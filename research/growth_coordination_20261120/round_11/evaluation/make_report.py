"""Render the registered immediate-feedback Seattle study from official JSON receipts."""
import csv
import json
import math
from pathlib import Path
from statistics import median


HERE=Path(__file__).resolve().parent
GATES=("selected","blind","explicit")
MODELS=(*GATES,"rank1","rank2","cut","exact","linear","full_scaled")
NATIVE=("prior_ftrl","prior_additive4","prior_full_share")
ARMS=(*MODELS,*NATIVE)
LABEL={"selected":"Confirmed endpoint, second factor","blind":"Blind coordinate, same review, second factor",
       "explicit":"One explicit pair, same review","rank1":"Fixed rank one","rank2":"Fixed dense rank two",
       "cut":"Blind singleton at deployment cut","exact":"Exact nomination, up to four explicit pairs",
       "linear":"Main effects only","full_scaled":"All 990 pairs, normalized step",
       "prior_ftrl":"FTRL","prior_additive4":"Fixed four-feature additive","prior_full_share":"Full one-feature bank with sharing"}
SHORT={"selected":"Targeted","blind":"Blind at review","explicit":"Explicit pair","rank1":"Rank one",
       "rank2":"Dense rank two","cut":"Blind at cut","exact":"Four-pair grower","linear":"Main",
       "full_scaled":"Normalized all pairs","prior_ftrl":"FTRL","prior_additive4":"Four features","prior_full_share":"Full bank"}
COMPARE=("rank2","blind","explicit","rank1","cut","exact","prior_additive4")


def read(name):
    return json.loads((HERE/name).read_text())


def table(headers,rows):
    return "\n".join(["| "+" | ".join(headers)+" |","| "+" | ".join("---" for _ in headers)+" |",
                     *("| "+" | ".join(map(str,r))+" |" for r in rows)])


def display(value,digits=None):
    if value is None:
        return "—"
    return f"{value:,.{digits}f}" if digits is not None else f"{value:,}"


def scalar_fields(record,prefix=""):
    return {prefix+k:v for k,v in record.items() if isinstance(v,(int,float)) and not isinstance(v,bool)}


def cost_rows(r,t,alloc):
    records=[]
    shared=t["shared_operation_ns"]
    reroute=shared["assignment_to_final_warm_routes_ns"]/1e9
    router_s=median(sum(x["shared_router_ns"].values()) for x in t["historical_control_timing"]["passes"])/1e9
    ftrl_s=t["historical_control_timing"]["summary"]["prior_ftrl"]["commission_s"]["median"]
    for a in ARMS:
        native=a in NATIVE
        side=r["control_receipt"] if native else r
        final=side["final"][a]
        initial=side["initial"][a]
        summary=t["historical_control_timing"]["summary"][a] if native else t["summary"][a]
        timing={k:x["median"] if isinstance(x,dict) else x for k,x in summary.items()}
        passed=t["historical_control_timing"]["passes"] if native else t["passes"]
        clocks=[pas["operation_ns"][a] for pas in passed]
        assert math.isclose(timing["total_us"],median((c["forecast_ns"]+c["update_ns"])/(1000*r["n"]) for c in clocks),abs_tol=1e-9)
        filter_cost=t["filter_construction"] if a in (*GATES,"cut","exact") else {}
        filter_s=filter_cost.get("construction_ns",0)/1e9
        h=alloc.get(a,{})
        row=dict(policy=a,name=LABEL[a],warm_hours=r["warm_n"],deployment_hours=r["n"],
                 loss_nats=r["loss_nats"][a],targeted_minus_policy_nats=r["paired_nats"]["selected"][a],
                 native_head_commission_s=timing["commission_s"],filter_construction_s=filter_s,
                 head_plus_filter_commission_s=timing["commission_s"]+filter_s,
                 native_control_standalone_warm_s=timing.get("standalone_warm_s"),
                 shared_router_warm_s=0 if a=="prior_ftrl" else router_s,
                 shared_ftrl_warm_s=0 if a=="prior_ftrl" else ftrl_s,
                 assign_final_warm_routes_s=0 if native else reroute,
                 standalone_warm_component_sum_s=(timing["standalone_warm_s"] if native else
                      timing["commission_s"]+filter_s+router_s+ftrl_s+reroute),
                 shared_ftrl_deployment_us=0 if a=="prior_ftrl" else
                      (shared["deployment_ftrl_forecast_ns"]+shared["deployment_ftrl_update_ns"])/(1000*r["n"]),
                 shared_routing_deployment_us=0 if native else shared["deployment_route_ns"]/(1000*r["n"]),
                 median_forecast_us=timing["forecast_us"],median_update_us=timing["update_us"],
                 median_total_us=timing["total_us"],initial_state_bytes=initial.get("state_array_bytes"),
                 final_state_bytes=final.get("state_array_bytes"),final_numeric_lower_bound_bytes=final.get("state_array_bytes_lower_bound"),
                 peak_retained_bytes=final.get("peak_state_array_bytes"),
                 filter_retained_id_bytes=filter_cost.get("retained_numeric_id_bytes",0),
                 filter_traced_peak_extra_bytes=filter_cost.get("traced_commissioning_peak_extra_bytes",0))
        if a in GATES:
            for phase in ("prebirth_or_trigger","postbirth"):
                visits=clocks[0].get(phase+"_visits",0)
                assert all(c.get(phase+"_visits",0)==visits for c in clocks)
                row[phase+"_visits"]=visits
                row[phase+"_median_total_us"]=(median((c[phase+"_forecast_ns"]+c[phase+"_update_ns"])/(1000*visits)
                                                        for c in clocks) if visits else None)
        row.update(scalar_fields(h,"traced_"))
        row.update(scalar_fields(final,"deploy_"))
        row.update(scalar_fields(final.get("warm",side.get("warm",{}).get(a,{})),"warm_"))
        row.update(scalar_fields(final.get("commission",{}),"model_commission_"))
        records.append(row)
    return records


def feature(k):
    names=([f"hour≥{h}" for h in range(1,24)]+[f"month≥{m}" for m in range(2,13)]+
           ["weekday","Saturday","Sunday"]+[f"prior hour≥{v}" for v in (25,50,100,150,200,300,450)]+["prior hour missing"])
    return f"{k} ({names[k]})"


def render_coverage(r):
    routes=sorted(r["births"].values(),key=lambda x:x["route"])
    opened=[x for x in routes if x["qualifying"] is not None]
    no_birth=sum(x["scored_visits"] for x in routes if x["qualifying"] is None)
    later=sum(x["arms"]["selected"]["later_visits"] for x in opened)
    matched=sum(x["common_prefix_rows"] for x in routes)
    total=sum(x["scored_visits"] for x in routes)
    assert total==r["n"] and len(opened)==r["opened_routes"]
    out=["## When the second factor opened"]
    out.append(f"{len(opened)} of {len(routes)} leaves reached the registered confirmation threshold. The {len(routes)-len(opened)} leaves without a birth contributed {no_birth:,} scored hours. Across all leaves, {total-later:,} forecasts came before or on a birth and {later:,} followed a birth. All three gated policies equaled fixed rank one for {matched:,} common-prefix forecasts, including each observed first same-route issue after installation.")
    visits=[]
    search=r["search"]["selected"]
    for group in routes:
        rid=group["route"]
        key=str(rid)
        tests=[x for x in search["tests"] if x["route"]==rid]
        part=search["terminal_windows"][key]
        age=part["age"] if part["kind"]=="probe" else 0
        born=group["qualifying"]
        visits.append([rid,display(group["scored_visits"]),group["eligible_pairs"],len(tests),age,
            born["timestamp"] if born else "Censored at end",born["case"] if born else "—",
            born["local_visit"] if born else "—",group["arms"]["selected"]["later_visits"] if born else 0])
    out.append(table(["Leaf","Scored hours","Eligible pairs","Closed tests","Open test age / 64","Closing local timestamp","Global hour","Leaf visit","Post-birth hours"],visits))
    out.append("Every complete test used 64 fresh labels after nomination. A passing test had log E₅ ≥ log(10). An incomplete test at the data boundary had no admission decision. Each gated policy allowed one birth per leaf.")
    if opened:
        anchors=[]
        effects=[]
        for g in opened:
            q=g["qualifying"]
            arms=g["arms"]
            anchors.append([g["route"],f"{q['pair_id']} · "+", ".join(feature(i) for i in q["pair"]),
                feature(arms["selected"]["coordinate"]),feature(arms["blind"]["coordinate"]),q["confirmation_start"],f"{q['log_e5']:.4f}"])
            for a in GATES:
                e=arms[a]
                first=e["first_material_influence"]
                loc=lambda k:e[k]["local_visit"] if e[k] else "—"
                effects.append([g["route"],SHORT[a],e["later_visits"],loc("first_training"),loc("first_exact_influence"),
                    loc("first_material_influence"),f"{first['probability_effect']:+.3g}" if first else "—",
                    loc("first_path_divergence"),f"{e['same_state_extra_structure_loss_nats']:+.3f}",
                    f"{e['trajectory_minus_rank1_nats']:+.3f}"])
        out.append(table(["Leaf","Confirmed pair ID and features","Selected anchor","Blind anchor","First test visit","Closing log E₅"],anchors))
        out.append("At installation the second factor had one coordinate equal to 1/√44 and 44 zeros. The explicit pair had coefficient zero. All new accumulators started at one. The first forecast after each birth had zero added logit. Its label provided the first training opportunity. The following table gives local visit numbers. Material influence means an absolute probability difference of at least 10⁻¹². A dash means the event was unobserved by the end of the replay.")
        out.append(table(["Leaf","Born policy","Later hours","First training","First nonzero effect","First material effect","First material Δp","First path divergence","Same-state Δloss","Full path − rank one"],effects))
    out.append("The same-state contrast is served loss minus loss after deleting only the new term from that hour’s fitted predictor. The path contrast compares with the separately trained fixed rank-one policy. The latter includes all later changes to incumbent coefficients. Negative nats favor the added structure. Seattle provides no ground-truth causal interaction labels. [Per-route births and complete parameter vectors](results.json) · [Row forecasts and same-state terms](ledgers/seattle.csv.gz)")
    return "\n\n".join(out)


def render(r,t,alloc,costs):
    n=r["n"]
    comparison=r["paired_nats"]["selected"]
    per1000={a:d*1000/n for a,d in comparison.items()}
    costs={c["policy"]:c for c in costs}
    groups=r["months"]
    text=[]
    emit=text.append
    def relative(d):
        if d==0:
            return "tied"
        return f"{'lost' if d>0 else 'saved'} {abs(d):,.3f} nats"
    def against(a):
        return f"{relative(comparison[a])} against {SHORT[a].lower()}"
    best=min(ARMS,key=lambda a:r["loss_nats"][a])
    emit("# Growing a second interaction factor on Seattle’s Fremont Bridge")
    emit(f"Targeted factor birth {relative(comparison['rank2'])} against fixed dense rank two across {n:,} hourly forecasts ({per1000['rank2']:+.3f} nats per 1,000 hours). {LABEL[best]} had the lowest loss at {r['loss_nats'][best]:,.3f} nats. [Registration](PROTOCOL.md) · [Official scores](results.json)")
    fix=r["paired_nats"]["rank1"]["rank2"]
    emit(f"Keeping rank one throughout saved {abs(fix):.3f} nats against fixed rank two. The targeted birth gave back {comparison['rank1']:.3f} nats of that advantage. It also lost {comparison['explicit']:.3f} nats to the single confirmed pair and {comparison['blind']:.6f} nats to the blind coordinate installed at the same time. This replay favors deferring a second factor over training it from the start. It supplies no accuracy gain from the registered endpoint selection.")
    emit(f"All twelve policies used {r['warm_n']:,} eligible warm hours from 2017–2022 and were scored on the same 2023–2024 hours. The target was at least 100 combined sensor passages in the coming local hour. There were {r['positive']:,} positive and {r['negative']:,} negative hours. Each policy issued before seeing that hour’s label. The immediate-feedback replay assumes the valid count becomes available when its hour closes. [Source rules](source/PROTOCOL.md)")
    emit("## Whole-deployment scores")
    emit("The signed contrast is targeted minus the named policy. Negative values favor targeted. Natural-log loss for the nine comparison heads uses the issued unrounded logits. The three named historical controls use their native forecast probabilities after fitting anew to this window. The timing column gives median forecast-plus-update time over three rotated passes. [Full paired results](results.json) · [Machine-readable costs](costs.csv)")
    emit(table(["Policy","Loss, nats","Targeted − policy, nats","Per 1,000 hours","Native µs/hour"],
        [[LABEL[a],display(r["loss_nats"][a],3),f"{comparison[a]:+.3f}",f"{per1000[a]:+.6f}" if 0<abs(per1000[a])<.001 else f"{per1000[a]:+.3f}",display(costs[a]["median_total_us"],2)] for a in ARMS]))
    emit("The blind-at-review policy shares the targeted trigger and uses an independently predetermined coordinate. The explicit policy adds only the confirmed scalar pair at that same review. Dense rank two trains both factors from the first warm observation. Blind at cut learns a singleton second factor from the start of deployment. The four-pair grower uses the prior exact-residual procedure. [Frozen architectures](../prototype/API.md)")
    emit(f"The targeted policy {against('cut')}. The four-feature additive policy saved {comparison['prior_additive4']:.3f} nats against targeted, with {costs['prior_additive4']['median_total_us']:.2f} µs per routed forecast/update and {costs['prior_additive4']['final_state_bytes']:,} bytes of numerical state. Targeted used {costs['selected']['median_total_us']:.2f} µs and {costs['selected']['final_state_bytes']:,} bytes. Both consume the chronological FTRL probability. The additive timing includes traversal of the frozen router, while the targeted head receives its route as an input.")
    def contrasts(g):
        possible=("selected_minus_other_nats","targeted_minus_other_nats")
        for k in possible:
            if k in g:
                return g[k]
        return {a:g["loss_nats"]["selected"]-g["loss_nats"][a] for a in ARMS}
    emit("## Time periods and routes")
    emit("Each cell gives cumulative paired nats, targeted minus the column policy. A route is a leaf of the fixed warm router. Monthly counts in the final row include ties.")
    agg=[]
    for yy in ("2023","2024"):
        sub=[m for k,m in groups.items() if k.startswith(yy)]
        agg.append([yy,sum(m["n"] for m in sub),*(f"{math.fsum(contrasts(m)[a] for m in sub):+.3f}" for a in COMPARE)])
    for route,m in sorted(r["routes"].items(),key=lambda x:int(x[0])):
        agg.append(["Route "+route,m["n"],*(f"{contrasts(m)[a]:+.3f}" for a in COMPARE)])
    agg.append(["Months better / tied / worse",len(groups),*(" / ".join(str(sum(test(contrasts(m)[a]) for m in groups.values()))
                            for test in (lambda x:x<0,lambda x:x==0,lambda x:x>0)) for a in COMPARE)])
    emit(table(["Period or leaf","Hours or months",*(SHORT[a] for a in COMPARE)],agg))
    d={k:contrasts(m)["rank2"] for k,m in groups.items()}
    lowest,highest=min(d,key=d.get),max(d,key=d.get)
    emit(f"The most favorable monthly primary difference was {d[lowest]:+.3f} nats in {lowest}. The least favorable was {d[highest]:+.3f} nats in {highest}. Each number describes one observed chronology. [Monthly and route records](results.json)")
    emit("<details><summary>All 24 monthly contrasts, targeted minus comparator in nats</summary>\n\n"+table(
        ["Month","Hours",*(SHORT[a] for a in COMPARE)],[[k,display(m["n"]),*(f"{contrasts(m)[a]:+.3f}" for a in COMPARE)]
                                                        for k,m in sorted(groups.items())])+"\n\n</details>")
    primary_by_route={k:contrasts(m)["rank2"] for k,m in r["routes"].items()}
    no_birth_nats=math.fsum(primary_by_route[k] for k,g in r["births"].items() if g["qualifying"] is None)
    birth_nats=math.fsum(primary_by_route[k] for k,g in r["births"].items() if g["qualifying"] is not None)
    emit(f"On leaves that never opened, targeted minus dense rank two totaled {no_birth_nats:+.3f} nats. On the leaf that opened, it totaled {birth_nats:+.3f} nats over its full scored history. The comparison also changed sign between years, from {contrasts(r['years']['2023'])['rank2']:+.3f} nats before any birth in 2023 to {contrasts(r['years']['2024'])['rank2']:+.3f} nats in 2024.")
    emit(render_coverage(r))
    change=r["probability_changes"]["selected"]["blind"]
    effect=math.fsum(x["arms"]["selected"]["same_state_extra_structure_loss_nats"] for x in r["births"].values() if x["qualifying"])
    assert all(r["actions"]["blind"][u]["switches_vs_selected"]==0 for u in ("0.20","0.50","0.80"))
    emit(f"The targeted and blind anchors were different predicates. Their probabilities first differed by at least 10⁻¹² on {change['first_material_timestamp'][:10]}, more than six months after both factors began influencing their own forecasts. Across {change['materially_different']:,} such hours their maximum difference was {change['max_abs_delta']:.6f}. Their alerts matched at all three thresholds. On the sole birth leaf, retaining the targeted second term raised cumulative loss by {effect:.3f} nats relative to removing it from the same evolving state. [Birth and censoring ledger](births.csv)")
    emit("## Cost of training and serving")
    emit("The table separates numerical warm commissioning, pair-filter construction, and forecast/update time. A routed policy running by itself must obtain chronological FTRL forecasts and fit its warm router. Numerical head times omit the shared FTRL channel. The nine experimental policies also receive their frozen route as input. The two routed historical controls measure their own route traversal inside forecast. Filtered policies each pay the full filter construction cost when considered individually. The retained state columns count numerical buffers. The FTRL memory figure is a numeric lower bound and omits the Python dictionary and keys. [Detailed counters](costs.csv) · [Timing receipts](timing.json)")
    rr=[]
    for a in ARMS:
        c=costs[a]
        state_b=display(c["final_state_bytes"]) if c["final_state_bytes"] is not None else "≥"+display(c["final_numeric_lower_bound_bytes"])
        rr.append([SHORT[a],display(c["native_head_commission_s"],4),display(c["filter_construction_s"],4),state_b,
                   display(c["peak_retained_bytes"]),display(c["median_forecast_us"],2),display(c["median_update_us"],2),
                   display(c.get("traced_warm_peak_above_start_bytes")),display(c.get("traced_deployment_peak_above_postwarm_bytes"))])
    emit(table(["Policy","Head warm s","Filter s","Final state B","Peak retained B","Forecast µs","Update µs","Traced warm peak B","Traced deploy peak above warm B"],rr))
    sc=costs["selected"]
    ac=costs["prior_additive4"]
    rc=costs["rank2"]
    emit(f"Summing separately measured warm components gives {sc['standalone_warm_component_sum_s']:.3f} s for targeted and {rc['standalone_warm_component_sum_s']:.3f} s for dense rank two, including FTRL, router fitting, retrospective leaf assignment and any filter. For the four-feature control, the median sum of the three components within the same timing pass was {ac['native_control_standalone_warm_s']:.3f} s. At deployment, adding the common FTRL path and frozen traversal to the experimental heads costs {sc['shared_ftrl_deployment_us']+sc['shared_routing_deployment_us']:.2f} µs per hour on the separate preparation pass. Timings reflect this machine and these native implementations. Nine experimental heads have separate traced passes. Native-control traces were unmeasured.")
    fc=t["filter_construction"]
    emit(f"The static dictionary drew on the supported 7,776 calendar/lag states. Its timed construction took {fc['construction_ns']/1e9:.4f} s, retained {fc['retained_numeric_id_bytes']:,} bytes of pair IDs and had a separately traced peak of {fc['traced_commissioning_peak_extra_bytes']:,} additional bytes. That state is shared within a joint evaluation. The individual warm cost above charges each registered user of the filter. Cut releases its packed dictionary after drawing the blind coordinate. [Dictionary and work](results.json)")
    work=[]
    for a in (*GATES,"exact"):
        fin=r["final"][a]
        work.append([SHORT[a],*(display(fin.get(k,0)) for k in ("statistic_live_labels","exact_score_updates","ranked_pairs",
                    "nominations","closed_tests","terminal_rejections","admissions","shadow_component_forecasts",
                    "second_factor_updates","explicit_pair_updates"))])
    emit(table(["Search policy","Labels updating statistic","Pair scores updated","Scores ranked","Nominations","Closed tests",
                "Rejected","Admitted","Offset forecasts","Second-factor updates","Born scalar updates"],work))
    sel=r["final"]["selected"]
    blind=r["final"]["blind"]
    cut=r["final"]["cut"]
    dense=r["final"]["rank2"]
    warm=dense["warm"]
    emit(f"Targeted preassigned {sel['endpoint_bit_draws']:,} endpoint bits and used {sel['birth_endpoint_lookups']:,} of them at births. Blind at review read {blind['blind_endpoint_operand_reads']:,} eligible endpoints and drew {blind['blind_coordinate_draws']} coordinates. Blind at cut installed {cut['cut_installations']} singletons. Fixed rank two updated its second factor {warm['fit_second_factor_updates']:,} times during warm fitting and {dense['second_factor_updates']:,} times during deployment. The original exact grower tabulates its confirmed coefficients as served pair work in the cost ledger. [Operation counts by policy](costs.csv)")
    phase=costs["selected"]
    before=display(phase["prebirth_or_trigger_median_total_us"],2)
    after=display(phase["postbirth_median_total_us"],2)
    emit(f"Targeted took {before} µs per forecast/update on {phase['prebirth_or_trigger_visits']:,} pre-birth or closing hours and {after} µs on {phase['postbirth_visits']:,} later hours. Search ends at birth. Phase-specific timings also reflect which routes and hours fell into each phase. Shared FTRL and routing costs, workspace bounds and the three measured pass clocks are listed separately. [Warm and deployment timing](timing.json) · [Allocation pass](allocations.json)")
    emit("## Operational thresholds")
    emit("Alerts flag a forecast probability at least equal to the listed threshold. The illustrative cost assigns weight t to a false alarm and 1−t to a missed busy hour. Monetary operating costs are unknown. Switched alerts and counts in individual periods remain separate from the registered log-loss comparison.")
    ar=[]
    for threshold in ("0.20","0.50","0.80"):
        for a in ("selected","blind","explicit","rank1","rank2","prior_additive4"):
            f=r["actions"][a][threshold]
            switch=next((v for k,v in f.items() if k.startswith("switches_vs_")),None)
            ar.append([threshold,SHORT[a],display(f["alerts"]),display(f["false_alarms"]),display(f["misses"]),
                       display(switch),display(f["weighted_cost"],1)])
    emit(table(["Threshold","Policy","Alerts","False alarms","Misses","Changed vs targeted","Illustrative cost"],ar))
    deltas=[r["actions"]["selected"][t]["weighted_cost"]-r["actions"]["rank2"][t]["weighted_cost"] for t in ("0.20","0.50","0.80")]
    switches=[str(r["actions"]["rank2"][t]["switches_vs_selected"]) for t in ("0.20","0.50","0.80")]
    emit(f"Targeted changed {', '.join(switches)} decisions against dense rank two at the three thresholds, respectively. Its illustrative cost changed by {deltas[0]:+.2f}, {deltas[1]:+.2f} and {deltas[2]:+.2f}. The preferred alert rule therefore depends on the relative cost of a missed busy hour and a false alarm. [Decision changes, direction and outcomes](DECISIONS.md)")
    emit("The separate monthly calendar evaluation issues full panels under two assumed release schedules. Its forecasts use calendar information available at those issue times. [Monthly-release results](monthly/RESULTS.md) · [Model reconstruction](verification.json) · [Source verification](source/source_verification.json)")
    emit("The independent reconstruction checked all twelve forecasts at every scored hour and the birth, censoring and outcome records. To reproduce the tables from the official JSON receipts, run `python3 make_report.py` from the evaluation directory. [Independent verification](verification.json) · [Report generator](make_report.py)")
    return "\n\n".join(block for block in text if block)+"\n"


def main():
    r,t=read("results.json"),read("timing.json")
    if set(r["loss_nats"])!=set(ARMS) or r["identical_passes"]!=3:
        raise ValueError("expected the full official twelve-policy replay")
    alloc=read("allocations.json")["arms"]
    if set(alloc)!=set(MODELS) or not read("verification.json")["verified"]:
        raise ValueError("a measured head allocation or independent numerical verification is missing")
    records=cost_rows(r,t,alloc)
    fields=list(dict.fromkeys(k for rec in records for k in rec))
    with (HERE/"costs.csv").open("w",newline="") as h:
        w=csv.DictWriter(h,fieldnames=fields,lineterminator="\n")
        w.writeheader()
        w.writerows(records)
    (HERE/"RESULTS.md").write_text(render(r,t,alloc,records))


if __name__=="__main__":
    main()
