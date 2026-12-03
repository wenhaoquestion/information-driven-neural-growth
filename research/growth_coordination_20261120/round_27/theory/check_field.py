"""Independent reconciliation of published aggregate Seattle field evidence."""

import argparse
import csv
import gzip
import hashlib
import json
import math
from collections import Counter
from pathlib import Path
from statistics import median


DIRECTORY = Path(__file__).resolve().parents[1] / "evaluation"
PREVIOUS = DIRECTORY.parents[1] / "round_26" / "evaluation"
SITES = ("broadway_2019", "broadway_2017", "fremont_2015")


def load(path):
    if path.suffix == ".gz":
        with gzip.open(path, "rt") as stream:
            return json.load(stream)
    return json.loads(path.read_bytes())


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def equal(a, b, tol=1e-9):
    assert math.isclose(a, b, abs_tol=tol, rel_tol=0), (a,b)


def csv_rows(path):
    with gzip.open(path,"rt",newline="") as stream:
        return list(csv.DictReader(stream))


def old_scores(site):
    directory = PREVIOUS / site
    receipt = load(directory/"results.json")
    filename = "score_groups.json.gz"
    assert sha(directory/filename)==receipt["artifacts"][filename]["sha256"]
    clocks=load(directory/filename)["scenarios"]["permanent"]["clocks"]
    return {clock:(path["all"],{month:v["arms"]["bank"]["a"]["withheld"] for month,v in path["months"].items()})
            for clock,path in clocks.items()}


def issued_differences(directory, receipt, old):
    """Read only pre-assessment forecasts. R26 monthly aggregates identify the newest-window pricing subsets."""
    path=directory/"allocated.csv.gz"
    assert sha(path)==receipt["sha256"][path.name]
    changes={clock:{} for clock in old}
    costs={clock:[] for clock in old}
    hidden={clock:[] for clock in old}
    audit_n={clock:Counter() for clock in old}
    with gzip.open(path,"rt",newline="") as f:
        for row in csv.DictReader(f):
            if row["phase"]!="scored":
                continue
            clock,month=row["clock"],row["month"]
            a,m=map(float,(row["m_allocator"],row["m_menu"]))
            bucket=changes[clock].setdefault(month,[0,0])
            bucket[0]+=int(a!=m)
            bucket[1]+=int(abs(a-m)>1e-12)
            if directory.name!="broadway_2019":
                continue
            key=f"R26-A|j4vh-b42a|{row['timestamp'][:10]}".encode()
            if hashlib.sha256(key).digest()[0]>=64:
                continue
            audit_n[clock][month]+=1
            quiet=math.log1p((m-a)/(1-m))
            busy=math.log1p((a-m)/m)
            old_month=old[clock][1][month]
            if not old_month["valid"]:
                hidden[clock].append((month,quiet,busy))
            elif a!=m:
                assert old_month["missing"]==0 and old_month["by_class"]["busy"]["n"]==0
                costs[clock].append(quiet)
    result={}
    for clock in old:
        result[clock]={"monthly_changes":changes[clock]}
        if directory.name!="broadway_2019":
            continue
        assert all(audit_n[clock][mo]==v["intended"] for mo,v in old[clock][1].items())
        signed=math.fsum(costs[clock])
        unknown=hidden[clock]
        previous=[(q,b) for month,q,b in unknown if "2020-09"<=month<="2020-11"]
        outside=[(q,b) for month,q,b in unknown if not "2020-09"<=month<="2020-11"]
        assert len(previous)==455 and len(outside)==744 and all(q==b==0 for q,b in outside)
        baseline=math.fsum([signed,*(q for q,_ in previous)])
        increments=sorted(b-q for q,b in previous)
        curve=[(math.fsum([baseline,*increments[:j]]),math.fsum([baseline,*increments[len(increments)-j:]]))
               for j in range(len(increments)+1)]
        result[clock].update(measured=signed,changed_in_455=sum(q!=b for q,b in previous),
            full_range=[math.fsum([signed,*(min(q,b) for q,b in previous)]),
                        math.fsum([signed,*(max(q,b) for q,b in previous)])],subgroup_curve=curve)
    return result


def scores(current, previous):
    arms = current["arms"]
    for name,old_arm in previous["arms"].items():
        arm = arms[name]
        assert arm["schedules"] == old_arm["schedules"]
        for target, entries in old_arm["a"].items():
            assert all(arm["a"][target][k]==v for k,v in entries.items() if k!="rank")
    for name,entry in previous["comparisons"].items():
        assert current["comparisons"][name] == entry
    assert len(previous["comparisons"])==231 and len(current["comparisons"])==276
    return {n:{"loss":v["a"]["withheld"]["observed_nats"],"rank":v["a"]["withheld"]["rank"]} for n,v in arms.items()}


def primary(current, monthly):
    name = "allocator_vs_menu"
    pair=current["comparisons"][name]
    audit=pair["a"]["withheld"]
    cases=[m["comparisons"][name] for m in monthly.values()]
    for k in ("valid","intended","missing","additive_nats","lower_nats","upper_nats"):
        equal(audit[k],math.fsum(m["a"]["withheld"][k] for m in cases))
    for k in ("changed_a","materially_changed_a"):
        assert pair[k]==sum(m[k] for m in cases)
    abs_loss = [current["arms"][a]["a"]["withheld"]["additive_nats"] for a in ("menu","allocator")]
    equal(audit["additive_nats"],abs_loss[0]-abs_loss[1])
    busy,quiet=(audit["by_class"][k] for k in ("busy","quiet"))
    equal(busy["additive_nats"]+quiet["additive_nats"],audit["additive_nats"])
    membership={}
    for plan,stats in pair["schedules"].items():
        arms=[current["arms"][a]["schedules"][plan]["all"] for a in ("allocator","menu")]
        assert stats["additive_observed_hit_gain"]==arms[0]["additive_observed_hits"]-arms[1]["additive_observed_hits"]
        assert stats["shared_hour"]+stats["first_only_hours"]==current["budget"]
        assert stats["shared_slot"]+stats["opposite_on_shared"]==stats["shared_hour"]
        for k in ("lower","upper","shared_slot"):
            equal(stats[k],sum(m["schedules"][plan][k] for m in cases))
        membership[plan]=dict(quota=current["budget"],shared=stats["shared_slot"],
            observed=[v["observed_hits"] for v in arms],absolute_ranges=[[v["identified_hits"],v["possible_hits"]] for v in arms],
            paired_range=[stats["lower"],stats["upper"]])
    changed={mo:[m["comparisons"][name]["changed_a"],m["comparisons"][name]["materially_changed_a"]]
             for mo,m in monthly.items() if m["comparisons"][name]["changed_a"]}
    return dict(intended=current["intended"],audit=audit,changed=changed,schedule=membership)


def check_curve(bounds):
    """Fixed-count extrema are cumulative ordered sums of binary increments."""
    n=len(bounds)-1
    equal(bounds[0][0],bounds[0][1])
    equal(bounds[n][0],bounds[n][1])
    for j,(lo,hi) in enumerate(bounds):
        assert lo <= hi+1e-10
        equal(lo+bounds[n-j][1],bounds[0][0]+bounds[n][0])
        if 0<j<n:
            assert lo-bounds[j-1][0]<=bounds[j+1][0]-lo+1e-10
            assert hi-bounds[j-1][1]>=bounds[j+1][1]-hi-1e-10


def cardinalities(all_bounds, subgroup, audit):
    """On the 744 neutral missing hours every target contributes exactly zero."""
    assert (len(all_bounds),len(subgroup))==(1200,456)
    check_curve(subgroup)
    check_curve(all_bounds)
    for j,(lo,hi) in enumerate(all_bounds):
        admissible=subgroup[max(0,j-744):min(j,455)+1]
        equal(lo,min(v[0] for v in admissible))
        equal(hi,max(v[1] for v in admissible))
    equal(min(v[0] for v in all_bounds),audit["lower_nats"])
    equal(max(v[1] for v in all_bounds),audit["upper_nats"])
    return {"all_quiet":all_bounds[0][0],"all_busy":all_bounds[-1][0],
            "first_455_busy_permitting_negative":next((j for j,v in enumerate(subgroup) if v[0]<0),None),
            "first_455_busy_permitting_positive":next((j for j,v in enumerate(subgroup) if v[1]>0),None),
            "point_at_zero_every_455_count":all(v[0]==v[1]==0 for v in subgroup)}


def issue_summary(ledger, clock, monthly):
    counts,choice,active=Counter(),Counter(),[]
    work,fallback=Counter(),Counter()
    same_digest=0
    min_slack=math.inf
    max_gap=0
    self_gain=[]
    for block in range(24,48):
        alloc,menu=(ledger[clock,block,a] for a in ("allocator","menu"))
        assert alloc["N"]==menu["N"] and alloc["K"]==menu["K"]==max(1,alloc["N"]//10)
        counts[alloc["path"]]+=1
        choice[menu["menu_choice"]]+=1
        for k in ("threshold_steps","dual_steps","repair_steps","exact_equal_kkt_checks"):
            work[k]+=alloc["work"].get(k,0)
        reason=alloc["certificate"].get("fallback_reason")
        if reason:
            fallback[reason]+=1
        if alloc["growth_disagreement"]:
            active.append(alloc["month"])
        if alloc["sha256"]==menu["sha256"]:
            same_digest+=1
            assert monthly[alloc["month"]]["comparisons"]["allocator_vs_menu"]["changed_a"]==0
        min_slack=min(min_slack,*(r["K"]*r["allowance"]-r["top_k_sum_c"] for r in (alloc,menu)))
        max_gap=max(max_gap,alloc["gap_bound"])
        self_gain.append(menu["objective"]-alloc["objective"])
    assert min_slack>=-3e-11
    return dict(paths=dict(counts),menu_choices=dict(choice),active=active,identical_joint_and_A_issues=same_digest,
                max_certified_gap=max_gap,min_emitted_budget_slack=min_slack,
                solver_work=dict(work),reported_fallbacks=dict(fallback),gain_from_rounded_objective_totals=math.fsum(self_gain))


def counts_and_prices(rows):
    keys=("n","known","busy","quiet","q_equals_g","full_growth","partial_growth","zero_growth",
          "allocator_menu_changed","allocator_menu_materially_changed")
    res={k:sum(int(r[k]) for r in rows) for k in keys}
    for k in ("primary_additive_gain_nats","primary_full_lower_nats","primary_full_upper_nats","own_worst_excess_nats"):
        res[k]=math.fsum(float(r[k]) for r in rows)
    assert res["known"]==res["busy"]+res["quiet"]
    assert res["n"]==res["q_equals_g"]+res["full_growth"]+res["partial_growth"]+res["zero_growth"]
    return res


def compute_costs(directory, native, clock, intended):
    receipt=load(directory/"incremental_costs.json")
    assert receipt["allocation_receipt_sha256"]==sha(directory/"allocation_receipt.json")
    timing=receipt["clocks"][clock]
    combined=load(directory/"allocation_costs.json")
    assert combined["incremental_cost_sha256"]==sha(directory/"incremental_costs.json")
    assert combined["native_cost_sha256"]==sha(native/"standalone_costs.json")
    base=load(native/"standalone_costs.json")["clocks"][clock]["domain_direct"]
    out={}
    for arm in ("allocator","menu"):
        value=timing[arm]["scored"]
        assert value["rows"]==intended and value["issues"]==24
        incremental=median(value["wall_ns"])/(intended*1000)
        equal(incremental,value["median_us_per_hour"])
        baseline=base["median_scored_issue_us_per_hour"]
        out[arm]=dict(incremental_us_per_intended_hour=incremental,native_issue_us_per_hour=baseline,
            component_sum_us_per_hour=baseline+incremental,cpu_us_per_hour=value["median_cpu_us_per_hour"],
            new_peak_traced_bytes=value["peak_traced_bytes"],native_release_us_per_hour=base["median_scored_release_us_per_hour"])
        equal(combined["clocks"][clock][arm]["component_sum_issue_us_per_hour"],baseline+incremental)
    return out


def audit_site(site, with_costs):
    directory=DIRECTORY/site
    prior=PREVIOUS/site
    native=prior/"native" if site=="broadway_2019" else PREVIOUS.parents[1]/"round_25"/"evaluation"/site.split("_")[0]
    meta=load(directory/"results.json")
    receipt=load(directory/"allocation_receipt.json")
    assert meta["primary"]=="allocator_vs_menu" and meta["cohort"]=="retrospective"
    assert meta["native_panel_sha256"]==receipt["native_panel_sha256"]
    assert meta["r26_protected_panel_sha256"]==receipt["transformed_sha256"]
    assert meta["allocated_sha256"]==receipt["sha256"]["allocated.csv.gz"]
    assert sha(prior/"transform_receipt.json")==receipt["prior_transform_receipt_sha256"]
    assert sha(prior/"score_groups.json.gz")==meta["prior_scores_sha256"]
    assert sha(native/"execution_receipt.json")==receipt["native_receipt_sha256"]
    filename="allocation_issues.jsonl.gz"
    assert sha(directory/filename)==receipt["sha256"][filename]
    with gzip.open(directory/filename,"rt") as stream:
        ledger={(r["clock"],r["block"],r["arm"]):r for line in stream if (r:=json.loads(line))["phase"]=="scored"}
    assert len(ledger)==96
    old=old_scores(site)
    direct=issued_differences(directory,receipt,old)
    names=("score_groups.json.gz","issue_risk.csv.gz","exposure.csv.gz","missing_cardinality.csv.gz","same_set_budgets.csv.gz")
    for name in names:
        assert sha(directory/name)==meta["artifacts"][name]["sha256"]
    groups=load(directory/names[0])["scenarios"]["permanent"]["clocks"]
    issue,expo,cards,budgets=(csv_rows(directory/name) for name in names[1:])
    out={}
    for clock, path in groups.items():
        full,monthly=path["all"],path["months"]
        assert len(monthly)==24 and full["comparisons"][meta["primary"]]==meta["clocks"][clock]["primary"]
        rec=out[clock]=dict(primary=primary(full,monthly),loss_ranks=scores(full,old[clock][0]),issue=issue_summary(ledger,clock,monthly))
        p=rec["primary"]
        assert p["changed"]=={m:v for m,v in direct[clock]["monthly_changes"].items() if v[0]}
        valid=p["audit"]["valid"]
        affected=rec["issue"]["active"]
        rec["active_months_materially_different"]=sum(p["changed"].get(m,[0,0])[1]>0 for m in affected)
        changes=sum(v[0] for v in p["changed"].values())
        assert changes==p["intended"]-meta["clocks"][clock]["exact_forecast_ties_total"]
        risk=[r for r in issue if r["phase"]=="scored" and r["clock"]==clock and r["arm"]=="allocator"]
        rec["candidate_valued_gain"]=math.fsum(float(r["primary_valued_gain_nats"]) for r in risk)
        equal(rec["candidate_valued_gain"],rec["issue"]["gain_from_rounded_objective_totals"])
        assert len(risk)==24
        for r in risk:
            changed=p["changed"].get(r["month"],[0,0])
            assert changed==[int(r["N"])-int(r["identical"]),int(r["materially_changed"])]
        sub=rec["exposure"]={}
        for tag in ("all_intended","audit_valid","audit_missing","audit_moved_missing","audit_moved_known","audit_unchanged_known","audit_unchanged_missing"):
            rr=[r for r in expo if r["clock"]==clock and r["arm"]=="allocator" and r["subset"]==tag]
            assert len(rr)==24
            sub[tag]=counts_and_prices(rr)
        assert sub["all_intended"]["allocator_menu_changed"]==changes
        assert valid-meta["clocks"][clock]["exact_forecast_ties_valid_held"]==sub["audit_valid"]["allocator_menu_changed"]
        for edge in ("lower","upper"):
            equal(p["audit"][edge+"_nats"],sub["audit_valid"]["primary_additive_gain_nats"]+
                  sub["audit_missing"]["primary_full_"+edge+"_nats"])
        schedule=rec["same_set"]={}
        for arm in ("allocator","menu"):
            schedule[arm]={}
            for design in ("a","exclusive"):
                for policy in ("allocator","menu","bank"):
                    key=f"schedule/{design}/{policy}"
                    rr=[r for r in budgets if r["clock"]==clock and r["arm"]==arm and r["subset"]==key]
                    assert len(rr)==24 and sum(int(r["n"]) for r in rr)==full["budget"]
                    assert all(int(r["n"])==int(r["K_protection"]) and float(r["all_labels_worst_nats"])<=float(r["e_times_n_nats"])+3e-11 for r in rr)
                    schedule[arm][key]=[math.fsum(float(r[k]) for r in rr) for k in ("observed_additive_excess_nats","all_labels_worst_nats")]
        curves={}
        for name in {r["subset"] for r in cards if r["clock"]==clock}:
            rr=sorted((r for r in cards if r["clock"]==clock and r["subset"]==name),key=lambda r:int(r["exactly_busy"]))
            assert [int(r["exactly_busy"]) for r in rr]==list(range(int(rr[0]["unknown_in_stratum"])+1))
            curves[name]=[(float(r["full_audit_gain_lower_nats"]),float(r["full_audit_gain_upper_nats"])) for r in rr]
        if site=="broadway_2019":
            assert [sub[k]["n"] for k in ("audit_moved_known","audit_moved_missing","audit_unchanged_missing")]==[96,455,744]
            assert sub["audit_moved_known"]["busy"]==sub["audit_unchanged_missing"]["allocator_menu_changed"]==0
            rec["cardinalities"]=cardinalities(curves["all_missing_audit"],curves["original_moved_missing_audit"],p["audit"])
            own=direct[clock]
            equal(own["measured"],p["audit"]["observed_nats"])
            assert own["changed_in_455"]==sub["audit_moved_missing"]["allocator_menu_changed"]
            for (a,b),(c,d) in zip(own["subgroup_curve"],curves["original_moved_missing_audit"],strict=True):
                equal(a,c)
                equal(b,d)
            for v,k in zip(own["full_range"],("lower_nats","upper_nats")):
                equal(v,p["audit"][k])
            if clock=="delayed":
                rec["predictions"]=dict(material_change_in_active_issue=rec["active_months_materially_different"]>=1,
                                        magnitude_below_previous=abs(p["audit"]["observed_nats"])<.1575512)
        else:
            check_curve(curves["all_missing_audit"])
            if site=="broadway_2017":
                rec["predictions"]=dict(exact_zero_gain_and_bounds=all(p["audit"][k]==0 for k in ("observed_nats","lower_nats","upper_nats")))
            elif clock=="delayed":
                rec["predictions"]=dict(magnitude_below_previous=abs(p["audit"]["observed_nats"])<3.404280)
        if with_costs:
            rec["costs"]=compute_costs(directory,native,clock,p["intended"])
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site",choices=SITES,action="append")
    parser.add_argument("--prices",action="store_true",help="Verify native plus incremental issue timing receipts.")
    args=parser.parse_args()
    print(json.dumps({site:audit_site(site,args.prices) for site in (args.site or SITES)},indent=2,allow_nan=False))
