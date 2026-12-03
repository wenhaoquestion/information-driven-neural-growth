"""Check the public reporting tables against the archived score groups without refitting."""
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import tempfile

from make_report import absolute_class_bounds,aggregate_budgets,ALL,CLOCKS,HERE,SITES,normalized,paths,put,read,rows


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(site):
    d=paths(site)["directory"];meta=read(d/"results.json");clocks=read(d/"score_groups.json.gz")["scenarios"]["permanent"]["clocks"]
    outputs=("policy_scores.csv.gz","paired_gains.csv.gz","primary_by_period.csv","shift_comparisons.csv.gz","absolute_class_bounds.csv.gz","budget_totals.csv.gz")
    with tempfile.TemporaryDirectory() as t:
        temp=Path(t);normalized(temp,meta,clocks);absolute_class_bounds(site,d,clocks,temp);aggregate_budgets(rows(d/"same_set_budgets.csv.gz"),temp)
        if any(sha(temp/k)!=sha(d/k) for k in outputs):raise ValueError("Deterministic compact table mismatch")
    for name,data in meta["artifacts"].items():assert sha(d/name)==data["sha256"]
    absolute={(r["clock"],r["period"],r["arm"],r["sample"],r["label"]):r for r in rows(d/"absolute_class_bounds.csv.gz")}
    for c,branch in clocks.items():
        for period,group in (("all",branch["all"]),*branch["years"].items(),*branch["months"].items()):
            for a,arm in group["arms"].items():
                for target,z in arm["a"].items():
                    cls=[absolute[c,period,a,target,y] for y in ("quiet","busy")]
                    assert math.isclose(sum(float(v["lower_full_class_nats"]) for v in cls),z["additive_nats"],abs_tol=2e-10)
                    extremes=sum(float(v[k]) for k in ("lower_full_class_nats","upper_full_class_nats") for v in cls)
                    assert math.isclose(extremes,z["lower_nats"]+z["upper_nats"],abs_tol=2e-10)
    for c,g in clocks.items():
        assert len(g["months"])==24 and len(g["years"])==2
        assert len(g["all"]["arms"])==22 and len(g["all"]["comparisons"])==231
        for key,comparison in g["all"]["comparisons"].items():
            a,b=key.split("_vs_")
            for target,z in comparison["a"].items():
                raw=g["all"]["arms"];delta=raw[b]["a"][target]["additive_nats"]-raw[a]["a"][target]["additive_nats"]
                monthly=sum(v["comparisons"][key]["a"][target]["additive_nats"] for v in g["months"].values())
                subtotal=sum(v["additive_nats"] for v in z["by_class"].values())
                assert all(math.isclose(z["additive_nats"],x,abs_tol=2e-10) for x in (delta,monthly,subtotal))
                assert math.isclose(z["lower_nats"],sum(v["comparisons"][key]["a"][target]["lower_nats"] for v in g["months"].values()),abs_tol=2e-10)
                assert math.isclose(z["upper_nats"],sum(v["comparisons"][key]["a"][target]["upper_nats"] for v in g["months"].values()),abs_tol=2e-10)
            for design,z in comparison["schedules"].items():
                if z["first_only_hours"]==z["second_only_hours"]==z["opposite_on_shared"]==0:assert z["lower"]==z["upper"]==0
                for bound in ("lower","upper"):assert z[bound]==sum(v["comparisons"][key]["schedules"][design][bound] for v in g["months"].values())
    with (d/"costs.csv").open(newline="") as f:costs=list(csv.DictReader(f))
    assert {(r["clock"],r["arm"]) for r in costs}=={(c,a) for c in CLOCKS for a in ALL}
    assert all(float(r["full_issue_us_per_hour"])>0 for r in costs)
    valid_links=re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)",(d/"RESULTS.md").read_text())
    assert all((d/x).exists() for x in valid_links)
    for r in rows(d/"same_set_budgets.csv.gz"):
        if r["point_or_size_theorem_applies"]=="True":assert float(r["size_only_max_nats"])<=float(r["e_times_n_nats"])+2e-10
        if int(r["n"])==0:assert r["all_labels_worst_nats_per_member"]==r["realized_excess_nats"]==""
    files=(*outputs,"costs.csv","ranking_costs.csv","work_counts.csv.gz","storage.csv","RESULTS.md")
    return dict(site=site,periods_per_clock=27,arms=22,pairs=231,clocks=2,policy_cost_rows=len(costs),verified_relative_links=len(valid_links),
                sha256={n:sha(d/n) for n in files},deterministic_tables_independently_regenerated=list(outputs))


if __name__=="__main__":
    receipt=dict(status="passed",checks="Compare retained scores to both raw absolute totals and signed classes, add calendar periods for all gain and hit bounds, verify nulls and risk inequalities, regenerate normalized CSV bytes, validate links and price coverage.",sites=[verify(s) for s in SITES])
    put(HERE/"report_verification.json",(json.dumps(receipt,indent=2)+"\n").encode())
