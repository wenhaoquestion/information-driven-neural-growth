"""Produce compact reproducible site reports from original committed field assessments."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import os
from pathlib import Path
from collections import defaultdict
from itertools import groupby

import numpy as np
from statistics import median
import tempfile

from cohorts import ARMS,BASELINES,HERE,SITES,paths

ALL=(*ARMS,*BASELINES)
TRIALS=("casewise_vs_uniform","subset_common_vs_hourly_common")
CLOCKS=("delayed","prompt")
TITLES={"broadway_2019":"Broadway 2019–20","broadway_2017":"Broadway 2017–18","fremont_2015":"Fremont 2015–16"}
EPS=math.log1p(.05)


def read(path):
    with (gzip.open(path,"rt") if path.suffix==".gz" else path.open()) as f:return json.load(f)


def rows(path):
    with gzip.open(path,"rt",newline="") as f:return list(csv.DictReader(f))


def put(path,data):
    if path.is_file() and path.read_bytes()==data:return
    with tempfile.NamedTemporaryFile(dir=path.parent,prefix="."+path.name,delete=False) as f:f.write(data);temp=f.name
    os.replace(temp,path)


def csvfile(d,name,items):
    cols=dict.fromkeys(k for r in items for k in r);stream=io.StringIO(newline="")
    w=csv.DictWriter(stream,cols,lineterminator="\n");w.writeheader();w.writerows(items)
    data=stream.getvalue().encode("utf-8")
    put(d/name,gzip.compress(data,6,mtime=0) if name.endswith(".gz") else data)


def n(v,digits=3,signed=False):
    if v is None or v=="":return "—"
    if int(v)==v and not digits:return f"{int(v):+,}" if signed and v else f"{int(v):,}"
    if v==0:v=0
    return f"{v:+,.{digits}f}" if signed and v else f"{v:,.{digits}f}"


def rg(s,a,b,precision=3):
    return "["+n(s[a],precision,True)+", "+n(s[b],precision,True)+"]"


def table(h,data):
    return ["| "+" | ".join(h)+" |","|"+"|".join(["---"]*len(h))+"|",*["| "+" | ".join(map(str,row))+" |" for row in data],""]


def link(d,file):
    return os.path.relpath(file,d)


def groups(cl):
    yield "all",cl["all"]
    yield from cl["years"].items();yield from cl["months"].items()


def normalized(d,meta,clocks):
    policies=[];pairs=[];all_shifts=[];primary=[]
    for c,cl in clocks.items():
        for period,g in groups(cl):
            k=dict(clock=c,period=period)
            for a,v in g["arms"].items():
                for target,price in v["a"].items():
                    cc=v["calibration"][target]
                    policies.append(dict(**k,arm=a,sample=target,**{x:w for x,w in price.items() if x!="by_class"},
                        busy_n=price["by_class"]["busy"]["n"],quiet_n=price["by_class"]["quiet"]["n"],
                        quiet_loss_nats=price["by_class"]["quiet"]["nats"],busy_loss_nats=price["by_class"]["busy"]["nats"],
                        expected_busy=cc["expected_busy"],signed_calibration_error=cc["signed_calibration_error"],brier=cc["brier"],ece=cc["ece"],
                        complete_joint_n=v["joint"]["complete"],complete_joint_nats=v["joint"]["observed_nats"]))
            for key,x in g["comparisons"].items():
                a,b=key.split("_vs_")
                for target,z in x["a"].items():
                    row=dict(**k,candidate=a,comparator=b,sample=target,**{h:v for h,v in z.items() if h!="by_class"})
                    for cls,rec in z["by_class"].items():row.update({cls+"_"+h:v for h,v in rec.items()})
                    pairs.append(row)
                    if key in TRIALS and target=="withheld":primary.append(row)
                for design,stats in x["schedules"].items():
                    all_shifts.append(dict(**k,candidate=a,comparator=b,design=design,slot_budget=g["budget"],**{key:value for key,value in stats.items() if key not in ("parts","by_direction")}))
    csvfile(d,"policy_scores.csv.gz",policies);csvfile(d,"paired_gains.csv.gz",pairs);csvfile(d,"primary_by_period.csv",primary);csvfile(d,"shift_comparisons.csv.gz",all_shifts)


def absolute_class_bounds(site,d,clocks,output):
    """A missing A can enter either class, contributing its positive raw loss or zero."""
    cfg=paths(site);native=d/"native/panels.csv.gz" if (d/"native/panels.csv.gz").exists() else cfg["native"]/"panels.csv.gz"
    meta=read(d/"results.json")
    for path,key in ((native,"native_panel_sha256"),(d/"transformed.csv.gz","transformed_sha256"),(cfg["source"]/"assessment.csv.gz","assessment_sha256")):
        if hashlib.sha256(path.read_bytes()).hexdigest()!=meta[key]:raise ValueError("Unverified class-bound source")
    with gzip.open(cfg["source"]/"assessment.csv.gz","rt") as f:
        unknown={r["timestamp"] for r in csv.DictReader(f) if r[cfg["a"]]==""}
    with (cfg["source"]/"day_mask.csv").open() as f:held={r["date"] for r in csv.DictReader(f) if r["A_held_out"]=="1"}
    ub=defaultdict(list)
    with gzip.open(native,"rt") as f,gzip.open(d/"transformed.csv.gz","rt") as h:
        pairs=zip(csv.DictReader(f),csv.DictReader(h),strict=True)
        for (clock,phase,mo),rr in groupby(pairs,lambda x:tuple(x[0][k] for k in ("clock","phase","month"))):
            if phase!="scored":continue
            cases=[]
            for x,b in rr:
                t=x["timestamp"]
                if any(x[k]!=b[k] for k in ("clock","phase","month","timestamp")):raise ValueError("Different issue axis")
                if t in unknown:cases.append((t[:10] in held,[float(b["m_"+a] if a in ARMS else x["m_"+a]) for a in ALL]))
            flags=np.asarray([r[0] for r in cases],bool);m=np.asarray([r[1] for r in cases]).reshape(-1,len(ALL))
            for key,mask in (("withheld",flags),("all",np.ones(len(flags),bool)),("nonwithheld",~flags)):
                vals=m[mask]
                for label,loss in (("quiet",-np.log1p(-vals)),("busy",-np.log(vals))):
                    for i,a in enumerate(ALL):
                        extra=math.fsum(loss[:,i])
                        for period in (mo,mo[:4],"all"):ub[clock,period,key,a,label].append(extra)
    answer=[]
    for c,cl in clocks.items():
        for period,g in groups(cl):
            for a,arm in g["arms"].items():
                for sample,z in arm["a"].items():
                    for cls,v in z["by_class"].items():
                        subtotal=v["additive_nats"]
                        answer.append(dict(clock=c,period=period,arm=a,sample=sample,label=cls,observed_class_count=v["n"],
                                    unknown_A=z["missing"],observed_class_nats=v["nats"],additive_nats=subtotal,
                                    lower_full_class_nats=subtotal,upper_full_class_nats=subtotal+math.fsum(ub[c,period,sample,a,cls])))
    csvfile(output,"absolute_class_bounds.csv.gz",answer)


def aggregate_budgets(data,d):
    result={}
    for r in data:
        for period in ("all",r["month"][:4]):
            key=(r["clock"],period,r["arm"],r["subset"]);out=result.setdefault(key,defaultdict(list))
            for name in ("n","valid","missing","busy","quiet","observed_additive_excess_nats","compatible_min_excess_nats","compatible_max_excess_nats",
                         "all_labels_worst_nats","size_only_max_nats","e_times_n_nats"):
                out[name].append(float(r[name]))
            out["empty_months"].append(int(r["n"])==0);out["nonempty_below_K_months"].append(r["nonempty_below_K"]=="True")
    answer=[]
    for (c,period,a,subset),values in result.items():
        z={k:math.fsum(xs) for k,xs in values.items()}
        for k in ("n","valid","missing","busy","quiet","empty_months","nonempty_below_K_months"):z[k]=int(z[k])
        answer.append(dict(clock=c,period=period,arm=a,subset=subset,**z,observed_excess_nats=z["observed_additive_excess_nats"] if z["valid"] else None))
    csvfile(d,"budget_totals.csv.gz",answer)


def aggregation(records):
    def aggregate(c,a,subset):
        v=[r for r in records if r["clock"]==c and r["arm"]==a and r["subset"]==subset]
        if len(v)!=24:raise ValueError("Unexpected issue count in budget")
        ints=("n","valid","missing","busy","quiet");floats=("observed_additive_excess_nats","compatible_min_excess_nats","compatible_max_excess_nats",
            "all_labels_worst_nats","size_only_max_nats","e_times_n_nats")
        return dict(**{k:sum(int(r[k]) for r in v) for k in ints},**{k:math.fsum(float(r[k]) for r in v) for k in floats},
            below_K=sum(r["nonempty_below_K"]=="True" for r in v),empty=sum(int(r["n"])==0 for r in v),
            max_monthly_actual_mean=max((float(r["all_labels_worst_nats_per_member"]) for r in v if r["all_labels_worst_nats_per_member"]),default=None),
            monthly_actual_exceeds_count=sum(float(r["all_labels_worst_nats"])>float(r["e_times_n_nats"])+1e-11 for r in v),
            monthly_size_only_exceeds_count=sum(float(r["size_only_max_nats"])>float(r["e_times_n_nats"])+1e-11 for r in v))
    return aggregate


def expo(records,c,a,subset):
    v=[r for r in records if r["clock"]==c and r["arm"]==a and r["subset"]==subset]
    counts=("n","known","q_equals_g","growth_disagrees","fully_retained","partially_retained","no_retained_move")
    values=("growth_gain_over_bank_nats","issued_gain_over_bank_nats","issued_gain_over_growth_nats","all_label_max_raw_growth_harm","all_label_max_issued_harm","all_label_max_raw_growth_gain","realized_fraction_sum")
    return {**{k:sum(int(r[k]) for r in v) for k in counts},**{k:math.fsum(float(r[k]) for r in v if r[k]!="") for k in values}}


def prices(site,d,clocks):
    cfg=paths(site);native=d/"native" if (d/"native/standalone_costs.json").exists() else cfg["native"]
    base=read(native/"standalone_costs.json")["clocks"];sums=read(d/"transform_costs.json")["clocks"]
    inc=read(d/"incremental_costs.json")["clocks"];schedule=read(d/"schedule_costs.json");work=read(native/"work.json")["clocks"]
    live=read(d/"full_standalone.json")["clocks"] if site=="broadway_2019" else None
    actual=[];sh=[];workrows=[];data=[]
    def flatten(obj,prefix=""):
        for k,v in obj.items():
            name=prefix+k
            if isinstance(v,dict):yield from flatten(v,name+"/")
            elif isinstance(v,(float,int)) and not isinstance(v,bool):yield name,v
    for c,cl in clocks.items():
        h=cl["all"]["intended"]
        for a in ALL:
            row=dict(clock=c,arm=a,intended_hours=h)
            if a in ARMS:
                z=sums[c][a];i=inc[c][a]["scored"]
                row.update(scope="integrated live replay" if live else "sum of measured components with original native replay",
                    incremental_us_per_hour=z["incremental_us_per_hour"],incremental_cpu_us_per_hour=i["median_cpu_us_per_hour"],
                    component_sum_issue_us_per_hour=z["component_sum_issue_us_per_hour"],
                    full_issue_us_per_hour=live[c][a]["wall_issue_us_per_hour"] if live else z["component_sum_issue_us_per_hour"],
                    full_release_us_per_hour=live[c][a]["wall_release_us_per_hour"] if live else z["native_standalone_release_us_per_hour"],
                    transform_peak_traced_bytes=z["incremental_peak_traced_bytes"],trace_upper_component_sum_bytes=z["peak_traced_sum_upper_estimate_bytes"],
                    peak_numeric_components_sum_bytes=sum(z[k] for k in ("native_calendar_peak_numeric_bytes","native_bank_peak_numeric_bytes","native_residual_peak_numeric_bytes")),
                    transform_state_between_issues_bytes=z["transform_state_between_issues_bytes"])
                if live:
                    r=live[c][a];row.update(full_cpu_issue_us_per_hour=r["cpu_issue_us_per_hour"],full_cpu_release_us_per_hour=r["cpu_release_us_per_hour"],
                                         full_trace_peak_bytes=r["trace"]["total_traced_bytes"],transform_peak_output_bytes=r["transform_peak_output_bytes"])
            else:
                z=base[c][a]
                row.update(scope="fresh native replay" if live else "original R25 native replay",full_issue_us_per_hour=z["median_scored_issue_us_per_hour"],
                           full_release_us_per_hour=z["median_scored_release_us_per_hour"],incremental_us_per_hour=z["incremental_issue_us_per_hour"],
                           peak_numeric_components_sum_bytes=sum(z[k] for k in ("calendar_peak_numeric_bytes","head_peak_numeric_bytes","residual_peak_numeric_bytes")),
                           full_trace_peak_bytes=z["trace"]["total_traced_bytes"])
            actual.append(row)
            for design in ("a","exclusive"):
                z=schedule["clocks"][c][a+"/"+design];common=schedule["clocks"][c]["tie_keys"]
                sh.append(dict(clock=c,arm=a,design=design,calls=z["calls"],rank_us_per_intended_hour=z["median_ns"]/(1000*h),
                    rank_plus_key_us_per_intended_hour=(z["median_ns"]+common["median_ns"])/(1000*h),peak_above_entry_bytes=z["peak_above_entry"],
                    temporary_bytes=z["temporary_bytes"],common_key_median_ns=common["median_ns"]))
        for k,v in flatten(work[c]):workrows.append(dict(clock=c,scope="native",statistic=k,value=v))
        workrows.append(dict(clock=c,scope="postprocessing",statistic="reconstructed_all_sets_elapsed_ns",value=schedule["observed_subset_audit_ns"][c]))
    issues=rows(d/"issue_risk.csv.gz")
    for r in issues:
        for k,v in json.loads(r["native_work"]).items():workrows.append(dict(clock=r["clock"],scope=r["arm"]+"/"+r["month"],statistic=k,value=v))
    for scope,folder,names in (("source",cfg["source"],None),("native deployment",native,("panels.csv.gz","commitments.jsonl.gz","work.json","issues.jsonl.gz","standalone_costs.json")),
            ("transform and assessment",d,("transformed.csv.gz","transform_issues.jsonl.gz","score_groups.json.gz","results.json","schedules.csv.gz","same_set_budgets.csv.gz","exposure.csv.gz","issue_risk.csv.gz","incremental_costs.json","transform_costs.json","full_standalone.json","schedule_ties.csv.gz","bounds_witness.csv.gz","schedule_costs.json"))):
        for name in (sorted(f.name for f in folder.iterdir() if f.is_file()) if names is None else names):
            f=folder/name
            if f.exists():data.append(dict(scope=scope,file=name,bytes=f.stat().st_size))
    csvfile(d,"costs.csv",actual);csvfile(d,"ranking_costs.csv",sh);csvfile(d,"work_counts.csv.gz",workrows);csvfile(d,"storage.csv",data)
    return {(r["clock"],r["arm"]):r for r in actual}


def render(site,d,meta,clocks,budget,exposure,risk,cost):
    cfg=paths(site);fresh=site=="broadway_2019";g0=clocks["delayed"]["all"];core=g0["arms"]["casewise"]["a"]["withheld"]
    assess=read(cfg["source"]/"source_receipt.json");when=assess["preserved_utc"].split(".")[0].replace("T"," ")+" UTC"
    report=[f"# {TITLES[site]} · protected growth forecasts",""]
    if fresh:
        report.extend(["On the registered two-month feedback clock, the casewise cap saved **0.158 nats** against the uniform mixture over 2,976 measured audit hours. All of that difference arose on 96 quiet hours in December 2020. Across *all* 4,175 intended audit hours the sharp gain interval was **[−13.487, +0.304] nats**. The available observations leave the sign unresolved. Both shift designs selected identical assignments.", ""])
    elif site=="broadway_2017":
        report.extend(["The updating bank and the fully served growth forecast agreed on every intended hour. All four rules therefore issued the same probabilities, incurred zero excess and made identical shift assignments. The one missing audit reading cannot change the between-rule difference. This retrospective replay measures the cost of applying the rules on a window with zero growth exposure.", ""])
    else:
        report.extend(["This previously studied deployment motivated the protection rule. On delayed feedback the casewise cap recovered 94.219 nats of the fully served candidate’s 100.314-nat loss against the bank. The bank still led it by 6.095 nats, and the uniform mixture led it by 3.404. On prompt feedback the uniform advantage grew to 6.762 nats. All 4,775 audit hours were measured.", ""])
    source_link=link(d,cfg["source"].parent/"CENSUS.md")
    report.extend([f"A busy hour means at least 25 accepted passages in counter `{cfg['a']}`. The companion counter is `{cfg['b']}`. The City snapshot was preserved {when}. Both clocks covered {g0['intended']:,} intended hours and {g0['complete']:,} complete pairs. The date-defined audit contained {core['by_class']['busy']['n']:,} measured busy, {core['by_class']['quiet']['n']:,} measured quiet and {core['missing']:,} missing A readings. A delayed release followed two monthly blocks and a prompt release followed one. All shifts were selected before settlement. [Source census]({source_link}) · [Field scoring protocol](../OUTCOMES_PROTOCOL.md)",""])
    if fresh:report.extend(["The full native correction was zero through August 2020. September–December used a single global log-odds correction, −0.50 delayed or −0.25 prompt. Neither clock served an hour-specific split. Each lowered the bank probability on 2,927 hours and copied it on 14,613. September–November had no accepted readings, leaving just 96 measured audit hours where the bank and candidate differed. The archive also has no observations for February or July 2019 or July–August 2020. The archive records 425 consecutive northbound zeros beginning on December 1. All 17,516 warm hours reconcile by timestamp to the earlier frozen edition. [Full source chronology](../source/CENSUS.md) · [Original native issues](native/issues.jsonl.gz)",""])
    report.extend(["## Registered comparisons","","Positive gain equals comparator loss minus candidate loss. Class gains use the same measured A hours within each row. Full-audit endpoints range over all compatible assignments of missing labels. Each pair assigns the same label to both forecasts on an hour.",""])
    out=[]
    for c,cl in clocks.items():
        for key in TRIALS:
            z=cl["all"]["comparisons"][key]["a"]["withheld"];bc=z["by_class"]
            out.append([c,key.replace("_vs_"," vs "),n(z["observed_nats"],6,True),n(bc["quiet"]["nats"],6,True),n(bc["busy"]["nats"],6,True),n(z["nats_per_valid"],8,True),rg(z,"lower_nats","upper_nats",6)])
    report+=table(["Release","Candidate vs comparator","Measured gain, nats","Quiet","Busy","Nats / measured hour","Full-audit sharp range"],out)
    out=[]
    for c,cl in clocks.items():
        for year,g in cl["years"].items():
            z=g["comparisons"][TRIALS[0]]["a"]["withheld"];bc=z["by_class"]
            out.append([c,year,z["valid"],z["missing"],n(bc["quiet"]["nats"],4,True),n(bc["busy"]["nats"],4,True),n(z["observed_nats"],5,True),rg(z,"lower_nats","upper_nats",5)])
    report+=table(["Release","Year","Measured","Missing","Quiet gain","Busy gain","Total nats","Sharp range"],out)
    for c,cl in clocks.items():
        z={m:g["comparisons"][TRIALS[0]]["a"]["withheld"]["observed_nats"] for m,g in cl["months"].items()}
        adverse=[f"{m} ({n(v,3,True)})" for m,v in z.items() if v is not None and v<0]
        unpaid=[m for m,v in z.items() if v is None]
        report.append(f"{c.capitalize()} had {sum(x is not None and x>0 for x in z.values())} positive, {sum(x==0 for x in z.values())} measured-zero, {len(adverse)} adverse and {len(unpaid)} unmeasured monthly primary comparisons."+(" Adverse months were "+", ".join(adverse)+"." if adverse else "")+(" Unmeasured months were "+", ".join(unpaid)+"." if unpaid else ""));report.append("")
    report.extend(["[Both comparisons across all months and years](primary_by_period.csv) · [All 231 pairs and class gain bounds](paired_gains.csv.gz) · [Absolute raw class loss bounds](absolute_class_bounds.csv.gz) · [Missing-hour witnesses for the primary](bounds_witness.csv.gz)","",
            "## How much growth reached the forecast?","","Full, partial and zero count only bank–candidate disagreements. The raw and issued gains below compare to the same bank on valid audit hours. The final columns count every intended hour. The label-fixed gains and the worst possible harm answer different questions.",""])
    out=[]
    for c in CLOCKS:
        for a in ARMS:
            z=expo(exposure,c,a,"all_intended");s=expo(exposure,c,a,"audit_valid")
            out.append([c,a,n(s["growth_gain_over_bank_nats"],4,True),n(s["issued_gain_over_bank_nats"],4,True),n(s["issued_gain_over_growth_nats"],4,True),
                        s["growth_disagrees"],z["q_equals_g"],z["fully_retained"],z["partially_retained"],z["no_retained_move"]])
    report+=table(["Release","Rule","Raw vs bank","Issued vs bank","Issued vs raw","Changed eligible audit hours","Originals agree","Full","Partial","Zero"],out)
    report.extend(["[Native growth histories and changed hours](../FIELD_PATHS.md) · [Observed gains by class, possible raw gain/harm and realized movement per original issue](exposure.csv.gz)","",
        "## Risk on a common set of hours","","The allowance is ln(1.05), or 0.0487901642 nats per hour. Casewise, uniform and hourly-common constrain each binary outcome individually. Subset-common constrains the sum of the K largest prices on each issued panel, K = max(1, floor(N/10)). The table compares the issued forecast to the bank on identical, measured audit timestamps. Its worst total allows each binary label to vary. The observed excess uses the actual labels. A negative observed excess favors the transformed forecast.",""])
    agg=aggregation(budget);out=[]
    for c in CLOCKS:
        for a in ARMS:
            s=agg(c,a,"audit_valid");rr=[x for x in risk if x["clock"]==c and x["arm"]==a]
            out.append([c,a,n(max(float(x["max_case_nats"]) for x in rr),8),n(s["all_labels_worst_nats"],3),n(s["size_only_max_nats"],3),
                        n(s["e_times_n_nats"],3),n(s["observed_additive_excess_nats"],4,True),s["below_K"],s["empty"]])
    report+=table(["Release","Rule","Largest single-hour harm","Exact audit worst, nats","Size-only worst, nats","Allowance × audit size","Observed excess","Months with 0 < valid < K","Empty months"],out)
    subset=[r for r in budget if r["arm"]=="subset_common" and r["subset"]=="audit_valid" and r["nonempty_below_K"]=="True"]
    if subset:
        report+=["For the shorter measured audit sets the general K-or-larger guarantee did not apply. These are their exact sums and independently attainable size-only maxima.",""]
        report+=table(["Release","Month","Valid / K","Exact worst","Worst at this size","Allowance × size"],[[r["clock"],r["month"],f"{r['n']} / {r['K_protection']}",n(float(r["all_labels_worst_nats"]),6),n(float(r["size_only_max_nats"]),6),n(float(r["e_times_n_nats"]),6)] for r in subset])
    report.extend(["For the common-weight arms, the following ranges cover all 24 original scored issues. Each bound was reconstructed from both possible binary outcomes of the rounded, emitted probability.",""])
    roots=[]
    for c in CLOCKS:
        for a in ("hourly_common","subset_common"):
            subset_r=[r for r in risk if r["arm"]==a and r["clock"]==c]
            weights=[float(r["common_weight"]) for r in subset_r];res=[float(r["projected_maximum_budget_residual"]) for r in subset_r]
            roots.append([c,a,n(min(weights),6),n(max(weights),6),sum(r["binding"]=="True" for r in subset_r),f"{max(res):.3g}"])
    report+=table(["Release","Rule","Smallest weight","Largest weight","Binding issues","Largest emitted cost minus cap (nats)"],roots)
    report.extend(["The size-only total adds each issue’s largest prices for its actual audit size. Each exact total uses that issue’s particular timestamps. The separate records cover all intended audit hours, valid classes, each policy’s two selected sets, and intersections and unions for principal comparisons. An empty set has zero total and an undefined mean. The reconstructed binary excesses agree with the original issued prices to an absolute tolerance of 1.2×10⁻¹³ plus a relative tolerance of 2×10⁻¹¹. [Every set and its source-compatible interval](same_set_budgets.csv.gz) · [Annual and total subset budgets](budget_totals.csv.gz) · [Risk maxima, roots, residuals and sort/search work](issue_risk.csv.gz)","",
            "## Equal-budget shift choices","","Each policy assigned floor(N/10) distinct hours monthly. The A-only plan aimed for a busy A reading. The exclusive plan aimed for exactly one busy direction and chose the direction as well as the hour. The result covers scheduled detections; staffing and safety effects were unobserved.",""])
    out=[]
    for c,cl in clocks.items():
        g=cl["all"]
        for key in TRIALS:
            a,b=key.split("_vs_")
            for design,z in g["comparisons"][key]["schedules"].items():
                x=g["arms"][a]["schedules"][design]["all"];y=g["arms"][b]["schedules"][design]["all"]
                out.append([c,key.replace("_vs_"," / "),design,g["budget"],f"{x['valid_shifts']} / {y['valid_shifts']}",f"{x['observed_hits']} / {y['observed_hits']}",
                        z["first_only_hours"],z["opposite_on_shared"],n(z["observed_hit_gain"],0,True),rg(z,"lower","upper",0)])
    report+=table(["Release","Candidate / comparator","Plan","Quota","Measured shifts","Hits","Candidate-only hours","Opposite field on shared hour","Hit gain","Sharp range"],out)
    report.extend(["The loss guarantee compares the two forecasts on a common set of hours. Different shifts can change the number of hits in either direction. [Every original assignment and tie key](schedules.csv.gz) · [Paired switches and hit bounds by period](shift_comparisons.csv.gz) · [Budget-edge ties](schedule_ties.csv.gz)","",
        "## All 22 policies","","Lower losses rank higher. Competition ranks use the unrounded values on the common valid audit sample. The joint column in the supporting table uses every complete pair in the period. [Loss and calibration tables for all dates, audit dates and non-audit dates](policy_scores.csv.gz) · [All score groups, ten calibration bins, joint marginals and detailed shifts](score_groups.json.gz)",""])
    leads=[]
    for c in CLOCKS:
        group=clocks[c]["all"];best=min(ALL,key=lambda a:group["arms"][a]["a"]["withheld"]["observed_nats"]);loss=group["arms"][best]["a"]["withheld"]["observed_nats"]
        wrapped=group["arms"]["casewise"]["a"]["withheld"]
        leads.append(f"{c} {best} led casewise by {n(wrapped['observed_nats']-loss,3)} nats (casewise rank {wrapped['rank']} of 22)")
    report.extend([""+". ".join(v[0].upper()+v[1:] for v in leads)+".",""])
    out=[]
    for a in sorted(ALL,key=lambda v:g0["arms"][v]["a"]["withheld"]["rank"]):
        row=[a]
        for c in CLOCKS:
            v=clocks[c]["all"]["arms"][a];price=v["a"]["withheld"];cal=v["calibration"]["withheld"];row+=[n(price["observed_nats"],4),price["rank"],n(cal["brier"],5),n(cal["expected_busy"],1)]
        out.append(row)
    report+=table(["Policy","Delayed loss","Rank","Brier","Expected busy","Prompt loss","Rank","Brier","Expected busy"],out)
    report+=["## Operational cost","","One deployable protected path requires the calendar, updating bank, underlying direct growth learner and a single stateless issuing rule. Each of the four protected paths uses the same learning trajectory. The last two columns separate peak Python-visible allocations from incremental transform time. Numeric component peaks in the CSV are upper bounds obtained by summing component maxima.",""]
    if fresh:report.append("The full values below come from independent, live four-component replays. Three rotated timing passes and one separate allocation pass reconciled all original issue hashes and native work. The component-sum estimate remains separately recorded. [Unrounded integrated prices and work](full_standalone.json)")
    else:report.append("Each protected full issue price adds this replay’s transform time to the original R25 standalone growth, bank and calendar measurement. Release time uses the original native replay. The two measured component peaks give an upper estimate when added. No historical model was refit for pricing.")
    report+=[""];out=[]
    for c in CLOCKS:
        for a in (*ARMS,"domain_direct","bank"):
            row=cost[c,a];peak=row.get("full_trace_peak_bytes",row.get("trace_upper_component_sum_bytes"))
            out.append([c,a,n(row["full_issue_us_per_hour"],3),n(row["full_release_us_per_hour"],3),n(peak/1e6,3),n(row["incremental_us_per_hour"],3)])
    report+=table(["Release","Policy","Issue µs / intended hour","Release µs / intended hour","Peak MB or component upper estimate","Incremental issue µs / hour¹"],out)
    report+=["¹ For a protected rule the increment is just the transform. For a native residual or bank it is the native incremental component. Archive I/O, schedule selection, exact subset reconstruction and score checking are priced or recorded separately. [All 22 policies and timing scopes](costs.csv) · [Schedule ranking](ranking_costs.csv) · [Actual native and transform work](work_counts.csv.gz) · [Archive storage](storage.csv) · [Original numerical commitments](transform_receipt.json)",""]
    put(d/"RESULTS.md",("\n".join(report)).encode())


def generate(site,d,render_only=False):
    meta=read(d/"results.json")
    for name,artifact in meta["artifacts"].items():
        if hashlib.sha256((d/name).read_bytes()).hexdigest()!=artifact["sha256"]:raise ValueError("Unverified outcome file "+name)
    clocks=read(d/"score_groups.json.gz")["scenarios"]["permanent"]["clocks"]
    budget=rows(d/"same_set_budgets.csv.gz");exposure=rows(d/"exposure.csv.gz");risk=rows(d/"issue_risk.csv.gz")
    if render_only:
        with (d/"costs.csv").open(newline="") as f:
            cost={(r["clock"],r["arm"]):{k:(float(v) if k not in ("clock","arm","scope") else v) for k,v in r.items() if v!=""} for r in csv.DictReader(f)}
    else:
        normalized(d,meta,clocks);absolute_class_bounds(site,d,clocks,d);aggregate_budgets(budget,d);cost=prices(site,d,clocks)
    render(site,d,meta,clocks,budget,exposure,risk,cost)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--site",choices=SITES,required=True);p.add_argument("--directory",type=Path);p.add_argument("--render-only",action="store_true")
    args=p.parse_args();generate(args.site,args.directory or paths(args.site)["directory"],args.render_only)
