"""Render the registered Seattle continuation from its official model and timing receipts."""
import csv
import json
import math
from pathlib import Path
from statistics import median


HERE=Path(__file__).resolve().parent
GROW=("lex64","early","permutation","compressed","exact")
CURRENT=(*GROW,"main","fixed4","full","fm")
HIST=("prior_ftrl","prior_table","prior_full_share","prior_additive4","prior_dense_common_clock")
ARMS=(*CURRENT,*HIST)
NAMES=dict(lex64="Lexicographic 64",early="Lexicographic early rejection",permutation="Fixed permutation",
           compressed="Four-column compressed score",exact="Exact residual score",main="Main effects only",
           fixed4="Warm-selected four pairs",full="All 990 pairs",fm="Rank-one factorization machine",
           prior_ftrl="FTRL",prior_table="Calendar/lag table",prior_full_share="Full one-feature bank with sharing",
           prior_additive4="Fixed four-bit additive",prior_dense_common_clock="Dense common-clock search")
COMPARATORS=("lex64","permutation","exact","fm","prior_table")


def load(name):
    return json.loads((HERE/name).read_text())


def table(columns,rows):
    return "\n".join(["| "+" | ".join(columns)+" |","| "+" | ".join("---" for _ in columns)+" |",
                      *("| "+" | ".join(map(str,row))+" |" for row in rows)])


def tick(v):
    return "—" if v is None else f"{v:,}"


def build_costs(r,t,allocations):
    n=r["n"]
    cols=[]
    for a in ARMS:
        is_new=a in CURRENT
        f=r["final"][a] if is_new else r["control_receipt"]["final"][a]
        w=f.get("warm",{})
        op=t["summary"][a] if is_new else {k:x["median"] for k,x in t["historical_control_timing"]["summary"][a].items()}
        passes=t["passes"] if is_new else t["historical_control_timing"]["passes"]
        assert abs(op["total_us"]-median((p["operation_ns"][a]["forecast_ns"]+p["operation_ns"][a]["update_ns"])/(1000*n) for p in passes))<1e-10
        filter_cost=t["filter_construction"] if a in GROW else {}
        filter_s=filter_cost.get("construction_ns",0)/1e9
        allocated=allocations.get(a,{})
        row=dict(policy=a,scored_hours=n,warm_hours=r["warm_n"],retained_explicit_pair_coefficients=(
            sum(map(len,f["selected"].values())) if is_new else None),parameter_count=f.get("parameter_count"),
            retained_numeric_bytes=f.get("state_array_bytes"),numeric_payload_lower_bound_bytes=f.get("state_array_bytes_lower_bound"),
            peak_retained_numeric_bytes=f.get("peak_state_array_bytes",f.get("allocated_numeric_bytes")),
            head_commission_s=op["commission_s"],dataset_filter_s=filter_s,
            standalone_head_plus_filter_s=op["commission_s"]+filter_s,
            median_forecast_us=op["forecast_us"],median_update_us=op["update_us"],median_total_us=op["total_us"],
            separate_filter_traced_peak_bytes=filter_cost.get("traced_commissioning_peak_extra_bytes",0),
            traced_head_warm_peak_bytes=allocated.get("warm_peak_above_start_bytes"),
            traced_head_postwarm_current_bytes=allocated.get("postwarm_current_above_start_bytes"),
            traced_head_deploy_peak_above_postwarm_bytes=allocated.get("deployment_peak_above_postwarm_bytes"),
            traced_head_deploy_end_above_start_bytes=allocated.get("deployment_end_above_start_bytes"),
            warm_fit_pair_products=w.get("fit_pair_products"),warm_selection_parent_forecasts=w.get("selection_parent_predictions",0),
            warm_selection_screened_pair_cases=w.get("selection_pair_products",0),
            warm_selection_actual_offset_likelihoods=w.get("selection_offset_likelihoods_evaluated",0),
            warm_selection_logical_evidence_additions=w.get("selection_pair_offset_evidence_additions",0),
            raw_feature_materialization_global=r["shared_work"]["predicate_bits_materialized"])
        keys=("dictionary_id_bytes","statistic_bytes","sketch_sign_bytes","permutation_bytes","unserved_mask_bytes",
              "statistic_update_workspace_bound_bytes","peak_nomination_workspace_bound_bytes",
              "ticket_array_bytes_per_forecast","statistic_live_labels","projection_dot_terms","sketch_outer_products",
              "sketch_coordinate_updates","exact_score_updates","exact_sign_products","nomination_pool_mask_reads",
              "decoded_pairs","decode_dot_terms","ranked_pairs","permutation_ids_scanned","permutation_ids_skipped",
              "nominations","scored_nominations","nomination_excluded_previous","slot_advances","stop_checks",
              "evidence_resets","evidence_reset_writes","served_pair_products","shadow_pair_products",
              "shadow_component_forecasts","shadow_evidence_updates","closed_tests","reviews","admissions",
              "skipped_resident_visits","stopped_capacity_visits","forecast_bit_reads","validation_bit_reads",
              "candidate_forecasts","candidate_updates","forecast_tag_reads","update_tag_reads",
              "count_estimates","count_increments","posterior_mixes","mixture_log_odds_updates",
              "prelabel_cell_hits","prelabel_unseen_cells")
        row.update({k:f.get(k) for k in keys})
        historical_warm=r["control_receipt"]["warm"].get(a,{})
        row.update(warm_table_cell_visits=historical_warm.get("cell_visits"),
                   warm_table_cell_hits=historical_warm.get("prelabel_cell_hits"),
                   warm_table_cell_unseen=historical_warm.get("prelabel_unseen_cells"),
                   warm_ftrl_tag_reads=historical_warm.get("forecast_tag_reads"),
                   warm_ftrl_tag_updates=historical_warm.get("update_tag_reads"),
                   table_allocated_cells=f.get("allocated_count_cells"),
                   table_occupied_cells=f.get("occupied_count_cells"),
                   ftrl_state_keys=f.get("ftrl_state_keys"))
        for key,val in f.get("commission",{}).items():
            if isinstance(val,(int,float)):
                row["commission_"+key]=val
        if a in GROW:
            p=r["policies"][a]
            row["nominations"]=len(p["nominations"])
            assert row["shadow_component_forecasts"]==5*row["shadow_pair_products"]==row["shadow_evidence_updates"]
            assert row["dictionary_id_bytes"]==filter_cost["retained_numeric_id_bytes"]
        for k,v in f.items():
            if k.startswith("factor_") and isinstance(v,(int,float)):
                row[k]=v
        cols.append(row)
    return cols


def render(r,t,costs,have_allocations):
    text=[]
    emit=text.append
    n,positive,negative=r["n"],r["positive"],r["negative"]
    pp=r["paired_nats"]["compressed"]
    best=min(ARMS,key=lambda a:r["loss_nats"][a])
    cost={v["policy"]:v for v in costs}
    change="lowered" if pp["lex64"]<0 else "raised" if pp["lex64"]>0 else "matched"
    emit("# Choosing which interaction to test on Seattle’s Fremont Bridge")
    emit(f"The four-column residual score {change} cumulative loss by {abs(pp['lex64']):.3f} nats against lexicographic 64 over {n:,} held-forward hours ({r['paired_nats_per_1000']['compressed']['lex64']:+.3f} nats per 1,000). {NAMES[best]} had the lowest loss, {r['loss_nats'][best]:,.2f} nats. Exact nomination beat compressed by {pp['exact']:.3f} nats, and the fixed four-bit additive head beat it by {pp['prior_additive4']:.3f} nats while taking {cost['prior_additive4']['median_total_us']:.2f} µs/hour against {cost['compressed']['median_total_us']:.2f}. [Protocol](PROTOCOL.md) · [Forecasts and paired outcomes](results.json)")
    emit(f"Each policy trained from scratch on {r['warm_n']:,} eligible hours in 2017–2020, then predicted whether the bridge counter would record at least 100 passages in each eligible 2021–2022 hour. There were {positive:,} positive and {negative:,} negative hours. The replay assumes that each valid observation became available immediately after the hour closed. The clock, missing-lag handling and 45 predictors were shared. [Source coverage and verification](source/README.md)")
    emit("## All 14 policies")
    emit("Negative paired differences favor compressed nomination. Loss uses stable Bernoulli log likelihood from retained logits for the nine new-policy implementations and the native interior probabilities for the five historical controls. Each control was refitted from the same warm dates. Runtime is median forecast plus update time per scored hour, aggregated within each of three rotated passes. [All costs](costs.csv) · [Timing passes](timing.json)")
    emit(table(["Policy","Total loss, nats","Compressed − policy, nats","Per 1,000 hours","Mean absolute probability change vs compressed","Native µs/hour"],
      [[NAMES[a],f"{r['loss_nats'][a]:,.3f}",f"{pp[a]:+.3f}",f"{r['paired_nats_per_1000']['compressed'][a]:+.3f}",
        f"{r['probability_changes']['compressed'][a]['mean_abs_delta']:.5f}",f"{cost[a]['median_total_us']:.2f}"] for a in ARMS]))
    emit("The full fixed one-feature bank and the four-bit additive control both improved on compressed nomination. The fixed rank-one machine beat the exhaustive 990-pair fit but lost to all five growth policies. Its result measures the frozen architecture, initialization, regularization and optimizer jointly. [Fixed factor model](../prototype/FACTOR.md)")
    emit("## Where the paired result came from")
    emit("Each value is compressed minus the named comparator in cumulative nats. Annual totals sum the constituent monthly paired differences. The route table uses the leaves frozen at the warm cut. [Unrounded monthly and route results](results.json)")
    headers=["Period or route","Hours",*(NAMES[a] for a in COMPARATORS)]
    rows=[]
    for year in ("2021","2022"):
        groups=[v for k,v in r["months"].items() if k.startswith(year)]
        rows.append([year,sum(v["n"] for v in groups),*(f"{math.fsum(v['compressed_minus_other_nats'][a] for v in groups):+.3f}" for a in COMPARATORS)])
    for key,g in sorted(r["routes"].items(),key=lambda kv:int(kv[0])):
        rows.append([f"Route {key}",g["n"],*(f"{g['compressed_minus_other_nats'][a]:+.3f}" for a in COMPARATORS)])
    emit(table(headers,rows))
    mn={k:v["compressed_minus_other_nats"]["lex64"] for k,v in r["months"].items()}
    lo,hi=min(mn,key=mn.get),max(mn,key=mn.get)
    emit(f"Compressed nomination beat lexicographic 64 in {sum(v<0 for v in mn.values())} of {len(mn)} months and tied in {sum(v==0 for v in mn.values())}. Its most favorable monthly difference was {mn[lo]:+.3f} nats in {lo}. Its least favorable was {mn[hi]:+.3f} in {hi}. Nearly all of the net improvement came in 2022. Route 18 alone contributed −3.448 nats, while routes 8 and 16 together contributed +1.416. The counts describe this one chronological replay.")
    emit("## Nominations, confirmation and trained influence")
    emit("All five policies start with a warm main-effects head, a filtered dictionary and up to four permanent pairs per route. The three new policies share the opening pair. Permutation walks a predetermined random order. Compressed nomination decodes scores from four fixed sign projections; exact nomination maintains a residual score for every admissible pair. The two score-based methods use their own past forecast errors. Each nomination starts a cold five-offset confirmation on the next local visit. A completed 64-observation likelihood ratio of at least 10 is required to admit. Only the inherited early policy can abandon before 64 observations. [Search rules](../prototype/API.md)")
    probes=[]; nominees=[]; admissions=[]
    for a in GROW:
        f=r["final"][a];p=r["policies"][a];rank=r["route_grid_rank"][a]
        hist={int(k):v for k,v in p["eligibility_histogram_at_nomination"].items()}
        completed=p["completed_tests"]
        part=sum(v["open_probes"] for v in p["routes"].values());partn=sum(v["unfinished_observed_visits"] for v in p["routes"].values())
        probes.append([NAMES[a],len(p["nominations"]),len({e["pair_id"] for e in p["nominations"]}),
                       f"{min(hist)}–{max(hist)}" if hist else "—",completed,f.get("abandoned",0),
                       f"{part}/{partn}",f["shadow_pair_products"],f["stopped_capacity_visits"]])
        nominees.append([NAMES[a],", ".join(f"{k}×{v}" for k,v in sorted(hist.items()))])
        events=p["admissions"]
        def lag(key):
            delays=[e[key]["local_visit"]-e["local_visit"] for e in events if e[key] is not None]
            return (str(min(delays)) if min(delays)==max(delays) else f"{min(delays)}–{max(delays)}") if delays else "—"
        admissions.append([NAMES[a],f"{len(events)}/{len(events)+p['unused_slots']}",rank["independent_directions_added"],
                           sum(e["subsequent_visits"] for e in events),lag("first_update"),lag("first_material_influence"),
                           p["no_later_material_influence"],p["positive_ablation_loss"]])
    emit(table(["Policy","Nominations","Distinct IDs nominated","Eligible pool range","Closed tests","Early exits","Open tests/observations","Probe visits","Capacity-stopped visits"],probes))
    emit("<details>\n<summary>Eligible pool size at every nomination</summary>\n\nCells give pool size × number of nominations. The three new controls exclude the most recently tested pair when an alternative remains.\n\n"+table(["Policy","Pool-size histogram"],nominees)+"\n\n</details>")
    emit(table(["Policy","Admissions/available slots","Exact rank gains","Later term-visits","First update delay","First ≥10⁻¹² effect delay","No later ≥10⁻¹² effect","Positive ablated loss Δ"],admissions))
    emit("Each new coefficient starts at zero after the closing label. The delays above count subsequent visits to its own route. A probability effect is measured by zeroing only this coefficient in the otherwise identical state. Positive inclusion-minus-ablation loss means that keeping the coefficient increased subsequent cumulative loss on that same fitted path. The exact rank test checks each term against the intercept, all main effects and earlier additions over the whole feasible route grid. The bridge counts supply the threshold-crossing outcomes. The true interactions remain unknown. [All admissions and first effects](admissions.csv) · [Rank receipts](results.json)")
    events=r["policies"]["compressed"]["admissions"]
    emit(table(["Compressed admission time","Route","Signed predicate pair","Further route visits","Inclusion − ablation, nats"],
               [[e["timestamp"],e["route"]," × ".join(map(str,e["pair"])),e["subsequent_visits"],
                 f"{e['same_state_ablated_loss_difference_nats']:+.3f}"] for e in events]))
    emit("All three compressed admissions added a genuine dimension. On route 18 the interaction joined hour ≥18 and working day. Its later inclusion improved same-state loss by 3.812 nats across 360 visits. On route 15 the added direction slightly increased loss. Single-coefficient ablations use the trained growing trajectory; a separately trained comparator can follow different parameter updates.")
    emit("## What each policy paid")
    res=[]
    for a in GROW:
        f=r["final"][a]
        res.append([NAMES[a],f.get("statistic_live_labels",0),f.get("sketch_coordinate_updates",0),
                    f.get("exact_score_updates",0),f.get("nomination_pool_mask_reads",0),f.get("ranked_pairs",0),
                    f.get("decoded_pairs",0),f.get("decode_dot_terms",0),f.get("permutation_ids_scanned",0),
                    f["served_pair_products"],f["shadow_component_forecasts"]])
    emit(table(["Policy","Statistic labels","Sketch updates","Exact score updates","Mask reads","Scores ranked","Pairs decoded","Decoder dot terms","Permutation ID reads","Served pair products","Shadow offset forecasts"],res))
    c0,c1=cost["compressed"],cost["exact"]
    emit(f"The compressed estimator stored {c0['statistic_bytes']:,} bytes of learned statistics and {c0['sketch_sign_bytes']:,} bytes of fixed random signs. Exact scores occupied {c1['statistic_bytes']:,} bytes. Compressed scoring used {c0['projection_dot_terms']:,} projection terms and {c0['sketch_outer_products']:,} outer products during updates, then {c0['decode_dot_terms']:,} dot-product terms for nominations. Exact updates used {c1['exact_sign_products']:,} sign products. The two policies incurred {c0['median_total_us']:.2f} and {c1['median_total_us']:.2f} µs per hour respectively; lexicographic 64 used {cost['lex64']['median_total_us']:.2f} µs.")
    rt=[]
    for a in ARMS:
        c=cost[a]
        state=tick(c["retained_numeric_bytes"]) if c["retained_numeric_bytes"] is not None else "≥"+tick(c["numeric_payload_lower_bound_bytes"])
        rt.append([NAMES[a],c["retained_explicit_pair_coefficients"] if c["retained_explicit_pair_coefficients"] is not None else "—",
                   state,tick(c["peak_retained_numeric_bytes"]),f"{c['head_commission_s']:.4f}",f"{c['dataset_filter_s']:.4f}",
                   f"{c['median_forecast_us']:.2f}",f"{c['median_update_us']:.2f}",
                   tick(c["traced_head_warm_peak_bytes"]),tick(c["traced_head_deploy_peak_above_postwarm_bytes"])])
    emit(table(["Policy","Explicit pair coefs","Retained numeric B","Peak retained B","Head warm s","Filter s","Forecast µs","Update µs","Traced warm peak B","Traced deploy peak above warm B"],rt))
    warm=r["final"]["fixed4"]["warm"]; fc=t["filter_construction"]; dictwork=r["dictionary"]["work"]
    emit(f"Every growth policy pays the static dictionary’s {fc['construction_ns']/1e9:.4f} s, {dictwork['pair_products']:,} grid products, {fc['retained_numeric_id_bytes']:,} retained ID bytes and {fc['traced_commissioning_peak_extra_bytes']:,} separately traced construction peak bytes. Retained IDs are included in its state. Warm-selected four screened {warm['selection_pair_products']:,} pair cases. Sign symmetry reduced actual offset likelihood evaluations to {warm['selection_offset_likelihoods_evaluated']:,} while it still made {warm['selection_pair_offset_evidence_additions']:,} evidence additions before refitting. The full model fitted all 990 pairs from the first warm row. [Detailed cost table](costs.csv) · [Timing and filter measurements](timing.json)")
    emit(f"The declared explicit workspace bounds for sketch updates and nominations are {c0['statistic_update_workspace_bound_bytes']:,} and {c0['peak_nomination_workspace_bound_bytes']:,} bytes. The corresponding exact-score bounds are {c1['statistic_update_workspace_bound_bytes']:,} and {c1['peak_nomination_workspace_bound_bytes']:,} bytes. Byte columns describe numeric buffers; the FTRL figure is a numeric lower bound. Historical controls were timed in a separate three-pass run. "+("The nine new heads also received separate untimed allocation measurements. Deployment peak above the fitted baseline includes both state growth and workspace. [Traced allocations](allocations.json)" if have_allocations else "The separate untimed allocation measurements are pending."))
    tab=r["control_receipt"]["final"]["prior_table"]
    emit(f"The fixed calendar/lag table reached seven cells per hour and updated eight posterior mixing weights. Across {tab['cell_visits']:,} scored cell visits, {tab['prelabel_cell_hits']:,} already had history and {tab['prelabel_unseen_cells']:,} were first visits. It occupied {tab['occupied_count_cells']:,} of {tab['allocated_count_cells']:,} count cells by the end. FTRL used the global eight-tag clock. The full-share, additive and common-clock controls used the fitted routing architecture. [Historical control work](results.json)")
    emit("## Forecast differences and alert decisions")
    deltas=r["probability_changes"]["compressed"]
    pdata=[]
    for a in COMPARATORS:
        d=deltas[a]
        pdata.append([NAMES[a],d["materially_different"],d["first_material_timestamp"] or "—",
                      f"{d['mean_abs_delta']:.5f}",f"{d['max_abs_delta']:.5f}",d["max_at"]])
    emit(table(["Compared with compressed","Hours differing by ≥10⁻¹²","First such hour","Mean absolute Δp","Maximum absolute Δp","Hour of maximum"],pdata))
    ad=[]
    for cutoff in ("0.20","0.50","0.80"):
        for a in ("compressed","lex64","prior_table"):
            k=r["actions"][a][cutoff]
            ad.append([cutoff,NAMES[a],k["alerts"],k["false_alarms"],k["misses"],k["switches_vs_compressed"],f"{k['weighted_cost']:,.1f}"])
    emit(table(["Probability threshold","Policy","Alerts","False alarms","Misses","Switches vs compressed","Illustrative cost"],ad))
    emit("At 0.50, compressed nomination and lexicographic 64 changed six alert decisions and had identical illustrative cost. At 0.20 compressed nomination lowered cost by 1.8 units; at 0.80 it raised cost by 0.6. The calendar table incurred greater cumulative log loss than compressed nomination, yet had lower illustrative cost at 0.80. The practical choice depends on the cost of false alarms and missed busy hours.")
    emit(f"All thresholds use the same {n:,} hours, {positive:,} with at least 100 passages and {negative:,} below 100. The cost is t × false alarms + (1−t) × misses at threshold t. Monetary and staffing costs are unknown. The decision analysis retains period-specific outcomes and switches for all policies. [Decision analysis](DECISIONS.md) · [All forecast and decision counts](results.json)")
    if (HERE/"verification.json").is_file() and (HERE/"reproduction.json").is_file():
        emit("An independent reconstruction checked all 245,224 policy-hour forecasts. A second execution in an isolated project reproduced the full results and both chronological ledgers byte for byte. The first run's final integrity check detected a documentation appendix added to the shared API guide. The repeat used the exact pre-score copy. [Numerical verification](verification.json) · [Isolated repeat](reproduction.json) · [Integrity record](registration/REPLAY_NOTE.md)")
    return "\n\n".join(text)+"\n"


def main():
    r,t=load("results.json"),load("timing.json")
    assert set(r["loss_nats"])==set(ARMS) and r["identical_passes"]==3
    have=(HERE/"allocations.json").is_file()
    allocations=load("allocations.json")["arms"] if have else {}
    costs=build_costs(r,t,allocations)
    fields=list(dict.fromkeys(k for row in costs for k in row))
    with (HERE/"costs.csv").open("w",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=fields,lineterminator="\n")
        writer.writeheader()
        writer.writerows(costs)
    (HERE/"RESULTS.md").write_text(render(r,t,costs,have))


if __name__=="__main__":
    main()
