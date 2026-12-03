"""Report measured pedestrian forecasts and protected exposure on the fixed Thomas Street 2026 holdout."""
import csv
import gzip
import json
import math
from pathlib import Path
from statistics import median

from outcomes import ARMS, CLOCKS, DIRECTIONS

HERE=Path(__file__).resolve().parent
NAMES=dict(protect05="Protected, B=74.40",reference="Fixed warm fitted reference",proposal="Unrestricted warm-start proposal",
           half="Fixed 50:50 mixture",empty8="H=8 growth initialized empty",base="Seasonal calendar",anchor="Frozen warm pair",
           bank="Structural bank",quarter="Quarter calendar",cell144="Pooled 144-cell calendar",protect01="Protected, B=14.88",
           protect20="Protected, B=297.60",no_reinvest="B=74.40, no reinvestment",bayes="Bayesian lane mixture")
M=1488
WRAPPERS=("protect05","protect01","protect20","no_reinvest","half","bayes")
GUARDS=("protect01","protect05","protect20","no_reinvest")

def read(name):
    return json.loads((HERE/name).read_bytes())


def compact(value):
    return json.dumps(value,separators=(",",":"))


def scalar(record,prefix=""):
    result={}
    for key,value in record.items():
        if isinstance(value,(float,int,str)) or value is None:
            result[prefix+key]=value
        elif isinstance(value,dict):
            result.update(scalar(value,prefix+key+"_"))
    return result


def write(name,rows,first=()):
    keys=list(dict.fromkeys([*first,*(k for r in rows for k in r)]))
    with (HERE/name).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=keys,lineterminator="\n");w.writeheader();w.writerows(rows)


def table(head,rows):
    return "\n".join(["| "+" | ".join(head)+" |","| "+" | ".join("---" for _ in head)+" |",
                      *("| "+" | ".join(map(str,row))+" |" for row in rows)])


def number(x,d=3,signed=False):
    if x is None:return "—"
    if abs(x)<.5*10**(-d):x=0.0
    return format(x,("+" if signed else "")+",."+str(d)+"f")


def groups(z):
    yield "all","2026","both",z["all"]
    for y,g in z["years"].items():yield "year",y,"both",g
    for m,g in z["months"].items():yield "month",m,"both",g
    for d,g in z["directions"].items():yield "direction","2026",d,g
    for key,name in (("months_by_direction","direction_month"),("years_by_direction","direction_year")):
        for t,v in z[key].items():
            for d,g in v.items():yield name,t,d,g


def metric_exports(r):
    scores=[];contrasts=[];actions=[];switches=[];plans=[];overlap=[];bounds=[];random=[]
    for c in CLOCKS:
        for k,t,d,g in groups(r["clocks"][c]):
            common=dict(clock=c,group=k,period=t,direction=d,**{v:g[v] for v in ("intended","settled","missing","positives","negatives","realized_score_available")})
            for a,values in g["arms"].items():
                scores.append(dict(**common,arm=a,**{m:v for m,v in values.items() if m not in ("actions","schedule") and not isinstance(v,dict)}))
                plans.append(dict(**common,arm=a,**values["schedule"]))
                for th,v in values["actions"].items():actions.append(dict(**common,arm=a,threshold=th,**v))
            for key,values in g["comparisons"].items():
                a,b=key.split("_minus_")
                contrasts.append(dict(**common,first=a,second=b,**{m:v for m,v in values.items() if m not in ("actions","schedule") and not isinstance(v,dict)}))
                overlap.append(dict(**common,first=a,second=b,**values["schedule"]))
                for th,v in values["actions"].items():switches.append(dict(**common,first=a,second=b,threshold=th,**v))
            bounds.append(dict(**common,**g["primary_bounds"]))
            random.append(dict(**common,**g["random_schedule"]))
    for f,x in (("scores",scores),("contrasts",contrasts),("decisions",actions),("action_switches",switches),
        ("allocations_by_policy",plans),("allocation_contrasts",overlap),("bounds",bounds),("uniform_allocation",random)):
        write(f+".csv",x)


def comp(group,first,second):
    """Orient every contrast as first minus second, including the direction of both bounds."""
    if first==second:return (0. if group["settled"] else None),0.,0.
    key=first+"_minus_"+second
    if key in group["comparisons"]:
        v=group["comparisons"][key]
        return v["paired_nats"],v["full_panel_lower_nats"],v["full_panel_upper_nats"]
    v=group["comparisons"][second+"_minus_"+first]
    x=v["paired_nats"]
    return -x if x is not None else None,-v["full_panel_upper_nats"],-v["full_panel_lower_nats"]




def spectrum_exports(r):
    rows=[];contributions=[]
    for c in CLOCKS:
        for k,t,d,g in groups(r["clocks"][c]):
            common=dict(clock=c,group=k,period=t,direction=d,intended=g["intended"],settled=g["settled"])
            for a,v in g["arms"].items():
                for key in ("issued_probability_spectrum","settled_loss_spectrum"):
                    rows.append(dict(**common,first=a,second=None,quantity=key,**v[key]))
            for name,v in g["comparisons"].items():
                a,b=name.split("_minus_")
                for key in ("issued_probability_delta_spectrum","settled_loss_delta_spectrum"):
                    rows.append(dict(**common,first=a,second=b,quantity=key,**v[key]))
                contributions.append(dict(**common,first=a,second=b,
                    material_issued=v["material_probability_disagreements"],material_settled=v["materially_changed_valid"],
                    nonmaterial_issued=v["nonmaterial_probability_cases"],material_loss_delta_nats=v["material_valid_loss_delta"],
                    nonmaterial_loss_delta_nats=v["nonmaterial_valid_loss_delta"],total_observed_delta_nats=v["paired_nats"]))
    write("spectra.csv",rows);write("disagreement_contributions.csv",contributions)


def ordered_schedule(g,a,b):
    if a+"_minus_"+b in g["comparisons"]:return g["comparisons"][a+"_minus_"+b]["schedule"]
    s=g["comparisons"][b+"_minus_"+a]["schedule"]
    return {**s,"only_first":s["only_second"],"only_second":s["only_first"],"first_only_unknown":s["second_only_unknown"],
        "second_only_unknown":s["first_only_unknown"],"known_difference":-s["known_difference"],"lower":-s["upper"],"upper":-s["lower"]}


def verdict(x):
    if x is None:return "had no measured loss difference"
    if x==0:return "had the same observed loss"
    return ("saved " if x<0 else "lost ")+f"{abs(x):,.3f} nats"


def scores_section(r):
    overall={c:r["clocks"][c]["all"] for c in CLOCKS};g=overall["delayed"]
    out=["# Limiting adaptive forecast loss at the Thomas Street Overpass"]
    for c in CLOCKS:
        v,lo,hi=comp(overall[c],"protect05","reference")
        bounds=f" Missing-label completions span {number(lo,3,True)} to {number(hi,3,True)} nats." if lo!=hi else ""
        out.append(f"On {c} release, protected warm-start growth {verdict(v)} against the fixed warm fitted reference.{bounds}")
    if all(overall[c]["comparisons"]["protect05_minus_reference"]["schedule"]["only_first"]==0 and overall[c]["comparisons"]["protect05_minus_reference"]["schedule"]["only_second"]==0 for c in CLOCKS):
        delayed=overall["delayed"];pr=comp(delayed,"proposal","reference")[0]
        note=f" The unrestricted proposal {verdict(pr)} over the fixed reference on delayed release." if pr is not None else ""
        if all(x["settled"] and min(ARMS,key=lambda a:x["arms"][a]["loss_nats"])=="quarter" for x in overall.values()):
            note+=" The quarter-smoothed calendar had the lowest observed total on each clock."
        out.append(f"Both release clocks gave the protected and reference policies exactly the same {delayed['arms']['reference']['schedule']['shifts']:,} observation shifts.{note}")
    out.append(f"Each month from January through August 2026, every policy issued a probability of at least 25 pedestrian passages during each intended Seattle hour in each direction. This yielded {g['intended']:,} forecast direction-hours per policy, of which {g['settled']:,} settled, {g['positives']:,} were busy and {g['missing']:,} lacked a usable outcome. All model paths used the pinned January 2022–December 2025 warm edition and the same holdout. The clocks release each month’s observations after two or one month-starts. [Study registration](PROTOCOL.md) · [Source availability](source/README.md) · [Original panels](panels.csv.gz)")
    if all(overall[c]["settled"]==overall[c]["intended"] for c in CLOCKS):
        out.append("All eight target months settled completely. Every missing-label interval therefore reduces to the measured contrast. Published counts from a later City edition support this retrospective comparison. Original month-by-month publication vintages are unavailable.")
    out.append("## Forecast loss against the fixed reference")
    rows=[]
    for a in ARMS:
        cells=[]
        for c in CLOCKS:
            x=overall[c];v=x["arms"][a]
            cells.extend([number(v["loss_nats"]),number(v["nats_per_1000"]),number(comp(x,a,"reference")[0],3,True)])
        rows.append([NAMES[a],*cells])
    out.append(table(["Policy","Delayed nats","Per 1,000 valid","Policy − reference","Prompt nats","Per 1,000 valid","Policy − reference"],rows))
    rows=[]
    for k,t,d,x in groups(r["clocks"]["delayed"]):
        if k not in ("all","month","direction","direction_month"):continue
        if k=="all":other=overall["prompt"]
        elif k=="month":other=r["clocks"]["prompt"]["months"][t]
        elif k=="direction":other=r["clocks"]["prompt"]["directions"][d]
        else:other=r["clocks"]["prompt"]["months_by_direction"][t][d]
        rows.append([t,d,x["intended"],x["settled"],x["missing"],x["positives"],
                     *(number(val,2,True) for gg in (x,other) for val in comp(gg,"protect05","reference"))])
    out.append(table(["Period","Direction","Issued","Valid","Missing","≥25","Delayed Δ","Lower","Upper","Prompt Δ","Lower","Upper"],rows))
    for c in CLOCKS:
        dirs=r["clocks"][c]["directions"]
        if all(x["settled"] for x in dirs.values()):
            north=comp(dirs["northbound"],"protect05","reference")[0];south=comp(dirs["southbound"],"protect05","reference")[0]
            out.append(f"The {c} protected-minus-reference difference was {north:+.3f} nats northbound and {south:+.3f} southbound. Summing both directions gives the registered primary total.")
    out.append("Known-case loss uses only settled indicators. The full interval substitutes the more or less favorable common binary label for both models on each missing direction-hour, with the original issue paths fixed. Unknown labels enter the protection ledger at their maximum possible loss, a distinct quantity. The two directions share a counter and release schedule. [Every policy by direction and month](scores.csv) · [All 91 contrasts and their sharp bounds](contrasts.csv) · [Primary bounds](bounds.csv) · [Attaining labels](bounds_witness.csv.gz)")
    rows=[]
    for c in CLOCKS:
        for a in ("protect05","proposal","half","empty8","bank","protect01","protect20","no_reinvest","bayes"):
            x=overall[c]
            orient=a+"_minus_reference" in x["comparisons"]
            v=x["comparisons"].get(a+"_minus_reference") or x["comparisons"]["reference_minus_"+a]
            sd=v["settled_loss_delta_spectrum"];n=sd["n"]
            if orient:
                neg,nul,pos=sd["negative"],sd["zero"],sd["positive"]
                vals=[sd[q] for q in ("q00","q05","q50","q95","q100")]
            else:
                neg,nul,pos=sd["positive"],sd["zero"],sd["negative"]
                vals=[None if sd[q] is None else -sd[q] for q in ("q100","q95","q50","q05","q00")]
            signed=1 if orient else -1
            rows.append([c,a,n,neg,nul,pos,*(number(q,5,True) for q in vals),
                         v["material_probability_disagreements"],number(signed*v["material_valid_loss_delta"],3,True),
                         number(signed*v["nonmaterial_valid_loss_delta"],3,True)])
    out.append("## Distribution over all issued cases")
    out.append(table(["Clock","Policy vs reference","Valid","Lower row loss","Equal","Higher","Min Δ","5%","Median","95%","Max Δ",
                      "Material p changes issued","Δ on material valid","Δ on remaining valid"],rows))
    for c in CLOCKS:
        sp=overall[c]["comparisons"]["protect05_minus_reference"]["settled_loss_delta_spectrum"]
        out.append(f"Under {c} feedback, {sp['negative']:,} settled cases contributed {sp['negative_sum']:+.3f} nats, {sp['positive']:,} contributed {sp['positive_sum']:+.3f} and {sp['zero']:,} had exactly equal losses. This preserves the full mass at zero.")
    out.append("The distribution includes exact ties. A material probability change exceeds 10⁻¹² in absolute value. Percentiles linearly interpolate adjacent sorted observations, and do not assign a loss to missing targets. The exports retain complete probability, probability-difference and observed loss distributions across registered strata and policy pairs. [Full spectra](spectra.csv) · [All disagreement contributions](disagreement_contributions.csv)")
    return out


def decisions(r):
    out=["## Where the observation shifts go","At monthly issue, each path chose the direction with higher unrounded probability for each hour and ranked those candidates for floor(H/10) one-hour shifts. H is the full intended hour count. At most one direction of an hour can be selected. The same fixed hash breaks ties on every path. A hit is a selected direction-hour with at least 25 measured passages."]
    rows=[]
    for a in ARMS:
        row=[NAMES[a]]
        for c in CLOCKS:
            x=r["clocks"][c]["all"]["arms"][a]["schedule"]
            row.extend([x["shifts"],x["known_hits"],x["unknown"],f"{x['lower_hits']}–{x['upper_hits']}",number(x["forecast_expected_hits"],1)])
        rows.append(row)
    out.append(table(["Policy","Delayed shifts","Known hits","Unknown shifts","Possible hits","Σ issued p","Prompt shifts",
                      "Known hits","Unknown shifts","Possible hits","Σ issued p"],rows))
    rows=[]
    for c in CLOCKS:
        g=r["clocks"][c]["all"]
        for a in ("protect05","proposal","half","empty8","base","bank","protect01","protect20","no_reinvest","bayes","quarter","cell144"):
            s=ordered_schedule(g,a,"reference")
            rows.append([c,a,s["shared"],s["shared_unknown"],s["only_first"],s["only_second"],s["known_difference"],s["lower"],s["upper"]])
    out.append(table(["Clock","Policy vs reference","Shared shifts","Shared unknown","First only","Reference only","Known hit Δ","Lower","Upper"],rows))
    u=r["clocks"]["delayed"]["all"]["random_schedule"]
    out.append(f"A uniform feasible schedule under the same resource constraint has {u['expected_shifts']:,.0f} expected shifts and between {u['lower_expected_hits']:.2f} and {u['upper_expected_hits']:.2f} expected busy shifts. Positive hit differences favor the first plan. Shared unknown selections cancel exactly, so only one-sided missing slots widen the paired interval. Staffing effects and monetary costs were unobserved. [Complete selected slots](schedule.csv.gz) · [Policy schedules by direction and month](allocations_by_policy.csv) · [All overlap bounds](allocation_contrasts.csv) · [Uniform plan](uniform_allocation.csv)")
    rows=[]
    for c in CLOCKS:
        g=r["clocks"][c]["all"]
        for t in ("0.20","0.50","0.80"):
            a=g["arms"]["protect05"]["actions"][t];v=g["comparisons"]["protect05_minus_reference"]["actions"][t]
            rows.append([c,t,a["issued_alerts"],a["settled_alerts"],a["missing_alerts"],a["false_alarms"] if g["settled"] else "—",
                a["misses"] if g["settled"] else "—",v["issued_action_flips"],f"{v['on_y0']}/{v['on_y1']}",f"{v['off_y0']}/{v['off_y1']}",
                f"{v['on_missing']}/{v['off_missing']}",number(v["weighted_cost_difference"],2,True)])
    out.append(table(["Clock","Threshold","Protected alerts","Known alerts","Unknown","False alarms","Misses","Flips vs reference",
                      "On, y=0/1","Off, y=0/1","Unknown on/off","Known cost Δ"],rows))
    for c in CLOCKS:
        g=r["clocks"][c]["all"]
        s=ordered_schedule(g,"protect05","reference")
        v=g["comparisons"]["protect05_minus_reference"]["actions"]
        if s["only_first"]==s["only_second"]==0:
            out.append(f"On {c} release, all {s['shared']:,} protected shifts matched reference, including {g['arms']['protect05']['schedule']['known_hits']:,} known busy shifts. Unconstrained alerts changed {v['0.20']['issued_action_flips']}, {v['0.50']['issued_action_flips']} and {v['0.80']['issued_action_flips']} times at the three thresholds. A probability change can alter an alert while leaving the top-ranked departure times and directions unchanged.")
    out.append("These alerts have no monthly capacity limit. The illustrative cost weights false alarms by t and misses by 1−t on settled targets. [All threshold decisions](decisions.csv) · [All paired alert switches](action_switches.csv)")
    return out


def cost_exports(r):
    work,timing,trace,base,schedule=map(read,("work.json","timing.json","allocations.json","base_costs.json","schedule_costs.json"))
    standalone=read("standalone_costs.json")
    rows=[]
    for c in CLOCKS:
        units=r["clocks"][c]["all"]["intended"]
        stages=work["clocks"][c];timers=[v["clocks"][c] for v in timing["passes"]]
        native=stages["after_terminal"]["arms"]
        for a in ARMS:
            cal=a if a in ("quarter","cell144") else "base"
            cb=base["clocks"][c][cal];bw=cb["work"]
            row=dict(clock=c,arm=a,intended=units,settled=r["clocks"][c]["all"]["settled"],
                calendar=cal,base_warm_s=cb["median_warm_s"],base_issue_us=cb["median_scored_issue_us_per_direction_hour"],
                base_release_us=cb["median_scored_release_us_per_direction_hour_including_terminal"],
                base_state_bytes=bw["state_count_array_bytes"],base_peak_numeric_bytes=bw["peak_total_retained_numeric_bytes"],
                **scalar(cb["traced_allocation"],"base_traced_"),**scalar(bw["scored"],"base_scored_"))
            parts=("reference","proposal",a) if a in WRAPPERS else () if a in ("quarter","cell144","base") else (a,)
            row.update(required_native_components="+".join(parts),simultaneous_forecast_heads=2 if a in WRAPPERS else 1,
                calendar_component_count=1)
            warm_s=issue_us=release_us=0.;peak=0;own_mem=0;cut=0.
            for name in parts:
                h=native[name]
                for key,val in scalar(h).items():
                    if key.startswith("commission_receipt_original_scores"):continue
                    row[name+"_"+key]=val
                spans=[x["elapsed_ns"][name] for x in timers]
                op=lambda *ks:median(sum(q.get(k,0) for k in ks) for q in spans)
                w=op("commission","warm_issue","warm_release")/1e9
                issue=op("cut_issue","scored_issue")/(1000*units)
                release=op("scored_release","terminal_release")/(1000*units)
                first=op("cut_issue")/1e9
                warm_s+=w;issue_us+=issue;release_us+=release;cut+=first
                mem=h["peak_state_array_bytes"]
                peak+=mem
                if name==a:own_mem=mem
                row.update({name+"_median_warm_s":w,name+"_median_scored_issue_us":issue,
                            name+"_median_scored_release_us":release,name+"_first_scored_issue_s":first,
                            name+"_peak_retained_numeric_bytes":mem})
                for key in spans[0]:
                    row[name+"_native_"+key+"_ns"]=op(key)
                    row[name+"_native_"+key+"_rows"]=timers[0]["cases"][name].get(key,0)
                for stage,hist in stages.items():
                    state=hist["arms"].get(name) or {}
                    for k,v in state.items():
                        if isinstance(v,(int,float)) and ("byte" in k or "pending" in k):
                            row[name+"_"+stage+"_"+k]=v
                calls=trace["clock_mode_operations"][c][name]
                row.update(scalar(calls,name+"_traced_"))
            row.update(combined_warm_s=warm_s+row["base_warm_s"],combined_issue_us=issue_us+row["base_issue_us"],
                combined_release_us=release_us+row["base_release_us"],combined_first_scored_native_issue_s=cut,
                combined_peak_numeric_bound=peak+row["base_peak_numeric_bytes"],own_peak_retained_numeric_bytes=own_mem,
                **scalar(schedule["clocks"][c][a],"schedule_"),**scalar(schedule["clocks"][c]["shared_keys"],"schedule_shared_"))
            for key in ("warm_s","issue_us","release_us","first_scored_native_issue_s","peak_numeric_bound"):
                row["separate_endpoint_component_sum_"+key]=row["combined_"+key]
            if a in WRAPPERS:
                pair_state=stages["after_terminal"]["growth_pair"]
                row["growth_pair_peak_retained_numeric_bytes"]=pair_state["peak_state_array_bytes"]
                row["growth_pair_final_retained_numeric_bytes"]=pair_state["state_array_bytes"]
                metrics=(("warm_s",("commission","warm_issue","warm_release"),1.e9,row["base_warm_s"]),
                         ("issue_us",("cut_issue","scored_issue"),1000*units,row["base_issue_us"]),
                         ("release_us",("scored_release","terminal_release"),1000*units,row["base_release_us"]),
                         ("first_scored_native_issue_s",("cut_issue",),1.e9,0.))
                for label,ops,den,calendar_value in metrics:
                    native_samples=[]
                    pair_samples=[]
                    for timed in timers:
                        actual_pair=timed["elapsed_ns"]["growth_pair"]
                        actual_wrapper=timed["elapsed_ns"][a]
                        pn=sum(actual_pair.get(k,0) for k in ops)
                        wn=sum(actual_wrapper.get(k,0) for k in ops)
                        native_samples.append(pn+wn);pair_samples.append(pn)
                    row["growth_pair_median_"+label]=median(pair_samples)/den
                    row["combined_"+label]=calendar_value+median(native_samples)/den
                row["combined_peak_numeric_bound"]=row["base_peak_numeric_bytes"]+pair_state["peak_state_array_bytes"]+own_mem
            for key in ("warm_s","issue_us","release_us","first_scored_native_issue_s","peak_numeric_bound"):
                row["pair_plus_wrapper_component_"+key]=row["combined_"+key]
            if a in standalone["clocks"][c]:
                direct=standalone["clocks"][c][a]
                samples=direct["passes_ns"]
                direct_warm=median(sum(z.get(k,0) for k in ("constructor","warm_issue","warm_release")) for z in samples)/1e9
                row.update(raw_standalone_issue_us=direct["median_scored_issue_us_per_intended"],
                           raw_standalone_release_us=direct["median_scored_release_us_per_intended"],
                           raw_standalone_later_issue_us=median(z["scored_issue"] for z in samples)/(1000*(units-r["clocks"][c]["months"][min(r["clocks"][c]["months"])]["intended"])),
                           raw_standalone_peak_numeric_bytes=direct["peak_state_array_bytes"],
                           raw_standalone_terminal_numeric_bytes=direct["state_array_bytes_after_terminal"],
                           combined_warm_s=row["base_warm_s"]+direct_warm,
                           combined_issue_us=row["base_issue_us"]+direct["median_scored_issue_us_per_intended"],
                           combined_release_us=row["base_release_us"]+direct["median_scored_release_us_per_intended"],
                           combined_first_scored_native_issue_s=median(z["cut_issue"] for z in samples)/1e9,
                           combined_peak_numeric_bound=row["base_peak_numeric_bytes"]+direct["peak_state_array_bytes"])
            rows.append(row)
    write("costs.csv",rows)
    return rows


def costs_section(costs):
    out=["## What each deployable path costs"]
    rows=[]
    for v in costs:
        a=v["arm"]
        rows.append([v["clock"],a,v["required_native_components"] or "calendar",number(v["combined_warm_s"],3),
            number(v["combined_first_scored_native_issue_s"],4),number(v["combined_issue_us"]),number(v["combined_release_us"]),
            f"{v['combined_peak_numeric_bound']:,}",number(v["schedule_median_ns"]/1e6,2)])
    out.append(table(["Clock","Policy","Native components plus one calendar","Warm seconds","First scored native issue s",
                      "Issue µs/direction-hour","Release µs/direction-hour","Peak retained numeric bound B","All shift ranking ms"],rows))
    for c in CLOCKS:
        v=next(x for x in costs if x["clock"]==c and x["arm"]=="protect05")
        out.append(f"The primary standalone protected issue cost was {v['combined_issue_us']:.3f} µs per intended direction-hour on {c} release, using the fully assembled native policy and one calendar. Pricing the co-executed pair and wrapper as separate components gives {v['pair_plus_wrapper_component_issue_us']:.3f} µs. Adding separate endpoint, wrapper and calendar medians gives {v['separate_endpoint_component_sum_issue_us']:.3f} µs. After the first scored commissioning call, the primary standalone head alone needed {v['raw_standalone_later_issue_us']:.3f} µs per remaining direction-hour. The actual pair’s own high-water mark was {v['growth_pair_peak_retained_numeric_bytes']:,} retained numeric bytes.")
    table_rows=[]
    for v in costs:
        a=v["arm"]
        if a not in WRAPPERS:continue
        count=lambda k:v.get(a+"_scored_"+k,0)
        table_rows.append([v["clock"],a,count("input_probability_reads"),count("d_rows"),count("price_calls"),
            count("compressed_price_evaluations"),count("dense_equivalent_price_rows"),count("dense_sum_rows"),
            count("bisection_steps"),count("nontrivial_blend_rows"),count("pending_bytes_written"),
            v[a+"_peak_retained_numeric_bytes"]])
    out.append(table(["Clock","Wrapper","Endpoint reads","Rows priced","Price calls","Grouped price evaluations","Dense equivalent rows",
        "Dense cross-check rows","Bisections","Nontrivial blended rows","Pending bytes written","Own retained peak B"],table_rows))
    table_rows=[]
    for v in costs:
        a=v["arm"]
        if a not in ("reference","proposal","empty8","bank"):continue
        ct=lambda phase,k:v.get(a+"_"+phase+"_"+k,0)
        table_rows.append([v["clock"],a,ct("cut_work","fit_physical_tuples"),ct("cut_work","fit_bisect_steps"),ct("scored","history_searches"),
             ct("scored","fit_physical_tuples"),ct("scored","fit_bisect_steps"),ct("scored","shadow_rows_issued"),
             ct("scored","discarded_shadow_rows"),ct("scored","bank_expert_case_rows")])
    out.append(table(["Clock","Head","Warm tuple fits","Warm bisections","Holdout searches","Holdout tuple fits","Holdout bisections",
          "Shadow rows","Retired shadow rows","Issued bank expert × rows"],table_rows))
    out.append("Each wrapper needs both standalone reference and proposal heads, one shared seasonal calendar and the quoted wrapper arithmetic. Primary deployment timings add one standalone calendar to the median native time for a fully assembled policy, including its required endpoint heads and mixture. Primary retained memory adds that complete policy’s simultaneous high-water mark to the external calendar peak. Quarter and pooled calendars run directly. The CSV additionally prices the co-executed pair and wrapper separately and gives the independent endpoint component sum. The instrumented pair timing includes native validation and nested endpoint measurement. The fixed reference and adaptive proposal have separate warm commissioning costs. Calendar-only policies have a direct standalone benchmark. Head profiling, schedule timing, raw audit storage and trace peaks are reported separately; none of these timings measures intervention costs. [Complete-deployment timing](standalone_costs.json) · [Complete resource and native counter table](costs.csv) · [Native timings](timing.json) · [Native work](work.json) · [Allocation traces](allocations.json) · [Independent calendar benchmark](base_costs.json) · [Schedule work](schedule_costs.json)")
    return out


def practical_section(r,exposure,costs):
    out=["## Forecast gains, shift coverage and cost"]
    rows=[]
    for c in CLOCKS:
        x=r["clocks"][c]["all"];ps=x["arms"];paid=ordered_schedule(x,"protect05","reference")
        for a in (*GUARDS,"half","bayes","proposal","empty8","bank","base","quarter","cell144"):
            v,l,h=comp(x,a,"reference");s=ordered_schedule(x,a,"reference")
            cost=next(k for k in costs if k["clock"]==c and k["arm"]==a)
            exp=[z for z in exposure if z["arm"]==a and z["clock"]==c]
            weight=(math.fsum(z["issue_exposure"]*z["intended"] for z in exp)/x["intended"]) if exp else (1. if a=="proposal" else None)
            rows.append([c,a,number(weight,5),number(v,3,True),number(l,3,True),number(h,3,True),
                         s["known_difference"],s["lower"],s["upper"],number(cost["combined_issue_us"])])
        if x["settled"]:
            best=min(ARMS,key=lambda a:ps[a]["loss_nats"])
            obs=comp(x,"protect05","reference")[0];prop=comp(x,"proposal","reference")[0];amt=comp(x,"protect05","proposal")[0]
            total=x["settled"];casediff=x["comparisons"]["protect05_minus_reference"]["material_probability_disagreements"]
            out.append(f"On {c} release the protected-minus-reference difference was {number(1000*obs/total,3,True)} nats per 1,000 settled cases. The unrestricted proposal {verdict(prop)} against reference; protection changed the proposal’s observed loss by {number(amt,3,True)} nats. At the same budget it changed covered busy shifts by {paid['known_difference']:+d} versus reference. Protected and reference probabilities differed materially on {casediff:,} of {x['intended']:,} intended rows. The lowest observed total among registered policies was {NAMES[best].lower()} at {ps[best]['loss_nats']:,.3f} nats.")
    out.append(table(["Clock","Policy","Mean exposure, intended","Observed Δ vs reference","Full lower","Full upper",
                      "Known shift-hit Δ","Lower","Upper","Issue µs/direction-hour"],rows))
    return out


def original_events():
    with gzip.open(HERE/"issues.jsonl.gz","rt") as f:return [json.loads(line) for line in f]


def exposures(r,events):
    out=[];reviews=[];edits=[]
    for c in CLOCKS:
        relevant=[v for v in events if v["clock"]==c]
        scored={v["block"]:v for v in relevant if v["kind"]=="issue" and v["phase"]=="scored"}
        for rec in relevant:
            for a,rel in rec.get("mix_release",{}).items():
                if rel["block_id"] not in scored:continue
                original=scored[rel["block_id"]];receipt=original["wrappers"][a]
                assert receipt["row_count"]==rel["row_count"] and receipt["exposure"]==rel["exposure"]
                g=r["clocks"][c]["months"][original["month"]]
                dc=g["comparisons"]["reference_minus_proposal"]
                row=dict(clock=c,arm=a,month=original["month"],origin=original["block"],issue_time=original["issue_time"],
                    terminal_release=bool(rel["terminal"]),release_month=None if rel["terminal"] else rec["month"],
                    intended=g["intended"],settled=g["settled"],missing=g["missing"],
                    endpoint_changed_issued=dc["changed_issued_probabilities"],endpoint_material_issued=dc["material_probability_disagreements"],
                    endpoint_changed_valid=dc["changed_probabilities"],endpoint_material_valid=dc["materially_changed_valid"],
                    forecast_loss_delta_vs_reference=comp(g,a,"reference")[0],
                    **{"issue_"+k:v for k,v in receipt.items() if isinstance(v,(int,float,str,bool)) or v is None},
                    **{"settlement_"+k:v for k,v in rel.items() if isinstance(v,(int,float,str,bool)) or v is None})
                if a in GUARDS:
                    assert receipt["reservation"]<=receipt["capacity"]+1e-8
                    assert rel["min_free_capital"]>=-1e-8
                    assert rel["cumulative_pessimistic_gain"]>=-receipt["budget"]-1e-8
                out.append(row)
            for a in ("proposal","empty8"):
                rr=(rec.get("release") or {}).get(a) or {};v=rr.get("review")
                if not v or v["origin"] not in scored:continue
                q=scored[v["origin"]];rank=q["arms"][a]["ranking"]
                reviews.append(dict(clock=c,arm=a,origin=v["origin"],origin_month=q["month"],
                    release_month=None if v["terminal"] else rec["month"],effective_month=scored[v["effective_issue_id"]]["month"] if v["installed"] else None,
                    historical_gain=rank["incumbent_loss"]-rank["winner_loss"],**{k:compact(x) if isinstance(x,list) else x for k,x in v.items() if k!="origin"}))
        for a in ("reference","proposal","empty8","anchor","bank","base"):
            for i,q in scored.items():
                v=q["arms"][a];d={k:v.get(k) for k in ("anchor_id","incumbent_id","incumbent_coef","nominee_id","nominee_coef","review_origin","shadow_id","shadow_index","pending_review_block")}
                g=r["clocks"][c]["months"][q["month"]]
                edits.append(dict(clock=c,arm=a,block=i,month=q["month"],issue_time=q["issue_time"],intended=g["intended"],valid=g["settled"],
                    outstanding_origins=compact(q["pending_origins"]),last_released_absolute_month=q["history"]["through_month"],arrived_valid=q["history"]["valid"],**d))
    write("wrapper_months.csv",out)
    write("reviews.csv",reviews,("clock","arm","origin","origin_month"));write("service.csv",edits)
    return out,reviews,edits


def exposure_section(r,records,reviews,states):
    out=["## Loss allowance and exposure to the proposal",
        "The warm-selected reference keeps its correction fixed while the calendar base updates. The adaptive proposal begins at the same tuple and coefficient, then tests unblended future evidence for up to eight released panels before changing. Each protected monthly issue blends the two already-issued forecast vectors at one exposure λ. The primary allowance is 74.40 nats, or 0.05 × 1,488 intended rows per possible panel. At most half the free capital can be reserved at each issue."]
    tab=[]
    for c in CLOCKS:
        for a in (*GUARDS,"half","bayes"):
            vs=sorted((v for v in records if v["clock"]==c and v["arm"]==a),key=lambda x:x["origin"])
            l=[v["issue_exposure"] for v in vs]
            maxr=max(v["issue_outstanding_after"] for v in vs) if a in GUARDS else None
            end=vs[-1]
            mean=math.fsum(v["intended"]*v["issue_exposure"] for v in vs)/sum(v["intended"] for v in vs)
            num=sum(v["endpoint_material_issued"] for v in vs)
            matmean=math.fsum(v["issue_exposure"]*v["endpoint_material_issued"] for v in vs)/num if num else None
            tab.append([c,a,number(vs[0]["issue_budget"],2),number(min(l),5),number(mean,5),number(matmean,5),number(max(l),5),
                sum(v>=1-1e-12 for v in l),sum(v<=1e-12 for v in l),number(maxr),number(end["settlement_min_free_capital"]),
                number(end["settlement_cumulative_realized_gain"],3,True),number(end["settlement_cumulative_pessimistic_gain"],3,True)])
    out.append(table(["Clock","Policy","B nats","Min λ","Mean λ, intended","Mean λ, material endpoint gaps","Max λ",
                      "Issues λ≈1","Issues λ≈0","Max outstanding nats","Min free nats","Final realized gain","Pessimistic gain"],tab))
    rows=[]
    for v in sorted((x for x in records if x["arm"]=="protect05"),key=lambda z:(CLOCKS.index(z["clock"]),z["origin"])):
        rows.append([v["clock"],v["month"],v["endpoint_material_issued"],number(v["issue_exposure"],5),
             number(v["issue_budget"],2),number(v["issue_free_before"],3),number(v["issue_capacity"],3),
             number(v["issue_worst_full_charge"],3),number(v["issue_reservation"],3),number(v["settlement_realized_gain"],3,True),
             number(v["settlement_missing_charge"],3),number(v["settlement_capital_after"],3)])
    out.append(table(["Clock","Issue","Material endpoint gaps","λ","B","Free before issue","Capacity","Charge at full λ",
                      "Reserved","Settled gain","Missing charge","Capital after release"],rows))
    for c in CLOCKS:
        vs=sorted((x for x in records if x["clock"]==c and x["arm"]=="protect05"),key=lambda v:v["origin"])
        first=next((v["month"] for v in vs if v["endpoint_material_issued"]),"Never")
        below=next((v["month"] for v in vs if v["issue_exposure"]<1.-1e-12),"Never")
        above=next((v["month"] for v in vs if v["issue_exposure"]>1e-12),"Never")
        out.append(f"On {c} release, first material disagreement between reference and proposal occurred in {first}. The first λ materially below one was {below}, and the first materially above zero was {above}. An equal-endpoint issue can have λ=1 and zero charge.")
    for c in CLOCKS:
        g=r["clocks"][c]["all"]
        max_allow=comp(g,"protect20","proposal")[0]
        no_credit=comp(g,"protect05","no_reinvest")[0]
        if max_allow is not None:
            out.append(f"On {c} feedback the largest allowance incurred {max_allow:+.4f} nats relative to the unrestricted proposal. Reinvestment changed primary guarded loss by {no_credit:+.4f} nats relative to the same allowance with positive credits discarded.")
    out.append("At settlement, known targets contribute the original protected gain over reference. Permanently missing targets spend their quoted row-level maximum. Unsettled issues remain reserved. The registered guard limits loss above the fixed reference on every prefix for any completion of missing labels. The no-reinvestment control caps each pessimistic gain at zero before crediting capital. Bayes uses separate delay lanes and valid summed log likelihood divided by M per update. For delay d, its observed cumulative loss divided by M is at most the sum of the best fixed endpoint’s normalized loss in each lane plus d × ln 2. The guard instead limits loss relative to a single prespecified reference across every binary completion. [Monthly original issue and settlement receipts](wrapper_months.csv) · [Row-level reservations](row_liabilities.csv.gz) · [Chronology](issues.jsonl.gz)")
    tab=[]
    for c in CLOCKS:
        for a in ("reference","proposal","empty8"):
            ss=[v for v in states if v["clock"]==c and v["arm"]==a];rv=[v for v in reviews if v["clock"]==c and v["arm"]==a]
            first=ss[0];last=ss[-1];nchanged=next((v["month"] for v in ss if (v["incumbent_id"],v["incumbent_coef"])!=(first["incumbent_id"],first["incumbent_coef"])),"Never")
            tab.append([c,a,first["anchor_id"],first["incumbent_id"],number(first["incumbent_coef"],5,True),last["incumbent_id"],
                        number(last["incumbent_coef"],5,True),len(ss),len(rv),sum(v["qualified"] for v in rv),sum(v["installed"] for v in rv),
                        sum(v["terminal"] and v["qualified"] for v in rv),sum(v["reason"]=="terminal_censored" for v in rv),nchanged])
    out.append(table(["Clock","Policy","Signed anchor","Initial residual","Coefficient","Final residual","Coefficient","Holdout issues",
                      "Reviews","Upper crossings","Installed","Terminal passed","Censored","First changed service"],tab))
    for c in CLOCKS:
        rv=[v for v in reviews if v["clock"]==c and v["arm"]=="proposal"]
        openings=[v for v in rv if v["installed"]]
        horizon=sum(1 for v in states if v["clock"]==c and v["arm"]=="proposal")
        viable=max(0,horizon-(2 if c=="delayed" else 1))
        captures=", ".join(f"{v['effective_month']} (fresh gain {v['cumulative_gain']:+.3f} nats)" for v in openings)
        out.append(f"On {c} release, {viable} of {horizon} target panel releases could alter a subsequent holdout issue. The proposal closed {len(rv)} reviews, with {sum(v['reason']=='upper' for v in rv)} upper crossings, {sum(v['reason']=='lower' for v in rv)} lower crossings and {sum(v['reason']=='terminal_censored' for v in rv)} terminal censors. Its actually served changes began in {captures if captures else 'no month'}.")
    out.append("Comparisons and shadow evidence for the proposal used its original unblended forecasts. Each structural installation has a fresh evidence trajectory separate from the protected forecast’s capital. A terminal crossing cannot alter an earlier service decision. This counter does not reveal a true interaction or its optimal strength. [Served states](service.csv) · [Opened reviews and outcomes](reviews.csv)")
    return out


def main():
    r=read("results.json")
    if tuple(r["arms"])!=ARMS:raise ValueError("unexpected operational policies")
    metric_exports(r);spectrum_exports(r);costs=cost_exports(r)
    exp,reviews,states=exposures(r,original_events())
    out=scores_section(r)+practical_section(r,exp,costs)+exposure_section(r,exp,reviews,states)+decisions(r)+costs_section(costs)
    extras=(("review_service.csv","Fresh review to actual subsequent service"),("stage_service.csv","Original shadow evidence and discarded rows"),
            ("state_runs.csv","Runs of unchanged correction"),("exposure.json","Independent exposure/capital checks"),
            ("reproduction.json","Independent fresh-state reproduction"),("verify.py","Public independent verifier"))
    links=[f"[{label}]({name})" for name,label in extras if (HERE/name).is_file()]
    out.append("## Reproduction")
    if links:out.append(" · ".join(links))
    out.append("In this directory, `python3 outcomes.py --directory .` regenerates score distributions, constrained schedules and sharp bounds from the recorded panels. The deterministic numerical products are content-checked. Run `python3 base_costs.py --directory .` for standalone calendars and `python3 make_report.py` to regenerate the export tables and this report. [Execution receipt](execution_receipt.json) · [Numerical seal](implementation_lock.json) · [Source receipt](source/source_receipt.json)")
    (HERE/"RESULTS.md").write_text("\n\n".join(out)+"\n")


if __name__=="__main__":main()
