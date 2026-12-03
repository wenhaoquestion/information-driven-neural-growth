"""Read original assessments, retain the registered data exports and render each cohort."""
import argparse
import csv
from decimal import Decimal, localcontext
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import os
from collections import defaultdict
from itertools import groupby
import numpy as np

import outcomes as o
from cohorts import HERE,ROUND26,paths,SITES

r=o.prior_module("field_r26_report","make_report.py");r.TRIALS=("allocator_vs_menu",)
ALL=o.ALL;NEW=o.NEW;CLOCKS=o.frozen.CLOCKS;TITLE=r.TITLES
read=r.read;rows=r.rows;csvfile=r.csvfile;table=r.table;put=r.put;groups=r.groups
TARGET="allocator_vs_menu"


def num(x,p=4,sign=False):
    if x is None or x=="":return "—"
    x=float(x)
    if x!=0 and abs(x)<.5*10**(-p):return format(x,"+.3g" if sign else ".3g")
    return r.n(x,p,sign)


def span(v,lo="lower_nats",hi="upper_nats",p=4):
    return "["+num(v[lo],p,True)+", "+num(v[hi],p,True)+"]"


def absolute_classes(cfg,d,clocks):
    out=rows(cfg["prior"]/"absolute_class_bounds.csv.gz");inc=defaultdict(list)
    with gzip.open(cfg["source"]/"assessment.csv.gz","rt") as f:unknown={z["timestamp"] for z in csv.DictReader(f) if z[cfg["a"]]==""}
    with (cfg["source"]/"day_mask.csv").open() as f:held={z["date"] for z in csv.DictReader(f) if z["A_held_out"]=="1"}
    with gzip.open(d/"allocated.csv.gz","rt") as f:
        for (c,phase,mo),rr in groupby(csv.DictReader(f),lambda x:tuple(x[k] for k in ("clock","phase","month"))):
            if phase!="scored":continue
            missed=[x for x in rr if x["timestamp"] in unknown]
            ah=np.array([x["timestamp"][:10] in held for x in missed],bool)
            for a in NEW:
                v=np.array([float(x["m_"+a]) for x in missed])
                for target,mask in (("all",np.ones(len(v),bool)),("withheld",ah),("nonwithheld",~ah)):
                    for label,loss in (("busy",-np.log(v[mask])),("quiet",-np.log1p(-v[mask]))):
                        for period in (mo,mo[:4],"all"):inc[c,period,a,target,label].append(math.fsum(loss))
    for c,cl in clocks.items():
        for period,g in groups(cl):
            for a in NEW:
                for target,z in g["arms"][a]["a"].items():
                    for cls,v in z["by_class"].items():
                        subtotal=v["additive_nats"]
                        out.append(dict(clock=c,period=period,arm=a,sample=target,label=cls,observed_class_count=v["n"],unknown_A=z["missing"],
                            observed_class_nats=v["nats"],additive_nats=subtotal,lower_full_class_nats=subtotal,upper_full_class_nats=subtotal+math.fsum(inc[c,period,a,target,cls])))
    csvfile(d,"absolute_class_bounds.csv.gz",out)


def movement(site,d):
    """Compare the emitted binary worst prices on each identical timestamp."""
    cfg=paths(site)
    with gzip.open(cfg["source"]/"assessment.csv.gz","rt") as f:
        labels={r["timestamp"]:int(r[cfg["a"]]) if r[cfg["a"]]!="" else -1 for r in csv.DictReader(f)}
    with (cfg["source"]/"day_mask.csv").open() as f:days={r["date"] for r in csv.DictReader(f) if r["A_held_out"]=="1"}
    output=[]
    with gzip.open(d/"allocated.csv.gz","rt") as f:
        for (c,phase,mo),rr in groupby(csv.DictReader(f),lambda r:tuple(r[k] for k in ("clock","phase","month"))):
            if phase!="scored":continue
            zz=list(rr);yv=np.array([labels[z["timestamp"]] for z in zz]);held=np.array([z["timestamp"][:10] in days for z in zz])
            a,b=(np.array([float(z["c_"+arm]) for z in zz]) for arm in NEW);diff=a-b
            for subset,mask in (("all",np.ones(len(a),bool)),("audit_valid",held&(yv>=0)),("audit_missing",held&(yv<0)),("audit_quiet",held&(yv==0)),("audit_busy",held&(yv==1))):
                v=diff[mask]
                output.append(dict(clock=c,month=mo,subset=subset,n=len(v),allocator_spends_more=int((v>0).sum()),allocator_spends_less=int((v<0).sum()),
                                  equal_charge=int((v==0).sum()),sum_spending_increases_nats=math.fsum(v[v>0]),sum_spending_decreases_nats=math.fsum(-v[v<0]),
                                  max_allocator_singleton_nats=float(np.max(a[mask])) if mask.any() else None,max_menu_singleton_nats=float(np.max(b[mask])) if mask.any() else None))
    csvfile(d,"allocation_movement.csv",output);return output


def compute_costs(site,d,clocks):
    cfg=paths(site);fees=r.read(d/"allocation_costs.json")["clocks"];schedule=r.read(d/"schedule_costs.json");prices=[]
    with (cfg["prior"]/"costs.csv").open(newline="") as f:old=list(csv.DictReader(f))
    for c in CLOCKS:
        for a in NEW:
            v=fees[c][a];native=next(z for z in old if z["clock"]==c and z["arm"]=="domain_direct")
            prices.append(dict(clock=c,arm=a,intended_hours=clocks[c]["all"]["intended"],scope="sum of measured frozen native growth and actual new issue-only calls",
                incremental_us_per_hour=v["incremental_us_per_hour"],incremental_cpu_us_per_hour=v["incremental_cpu_us_per_hour"],component_sum_issue_us_per_hour=v["component_sum_issue_us_per_hour"],
                full_issue_us_per_hour=v["component_sum_issue_us_per_hour"],full_release_us_per_hour=v["native_release_us_per_hour"],transform_peak_traced_bytes=v["incremental_peak_traced_bytes"],
                trace_upper_component_sum_bytes=v["peak_traced_sum_upper_estimate_bytes"],peak_numeric_components_sum_bytes=native["peak_numeric_components_sum_bytes"],
                transform_state_between_issues_bytes=v["persistent_transform_state_bytes"]))
        for z in old:
            if z["clock"]==c:prices.append({**z,"scope":"R26 archived "+z["scope"]})
    csvfile(d,"costs.csv",prices);rank=[]
    for c in CLOCKS:
        totals=clocks[c]["all"]["intended"]
        for a in ALL:
            for design in o.frozen.DESIGNS:
                x=schedule["clocks"][c][a+"/"+design];tie=schedule["clocks"][c]["tie_keys"]
                rank.append(dict(clock=c,arm=a,design=design,calls=x["calls"],median_rank_us_per_hour=x["median_ns"]/totals/1000,median_shared_keys_us_per_hour=tie["median_ns"]/totals/1000,
                    peak_above_entry_bytes=x["peak_above_entry"],temporary_bytes=x["temporary_bytes"]))
    csvfile(d,"ranking_costs.csv",rank)
    workload=[]
    for z in rows(d/"issue_risk.csv.gz"):
        for key,v in json.loads(z["work"]).items():workload.append(dict(clock=z["clock"],phase=z["phase"],arm=z["arm"],month=z["month"],measure=key,value=v))
    for c,t in schedule["subset_audit_ns"].items():workload.append(dict(clock=c,phase="scored",arm="assessment",month="all",measure="postissue_subset_comparison_elapsed_ns",value=t))
    csvfile(d,"work_counts.csv.gz",workload);storage=[]
    for scope,base,files in (("source retained",cfg["source"],("assessment.csv.gz","feedback.csv.gz","day_mask.csv","source_receipt.json")),
            ("original native referenced",cfg["native"],("panels.csv.gz","commitments.jsonl.gz","work.json","standalone_costs.json")),
            ("R26 referenced",cfg["prior"],("transformed.csv.gz","transform_issues.jsonl.gz","transform_costs.json","results.json","score_groups.json.gz")),
            ("new issue",d,("allocated.csv.gz","allocation_issues.jsonl.gz","allocation_receipt.json","incremental_costs.json","allocation_costs.json")),
            ("new assessor",d,(*read(d/"results.json")["artifacts"],"results.json","schedule_costs.json"))):
        for name in files:storage.append(dict(scope=scope,file=name,stored_bytes=(base/name).stat().st_size))
    csvfile(d,"storage.csv",storage)
    return {(z["clock"],z["arm"]):z for z in prices}


def add(zs,field):
    return math.fsum(float(x[field]) for x in zs if x[field] not in ("",None))


def verify(d,meta,cls):
    for n,v in meta["artifacts"].items():
        if o.core.sha(d/n)!=v["sha256"]:raise ValueError("Changed score artifact "+n)
    for c,cl in cls.items():
        g=cl["all"];assert len(g["comparisons"])==276 and len(g["arms"])==24
        for key,diff in g["comparisons"].items():
            a,b=key.split("_vs_")
            for target,s in diff["a"].items():
                for quantity in ("additive_nats","lower_nats","upper_nats"):
                    v=sum(x["comparisons"][key]["a"][target][quantity] for x in cl["months"].values())
                    assert math.isclose(s[quantity],v,rel_tol=1e-12,abs_tol=1e-9)
                val=g["arms"][b]["a"][target]["additive_nats"]-g["arms"][a]["a"][target]["additive_nats"]
                assert math.isclose(s["additive_nats"],val,abs_tol=1e-9)
            for name,action in diff["schedules"].items():
                for k in ("lower","upper"):
                    assert action[k]==sum(x["comparisons"][key]["schedules"][name][k] for x in cl["months"].values())
    cards=rows(d/"missing_cardinality.csv.gz")
    for c,cl in cls.items():
        chosen=[z for z in cards if z["clock"]==c and z["subset"]=="all_missing_audit"]
        primary=cl["all"]["comparisons"][TARGET]["a"]["withheld"];assert len(chosen)==primary["missing"]+1
        assert math.isclose(primary["lower_nats"],min(float(r["full_audit_gain_lower_nats"]) for r in chosen),abs_tol=1e-9)
        assert math.isclose(primary["upper_nats"],max(float(r["full_audit_gain_upper_nats"]) for r in chosen),abs_tol=1e-9)


def report(site,d,meta,clocks,cost,moves):
    cfg=paths(site);issues=rows(d/"issue_risk.csv.gz");budgets=rows(d/"same_set_budgets.csv.gz");service=rows(d/"exposure.csv.gz")
    values=rows(d/"valuation.csv.gz");cards=rows(d/"missing_cardinality.csv.gz");g=clocks["delayed"]["all"];p=g["comparisons"][TARGET]["a"]["withheld"]
    def chosen(data,c,arm=None,**keys):
        match={"clock":c,**keys};match.update({"arm":arm} if arm else {})
        return [z for z in data if all(z.get(k)==v for k,v in match.items())]
    winner=min(ALL,key=lambda a:g["arms"][a]["a"]["withheld"]["observed_nats"])
    z=meta["clocks"]["delayed"];exact=z["exact_forecast_ties_total"]==z["intended"]
    opening=(f"The allocator and the issue-time menu issued exactly the same direct A probabilities on all {z['intended']:,} delayed-clock hours. " if exact else
        f"The allocator changed {z['intended']-z['exact_forecast_ties_total']:,} delayed-clock direct A probabilities relative to the menu. ")
    if p["observed_nats"]==0:verdict=f"Their measured audit loss difference was exactly zero on {p['valid']:,} observations."
    else:verdict=f"The allocator’s measured audit gain over the menu was {num(p['observed_nats'],7,True)} nats on {p['valid']:,} observations."
    phrase="Every compatible completion gives the same primary gain." if p["lower_nats"]==p["upper_nats"] else ("Missing outcomes can reverse the sign." if p["lower_nats"]<0<p["upper_nats"] else "All compatible completions place the gain in that range.")
    lines=[f"# {TITLE[site]} · allocating protected growth","",opening+verdict+f" The full {p['intended']:,}-hour audit range is **{span(p,p=8)} nats**. "+phrase,"",
        f"The source and all 22 original forecasts were known when this retrospective comparison was registered. A is the City counter `{cfg['a']}`, B is `{cfg['b']}`, and busy means at least 25 recorded passages per hour. The archive has {g['complete']:,} complete pairs among {g['intended']:,} intended targets. The audit has {p['by_class']['busy']['n']:,} measured busy, {p['by_class']['quiet']['n']:,} measured quiet and {p['missing']:,} unobserved A readings. Delayed feedback follows two monthly blocks and prompt feedback follows one. [Source custody](../source/CUSTODY.md) · [Registered scoring rules](../OUTCOMES_PROTOCOL.md) · [Reusable original scores]({os.path.relpath(cfg['prior']/'RESULTS.md',d)})","",
        "## What changed in the measured forecasts?","","Positive nats mean lower allocator loss. The sharp interval uses both possible outcomes for each missing A reading, with the same outcome for both forecasts. An unmeasured period retains its interval and an undefined empirical price.",""]
    entries=[]
    for c,cl in clocks.items():
        for period,gp in (("All",cl["all"]),*cl["years"].items()):
            x=gp["comparisons"][TARGET]["a"]["withheld"];z=x["by_class"];q=gp["comparisons"][TARGET]
            entries.append([c,period,x["valid"],x["missing"],num(x["observed_nats"],7,True),num(z["quiet"]["nats"],7,True),num(z["busy"]["nats"],7,True),span(x,p=7),q["changed_a"]])
    lines+=table(["Clock","Period","Measured","Missing","Measured gain","Quiet gain","Busy gain","Full range","Changed A, all hours"],entries)
    for c,cl in clocks.items():
        m={month:v["comparisons"][TARGET]["a"]["withheld"]["observed_nats"] for month,v in cl["months"].items()}
        z=meta["clocks"][c];adverse=[f"{k} ({num(v,4,True)})" for k,v in m.items() if v is not None and v<0];missing=[k for k,v in m.items() if v is None]
        lines.extend([f"{c.capitalize()} had {sum(v is not None and v>0 for v in m.values())} favorable, {sum(v==0 for v in m.values())} measured-zero, {len(adverse)} adverse and {len(missing)} unmeasured months. "
                      +f"On {z['exact_forecast_ties_valid_held']:,} measured audit hours the direct A probabilities matched exactly."+(" Adverse months were "+", ".join(adverse)+"." if adverse else "")+(" Missing months were "+", ".join(missing)+"." if missing else ""),""])
    lines.extend(["[All 24 monthly and annual primary prices](primary_by_period.csv) · [All 276 pairwise and class-specific sharp gain bounds](paired_gains.csv.gz) · [Absolute raw class loss bounds](absolute_class_bounds.csv.gz) · [Original hourly completion witnesses](bounds_witness.csv.gz)","",
        "## Missing-outcome sensitivity","","For each count of missing busy hours, the smallest and largest attainable gains sort the hourly differences between a busy and a quiet completion. A count with a negative lower endpoint permits a loss. A positive upper endpoint permits a gain. The table gives the first such count, including zero when appropriate. A dash means no such completion exists.",""])
    event=[]
    for c in CLOCKS:
        for subset in dict.fromkeys(z["subset"] for z in cards):
            sr=chosen(cards,c,subset=subset);neg=[int(z["exactly_busy"]) for z in sr if float(z["full_audit_gain_lower_nats"])<0];pos=[int(z["exactly_busy"]) for z in sr if float(z["full_audit_gain_upper_nats"])>0]
            zero=[int(z["exactly_busy"]) for z in sr if float(z["full_audit_gain_lower_nats"])==0 or float(z["full_audit_gain_upper_nats"])==0]
            event.append([c,subset,sr[0]["unknown_in_stratum"],sr[0]["delta_changed_unknown"],num(float(sr[0]["all_unknown_quiet_gain_nats"]),8,True),min(neg,default="—"),min(pos,default="—"),min(zero,default="—")])
    lines+=table(["Clock","Unknown set","Size","Allocator and menu differ","All quiet, nats","First possible loss","First possible gain","First zero endpoint"],event)
    if site=="broadway_2019":
        info=[]
        for c in CLOCKS:
            v=chosen(service,c,"allocator",subset="audit_moved_missing")
            measured=chosen(service,c,"allocator",subset="audit_moved_known");remaining=chosen(service,c,"allocator",subset="audit_unchanged_missing")
            info.append([c,int(add(v,"n")),int(add(v,"allocator_menu_changed")),num(add(v,"primary_full_lower_nats"),8,True),num(add(v,"primary_full_upper_nats"),8,True),
                int(add(measured,"n")),int(add(measured,"allocator_menu_changed")),int(add(remaining,"n")),int(add(remaining,"allocator_menu_changed"))])
        lines.extend(["The original candidate differed from bank on 455 unobserved date-held hours in September–November 2020. Their timestamps reconcile to both R26 clock commitments. For the subset cardinality curve, the other 744 unknown audit labels stay quiet. The separate all-missing curve frees all 1,199. The prior nine-hour finding addressed R26’s casewise and uniform comparison.",""])
        lines+=table(["Clock","Original missing subgroup","New policy differences","Subgroup min nats","Subgroup max nats","Original known subgroup","New policy differences","Other unknown","New differences there"],info)
    lines.extend(["[Every exact missing-busy count and its two endpoints](missing_cardinality.csv.gz) · [Original missing timestamp commitments](../source/verification.json)","",
        "## The grown model’s valuation and what received service","","The menu pays for both original forecasts and selects the lower forecast-weighted loss on all intended hours of each issue. The allocator minimizes the same quantity under the top-K budget. Actual binary observations are excluded from this valuation. The field provides no generating-rate oracle.",""])
    summary=[]
    for c in CLOCKS:
        rs=chosen(issues,c,"allocator",phase="scored");choices={k:sum(v["menu_choice"]==k for v in rs) for k in ("casewise","subset_common")}
        route_counts={k:sum(v["path"]==k for v in rs) for k in sorted({v["path"] for v in rs})}
        cert=[json.loads(v["certificate"]) for v in rs]
        gap=max(float(v["reported_gap_bound"] or 0) for v in rs);effective=sum(int(v["N"])-int(v["identical"]) for v in rs)
        with localcontext() as ctx:
            ctx.prec=75;gain=sum(Decimal(z["primary_valued_gain_decimal_nats"]) for z in rs)
        repair=max([float(z.get("repair_objective_cost",0) or 0) for z in cert],default=0.)
        summary.append([c,choices["casewise"],choices["subset_common"],", ".join(f"{k} {v}" for k,v in route_counts.items()),effective,num(float(gain),8,True),num(gap,7),num(repair,7)])
    lines+=table(["Clock","Menu casewise","Menu subset-common","Allocator paths (issues)","Different A hours","Candidate-valued gain over menu","Largest numerical gap bound","Largest repair cost"],summary)
    checks=[]
    for c in CLOCKS:
        rs=chosen(issues,c,"allocator",phase="scored");cc=[json.loads(v["certificate"]) for v in rs]
        reasons=[str(z["fallback_reason"]) for z in cc if z.get("fallback_reason")]
        checks.append([c,sum(z.get("equal_cap_kkt") is True for z in cc),sum(z.get("equal_cap_kkt") is False for z in cc),
            sum(bool(z.get("repair_steps")) for z in cc),sum(int(z.get("repair_steps",0)) for z in cc),sum(z.get("tolerance_met") is False for z in cc),
            ", ".join(f"{k} {reasons.count(k)}" for k in sorted(set(reasons))) or "none"])
    lines+=table(["Clock","Equal-cap tests passed","Equal-cap tests failed","Repaired issues","Repair steps","Above declared gap target","Fallback reasons and counts"],checks)
    entries=[]
    for c in CLOCKS:
        for a in NEW:
            s=chosen(service,c,a,subset="all_intended");h=chosen(service,c,a,subset="audit_valid")
            entries.append([c,a,int(add(s,"q_equals_g")),int(add(s,"full_growth")),int(add(s,"partial_growth")),int(add(s,"zero_growth")),num(add(h,"issued_gain_vs_bank_nats"),5,True),num(add(h,"raw_gain_vs_bank_nats"),5,True)])
    lines+=table(["Clock","Rule","Bank and growth agree","Full correction","Partial","No move on disagreement","Measured gain over bank","Raw growth gain over bank"],entries)
    spent=[]
    for c in CLOCKS:
        for cohort in ("all","audit_valid","audit_missing"):
            s=chosen(moves,c,subset=cohort)
            spent.append([c,cohort,int(add(s,"allocator_spends_more")),int(add(s,"allocator_spends_less")),int(add(s,"equal_charge")),
                          num(add(s,"sum_spending_increases_nats"),5),num(add(s,"sum_spending_decreases_nats"),5)])
    lines+=table(["Clock","Hours","Greater allocator charge","Smaller charge","Equal charge","Extra worst-charge nats","Removed worst-charge nats"],spent)
    lines.extend(["[Monthly reallocation of worst-case charges](allocation_movement.csv) · [All original-issue valuations versus all 24 alternatives](valuation.csv.gz) · [Emitted risks, 75-digit paired objective checks, solver paths and work](issue_risk.csv.gz) · [Service and class exposure](exposure.csv.gz) · [Native field paths](../FIELD_PATHS.md)","",
        "## Protection on the same hours","","The allowance is ln(1.05) nats per hour for sets with at least K members, where K=max(1, floor(N/10)) on each original issue. For a specified set, add the maximum of the two actual binary excess losses at each selected timestamp. For any set of its size, add the largest prices in that issue. Below K, an exact set can still have a small cost even though the general average guarantee does not apply.",""])
    out=[];aggregate=r.aggregation(budgets)
    for c in CLOCKS:
        for a in NEW:
            known=aggregate(c,a,"audit_valid");entire=aggregate(c,a,"audit_intended");rr=chosen(issues,c,a,phase="scored")
            out.append([c,a,num(max(float(x["max_singleton_nats"]) for x in rr),8),num(max(float(x["actual_budget_residual"]) for x in rr),5,True),
                num(known["all_labels_worst_nats"],4),num(known["size_only_max_nats"],4),num(entire["all_labels_worst_nats"],4),
                num(known["observed_additive_excess_nats"],6,True),known["below_K"],known["empty"]])
    lines+=table(["Clock","Rule","Worst single hour","Largest top-K excess above allowance","Actual valid audit worst","Size-only valid audit worst","Intended audit worst","Observed own excess vs bank","Short valid sets","Empty sets"],out)
    short=[z for z in budgets if z["subset"]=="audit_valid" and z["nonempty_below_K"]=="True"]
    if short:
        lines+=table(["Clock","Rule","Month with short audit","Valid / K","Fixed-set worst","Size-only worst","Allowance × size"],[[z["clock"],z["arm"],z["month"],f"{z['n']} / {z['K_protection']}",num(z["all_labels_worst_nats"],7),num(z["size_only_max_nats"],7),num(z["e_times_n_nats"],7)] for z in short])
    lines.extend(["[Min/max fixed-set charges at every size 0 through N](size_envelopes.csv.gz) · [Every actual fixed set, class, schedule union, intersection and difference](same_set_budgets.csv.gz) · [Annual and whole-window budgets](budget_totals.csv.gz)","",
        "## Equal-budget shifts","","The A-busy plan picks the highest direct A probabilities. The exclusive plan chooses one direction based on the larger exactly-one-direction probability. The quota is floor(N/10) distinct hours per month. Unknown labels preserve both possibilities at an eligible physical timestamp. The loss guarantee on a fixed set does not guarantee more hits across different selections.",""])
    entries=[]
    for c in CLOCKS:
        v=clocks[c]["all"]
        for design,actions in v["comparisons"][TARGET]["schedules"].items():
            p1,p2=(v["arms"][a]["schedules"][design]["all"] for a in NEW)
            entries.append([c,design,v["budget"],f"{p1['valid_shifts']} / {p2['valid_shifts']}",f"{p1['observed_hits']} / {p2['observed_hits']}",actions["first_only_hours"],
                            actions["opposite_on_shared"],num(actions["observed_hit_gain"],0,True),span(actions,"lower","upper",0)])
    lines+=table(["Clock","Plan","Quota","Observed allocator / menu shifts","Observed hits","Allocator-only hours","Opposite direction on shared hours","Hit gain","Sharp range"],entries)
    lines.extend(["[Every assigned hour, probability, original tie key and direction](schedules.csv.gz) · [All shift comparisons](shift_comparisons.csv.gz) · [Budget-edge ties](schedule_ties.csv.gz)","",
        "## Strong controls and operating cost","",f"The lowest delayed audit loss was {num(g['arms'][winner]['a']['withheld']['observed_nats'],4)} nats for {winner}. In the table, a positive candidate-valued gain means the allocator has lower cross entropy under the grown model than the named alternative. The raw domain_direct forecast may exceed the registered risk budget. Ranks use unrounded absolute measured losses on the same valid audit hours.",""])
    entries=[]
    for a in sorted(ALL,key=lambda a:g["arms"][a]["a"]["withheld"]["rank"]):
        row=[a]
        for c in CLOCKS:
            v=clocks[c]["all"]["arms"][a];s=v["a"]["withheld"];vals=chosen(values,c,a,phase="scored")
            row.extend([num(s["observed_nats"],5),s["rank"],num(add(vals,"candidate_valued_gain_of_allocator_nats"),6,True),num(v["calibration"]["withheld"]["brier"],5)])
        entries.append(row)
    lines+=table(["Policy","Delayed audit loss","Rank","Valued gain vs policy","Brier","Prompt audit loss","Rank","Valued gain vs policy","Brier"],entries)
    lines.extend(["[Absolute prices, competition ranks and calibration](policy_scores.csv.gz) · [Complete scored groups, joint prices, all calibration bins and all 276 pairs](score_groups.json.gz)","",
        "The two standalone estimates add the newly measured issue-only algorithm to one copy of the original calendar, updating bank and growth learner. The menu’s incremental measurement runs both original options. Both rules retain zero bytes between issues. Earlier policies retain their original measurement scopes. The peak allocation sum is a component upper estimate; retrospective score and schedule processing are measured separately.",""])
    entries=[]
    for c in CLOCKS:
        for a in (*NEW,"casewise","subset_common","domain_direct","bank"):
            v=cost[c,a];pk=v.get("full_trace_peak_bytes") or v.get("trace_upper_component_sum_bytes")
            entries.append([c,a,num(v["full_issue_us_per_hour"],3),num(v["full_release_us_per_hour"],3),num(v["incremental_us_per_hour"],3),num(float(pk)/1e6 if pk else None,3)])
    lines+=table(["Clock","Policy","Full issue µs / hour","Release µs / hour","Increment µs / hour","Peak MB or component upper estimate"],entries)
    lines.extend(["[All standalone prices and their scopes](costs.csv) · [Native incremental timing](incremental_costs.json) · [Component estimates](allocation_costs.json) · [Ranking work](ranking_costs.csv) · [Solver and assessment work](work_counts.csv.gz) · [Separate archive sizes](storage.csv) · [Issuance receipt](allocation_receipt.json)",""])
    put(d/"RESULTS.md",("\n".join(lines)).encode())


def generate(site,d):
    meta=read(d/"results.json");cl=read(d/"score_groups.json.gz")["scenarios"]["permanent"]["clocks"]
    verify(d,meta,cl);r.normalized(d,meta,cl);absolute_classes(paths(site),d,cl);r.aggregate_budgets(rows(d/"same_set_budgets.csv.gz"),d)
    moves=movement(site,d);cost=compute_costs(site,d,cl);report(site,d,meta,cl,cost,moves)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--site",choices=SITES,required=True);parser.add_argument("--directory",type=Path)
    args=parser.parse_args();generate(args.site,args.directory or paths(args.site)["directory"])
