"""Reconcile issued field policies using published aggregate evidence."""

import argparse
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import median


ROUND = Path(__file__).resolve().parents[1]
PREVIOUS = ROUND.parent / "round_25" / "evaluation"
FIELD = ROUND / "evaluation"
SITES = ("broadway_2019", "broadway_2017", "fremont_2015")
WRAPPERS = ("uniform", "casewise", "hourly_common", "subset_common")


def read_json(path):
    return json.loads(path.read_bytes())


def close(x, y, tolerance=1e-8):
    assert math.isclose(x, y, rel_tol=0, abs_tol=tolerance), (x, y)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def table(directory, name, manifest):
    path = directory / name
    assert digest(path) == manifest[name]["sha256"]
    with gzip.open(path, "rt", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == manifest[name]["rows"]
    return rows


def inherited():
    """Prior absolute scores, schedule hits and full-grid movement on reused paths."""
    comparisons = {}
    for site in ("broadway", "fremont"):
        report = read_json(PREVIOUS / site / "results.json")
        for clock, path in report["scenarios"]["permanent"]["clocks"].items():
            total = path["all"]
            assert len(path["months"]) == 24
            movement = total["comparisons"]["domain_direct_vs_bank"]["changed_a"]
            monthly = [
                block["comparisons"]["domain_direct_vs_bank"]["changed_a"]
                for block in path["months"].values()
            ]
            assert sum(monthly) == movement
            arms = {}
            for name, values in total["arms"].items():
                audit = values["a"]["withheld"]
                schedule = values["schedules"]["a"]["all"]
                arms[name] = {
                    "audit": audit["observed_nats"],
                    "audit_intended": audit["intended"],
                    "audit_valid": audit["valid"],
                    "all_intended": values["a"]["all"]["intended"],
                    "hits": schedule["observed_hits"],
                    "shifts": schedule["shifts"],
                }
            assert len(arms) == 18
            comparisons[site, clock] = arms, movement, sum(m > 0 for m in monthly)
    return comparisons


def prices(directory, native, clock, arm, intended):
    unit = read_json(directory / "incremental_costs.json")["clocks"][clock][arm]["scored"]
    assert unit["rows"] == intended and unit["issues"] == 24
    incremental = median(unit["wall_ns"]) / (intended * 1000)
    close(incremental, unit["median_us_per_hour"])
    cost = read_json(native / "standalone_costs.json")["clocks"][clock]
    full = cost["domain_direct"]["median_scored_issue_us_per_hour"]
    return dict(incremental_us_hr=incremental, native_plus_wrapper_us_hr=full+incremental,
                wrapper_peak_traced_bytes=unit["peak_traced_bytes"])


def budgets(rows, arm, subset):
    matches = [r for r in rows if r["arm"] == arm and r["subset"] == subset]
    assert len(matches) == 24
    def total(key):
        return math.fsum(float(r[key]) for r in matches)
    for r in matches:
        n, valid, k = (int(r[key]) for key in ("n", "valid", "K_protection"))
        assert n == valid + int(r["missing"])
        worst, size = (float(r[key]) for key in ("all_labels_worst_nats","size_only_max_nats"))
        assert worst <= size + 1e-9
        if r["point_or_size_theorem_applies"] == "True":
            assert n and (arm != "subset_common" or n >= k)
            assert size <= n * math.log1p(.05) + 1e-9
        else:
            assert not n or (arm == "subset_common" and n < k)
        assert float(r["compatible_max_excess_nats"]) <= worst + 1e-9
    return dict(n=int(total("n")), valid=int(total("valid")),
                worst=total("all_labels_worst_nats"), observed=total("observed_additive_excess_nats"),
                compatible_min=total("compatible_min_excess_nats"),
                compatible_max=total("compatible_max_excess_nats"),
                below_k=sum(r["nonempty_below_K"]=="True" for r in matches),
                empty=sum(int(r["n"])==0 for r in matches))


def site_report(site, old, with_costs):
    directory = FIELD / site
    native = directory / "native" if site == "broadway_2019" else PREVIOUS / site.split("_")[0]
    meta = read_json(directory / "results.json")
    receipt = read_json(directory / "transform_receipt.json")
    original = read_json(native / "execution_receipt.json")
    assert meta["native_panel_sha256"] == receipt["native_panel_sha256"] == original["sha256"]["panels.csv.gz"]
    assert meta["transformed_sha256"] == receipt["sha256"]["transformed.csv.gz"]
    assert meta["primary"] == "casewise_vs_uniform" and meta["secondary"] == "subset_common_vs_hourly_common"
    issue_path = native / "issues.jsonl.gz"
    assert digest(issue_path) == original["sha256"][issue_path.name]
    issued_states = {}
    with gzip.open(issue_path, "rt") as stream:
        for line in stream:
            row = json.loads(line)
            if row["kind"]=="issue" and row["block"]>=24:
                issued_states[row["clock"],row["block"]] = row["arms"]["domain_direct"]["state"]
    assert len(issued_states)==48
    summary = directory / "transform_issues.jsonl.gz"
    assert digest(summary) == receipt["sha256"][summary.name]
    with gzip.open(summary,"rt") as f:
        cert = {(r["clock"],r["block"],r["arm"]): r for line in f if (r:=json.loads(line))["phase"]=="scored"}
    assert len(cert) == 2*24*4
    artifact = meta["artifacts"]
    groups_path = directory / "score_groups.json.gz"
    assert digest(groups_path) == artifact[groups_path.name]["sha256"]
    with gzip.open(groups_path, "rb") as stream:
        groups = json.load(stream)["scenarios"]["permanent"]["clocks"]
    exposure = table(directory, "exposure.csv.gz", artifact)
    all_budgets = table(directory, "same_set_budgets.csv.gz", artifact)
    result = {}
    for clock, path in groups.items():
        g, months = path["all"], list(path["months"].values())
        assert len(months)==24 and len(g["arms"])==22 and len(g["comparisons"])==231
        assert g["intended"] == sum(mo["intended"] for mo in months)
        prior = old.get((site.split("_")[0],clock)) if site != "broadway_2019" else None
        scores = {a:v["a"]["withheld"] for a,v in g["arms"].items()}
        if prior:
            for a,vals in prior[0].items():
                close(scores[a]["observed_nats"], vals["audit"])
                assert scores[a]["valid"] == vals["audit_valid"]
                assert g["arms"][a]["schedules"]["a"]["all"]["observed_hits"] == vals["hits"]
        allow = [r for r in all_budgets if r["clock"] == clock]
        output = result[clock] = dict(intended=g["intended"], schedule_K=g["budget"])
        output["growth_state_changes"] = {
            i: issued_states[clock,i] for i in range(24,48)
            if i==24 or issued_states[clock,i]!=issued_states[clock,i-1]
        }
        for tag in ("primary","secondary"):
            key = meta[tag]
            case, other = key.split("_vs_")
            comp = g["comparisons"][key]
            assert comp == meta["clocks"][clock][tag]
            part = comp["a"]["withheld"]
            close(part["additive_nats"],scores[other]["additive_nats"]-scores[case]["additive_nats"])
            close(part["additive_nats"],math.fsum(v["additive_nats"] for v in part["by_class"].values()))
            for name in ("intended","valid","missing","additive_nats","lower_nats","upper_nats"):
                close(part[name],math.fsum(m["comparisons"][key]["a"]["withheld"][name] for m in months))
            assert comp["changed_a"]==sum(m["comparisons"][key]["changed_a"] for m in months)
            schedules={}
            for plan, pair in comp["schedules"].items():
                hits = [g["arms"][a]["schedules"][plan]["all"] for a in (case,other)]
                assert len({h["shifts"] for h in hits}|{g["budget"]})==1
                assert hits[0]["additive_observed_hits"]-hits[1]["additive_observed_hits"]==pair["additive_observed_hit_gain"]
                assert pair["lower"]==sum(m["comparisons"][key]["schedules"][plan]["lower"] for m in months)
                assert pair["upper"]==sum(m["comparisons"][key]["schedules"][plan]["upper"] for m in months)
                schedules[plan] = dict(candidate_hits=hits[0]["observed_hits"], comparator_hits=hits[1]["observed_hits"],
                    candidate_hit_bounds=[hits[0]["identified_hits"],hits[0]["possible_hits"]],
                    comparator_hit_bounds=[hits[1]["identified_hits"],hits[1]["possible_hits"]],
                    shared_slots=pair["shared_slot"], contrast_bounds=[pair["lower"],pair["upper"]])
            output[tag] = dict(audit=part, same=g["intended"]-comp["changed_a"], changed=comp["changed_a"], schedules=schedules)
        output["audit_losses_ranks"] = {a:[v["observed_nats"],v["rank"]] for a,v in scores.items()}
        output["all_A"] = g["arms"]["bank"]["a"]["all"]
        output["month_coverage"] = {
            m: [v["arms"]["bank"]["a"]["withheld"][k] for k in ("valid","intended")]
            for m,v in path["months"].items()
        }
        for arm in WRAPPERS:
            rows = [r for r in exposure if r["arm"]==arm and r["clock"]==clock and r["subset"]=="all_intended"]
            assert len(rows)==24
            keys={"q_equals_g":"equal","fully_retained":"full","partially_retained":"partial","no_retained_move":"no_move"}
            totals={k:sum(int(r[k]) for r in rows) for k in keys}
            assert sum(totals.values())==g["intended"]
            for r in rows:
                issue=cert[clock,int(r["block"]),arm]
                for k,j in keys.items():
                    assert int(r[k])==issue[j]
            moved = g["intended"]-totals["q_equals_g"]
            active={r["month"] for r in rows if int(r["growth_disagrees"])>0}
            active_valid=sum(path["months"][m]["arms"]["bank"]["a"]["withheld"]["valid"] for m in active)
            active_busy=sum(path["months"][m]["arms"]["bank"]["a"]["withheld"]["by_class"]["busy"]["n"] for m in active)
            assert moved==g["comparisons"]["domain_direct_vs_bank"]["changed_a"]
            assert output["primary"]["same"]>=totals["q_equals_g"]
            if prior:
                assert (moved,len(active))==prior[1:]
            sets={name:budgets(allow,arm,name) for name in
                  ("audit_intended","audit_valid","schedule/a/bank",f"schedule/a/{arm}",
                   "schedule/exclusive/bank",f"schedule/exclusive/{arm}")}
            close(sets["audit_valid"]["observed"], scores[arm]["additive_nats"]-scores["bank"]["additive_nats"])
            output[arm]=dict(exposure=totals,growth_active_months=len(active),
                             valid_audit_in_growth_months=active_valid,busy_audit_in_growth_months=active_busy,budgets=sets)
            if with_costs:
                output[arm]["cost"]=prices(directory,native,clock,arm,g["intended"])
        if with_costs:
            costs=read_json(native/"standalone_costs.json")["clocks"][clock]
            output["underlying_issue_us_hr"]={a:v["median_scored_issue_us_per_hour"] for a,v in costs.items()}
            output["underlying_release_us_hr"]={a:v["median_scored_release_us_per_hour"] for a,v in costs.items()}
        primary=output["primary"]
        gain=primary["audit"]["observed_nats"]
        if site=="broadway_2019" and clock=="delayed":
            output["predictions"]=dict(nonpositive_primary=gain<=0 if gain is not None else None,
                                       agreement_at_least_90_percent=10*primary["same"]>=9*g["intended"])
        elif site=="broadway_2017":
            output["predictions"]=dict(exact_zero_primary=gain==0 and primary["changed"]==0)
        elif site=="fremont_2015" and clock=="delayed":
            output["predictions"]=dict(casewise_smaller_excess_than_full=scores["casewise"]["observed_nats"]<scores["domain_direct"]["observed_nats"],
                                       uniform_smaller_loss_than_casewise=gain<0)
    return result


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site",choices=SITES,action="append",help="Include only the specified published cohort(s).")
    parser.add_argument("--prices",action="store_true",help="Include separately measured native and incremental wrapper costs.")
    args=parser.parse_args()
    old=inherited()
    print(json.dumps({site:site_report(site,old,args.prices) for site in (args.site or SITES)},indent=2,allow_nan=False))
