"""Create the Elliott Bay outcome, telemetry, action and resource tables from original receipts."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import io
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent


def load(d,name):
    return json.loads((d/name).read_bytes())


def compact(row):
    return {k:v for k,v in row.items() if not isinstance(v,(tuple,list,dict))}


def emit(d,name,rows):
    fields=tuple(dict.fromkeys(k for row in rows for k in row))
    with (d/(name+".csv")).open("w",newline="") as f:
        w=csv.DictWriter(f,fields,lineterminator="\n");w.writeheader();w.writerows(rows)


def periods(obj):
    yield "all","2026-01–08",obj["all"]
    for m,g in obj["months"].items():yield "month",m,g


def export(d,r):
    out=defaultdict(list)
    def row(name,head,v):out[name].append({**head,**v})
    def coarse(prefix,z):
        row("coarsened_scores",prefix,compact(z))
        for a,patterns in z["by_assessment_and_feedback"].items():
            for b,rec in patterns.items():
                row("coarsened_strata",dict(**prefix,assessment_pattern=a,feedback_pattern=b),rec)
    def actions(head,plans):
        for design,q in plans.items():
            h=dict(**head,design=design)
            row("shift_contrasts",h,compact(q))
            for key,sub in q["parts"].items():row("shift_attribution",dict(**h,component=key),sub)
            for key,sub in q["by_direction"].items():row("directional_shift_contrasts",dict(**h,direction=key),sub)
    def losses(head,ls):
        for objective,vals in ls.items():row("score_contrasts",dict(**head,criterion=objective),vals)
    for s,sc in r["scenarios"].items():
        for c,cl in sc["clocks"].items():
            for level,m,g in periods(cl):
                head=dict(scenario=s,clock=c,level=level,period=m)
                row("coverage",head,{**compact(g),**{("complete_"+t):n for t,n in g["complete_state_counts"].items()}})
                for src,v in g["availability"]["cross"].items():
                    for name,n in v.items():row("availability_patterns",head,dict(assessment_pattern=src,feedback_pattern=name,hours=n))
                for side,vals in g["availability"]["by_direction"].items():row("availability_directions",dict(**head,direction=side),vals)
                for a,z in g["arms"].items():
                    h=dict(**head,arm=a)
                    for objective,vals in z["loss"].items():row("scores",dict(**h,criterion=objective),vals)
                    for name,rec in z["direct_marginals"].items():row("directional_marginals",dict(**h,direction=name),rec)
                    for design,rec in z["schedules"].items():
                        for name,vals in {"all":rec["all"],**rec["by_direction"]}.items():
                            row("shift_coverage",dict(**h,design=design,direction=name),vals)
                    coarse(dict(**head,first=a,second="",scoring_mask=s),z["supplied_loss"])
                for name,z in g["comparisons"].items():
                    a,b=name.split("_minus_");h=dict(**head,first=a,second=b)
                    losses(h,z["loss"]);actions(h,z["schedules"]);coarse(dict(**h,scoring_mask=s),z["supplied_loss"])
    for c,v in r["telemetry"]["clocks"].items():
        for level,m,g in periods(v):
            for arm,z in g["arms"].items():
                h=dict(scenario="masked_minus_natural",clock=c,level=level,period=m,first=arm,second=arm)
                losses(h,z["loss"]);actions(h,z["schedules"])
                for scoring_mask,rec in z["common_coarsened_loss"].items():coarse(dict(**h,scoring_mask=scoring_mask),rec)
                row("telemetry",h,{**compact(z),"common_natural_loss_delta_nats":z["common_coarsened_loss"]["natural"]["loss_nats"],
                    "common_masked_loss_delta_nats":z["common_coarsened_loss"]["masked"]["loss_nats"]})
    for name,rows in out.items():emit(d,name,rows)


def audit(d,r):
    for name in ("bounds_witness.csv.gz","schedule.csv.gz","schedule_ties.csv.gz"):
        with (d/name).open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==r[name]["sha256"]
    ends=defaultdict(lambda:([],[]))
    with gzip.open(d/"bounds_witness.csv.gz","rt",newline="") as f:
        for row in csv.DictReader(f):
            key=(row["scenario"],row["clock"],row["month"],row["quantity"]);a,b=ends[key]
            legal=row["feasible_states"].split("|");assert row["min_state"] in legal and row["max_state"] in legal
            a.append(float(row["min_delta"]));b.append(float(row["max_delta"]))
    assert sum(len(lo) for lo,_ in ends.values())==r["bounds_witness.csv.gz"]["rows"]
    for s,sc in r["scenarios"].items():
        for c,cl in sc["clocks"].items():
            for m,g in cl["months"].items():
                pair=g["comparisons"]["obs_minus_complete"]
                for label,names in (("schedule",r["designs"]),("loss",r["losses"])):
                    for name in names:
                        a,b=ends[s,c,m,label+"_"+name];assert len(a)==g["missing_either"]
                        if label=="loss":
                            d0=pair["loss"][name];x,y,base=d0["lower_nats"],d0["upper_nats"],d0["sum_complete_delta_nats"]
                        else:
                            d0=pair["schedules"][name];x,y,base=d0["lower"],d0["upper"],d0["observed_complete_hit_difference"]
                        assert math.isclose(x,base+math.fsum(a),abs_tol=1e-9) and math.isclose(y,base+math.fsum(b),abs_tol=1e-9)
            for name,pair in cl["all"]["comparisons"].items():
                for design,rec in pair["schedules"].items():
                    for key in ("observed_complete_hit_difference","lower","upper"):
                        assert rec[key]==sum(g["comparisons"][name]["schedules"][design][key] for g in cl["months"].values())


def choices(d,r):
    plans={};tot=Counter();arms=r["arms"]
    with gzip.open(d/"schedule.csv.gz","rt",newline="") as f:
        for z in csv.DictReader(f):
            key=(z["scenario"],z["clock"],z["timestamp"],z["design"]);slot=plans.setdefault(key,{})
            assert z["arm"] not in slot;slot[z["arm"]]=z["direction"]
            k=(z["scenario"],z["clock"],z["month"],z["design"],z["arm"]);tot[k]+=1;assert int(z["rank"])==tot[k]
    assert sum(tot.values())==r["schedule.csv.gz"]["rows"]
    heads=("scenario","clock","month","timestamp","design","any_disagreement",*arms)
    with gzip.open(d/"panels.csv.gz","rt",newline="") as f, (d/"shift_choices.csv.gz").open("wb") as b:
        with gzip.GzipFile(mode="wb",fileobj=b,filename="",mtime=0) as z,io.TextIOWrapper(z,encoding="utf-8",newline="") as out:
            w=csv.DictWriter(out,heads,lineterminator="\n");w.writeheader()
            for source in csv.DictReader(f):
                if source["phase"]!="scored":continue
                for design in r["designs"]:
                    key=(source["scenario"],source["clock"],source["timestamp"],design);slot=plans.pop(key,{})
                    chosen={a:slot.get(a,"unassigned") for a in arms}
                    w.writerow({**{k:source[k] for k in heads[:4]},"design":design,"any_disagreement":int(len(set(chosen.values()))>1),**chosen})
    assert not plans
    for k,n in tot.items():
        s,c,m,_,_=k;assert n==r["scenarios"][s]["clocks"][c]["months"][m]["budget"]


def resources(d,r):
    work=load(d,"work.json")["scenarios"];prices=load(d,"standalone_costs.json")["scenarios"]
    sch=load(d,"schedule_costs.json")["scenarios"];cost=[];s_cost=[]
    for s,path in r["scenarios"].items():
        for c,b in path["clocks"].items():
            after=work[s]["clocks"][c]["after_terminal"];n=b["all"]["intended_hours"]
            for a in r["arms"]:
                cal=after["calendars"][a if a in ("month","pooled","product") else "base"]
                head=after["arms"].get(a,{}) if a!="base" else {}
                pr=prices[s]["clocks"][c][a]
                rec=dict(scenario=s,clock=c,arm=a,hours=n,
                    calendar_peak_numeric_bytes=cal["peak_numeric_bytes"],head_peak_numeric_bytes=head.get("peak_state_array_bytes",0),
                    separate_numeric_peak_upper_bytes=head.get("peak_state_array_bytes",0)+cal["peak_numeric_bytes"])
                rec.update(compact(pr));rec.update({"median_"+k+"_ns":v for k,v in pr["median_ns"].items()})
                rec.update({"traced_"+k:v for k,v in pr["trace"].items()})
                rec.update({"native_"+k:v for k,v in compact(head).items()})
                for stage in ("warm","cut_work","scored"):rec.update({stage+"_"+k:v for k,v in head.get(stage,{}).items()})
                rec.update({"calendar_"+k:v for k,v in cal["work"].items()});cost.append(rec)
                for design in r["designs"]:
                    own=sch[s][c][a+"/"+design];sha=sch[s][c]["tie_keys"];extra=sch[s][c]["base/exclusive"]["median_ns"] if design=="fixed_base_hours" else 0
                    s_cost.append(dict(scenario=s,clock=c,arm=a,design=design,ranking_median_ns=own["median_ns"],hash_median_ns=sha["median_ns"],
                        base_hours_median_ns=extra,sum_of_medians_us_per_intended_hour=(own["median_ns"]+sha["median_ns"]+extra)/(1000*n),
                        own_ranking_us_per_hour=own["median_ns"]/(1000*n),peak_above_entry_bytes=own["traced_peak_above_entry"],temporary_peak_bytes=own["traced_temporary"]))
    emit(d,"costs",cost);emit(d,"schedule_costs",s_cost)
    return {(z["scenario"],z["clock"],z["arm"]):z for z in cost}


def fmt(x,d=2,sign=False):
    if x is None:return "—"
    return (f"{x:+,.{d}f}" if sign else f"{x:,.{d}f}")


def rng(x,y,n=0):
    return f"[{fmt(x,n)}, {fmt(y,n)}]"


def table(headers,rows):
    return "\n".join(["| "+" | ".join(headers)+" |","| "+" | ".join("---" for _ in headers)+" |",
                    *("| "+" | ".join(map(str,r))+" |" for r in rows)])


def key_result(group):
    return group["comparisons"]["obs_minus_complete"]


def evidence_direction(x):
    if x["lower"]>0:return "All compatible source outcomes favor the observed-reading tree."
    if x["upper"]<0:return "All compatible source outcomes favor the complete-only tree."
    if x["lower"]==x["upper"]==0:return "The issued schedules have equal coverage under every compatible completion."
    if x["lower"]<0<x["upper"]:return "Compatible source outcomes allow either tree to cover more events."
    return "The bounds permit equal coverage as well as a difference in one direction."


def report(d,r,prices):
    views={(s,c):v["all"] for s,b in r["scenarios"].items() for c,v in b["clocks"].items()}
    primary=views["masked","delayed"];z=key_result(primary);dec=z["schedules"]["exclusive"]
    lines=["# Elliott Bay, January–August 2026","",
       f"**Primary result.** The observed-reading growing tree minus the complete-only growing tree had a sharp range of **{rng(dec['lower'],dec['upper'])} exclusive hits** on their original schedules under the artificial outage and two-month feedback. "
       +evidence_direction(dec)+f" Both issued {primary['budget']:,} one-direction shifts. Of {primary['intended_hours']:,} intended hours, {primary['complete_pairs']:,} had both assessment readings available.",
       "", "The complete-pair hit subtotal for each plan is additive zero when there are no complete observations. Its hit rate and observed paired difference are then unavailable. "
       "The reported range uses both archived directions when available, including readings hidden from the learner. Each missing side retains its two possible outcomes. An observed quiet north rules out a north-only event; it leaves a south-only event possible. "
       "[Registered outcome definitions](OUTCOMES_PROTOCOL.md) · [Source validity and outages](source/README.md)","",
       "## Sensor coverage and public decisions",""]
    rows=[]
    for s in ("masked","natural"):
        g=views[s,"delayed"];av=g["availability"];di=av["by_direction"]
        for side,rec in di.items():
            rows.append([s,side,fmt(rec["assessment_known"],0),fmt(rec["naturally_unknown"],0),fmt(rec["recorded_zero"],0),
                fmt(rec["assessment_busy"],0),fmt(rec["supplied_known"],0),fmt(rec["withheld_known"],0),fmt(rec["suppressed_already_unknown"],0)])
    lines.extend([table(["Telemetry","Direction","Archived readings","Naturally unknown","Recorded zeros","Archived busy","Supplied readings","Known withheld","Already unknown on suppressed slots"],rows),"",
        "The same source edition evaluates both feedback paths. A date-level hash suppresses a named sensor before the masked learner receives a release. Natural feedback retains every usable direct reading. "
        "Calendar counts update from supplied complete pairs only. The public experiment changes the inputs a model receives; it does not identify how many pedestrians actually used a naturally missing direction. "
        "[Month-by-month source and administrative availability](availability_directions.csv) · [Assessment by supplied pattern](availability_patterns.csv)",""])
    rows=[]
    for (s,c),g in views.items():
        p=key_result(g);v=p["schedules"]["exclusive"]
        rows.append([s,c,g["budget"],fmt(v["observed_hit_difference"],0,True),rng(v["lower"],v["upper"]),v["shared_slot"],v["opposite_on_shared"],
            v["first_only_hours"],fmt(p["supplied_loss"]["loss_nats"],3,True),
            rng(p["loss"]["joint"]["lower_nats"],p["loss"]["joint"]["upper_nats"],2)])
    lines.extend([table(["Telemetry","Feedback","Shifts","Observed complete Δ hits","Full Δ hits","Same slot","Opposite on shared hour","Hours only obs chose","Supplied-feedback Δ nats","Full joint Δ nats"],rows),"",
        "Positive shifts favor the observed-reading tree; negative loss differences favor its forecasts. Coarsened loss is the negative log of the probability of the supplied bits: "
        "a one-meter reading uses its binary marginal and an entirely absent pair contributes zero. It directly measures forecasts of available telemetry. Exclusive utility needs both directions. "
        "[All forecast scores](scores.csv) · [Every paired latent loss and bound](score_contrasts.csv) · [Supplied-reading scores](coarsened_scores.csv) · [Scores stratified by both masks](coarsened_strata.csv)",""])
    rows=[]
    for (s,c),g in views.items():
        p=key_result(g)
        for mode,rec in p["schedules"].items():
            pp=rec["parts"];di=pp["opposite_shared_hour"];only=[pp[x] for x in ("first_only_hour","second_only_hour")]
            rows.append([s,c,mode,rng(rec["lower"],rec["upper"]),rng(di["lower"],di["upper"]),
                rng(sum(o["lower"] for o in only),sum(o["upper"] for o in only)),
                rng(rec["by_direction"]["northbound"]["lower"],rec["by_direction"]["northbound"]["upper"]),
                rng(rec["by_direction"]["southbound"]["lower"],rec["by_direction"]["southbound"]["upper"])])
    lines.extend([table(["Telemetry","Feedback","Schedule","Full Δ hits","Shared-hour reversal Δ","Changed-hour Δ","North Δ","South Δ"],rows),"",
        "Fixed-base-hour schedules give both policies the calendar base’s exclusive hours within each telemetry path. Ordinary-busy schedules select by the marginal probability that a single direction is busy. "
        "North and south extrema can use different completions of a shared physical hour; the full bounds optimize their paired sum directly. "
        "[All schedule comparisons](shift_contrasts.csv) · [Per-slot attribution](shift_attribution.csv) · [Directional contrasts](directional_shift_contrasts.csv) · [Every original selection](schedule.csv.gz) · [All hourly choices](shift_choices.csv.gz)","",
        "### Monthly limits on the primary contrast",""])
    rows=[]
    for m,g in r["scenarios"]["masked"]["clocks"]["delayed"]["months"].items():
        p=key_result(g);v=p["schedules"]["exclusive"];marg=p["loss"]["marginal"];f=p["supplied_loss"]
        rows.append([m,g["intended_hours"],g["budget"],g["complete_pairs"],g["availability"]["by_direction"]["northbound"]["supplied_known"],
                     rng(v["lower"],v["upper"]),fmt(f["loss_nats"],3,True),rng(marg["lower_nats"],marg["upper_nats"],2)])
    lines.extend([table(["Month","Issued hours","Shifts","Complete assessment","North supplied","Full exclusive Δ hits","Supplied Δ nats","Full averaged marginal Δ nats"],rows),"",
        "The bounds combine month by month because scheduling was fixed before release and each month had its own budget. "
        "[Monthly denominators and retrospective ceilings](coverage.csv) · [Primary attaining witnesses](bounds_witness.csv.gz)","",
        "## Fifteen original probability paths","",
        "Each entry in the shift columns is the absolute full-assessment range of exclusive hits. The four loss columns give observed coarsened nats under the corresponding actual supplied feedback. "
        "Two paths can evaluate differently on one sensor while their exclusive schedules coincide. Comparisons across telemetry scenarios use a common scoring mask in the next table.",""])
    rows=[]
    for a in r["arms"]:
        x=[views[s,c]["arms"][a] for s in ("masked","natural") for c in ("delayed","prompt")]
        intervals=[v["schedules"]["exclusive"]["all"] for v in x]
        rows.append([a,*(rng(v["identified_hits"],v["possible_hits_upper"]) for v in intervals),*(fmt(v["supplied_loss"]["loss_nats"]) for v in x)])
    lines.extend([table(["Path","Masked D shifts","Masked P shifts","Natural D shifts","Natural P shifts","Masked D nats","Masked P nats","Natural D nats","Natural P nats"],rows),"",
        "D is the two-block feedback delay and P the one-block delay. The four growing arms vary whether ranking, confirmation, both or neither use the observed-reading likelihood. "
        "The root arms use one leaf. Fixed warm alternatives, both likelihood-weighted stump banks, immediate growth and the quarter, month, pooled and independent-product calendar controls use the same issue times. "
        "[Path scores and full latent ranges](scores.csv) · [Confirmed and possible coverage for all paths, months, directions and schedules](shift_coverage.csv) · [Direct marginal descriptive scores](directional_marginals.csv)","",
        "## What losing a sensor changed","",
        "Each row compares the same policy under masked versus natural telemetry. The two forecasts in a pair are scored against the same naturally available readings, so a signed loss change reflects a change in forecasts. "
        "Negative favors the path trained with the administrative mask. The reported coverage range likewise fixes the same assessment state for both paths on a physical hour.",""])
    rows=[]
    for a in r["arms"]:
        zz=[r["telemetry"]["clocks"][c]["all"]["arms"][a] for c in ("delayed","prompt")]
        x=[z["schedules"]["exclusive"] for z in zz]
        rows.append([a,*(rng(v["lower"],v["upper"]) for v in x),
                     *(fmt(v["common_coarsened_loss"]["natural"]["loss_nats"],3,True) for v in zz),
                     *(fmt(v["common_coarsened_loss"]["masked"]["loss_nats"],3,True) for v in zz),
                     *(v["joint_material_differences"] for v in zz)])
    lines.extend([table(["Path","D Δ exclusive hits","P Δ exclusive hits","D common natural Δ nats","P common natural Δ nats",
                         "D common masked Δ nats","P common masked Δ nats","D changed hours","P changed hours"],rows),"",
        "Changed hours use a joint-probability tolerance of 10⁻¹². The export also gives the difference between each path’s *own* supplied loss. That descriptive number depends on how many readings are supplied as well as on the forecasts. "
        "[All within-policy telemetry contrasts](telemetry.csv) · [Timing and direction changes by month](shift_contrasts.csv)","",
        "## Structure, resources and reproducibility",""])
    me=d/"MECHANISM.md"
    if me.exists():
        lines.extend(["[Structural review and split-service audit](MECHANISM.md) · [Prospective stages](stage_service.csv) · [Review outcomes](review_service.csv) · [Served states](state_runs.csv) · [Split versus unsplit parent](split_parent.csv)",""])
    rows=[]
    for (s,c),g in views.items():
        for a in ("obs","complete","fit_obs","gate_obs","root_obs","root_complete","bank_obs","bank_complete","base"):
            z=prices[s,c,a]
            rows.append([s,c,a,fmt(z["median_cut_issue_ns"]/1e6,2),fmt(z["median_scored_issue_us_per_hour"],3),
                    fmt(z["median_scored_release_us_per_hour"],3),fmt(z["separate_numeric_peak_upper_bytes"]/1048576,3),
                    fmt(z["traced_total_traced_bytes"]/1048576,3),z.get("scored_ranked_candidates",0),z.get("scored_ineligible_splits",0)])
    lines.extend([table(["Scenario","Feedback","Model","First scored issue ms","Issue µs/hour","Release µs/hour","Numeric peak upper MiB","Python-visible peak MiB","Ranked candidates","Unsupported splits"],rows),"",
        "Three reordered standalone replays checked each original issue digest and the final model work. Issue timing includes first-issue commissioning; release timing includes terminal releases. "
        "A separate traced pass measures Python-visible allocation. Summing each head and calendar numeric peak gives an upper bound because they may occur at different times. "
        "The stump banks have their own expert-row, marginalization and contraction counts. Sorting and tie-key generation for observation shifts have separate three-pass timings. "
        "[All 60 native deployments and commissioning, work and memory](costs.csv) · [All 180 schedule pricing rows](schedule_costs.csv) · [Original costs](standalone_costs.json) · [Tie counts](schedule_ties.csv.gz)","",
        "Rebuild the tables from the immutable original outputs with the following command at the project root.","","```sh",
        "python3 -B research/growth_coordination_20261120/round_20/evaluation/make_report.py","```","",
        "[Original label-free forecast panels](panels.csv.gz) · [First execution receipt](execution_receipt.json) · [Machine-readable results](results.json) · [Report generator](make_report.py)"])
    (d/"RESULTS.md").write_text("\n".join(lines)+"\n")


def main(d):
    r=load(d,"results.json");audit(d,r);export(d,r);choices(d,r);prices=resources(d,r);report(d,r,prices)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--directory",type=Path,default=HERE)
    main(p.parse_args().directory)
