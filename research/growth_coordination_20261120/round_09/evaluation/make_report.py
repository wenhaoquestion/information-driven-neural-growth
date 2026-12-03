"""Render the four registered historical deployments from their verified numerical receipts."""
import csv
import json
from pathlib import Path
from statistics import median


HERE=Path(__file__).resolve().parent
STREAM={"i94":"I-94","beijing":"Beijing","jc":"Jersey City","air":"Italian CO"}
GROW=("raw64","raw_early","filtered64","filtered_early")
ARMS=(*GROW,"main","fixed4","full")
LABEL={"raw64":"Raw 64","raw_early":"Raw early","filtered64":"Filtered 64","filtered_early":"Filtered early",
       "main":"Main effects only","fixed4":"Warm-selected four pairs","full":"All 990 pairs",
       "prior_ftrl":"FTRL baseline","prior_additive4":"Fixed four-bit additive","prior_fixed3":"Fixed three-feature bank",
       "prior_fixed4":"Fixed four-feature bank","prior_full":"Fixed full feature bank",
       "prior_fixed3_share":"Fixed three-feature bank with sharing","prior_fixed4_share":"Fixed four-feature bank with sharing",
       "prior_full_share":"Fixed full feature bank with sharing","prior_dense_share":"Dense search with sharing",
       "prior_square_share":"Square search with sharing","prior_dense_common_clock":"Dense search with common sharing clock"}
EFFECTS=(("raw_early","raw64"),("filtered_early","filtered64"),("filtered64","raw64"),("filtered_early","raw_early"))

def cost_rows(data,timing):
    rows=[]
    for s,r in data.items():
        t=timing[s]
        for a in ARMS:
            f=r["final"][a]
            w=f["warm"]
            c=t["summary"][a]
            d=t["filter_construction"] if a.startswith("filtered") else {}
            filter_s=d.get("construction_ns",0)/1e9
            record=dict(stream=s,policy=a,warm_rows=r["warm_n"],scored_rows=r["n"],warm_leaves=len(f["selected"]),
                retained_pair_coefficients=sum(map(len,f["selected"].values())),parameter_count=f["parameter_count"],
                retained_state_bytes=f["state_array_bytes"],peak_state_bytes=f["peak_state_array_bytes"],
                retained_dictionary_bytes_in_state=f.get("dictionary_id_bytes",0),
                filter_separate_traced_peak_extra_bytes=d.get("traced_commissioning_peak_extra_bytes",0),
                median_head_commission_seconds=c["commission_s"],filter_commission_seconds=filter_s,
                standalone_total_commission_seconds=c["commission_s"]+filter_s,
                median_forecast_us=c["forecast_us"],median_update_us=c["update_us"],median_total_us=c["total_us"],
                warm_fit_pair_products=w["fit_pair_products"],warm_selection_pair_products=w.get("selection_pair_products",0),
                warm_selection_actual_offset_likelihoods=w.get("selection_offset_likelihoods_evaluated",0),
                warm_selection_logical_offset_updates=w.get("selection_pair_offset_evidence_additions",0),
                filter_grid_pair_products=r["dictionary"]["work"]["pair_products"] if d else 0,
                served_pair_products=f["served_pair_products"],shadow_pair_products=f["shadow_pair_products"],
                shadow_offset_forecasts=f["shadow_component_forecasts"],shadow_evidence_updates=f["shadow_evidence_updates"],
                early_threshold_checks=f.get("stop_checks",0),early_logsumexp_terms=f.get("stop_logsumexp_terms",0),
                slot_advances=f.get("slot_advances",0),evidence_resets=f["evidence_resets"],
                full_reviews=f["reviews"],closed_tests=f.get("closed_tests",0),abandoned=f.get("abandoned",0),
                admissions=f["admissions"],skipped_resident_visits=f["skipped_resident_visits"],
                stopped_capacity_visits=f["stopped_capacity_visits"])
            passes=[p["operation_ns"][a] for p in t["passes"]]
            assert c["commission_s"]==median(p["commission_ns"] for p in passes)/1e9
            assert c["total_us"]==median(p["forecast_ns"]+p["update_ns"] for p in passes)/r["n"]/1000
            assert record["retained_pair_coefficients"]==f["parameter_count"]-46*len(f["selected"])
            assert record["shadow_offset_forecasts"]==5*record["shadow_pair_products"]==record["shadow_evidence_updates"]
            if d:
                assert record["retained_dictionary_bytes_in_state"]==d["retained_numeric_id_bytes"]
            rows.append(record)
    return rows


def table(headers,rows):
    return "\n".join(("| "+" | ".join(headers)+" |","| "+" | ".join("---" for _ in headers)+" |",
                     *("| "+" | ".join(map(str,row))+" |" for row in rows)))


def effect_values(r):
    return [*(r["paired_nats"][a][b] for a,b in EFFECTS),r["duration_by_dictionary_interaction_nats"]]


def site_list(names):
    return ", ".join(STREAM[s] for s in names) or "none"


def report(data,timing,costs):
    text=[]
    def emit(s):
        text.append(s)
    emit("# Search duration and pair filtering on four historical deployments")
    wins=[[s for s,r in data.items() if effect_values(r)[i]<0] for i in range(4)]
    all_best=sum(min(r["loss_nats"][a] for a in GROW) < r["loss_nats"][r["earlier_controls"]["best_prior_arm"]] for r in data.values())
    emit(f"Early rejection reduced cumulative log loss on {len(wins[0])} of four archives with the raw dictionary ({site_list(wins[0])}) and on {len(wins[1])} with the filtered dictionary ({site_list(wins[1])}). Holding the duration fixed, filtering improved {len(wins[2])} of four 64-visit comparisons and {len(wins[3])} of four early-rejection comparisons. The preidentified strongest earlier head beat every growing policy on {4-all_best} of four streams. These are paired historical replays of 84,738 forecast hours. [Registration](PROTOCOL.md) · [Full numerical results](results.json)")
    emit("## Predictive loss")
    emit("Cumulative natural-log loss uses the issued pre-label logits. Smaller values are better. Raw 64 and the three current fixed heads reproduced their round-eight probabilities and logits row by row. Earlier controls use their original forecast records. [Forecast ledgers](ledgers/) · [Earlier control provenance](../../round_08/evaluation/RESULTS.md)")
    prior_order=tuple(k for k in LABEL if k.startswith("prior_"))
    emit(table(["Policy",*STREAM.values()],[[LABEL[a],*(f"{data[s]['loss_nats'][a]:,.2f}" for s in STREAM)]
         for a in (*ARMS,*prior_order)]))
    emit("Each contrast below is cumulative nats followed by nats per 1,000 scored hours in parentheses. A negative sign favors the first policy in the column. The interaction subtracts the raw duration contrast from the filtered duration contrast.")
    emit(table(["Stream (hours)","Early − 64, raw","Early − 64, filtered","Filtered − raw, 64","Filtered − raw, early","Interaction"],
          [[f"{STREAM[s]} ({r['n']:,})",*(f"{v:+.2f} ({v*1000/r['n']:+.3f})" for v in effect_values(r))] for s,r in data.items()]))
    emit("The preidentified historical comparator is the four-bit additive model on I-94, dense common-clock search in Beijing, and the full feature bank with sharing in Jersey City and Italy. Each value below is growth minus its comparator in nats per 1,000 hours. The monthly counts include all calendar months in each deployment. [Monthly and route totals](results.json)")
    bench=[]
    for s,r in data.items():
        best=r["earlier_controls"]["best_prior_arm"]
        months=r["monthly_loss_nats"]
        for a in GROW:
            comp="raw64" if a.startswith("raw") else "filtered64"
            m=sum(v[a]<v[comp] for v in months.values())
            bench.append([STREAM[s],LABEL[a],*(f"{r['paired_nats_per_1000'][a][b]:+.3f}" for b in ("main","fixed4","full",best)),
                          f"{m}/{len(months)}" if a.endswith("early") else "—"])
    emit(table(["Stream","Policy","vs main","vs fixed four","vs full pairs","vs earlier best","Months early beat 64"],bench))
    emit("## What the search reached")
    emit("Each route starts with the same learned main effects. Every eligible probe pays for five offset predictions and evidence updates per observation. On visits 8–63, early rejection closes the probe when the average cumulative likelihood ratio of the four nonzero offsets is ≤1/16. All policies require 64 observations and five-offset average likelihood ratio ≥10 to admit. A closing label can only affect later forecasts. The 64-visit rules perform zero early threshold checks. [Thresholds and cost rules](PROTOCOL.md)")
    coverage=[]
    proxy=[]
    for s,r in data.items():
        for a in GROW:
            p=r["policies"][a]; f=r["final"][a]; q=r["route_grid_rank"][a]; d=r["dictionary"]["routes"]
            opened=sum(v["open_probes"] for v in p["routes"].values())
            tail=sum(v["unfinished_observed_visits"] for v in p["routes"].values())
            ended=p["completed_tests"]; remaining=p["unused_slots"]
            assert ended==f["abandoned"]+f["terminal_rejections"]+f["admissions"]
            novel_at_terminal={(e["route"],e["pair_id"]) for e in p["tests"] if e["age"]==64 and
                               d[str(e["route"])]["classifications"][e["pair_id"]][1]}
            coverage.append([STREAM[s],LABEL[a],f"{f['shadow_pair_products']:,}",f"{f['served_pair_products']:,}",
                f"{p['distinct_started_anywhere']}/{p['distinct_completed_anywhere']}",f"{ended:,}",
                f"{f['abandoned']:,} ({100*f['abandoned']/ended:.1f}%)" if ended else "0",
                f["terminal_rejections"],f"{opened}/{tail}",f"{f['stop_checks']:,}",f"{f['skipped_resident_visits']:,}/{f['stopped_capacity_visits']:,}"])
            flags={}
            for route,metrics in q["routes"].items():
                for term in metrics["terms"]:
                    flags[(int(route),tuple(term["pair"]))]=term["independent"]
            assert len(p["admissions"])==len(flags)
            count=len(flags);rank=q["independent_directions_added"]
            delays=[e["first_material_influence"]["local_visit"]-e["local_visit"] for e in p["admissions"] if e["first_material_influence"]]
            dels=(f"{min(delays)}–{max(delays)}" if len(set(delays))>1 else str(delays[0])) if delays else "—"
            proxy.append([STREAM[s],LABEL[a],len(novel_at_terminal),f"{count}/{count+remaining}",rank,count-rank,
                          p["no_later_material_influence"],p["positive_ablation_loss"],dels])
    emit("Distinct IDs are unions across routes. Completed tests include early abandonments, full rejections and admissions. Open probes/visits give their count and total observed unfinished visits. The last column counts skipped resident visits and visits after reaching capacity.")
    emit(table(["Stream","Policy","Probe visits","Served pair products","Distinct IDs started/completed","Closed tests","Early exits (% closed)","Full rejections","Open probes/visits","Early checks","Skip/stopped visits"],coverage))
    emit("Across 84,738 forecast hours each policy evaluated one shadow per row, for 423,690 offset forecasts and as many evidence updates. Raw early closed 1,412 tests versus 1,313 for raw 64. Filtered early closed 1,408 versus 1,313 for filtered 64. Advancing after rejection increased candidate coverage, while each early arm performed more than 73,500 extra threshold checks. Early rejection took longer per forecast-plus-update on every archive under both dictionaries. [Costs and timing](costs.csv)")
    emit("## Which admissions added a direction?")
    emit("A pair was attainable for immediate admission when the policy actually reached visit 64 on its test. The first count below includes distinct route–pair combinations that reached this point and were outside that route’s original main-effect span. For admissions, exact rank is recalculated against the main effects and all earlier additions in order. Positive ablation loss means including that coefficient increased cumulative loss on the subsequent forecasts when all other fitted weights were held fixed. The archive supplies no ground-truth interaction labels. Redundancy, no later measured effect and positive ablation loss are separate proxies and may overlap. [Exact filter cross-check](filter_crosscheck.json) · [Exact incremental rank implementation](filtering.py)")
    emit(table(["Stream","Policy","Attainable novel pairs","Filled/slots","Rank gains","Dependent fills","No later effect ≥10⁻¹²","Positive ablation loss","Visits to first effect ≥10⁻¹²"],proxy))
    emit("Across the two raw policies, 2 of 15 admissions added a direction. Across the two filtered policies, all 17 did. Every one of the 32 policy-specific additions first trained on its next route visit and produced a probability change of at least 10⁻¹² on the second. Twelve of the 17 filtered additions increased loss relative to zeroing that coefficient on subsequent forecasts. One reached direction can therefore have an adverse measured contribution. The event ledger supplies every pair, route, threshold, timestamp, remaining visits and signed ablation difference. [All admissions](admissions.csv)")
    emit("## Commissioning, memory and execution time")
    emit("Each static filter evaluates all 990 pairs across the 7,776 feasible grid inputs, costing 7,698,240 grid products per archive. The four routers retained 6,075 of 23,760 route–pair combinations with zero ambiguous classifications. The independent integer check agreed with every decision. Filter construction includes routing, numerical projection, exact checks and list creation. Each filtered policy below pays the full construction time as a standalone policy. [Filter receipt](filter_crosscheck.json) · [All cost fields](costs.csv)")
    ct={(v['stream'],v['policy']):v for v in costs}
    cs=[]
    for s in STREAM:
        for a in ARMS:
            c=ct[s,a]
            cs.append([STREAM[s],LABEL[a],c["retained_pair_coefficients"],c["parameter_count"],
                       f"{c['retained_state_bytes']:,}/{c['peak_state_bytes']:,}",f"{c['retained_dictionary_bytes_in_state']:,}",
                       f"{c['median_head_commission_seconds']:.3f} + {c['filter_commission_seconds']:.3f}",
                       f"{c['median_forecast_us']:.2f}",f"{c['median_update_us']:.2f}",f"{c['median_total_us']:.2f}"])
    emit(table(["Stream","Policy","Pair coefficients","All parameters","Retained/peak state B","Dictionary B within state","Commission s, head + filter","Forecast µs","Update µs","Total µs"],cs))
    emit("Head times are three-pass medians in rotated order. Total time is the median of each pass’s forecast plus update time. The separate traced filter pass includes grid, temporary allocations, receipt and index buffers. Its peak allocations were "+", ".join(f"{STREAM[s]} {timing[s]['filter_construction']['traced_commissioning_peak_extra_bytes']/2**20:.2f} MiB" for s in STREAM)+". The supervised fixed-four control first screens all 990 products on every warm row, evaluates five actual offset likelihoods using sign symmetry, makes 4,950 logical evidence updates per row, then refits from scratch. The full model trains all 990 pair coefficients from its first warm example. [Warm and deployment work](costs.csv) · [Timing passes](timing.json)")
    emit("## Descriptive alerts at probability 0.5")
    emit("Each cell gives false alarms / misses. Log loss remains the registered primary outcome. Compared with filtered 64, filtered early produced two fewer missed I-94 alerts at the same false-alarm count. In Italy the same change added two misses and left false alarms unchanged.")
    emit(table(["Stream",*(LABEL[a] for a in GROW),"Fixed four pairs","Earlier best"],
        [[STREAM[s],*(f"{r['actions_at_half'][a]['false_alarms']:,} / {r['actions_at_half'][a]['misses']:,}" for a in (*GROW,"fixed4",r["earlier_controls"]["best_prior_arm"]))] for s,r in data.items()]))
    emit("The chronological ledgers retain every probability, label, route, candidate, exit, weight and closing threshold. Monthly and route losses, event histories and open terminal windows are available at full precision. [Results](results.json) · [Ledgers](ledgers/) · [Report generation](make_report.py)")
    emit("An independent replay reconstructed all four search paths and checked the stopping decisions, admission times, subsequent coefficients, exact rank changes and candidate work against the recorded forecasts. [Verification receipt](verification.json) · [Reproduction commands](README.md)")
    total=lambda label,key:sum(data[s]["final"][label][key] for s in STREAM)
    assert [total(a,"admissions") for a in GROW]==[8,7,9,8]
    assert [total(a,"closed_tests") for a in GROW]==[1313,1412,1313,1408]
    assert [total(a,"shadow_pair_products") for a in GROW]==[84738]*4
    assert all(timing[s]["summary"][early]["total_us"]>timing[s]["summary"][fixed]["total_us"]
               for s in STREAM for early,fixed in EFFECTS[:2])
    assert sum(data[s]["policies"][a]["positive_ablation_loss"] for s in STREAM for a in GROW[2:])==12
    return "\n\n".join(text)+"\n"


def main():
    src=json.loads((HERE/"results.json").read_text())
    timing=json.loads((HERE/"timing.json").read_text())["streams"]
    assert src["group"]=="reused" and set(src["streams"])==set(STREAM)==set(timing)
    data={s:src["streams"][s] for s in STREAM}
    for r in data.values():
        assert r["identical_passes"]==3 and set(r["loss_nats"])==set(LABEL)
    costs=cost_rows(data,timing)
    with (HERE/"costs.csv").open("w",newline="") as file:
        w=csv.DictWriter(file,fieldnames=costs[0],lineterminator="\n")
        w.writeheader()
        w.writerows(costs)
    (HERE/"RESULTS.md").write_text(report(data,timing,costs))
    print(f"{len(costs)} cost rows, {len(data)} streams")

if __name__=="__main__":
    main()
