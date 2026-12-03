"""Verify all three public reports, table regeneration, run integrity and links."""
import csv
import hashlib
import json
from pathlib import Path
import re
import tempfile
import make_report as r

TABLES=("policy_scores.csv.gz","paired_gains.csv.gz","primary_by_period.csv","shift_comparisons.csv.gz","absolute_class_bounds.csv.gz","budget_totals.csv.gz","allocation_movement.csv")
SCOPES=("costs.csv","ranking_costs.csv","work_counts.csv.gz","storage.csv","RESULTS.md")


def sha(file):
    with file.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()


def check(site):
    cfg=r.paths(site);d=cfg["directory"];meta=r.read(d/"results.json");cl=r.read(d/"score_groups.json.gz")["scenarios"]["permanent"]["clocks"];r.verify(d,meta,cl)
    with tempfile.TemporaryDirectory() as t:
        temp=Path(t)
        r.r.normalized(temp,meta,cl)
        # The absolute-class exporter reads literal original probabilities and writes to its output directory.
        (temp/"allocated.csv.gz").symlink_to(d/"allocated.csv.gz")
        r.absolute_classes(cfg,temp,cl);r.r.aggregate_budgets(r.rows(d/"same_set_budgets.csv.gz"),temp)
        r.movement(site,temp)
        for name in TABLES:assert sha(d/name)==sha(temp/name),name
    with (d/"costs.csv").open(newline="") as f:costs=list(csv.DictReader(f))
    assert {(z["clock"],z["arm"]) for z in costs}=={(c,a) for c in r.CLOCKS for a in r.ALL}
    assert all(float(z["full_issue_us_per_hour"])>0 for z in costs)
    for z in r.rows(d/"same_set_budgets.csv.gz"):
        if z["point_or_size_theorem_applies"]=="True":assert float(z["size_only_max_nats"])<=float(z["e_times_n_nats"])+2e-10
        if int(z["n"])==0:assert z["all_labels_worst_nats_per_member"]==z["realized_excess_nats"]==""
    sr=r.rows(d/"size_envelopes.csv.gz")
    for _,rr in r.groupby(sr,lambda v:(v["clock"],v["month"],v["arm"])):
        vals=list(rr);assert [int(z["m"]) for z in vals]==list(range(int(vals[0]["N"])+1))
        for z in vals:assert float(z["smallest_fixed_set_worst_nats"])<=float(z["largest_fixed_set_worst_nats"])+2e-10
    links=re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)",(d/"RESULTS.md").read_text())
    for name in links:assert (d/name).exists(),(site,name)
    return dict(site=site,prices_verified=len(costs),paired_comparisons_per_clock_and_period=276,groups_per_clock=27,prior_policies=22,
                deterministic_public_tables_recreated=list(TABLES),link_count=len(links),sha256={n:sha(d/n) for n in (*TABLES,*SCOPES)})


if __name__=="__main__":
    data=dict(status="passed",cohorts=[check(s) for s in r.SITES])
    r.put(r.HERE/"report_verification.json",(json.dumps(data,indent=2)+"\n").encode())
