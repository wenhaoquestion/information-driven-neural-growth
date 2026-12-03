"""Build Spokane Street Bridge report tables from the registered issue, work and outcome receipts."""
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import median


HERE=Path(__file__).resolve().parent
CLOCKS=("delayed","prompt")
STATUS="supplemental_after_source_resolution_amendment"
SOURCE_RESOLUTION="omit_settlement_for_744_May_2022_warm_hours_and_retain_all_forecasts"
THRESHOLDS=("0.20","0.50","0.80")
FEATURES=([f"hour ≥ {h}" for h in range(1,24)]+[f"month ≥ {m}" for m in range(2,13)]
          +["weekday","Saturday","Sunday"])
AXES=(0,)*23+(1,)*11+(2,)*3
PAIRS=[(i,j) for i in range(37) for j in range(i+1,37) if AXES[i]!=AXES[j]]
OFFSETS=(-1.,-.5,.5,1.)


def read(name):
    return json.loads((HERE/name).read_text())


def entry(value):
    if value is None:
        return "—"
    if value==0:
        return "empty"
    p,o=divmod(int(value)-1,4)
    i,j=PAIRS[p]
    return f"{value} ({FEATURES[i]} × {FEATURES[j]}, {OFFSETS[o]:+g})"


def fmt(value,precision=3,signed=False):
    return "—" if value is None else format(value,("+" if signed else "")+",."+str(precision)+"f")


def table(head,rows):
    return "\n".join(["| "+" | ".join(head)+" |","| "+" | ".join("---" for _ in head)+" |",
                    *("| "+" | ".join(map(str,row))+" |" for row in rows)])


def write_csv(name,rows):
    fields=list(dict.fromkeys(k for row in rows for k in row))
    if not fields:
        raise ValueError("empty export "+name)
    with (HERE/name).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def periods(c):
    return (("2023–2024",c["all"]),*sorted(c["years"].items()),*sorted(c["months"].items()))


def pair(g,a,b):
    key=a+"_minus_"+b
    if key in g["comparisons"]:
        return g["comparisons"][key],1
    return g["comparisons"][b+"_minus_"+a],-1


def delta(g,a,b):
    if a==b:
        return 0.
    metric,sign=pair(g,a,b)
    return metric["paired_nats"]*sign


def outcome_exports(r,primary_control):
    comparisons=[]
    decisions=[]
    for clock in CLOCKS:
        for period,g in periods(r["clocks"][clock]):
            common=dict(analysis_status=STATUS,source_resolution=SOURCE_RESOLUTION,clock=clock,period=period,**{k:g[k] for k in ("intended","settled","missing","positives","negatives")})
            assert g["positives"]+g["negatives"]==g["settled"] and g["settled"]+g["missing"]==g["intended"]
            for nm,d in g["comparisons"].items():
                a,b=nm.split("_minus_")
                comparisons.append(dict(**common,a=a,b=b,loss_a=g["arms"][a]["loss_nats"],loss_b=g["arms"][b]["loss_nats"],
                    **{k:v for k,v in d.items() if k!="actions"}))
            for a in r["arms"]:
                for t,act in g["arms"][a]["actions"].items():
                    switches={k:0 for k in ("on_y0","on_y1","off_y0","off_y1","on_missing","off_missing")}
                    if a!=primary_control:
                        comparison,dirn=pair(g,a,primary_control)
                        for k in switches:
                            orig=k if dirn==1 else ("off_"+k[3:] if k.startswith("on_") else "on_"+k[4:])
                            switches[k]=comparison["actions"][t][orig]
                    assert act["issued_alerts"]==act["alerts"]+act["missing_alerts"]
                    assert sum(switches[k] for k in ("on_y0","on_y1"))-sum(switches[k] for k in ("off_y0","off_y1"))==act["alerts"]-g["arms"][primary_control]["actions"][t]["alerts"]
                    decisions.append(dict(**common,arm=a,threshold=t,**act,**{k+"_vs_"+primary_control:v for k,v in switches.items()}))
    assert len(comparisons)==2*27*36 and len(decisions)==2*27*9*3
    return comparisons,decisions


def storage(names):
    out=[]
    for name in names:
        path=HERE/name
        sha=hashlib.sha256()
        size=path.stat().st_size
        with path.open("rb") as f:
            for block in iter(lambda:f.read(1<<20),b""):
                sha.update(block)
        uncompressed=size
        if name.endswith(".gz"):
            with gzip.open(path,"rb") as f:
                uncompressed=sum(map(len,iter(lambda:f.read(1<<20),b"")))
        out.append(dict(artifact=name,stored_bytes=size,uncompressed_bytes=uncompressed,sha256=sha.hexdigest()))
    return out


LABEL={"protected":"Protected growth","repair":"Single-slot repair","anchor":"Fixed warm anchor",
       "fixed":"Two fixed warm terms","immediate":"Immediate residual","bank":"Full residual bank",
       "base":"Seasonal calendar","quarter":"Quarter-smoothed calendar","cell72":"72-cell calendar"}


def costs(r,work,timing,bases,allocations):
    rows=[]
    for clock in CLOCKS:
        ck=work["clocks"][clock]
        for a in r["arms"]:
            g=r["clocks"][clock]["all"]
            standalone_name=a if a in ("cell72","quarter") else "base"
            baseline=bases["clocks"][clock][standalone_name]
            bw=baseline["work"]
            row=dict(analysis_status=STATUS,source_resolution=SOURCE_RESOLUTION,clock=clock,arm=a,name=LABEL[a],intended=g["intended"],settled=g["settled"],missing=g["missing"],
                     loss_nats=g["arms"][a]["loss_nats"],underlying_calendar=standalone_name,
                     base_warm_s=baseline["median_warm_s"],base_issue_us=baseline["median_scored_issue_us_per_hour"],
                     base_release_us=baseline["median_scored_release_us_per_hour_including_terminal"],
                     base_state_count_bytes=bw["state_count_array_bytes"],
                     peak_base_with_pending_bytes=bw["peak_total_retained_numeric_bytes"],
                     **{"base_"+k:v for k,v in baseline["traced_allocation"].items()})
            for phase in ("warm","scored","terminal"):
                row.update({"base_"+phase+"_"+k:v for k,v in bw[phase].items()})
            head=ck["after_terminal"]["arms"].get(a)
            warm_s=issue_us=release_us=0.
            if head:
                traces=allocations["clock_mode_operations"][clock][a]
                for op,measurement in traces.items():
                    for key,value in measurement.items():
                        row["traced_head_"+op+"_"+key]=value
                for k,v in head.items():
                    if isinstance(v,(int,float)) and not isinstance(v,bool):
                        row["head_"+k]=v
                    elif isinstance(v,dict):
                        for name,value in v.items():
                            if isinstance(value,(int,float)) and not isinstance(value,bool):
                                row["head_"+k+"_"+name]=value
                for stage,snap in ck.items():
                    info=snap["arms"][a]
                    for k,v in info.items():
                        if isinstance(v,(int,float)) and not isinstance(v,bool) and ("byte" in k or "pending" in k or k in ("anchor_id","incumbent_id")):
                            row[stage+"_"+k]=v
                spans=[pas["clocks"][clock]["elapsed_ns"][a] for pas in timing["passes"]]
                for op in spans[0]:
                    row["native_median_"+op+"_ns"]=median(p[op] for p in spans)
                    row["native_"+op+"_cases"]=timing["passes"][0]["clocks"][clock]["cases"][a].get(op,0)
                warm_s=median(sum(p.get(k,0) for k in ("commission","warm_issue","warm_release")) for p in spans)/1e9
                issue_us=median(p.get("cut_issue",0)+p["scored_issue"] for p in spans)/(1000*g["intended"])
                row["native_cut_issue_s"]=median(p.get("cut_issue",0) for p in spans)/1e9
                row["cut_commission_subset_s"]=median(p["clocks"][clock]["cut_commission_subset_ns"][a] for p in timing["passes"])/1e9
                later=timing["passes"][0]["clocks"][clock]["cases"][a]["scored_issue"]
                row["native_later_issue_us"]=median(p["scored_issue"] for p in spans)/(1000*later)
                release_us=median(p.get("scored_release",0)+p.get("terminal_release",0) for p in spans)/(1000*g["intended"])
            row.update(native_head_warm_s=warm_s,native_head_issue_us=issue_us,native_head_release_us=release_us)
            use_head=a not in ("base","quarter","cell72")
            row.update(warm_component_sum_s=row["base_warm_s"]+(warm_s if use_head else 0),
                       issue_component_sum_us=row["base_issue_us"]+(issue_us if use_head else 0),
                       release_component_sum_us=row["base_release_us"]+(release_us if use_head else 0),
                       component_peak_numeric_bytes_bound=row["peak_base_with_pending_bytes"]+
                       (row.get("head_peak_state_array_bytes",0) if use_head else 0))
            rows.append(row)
    return rows


def better(d):
    return (f"saved {abs(d):,.3f} nats" if d<0 else f"lost {d:,.3f} nats" if d>0 else "tied")


def describe_loss(r):
    out=[]
    a=r["arms"]
    groups={c:r["clocks"][c]["all"] for c in CLOCKS}
    g=groups["delayed"]
    primary={c:delta(sub,"protected","repair") for c,sub in groups.items()}
    winner={c:min(a,key=lambda arm:sub["arms"][arm]["loss_nats"]) for c,sub in groups.items()}
    out.append("# Spokane Street Bridge under the amended source rule")
    out.append("**The original registered primary has no score.** The original study is unavailable for all nine policies, both clocks, each month and year, and the full window. Both registered City responses contained 2,232 non-hourly timestamps within the 744 hourly slots in May 2022. That violated the original source contract. Before model scoring, a separate amendment kept every warm and holdout forecast, left the 744 warm outcomes unsettled, and preserved the site, years, passage threshold and both release clocks. Every performance, decision and cost result below belongs to the supplemental **Spokane 2017–2024, mixed-resolution hours withheld** replay. [Original outcome status](registered_outcome.json) · [Supplemental registration](SUPPLEMENTAL_REGISTRATION.md) · [Original source failure](source/source_receipt.json) · [Sealed source amendment](source/AMENDMENT.md)")
    out.append(f"Protected growth {better(primary['delayed'])} against single-slot repair on the supplemental two-month release clock, over {g['settled']:,} settled hours in 2023–2024. Under supplemental one-month prompt release it {better(primary['prompt'])}. Lower cumulative natural-log loss is better. [Registration](PROTOCOL.md) · [Official results](results.json)")
    out.append(f"The lowest-loss delayed policy was {LABEL[winner['delayed']].lower()} at {fmt(groups['delayed']['arms'][winner['delayed']]['loss_nats'])} nats. Under prompt release, {LABEL[winner['prompt']].lower()} had the lowest loss at {fmt(groups['prompt']['arms'][winner['prompt']]['loss_nats'])}. Against the two terms selected at the warm cut, protected growth {better(delta(groups['delayed'],'protected','fixed'))} on delayed release and {better(delta(groups['prompt'],'protected','fixed'))} on prompt release.")
    out.append(f"Both clocks issued {g['intended']:,} forecasts for unique local target hours. The counter recorded {g['positives']:,} hours with at least 50 bicycle or scooter passages and {g['negatives']:,} hours below 50. {g['missing']:,} target hours had no valid outcome. Every policy issued on those hours. Missing outcomes contribute neither loss nor training feedback. The two clocks simulate historical availability under different issue-time assumptions. Under the delayed clock, keeping the anchor and testing a second term improved on replacing the anchor. Serving the residual selected during warm training was more accurate on both clocks.")
    out.append("## Full deployment and calendar periods")
    out.append("Each difference is protected growth minus the named policy. An entry is an offset applied to the signed product of two predicates from different calendar axes. The protected family retains the warm anchor A and can add at most one residual entry B with a different unordered pair. Repair can replace A with a new single entry. Both gate changes against fresh, previously issued incumbent and challenger probabilities.")
    out.append(table(["Policy","Delayed loss","Per 1,000 valid","Protected Δ","Prompt loss","Per 1,000 valid","Protected Δ"],[
        [LABEL[arm],*(s for c in CLOCKS for s in (fmt(groups[c]["arms"][arm]["loss_nats"]),fmt(groups[c]["arms"][arm]["nats_per_1000"]),
                   fmt(delta(groups[c],"protected",arm),3,True)))] for arm in a]))
    rows=[]
    for period,g in periods(r["clocks"]["delayed"]):
        blocks={c:dict(periods(r["clocks"][c]))[period] for c in CLOCKS}
        rows.append([period,g["intended"],g["settled"],g["missing"],g["positives"],*(
            fmt(delta(blocks[c],"protected",v),3,True) for c in CLOCKS for v in ("repair","anchor","fixed"))])
    out.append(table(["Target period","Issued","Valid","Missing","≥50","Delayed Δ repair","Δ anchor","Δ two fixed","Prompt Δ repair","Δ anchor","Δ two fixed"],rows))
    year_delta={c:{yy:delta(data,"protected","repair") for yy,data in r["clocks"][c]["years"].items()} for c in CLOCKS}
    out.append(f"The delayed advantage came from 2023 ({fmt(year_delta['delayed']['2023'],3,True)} nats). It reversed in 2024 ({fmt(year_delta['delayed']['2024'],3,True)}). Prompt protected growth lost in both years, by {fmt(year_delta['prompt']['2023'])} and {fmt(year_delta['prompt']['2024'])} nats. Immediate selection and the bank also changed rank across the clocks. The only policy to beat every alternative on the delayed clock kept both learned terms fixed for the entire holdout.")
    out.append("The machine-readable table contains all 36 pairwise comparisons for the entire holdout, each year and every month on each clock. Undefined per-valid rates are blank when a period has no settled hours. [All comparisons](contrasts.csv)")
    return out


def describe_actions(r):
    out=["## Operational thresholds"]
    out.append("At each threshold t the illustrative cost is t times false alarms plus (1−t) times missed high-volume hours. A positive change in cost favors single-slot repair. On-switches mean protected alone alerted. Off-switches mean repair alone alerted.")
    rows=[]
    for c in CLOCKS:
        g=r["clocks"][c]["all"]
        src,direction=pair(g,"protected","repair")
        assert direction==1
        for t in THRESHOLDS:
            stat=g["arms"]["protected"]["actions"][t]
            d=src["actions"][t]
            rows.append([c,t,stat["issued_alerts"],stat["alerts"],stat["missing_alerts"],stat["false_alarms"],stat["misses"],
                         d["action_flips"],f"{d['on_y0']} / {d['on_y1']}",f"{d['off_y0']} / {d['off_y1']}",fmt(d["weighted_cost_difference"],2,True)])
    out.append(table(["Clock","Threshold","Issued alerts","Valid alerts","Alerts missing y","False alarms","Missed busy","Switched on valid","On y=0 / 1","Off y=0 / 1","Cost Δ"],rows))
    d=r["clocks"]["delayed"]["all"]["comparisons"]["protected_minus_repair"]["actions"]
    p=r["clocks"]["prompt"]["all"]["comparisons"]["protected_minus_repair"]["actions"]
    out.append(f"At a 0.50 threshold, delayed protected growth saved {-d['0.50']['weighted_cost_difference']:.1f} illustrative units relative to repair. The prompt clock added {p['0.50']['weighted_cost_difference']:.1f} units. At threshold 0.20, delayed incurred {d['0.20']['weighted_cost_difference']:.1f} extra units despite its lower overall log loss. Unsettled alerts are included in the issued counts and excluded from these utility comparisons.")
    out.append("Action counts for every arm, month and year retain unsettled alerts and both directions of disagreement with repair. All other paired switches are in the official results. The experiment measures how the issued decisions differed. No intervention outcomes or monetary operating costs were observed. [All policies’ decisions](decisions.csv) · [All paired decisions](results.json)")
    return out


def coverage_notes(r):
    source=read("source/coverage.json")
    phases=source["phases"]
    issues=r["clocks"]["delayed"]["all"]
    assert phases["deployment"]["settled"]==issues["settled"] and phases["deployment"]["positive"]==issues["positives"]
    out=["## What the counter measured"]
    rows=[]
    for period,data in (("2017–2022 warm",phases["warm"]),("2023",source["years"]["2023"]),
                        ("2024",source["years"]["2024"]),("Both scored years",phases["deployment"])):
        rows.append([period,data["intended"],data["settled"],data["unsettled"],data["positive"],data["total_zero"],
                     data["side1_zero_other_positive"],data["side2_zero_other_positive"]])
    out.append(table(["Period","Intended","Valid totals","Missing","≥50","Recorded total = 0","First side 0, other positive","Second side 0, other positive"],rows))
    for phase in ("warm","deployment"):
        summary=source["runs"][phase]
        longest=summary["total_zero"]["longest"]
        if longest:
            out.append(f"During {phase}, the longest uninterrupted run of recorded zero totals spanned {longest['hours']:,} hours, {longest['start']} through {longest['end']}.")
    observed=phases["deployment"]
    missing_warm=[k for k,v in source["months"].items() if k<"2023-01" and v["settled"]==0]
    out.append(f"The entirely unsettled warm months were {', '.join(missing_warm)}. In the holdout, {observed['side_mismatch']:,} hours had combined totals inconsistent with the two recorded directions and {observed['absent']:,} had no record. All {observed['unsettled']:,} occurred in 2024. The 450-hour September 2023 zero run remains scored. Bridge access changes documented by the City provide context, while the cause of that zero run remains unknown. [City documentation and directional checks](source/README.md)")
    out.append("All explicit zeros remained in training and scoring as recorded. Counter gaps and direction-specific zeros limit what these labels can establish about actual traffic. The source report identifies the directional fields, the publisher’s description and any recorded interruptions. [Source provenance and interpretation](source/README.md) · [Monthly quality and zero-run counts](source/coverage.json)")
    return out


def cost_description(r,rows,artifacts):
    rows={(rec["clock"],rec["arm"]):rec for rec in rows}
    out=["## Computing and storing the forecasts"]
    out.append("Warm time includes all warm-origin releases. The first scored head issue includes selecting the anchor, any required warm reread and issuing that month. Its time is included across the 24 scored months. The standalone calendar measurements time cell-count updates and issue-time smoothing for each of the three bases separately. For a correction policy, the warm, issue and release figures sum separately measured calendar and native head components. Costs use intended hours as the denominator. The common feature grid, calendar discovery, serialization, numerical verification and disk storage are measured outside these model calls.")
    data=[]
    for c in CLOCKS:
        for arm in r["arms"]:
            h=rows[c,arm]
            data.append([c,LABEL[arm],fmt(h["warm_component_sum_s"]),fmt(h["issue_component_sum_us"]),
                         fmt(h["release_component_sum_us"]),f"{h['component_peak_numeric_bytes_bound']:,}"])
    out.append(table(["Clock","Policy","Warm s","Issue µs/hour","Release µs/hour","Head + base peak numeric bound B"],data))
    pr,rr,fx=rows["delayed","protected"],rows["delayed","repair"],rows["delayed","fixed"]
    out.append(f"On delayed release, the protected head’s first scored issue took {1000*pr['native_cut_issue_s']:.2f} ms against {1000*rr['native_cut_issue_s']:.2f} ms for repair. Protected reread {pr['head_cut_work_archive_reread_blocks']} released warm months with {pr['head_cut_work_archive_reread_valid']:,} valid labels. The fixed two-term head reread the same warm history to select B. Its subsequent head-plus-base updates averaged {fx['release_component_sum_us']:.3f} µs per intended hour against {pr['release_component_sum_us']:.3f} µs for protected. The fixed model also had lower loss on both clocks.")
    out.append("The byte bound adds the separately retained peaks of model and standalone base, and includes buffers awaiting the release of a label. It can exceed their simultaneous peak. Persistent Python object metadata, transient allocation traces, the packed issue grid and audit files are separate scopes. The end-of-horizon release expense is included even when no further decision can take effect. [Full native work and cost accounting](costs.csv) · [Three native timing passes](timing.json) · [Isolated native head allocations](allocations.json) · [Standalone base timing and allocations](base_costs.json)")
    out.append("The original numerical artifacts below archive both release clocks together. The separate source download and downstream reports fall outside this subtotal. Compressed output belongs to the published audit record, independently of how much live state a policy requires.")
    out.append(table(["Audit artifact","Published bytes","Bytes after decompression"],[[a["artifact"],f"{a['stored_bytes']:,}",f"{a['uncompressed_bytes']:,}"] for a in artifacts]+[["Total",f"{sum(a['stored_bytes'] for a in artifacts):,}",f"{sum(a['uncompressed_bytes'] for a in artifacts):,}"]]))
    return out


def attribution_tables(r):
    out=["## What the gate installed"]
    out.append("The two gates start from the same warm-selected anchor. Protected compares a fresh candidate with its incumbent residual while keeping A fixed. Repair compares complete one-slot forecasts. A review must save at least ln(10) nats on its entire issued validation block to change subsequent service. In both cases the nomination and the measured advantage use different issue blocks.")
    rows=[]
    events=[]
    effects=[]
    for c in CLOCKS:
        for a in ("protected","repair"):
            by=r["clocks"][c]["attribution"]["by_arm"][a]
            summary=by["summary"]
            changes=by["installations"]
            rows.append([c,LABEL[a],summary["reviews"],summary["qualified"],len(changes),
                         len(summary["no_change_months"]),summary["terminal_reviews"],
                         summary["terminal_qualified_uninstalled"],summary["unfavorable_on_served_interval"],
                         sum(e['through_horizon']['first_negative_cumulative_month'] is None for e in changes)])
            for rec in changes:
                short=rec["until_next_change"]
                rest=rec["through_horizon"]
                events.append([c,LABEL[a],rec["validation_month"],rec["effective_month"],rec["action"],
                    rec["incumbent_id"],rec["nominee_id"],rec["valid_count"],fmt(rec["gain"]),short["valid"],
                    fmt(short["new_minus_old_nats"],3,True),rest["valid"],rest["probability_ties"],
                    fmt(rest["new_minus_old_nats"],3,True),rest["first_negative_cumulative_month"] or "Never"])
                geom=short.get("anchor_residual_collinear_on_all_issued")
                effects.append([c,LABEL[a],rec["effective_month"],short["intended"],short["valid"],
                      short["distinct_valid_forecasts"],short["materially_changed_valid"],
                      short["first_materially_changed_valid"] or "None",short.get("equal_pair_product_issued")
                      if short.get("equal_pair_product_issued") is not None else "—",
                      "Same/opposite" if geom else "Distinct" if geom is False else "—"])
    out.append(table(["Clock","Gate","Closed tests","Qualified","Served changes","Months unchanged","Terminal tests",
                      "Terminal passed","Lost before next","No payback to end"],rows))
    if events:
        out.append(table(["Clock","Gate","Validated","First served","Action","Old ID","New ID","Valid test hours","Test gain",
                          "Valid until next","Δ to next","Valid through end","Exact p ties","Δ to end","First favorable month"],events))
        out.append(table(["Clock","Gate","Effective","Intended before next","Valid","Any p change, valid",
                    "Material change, valid","First material valid change","Old/new products equal, issued","A/new B directions"],
                    effects))
        out.append("A material change exceeds 10⁻¹² in absolute probability. Direction counts compare signed pair products on the actual issued interval. Distinct dictionary IDs can induce the same calendar function, opposed functions, or equal probabilities on a subset of the hours. Seattle provides no ground-truth causal interaction label.")
    else:
        out.append("The gates made no changes that took effect on the scored issues under either clock.")
    out.append("Each downstream Δ is new-model minus old-model loss on the same valid future cases and their original seasonal base. The first interval ends before the next actual change. The full suffix extends to the end of 2024. A positive Δ means the changed forecast increased loss. On the protected path the old and new IDs above refer to B, with A retained. On the repair path they refer to the entire one-slot term. [All reviews and follow-up](results.json) · [Calendar entry catalog](domain.json) · [Every issued term, nominee and pending review](service.csv)")
    return out


def explain_cut(r):
    out=["## Warm commissioning and the price of waiting"]
    data=[]
    identity=[]
    for clock in CLOCKS:
        af=r["clocks"][clock]["attribution"]
        f=af["fixed_warm_contender"]
        first=f["first_installed_residual_id"]
        before=f["fixed_minus_protected_before_first_fill"]
        after=f["fixed_minus_protected_since_first_fill"]
        hindsight=f.get("first_installed_residual_if_commissioned_minus_anchor_pre_install")
        data.append([clock,entry(f["anchor_id"]),entry(f["commissioned_residual_id"]),entry(first),
                     f["first_effective_month"] or "Never",before["valid"],fmt(before["new_minus_old_nats"],3,True),
                     after["valid"],fmt(after["new_minus_old_nats"],3,True),
                     fmt(hindsight["new_minus_old_nats"],3,True) if hindsight else "—"])
        ident=af["primary_identity"]
        identity.append([clock,ident["materially_equal_prefix_intended"],ident["materially_equal_prefix_settled"],
                         fmt(ident["protected_suffix_nats"],3,True),fmt(ident["repair_suffix_nats"],3,True),
                         fmt(ident["observed_protected_minus_repair_nats"],3,True)])
    out.append("After the first scored issue’s due warm release, each clock chose A from previously issued single-entry forecasts. The residual policies then reread the arrived warm history with A in place, preserving each month’s original q. All four offsets on A’s own unordered pair were masked when A was nonempty. Candidate IDs retain the original numbering. The delayed clock received the outstanding December 2022 warm labels on the following issue.")
    out.append(table(["Clock","Warm A","Fixed warm B","First gated B","First B served","Valid before","Fixed − protected before","Valid after","Fixed − protected after","First gated B at cut − anchor before"],data))
    gate={c:r["clocks"][c]["attribution"]["fixed_warm_contender"] for c in CLOCKS}
    if all(v["matched_first_install"] for v in gate.values()):
        out.append(f"Under each clock, protected growth first admitted the residual its fixed control had already selected, entry {gate['delayed']['commissioned_residual_id']}. Serving it at the cut saved {-gate['delayed']['fixed_minus_protected_before_first_fill']['new_minus_old_nats']:.3f} nats over the first {gate['delayed']['fixed_minus_protected_before_first_fill']['valid']:,} valid delayed-clock hours and {-gate['prompt']['fixed_minus_protected_before_first_fill']['new_minus_old_nats']:.3f} over the first {gate['prompt']['fixed_minus_protected_before_first_fill']['valid']:,} prompt-clock hours. After those first installations the unchanged warm pair saved a further {-gate['delayed']['fixed_minus_protected_since_first_fill']['new_minus_old_nats']:.3f} and {-gate['prompt']['fixed_minus_protected_since_first_fill']['new_minus_old_nats']:.3f} nats respectively. Waiting and subsequent switches each contributed to the gap.")
    out.append("The fixed policy’s B was available at the cut. The final column applies the first eventually admitted B to the earlier cases as a hindsight comparison. If the two Bs differ, this column answers a different question from the prospective fixed-policy comparison.")
    out.append(table(["Clock","Equal initial issued prefix","Valid in prefix","Protected changes vs A","Repair changes vs A","Protected − repair"],identity))
    out.append("For each path, the sum of every installed change’s full-suffix contribution reproduces its cumulative loss relative to the original anchor. Subtracting the repair sum from the protected sum reproduces the whole-window comparison, including all periods without a change. The prefix uses absolute probability differences at most 10⁻¹². [Entry and attribution receipts](results.json)")
    return out


def model_work(r,resources):
    rows={(x["clock"],x["arm"]):x for x in resources}
    out=["### Native head work at the first scored issue"]
    hdr=["Clock","Policy","Head warm s","First issue incl. commissioning s","Commissioning subset s","Steady issue µs/hour","Release µs/hour","Traced peak above cut-call entry B"]
    data=[]
    for c in CLOCKS:
        for a in r["arms"]:
            h=rows[c,a]
            if "native_cut_issue_s" not in h:
                continue
            data.append([c,LABEL[a],fmt(h["native_head_warm_s"]),fmt(h["native_cut_issue_s"],4),fmt(h["cut_commission_subset_s"],4),
                       fmt(h["native_later_issue_us"]),fmt(h["native_head_release_us"]),
                       f"{h['traced_head_cut_issue_peak_above_entry']:,}"])
    out.append(table(hdr,data))
    out.append("Steady issue time excludes the first scored call. Cut-call tracing includes temporary allocation visible to Python and NumPy, including model growth during that call. RSS, input preparation and disk use fall outside that peak.")
    extra=[]
    for c in CLOCKS:
        for a in r["arms"]:
            h=rows[c,a]
            if "native_cut_issue_s" not in h:
                continue
            extra.append([c,LABEL[a],h["head_cut_work_archive_reread_blocks"],f"{h['head_cut_work_archive_reread_rows']:,}",
                f"{h['head_cut_work_archive_reread_valid']:,}",f"{h['head_cut_work_archive_reread_payload_bytes']:,}",
                f"{h['head_cut_work_score_valid_expert_rows']:,}",f"{h['head_cut_work_bank_valid_expert_rows']:,}",
                f"{h['head_peak_archive_bytes']:,}",f"{h['head_peak_pending_payload_bytes']:,}"])
    out.append(table(["Clock","Policy","Cut reread months","Reread rows","Valid reread","Reread payload B","Cut score hour×entry",
                      "Cut bank hour×entry","Peak warm archive B","Peak pending B"],extra))
    out.append("Hour×entry columns count logical candidate evaluations. The implementation shares signed pair products and four-offset evaluations across entries. The per-policy CSV records physical arithmetic, bank normalizations and effective served terms separately. [Native commissioning vectors and eligible full IDs](commission.json) · [Persistent state checkpoints](work.json)")
    return out


def served_panels(r,cut):
    out=[]
    with gzip.open(HERE/"issues.jsonl.gz","rt") as h:
        for line in h:
            z=json.loads(line)
            if z["kind"]!="issue" or z["phase"]!="scored":
                continue
            c,m=z["clock"],z["month"]
            counts=r["clocks"][c]["months"][m]
            for a in r["arms"]:
                vals=z["arms"].get(a,{})
                ids=vals.get("served_ids",[])
                pool=cut[c][a]["eligible_residual_ids"] if a=="bank" else []
                out.append(dict(analysis_status=STATUS,clock=c,block=z["block"],month=m,issue_time=z["issue_time"],
                    arm=a,intended=counts["intended"],settled=counts["settled"],missing=counts["missing"],
                    source_released_through_month=f"{z['history']['through_month']//12:04d}-{z['history']['through_month']%12+1:02d}",
                    source_released_through_index=z["history"]["through_month"],available_valid_labels=z["history"]["valid"],
                    anchor_id=vals.get("anchor_id"),residual_id=vals.get("residual_id"),incumbent_id=vals.get("incumbent_id"),
                    served_ids=None if ids is None else ",".join(map(str,ids)),active_terms=None if ids is None else len(ids),
                    bank_expert_count=len(pool),bank_logical_active_terms_per_hour=(
                      (len(pool)-1)+len(pool)*int(bool(cut[c][a]["anchor_id"])) if pool else 0),
                    nominee_id=vals.get("nominee_id"),pending_review_block=vals.get("pending_review_block")))
    assert len(out)==432
    return out


def main():
    r,w,t,b,u=map(read,("results.json","work.json","timing.json","base_costs.json","allocations.json"))
    assert set(r["arms"])==set(LABEL)
    result=costs(r,w,t,b,u)
    paired,actions=outcome_exports(r,"repair")
    pack=read("audit_storage.json")["files"]
    artifacts=storage(pack)
    for item in artifacts:
        provided=pack[item["artifact"]]
        assert item["stored_bytes"]==provided.get("gzip_bytes",provided.get("plain_bytes"))
        assert item["uncompressed_bytes"]==provided.get("uncompressed_bytes",provided.get("plain_bytes"))
    served=served_panels(r,read("commission.json"))
    write_csv("service.csv",served)
    assert len(result)==18
    write_csv("costs.csv",result)
    write_csv("contrasts.csv",paired)
    write_csv("decisions.csv",actions)
    parts=describe_loss(r)+coverage_notes(r)+explain_cut(r)+attribution_tables(r)+describe_actions(r)
    parts.extend(cost_description(r,result,artifacts))
    parts.extend(model_work(r,result))
    parts.append("Run `python3 make_report.py` in the evaluation directory to reproduce the report, cost, contrast, decision and per-issue service tables. The standalone calendar benchmark command is `python base_costs.py --directory .`. Repeated wall-clock timings vary by machine load. [Generator](make_report.py) · [Frozen execution receipt](execution_receipt.json) · [Physical grid and coverage verification](source/source_verification.json)")
    (HERE/"RESULTS.md").write_text("\n\n".join(parts)+"\n")


if __name__=="__main__":
    main()
