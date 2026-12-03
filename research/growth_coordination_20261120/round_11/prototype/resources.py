"""Reconcile measured work to the frozen Round 11 birth chronology without refitting heads."""
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean


HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
PUBLIC = HERE.parent / "evaluation"
GATED = ("selected","blind","explicit")
LABEL = dict(selected="Selected birth", blind="Blind birth", explicit="Explicit birth", rank1="Rank one",
             rank2="Dense rank two", cut="Singleton at cut", exact="Exact four-slot grower",
             linear="Linear", full_scaled="Normalized exhaustive", base="Supplied base")
SHIFT = dict(strong_disjoint="Strong disjoint CD", weak_disjoint="Weak disjoint CD", linear_c="Linear C",
             reverse_ab="Reverse AB", stationary="Stationary")


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def numeric_average(samples):
    return {k:mean(x[k] for x in samples) for k in samples[0]}


def per_arm(row, arm, W, T, J):
    item = row["policies"][arm]
    w, wi = item["work"], item.get("initial_work", {})
    u = w["warm"]
    n = lambda key: w.get(key, 0)
    f = lambda key: u.get(key, 0)
    ns = row["timing"][arm]
    if arm != "base":
        assert f("fit_visits") == W and n("issued_predictions") == n("update_calls") == T
    terms = dict(
        warm_training_rows=f("fit_visits"), deployment_forecasts=n("issued_predictions"),
        warm_factor_coordinate_updates=f("fit_factor_parameter_updates"),
        lifetime_factor_coordinate_updates=f("fit_factor_parameter_updates")+n("factor_parameter_updates"),
        lifetime_factor_projection_terms=f("fit_factor_projection_terms")+n("factor_projection_terms"),
        lifetime_factor_norm_terms=f("fit_factor_norm_terms")+n("factor_norm_terms"),
        singleton_projection_scalar_products=n("singleton_projection_scalar_products"),
        lifetime_main_slope_updates=f("fit_main_slope_updates")+n("main_slope_updates"),
        lifetime_main_accumulator_updates=f("fit_accumulator_updates")+n("accumulator_updates"),
        lifetime_signed_feature_materializations=f("fit_main_bit_reads")+n("forecast_bit_reads")+n("validation_bit_reads"),
        supplied_base_reads=n("supplied_probability_reads"),
        warm_served_pair_products=f("fit_pair_products"), lifetime_served_pair_products=f("fit_pair_products")+n("served_pair_products"),
        lifetime_served_pair_weight_updates=f("fit_pair_coefficient_updates")+n("served_pair_coefficient_updates"),
        lifetime_factor_accumulator_updates=f("fit_factor_accumulator_updates")+n("factor_accumulator_updates"),
        explicit_scalar_accumulator_updates=n("explicit_accumulator_updates"),
        warm_second_factor_updates=f("fit_second_factor_updates"), deployment_second_factor_updates=n("second_factor_updates"),
        warm_factor_initial_uniform_draws=f("initial_factor_draws"), endpoint_bit_draws=n("endpoint_bit_draws"),
        blind_coordinate_draws=n("blind_coordinate_draws"), blind_endpoint_operand_reads=n("blind_endpoint_operand_reads"),
        initial_dictionary_row_count=(f("commission_dictionary_pair_id_rows") if "commission_dictionary_pair_id_rows" in u
                                      else sum(wi.get("eligible_pair_counts",{}).values())),
        commissioned_packed_id_bytes=(f("commission_dictionary_array_bytes") if "commission_dictionary_array_bytes" in u
                                      else wi.get("dictionary_id_bytes",0)),
        cut_released_packed_id_bytes=f("commission_released_cut_dictionary_bytes"),
        exact_live_labels=n("statistic_live_labels"), exact_pair_sign_products=n("exact_sign_products"),
        exact_ema_entry_updates=n("exact_score_updates"), exact_ranked_pair_entries=n("ranked_pairs"),
        nomination_mask_reads=n("nomination_pool_mask_reads"), confirmation_pair_products=n("shadow_pair_products"),
        confirmation_components=n("shadow_component_forecasts"), confirmation_evidence_updates=n("shadow_evidence_updates"),
        nominations=n("nominations"), closed_tests=n("closed_tests"), admissions=n("admissions"),
        state_bytes_at_cut=wi.get("state_array_bytes",0), state_bytes_final=n("state_array_bytes"),
        state_bytes_peak=n("peak_state_array_bytes"), parameters_final=n("parameter_count"),
        optimizer_bytes_cut=8*wi.get("optimizer_scalar_count",0), optimizer_bytes_final=8*n("optimizer_scalar_count"),
        ranking_workspace_bound_bytes=n("peak_nomination_workspace_bound_bytes"),
        exact_update_workspace_bound_bytes=n("statistic_update_workspace_bound_bytes"),
        registered_warm_ms=ns["warm_ns"]/1e6, registered_forecast_us=ns["forecast_ns"]/(T*1000),
        registered_update_us=ns["update_ns"]/(T*1000))
    assert terms["lifetime_factor_accumulator_updates"] == terms["lifetime_factor_coordinate_updates"]
    if arm in (*GATED,"exact"):
        assert terms["exact_pair_sign_products"] == terms["exact_ema_entry_updates"] == (J*(J-1)//2)*terms["exact_live_labels"]
        assert terms["confirmation_pair_products"] == terms["exact_live_labels"]
        assert terms["confirmation_components"] == 5*terms["confirmation_pair_products"]
    if arm != "base":
        assert terms["lifetime_signed_feature_materializations"] == J*(W+2*T)
    return terms


def gate_phases(row, per_mode, T, P, J, onset):
    birth = row["search"]["selected"]["birth"]
    close = birth["route_visit"] if birth else T
    active, following = close, T-close
    for mode in GATED:
        entry = row["search"][mode]["birth"]
        assert (entry["route_visit"] if entry else None) == (birth["route_visit"] if birth else None)
        s = per_mode[mode]
        assert s["exact_live_labels"] == active
        assert s["exact_ema_entry_updates"] == active*P
        if mode == "explicit":
            assert s["explicit_scalar_accumulator_updates"] == following
        else:
            assert s["deployment_second_factor_updates"] == following
            assert s["lifetime_factor_coordinate_updates"]-per_mode["rank1"]["lifetime_factor_coordinate_updates"] == J*following
    original = per_mode["exact"]["exact_live_labels"]
    original_tests = row["search"]["exact"]["tests"]
    admitted = [e["end"] for e in original_tests if e["outcome"]=="admitted"]
    if len(admitted)==4:
        assert original == admitted[-1]
    else:
        assert original == T
    return dict(birth_visit=close if birth else None, censored=birth is None, pre_onset=bool(birth and close<onset),
                gate_exact_labels_through_close_or_censor=active, gate_exact_updates_through_close_or_censor=P*active,
                gate_exact_updates_after_birth=0, post_birth_labels=following,
                post_birth_factor_coordinates=J*following, original_exact_admissions=len(admitted),
                original_exact_last_admission=admitted[-1] if admitted else None,
                original_exact_updates_after_own_last_admission=P*(original-admitted[-1]) if admitted else None,
                original_exact_updates_after_matched_birth=P*max(0,original-close) if birth else None)


def conditional_summary(rows):
    born=[r for r in rows if not r["censored"]]
    censored=[r for r in rows if r["censored"]]
    def avg(group,field):
        values=[r[field] for r in group if r[field] is not None]
        return mean(values) if values else None
    return dict(seeds=len(rows), births=len(born), censored=len(censored), pre_onset=sum(r["pre_onset"] for r in rows),
                born_mean_visit=avg(born,"birth_visit"), all_mean_gate_labels=avg(rows,"gate_exact_labels_through_close_or_censor"),
                all_mean_gate_entries=avg(rows,"gate_exact_updates_through_close_or_censor"),
                censored_mean_gate_entries=avg(censored,"gate_exact_updates_through_close_or_censor"),
                born_mean_gate_entries=avg(born,"gate_exact_updates_through_close_or_censor"),
                all_mean_post_birth_labels=avg(rows,"post_birth_labels"), born_mean_post_birth_labels=avg(born,"post_birth_labels"),
                born_mean_gate_updates_after_birth=avg(born,"gate_exact_updates_after_birth"),
                born_mean_original_exact_updates_after_matched_birth=avg(born,"original_exact_updates_after_matched_birth"),
                seeds_with_original_exact_admission=sum(r["original_exact_last_admission"] is not None for r in rows),
                mean_original_exact_updates_after_own_last_admission_conditional=avg(rows,"original_exact_updates_after_own_last_admission"))


def table(labels, rows):
    return ["| "+" | ".join(labels)+" |", "|"+"|".join("---" for _ in labels)+"|",
            *["| "+" | ".join(map(str, row))+" |" for row in rows]]


def f(n, places=0):
    return "—" if n is None else f"{n:,.{places}f}"


def text_report(receipt):
    W, T, J = receipt["warm"], receipt["scored"], receipt["width"]
    strong = receipt["conditions"]["strong_disjoint"]["mean_per_seed"]
    serial = receipt["fixture"]["median"]
    memory = receipt["fixture"]["traced_allocations_bytes"]
    lines = ["# What the birth gate costs","",
        f"Each of 24 paired seeds supplied {W:,} warm labels and {T:,} scored visits to one route with {J} signed features. "
        "The warm law already contained AB. The strong shift added a second disjoint interaction at scored visit 2,049. "
        "Work here includes warm training, every scored forecast and its subsequent update. Entries are means per seed. "
        "All nine learned heads made 152,064 main-slope updates and materialized 299,520 signed feature values including "
        "the second validation pass. The base read one supplied probability per scored visit. "
        "[Registered protocol](PROTOCOL.md) · [Per-seed counts](results/resources.json)", "",
        "## Strong disjoint shift", ""]
    lines.extend(table(["Policy","Factor coordinates trained, warm / lifetime","Served pair products, lifetime",
                        "Exact score entries updated","Confirmation components","State at cut / peak, B","Final optimizer, B"],
        [(LABEL[a],f(w["warm_factor_coordinate_updates"])+" / "+f(w["lifetime_factor_coordinate_updates"]),
          f(w["lifetime_served_pair_products"]),f(w["exact_ema_entry_updates"]),f(w["confirmation_components"]),
          f(w["state_bytes_at_cut"])+" / "+f(w["state_bytes_peak"]),f(w["optimizer_bytes_final"],1))
         for a,w in strong.items()]))
    samples=[(LABEL[a],f(v["commission_ms"],2),f(v["forecast_us"],2),f(v["update_us"],2),
              f(memory[a].get("commission",{}).get("peak_over_endpoints",0)),
              f(memory[a].get("forecast",{}).get("peak_over_endpoints",0)),
              f(memory[a].get("update",{}).get("peak_over_endpoints",0))) for a,v in serial.items()]
    sel,r2,ex,rank1,orig=(strong[a] for a in ("selected","rank2","explicit","rank1","exact"))
    lines += ["",f"Selected birth saved {f(r2['lifetime_factor_coordinate_updates']-sel['lifetime_factor_coordinate_updates'])} "
        f"factor-coordinate updates per seed relative to dense rank two. It spent {f(sel['exact_pair_sign_products'])} "
        f"signed pair products on nomination, updated the same number of scores, and ranked {f(sel['exact_ranked_pair_entries'])} "
        "candidate magnitudes. Rank one avoided all nomination and confirmation work. At the same reviews, the explicit "
        f"arm made {f(ex['explicit_scalar_accumulator_updates'])} updates to one new coefficient per seed. "
        f"Selected made {f(sel['lifetime_factor_coordinate_updates']-rank1['lifetime_factor_coordinate_updates'])} "
        "updates to its new factor coordinates across those visits. The original four-slot grower updated "
        f"{f(orig['exact_ema_entry_updates'])} score entries per seed. Each score-entry update also reads one freshly "
        "computed signed pair product. Forecast coefficient updates are counted separately.", "",
        "The selected arm made 66 endpoint-bit draws per route at commissioning. Blind and cut selected one coordinate "
        "after reading 132 endpoint indices. Cut released the 1,056-byte pair table after installation. The original "
        "exact grower and three birth gates retained their tables. Peak state measures persistent array payloads, which "
        "exclude Python containers and temporary arrays.","","## Search duration by shift",""]
    lines.extend(table(["Shift","Births / 24","Censored","Pre-onset births","Mean visit among births",
                        "Mean live labels, all","Mean exact entries, all","Mean subsequent labels among births",
                        "Original exact entries after matched birth, among births"],
        [(SHIFT[law],g["births"],g["censored"],g["pre_onset"],f(g["born_mean_visit"],1),
          f(g["all_mean_gate_labels"],1),f(g["all_mean_gate_entries"]),f(g["born_mean_post_birth_labels"],1),
          f(g["born_mean_original_exact_updates_after_matched_birth"])) for law,group in receipt["conditions"].items()
         for g in [group["gate_summary"]]]))
    lines += ["","The closing label contributes to the residual statistic and confirmation. On each route, selected, "
        "blind and explicit then stop nomination and use zero subsequent exact-score updates. Each censored path trains "
        f"all {J*(J-1)//2} residual scores for {T:,} visits, or {T*J*(J-1)//2:,} score entries. The four-slot grower "
        "can continue searching after its last observed admission until capacity or the end of observation. "
        "[Per-seed exposure and conditional denominators](results/resources.json)","",
        "## Elapsed time and temporary allocations","",
        "The separate matched fixture has two 12-feature routes, 384 total warm rows and 2,048 scored rows. "
        "Times are medians from three serial rotations. Scratch is the maximum traced allocation above both call "
        "endpoints from a separate pass. These bytes omit untraced native library allocations. The main resource "
        "receipt also gives measured times for every registered seed, where concurrent workers affect elapsed costs.",""]
    lines.extend(table(["Policy","Warm, ms","Forecast, µs","Update, µs","Warm scratch, B","Forecast scratch, B","Update scratch, B"], samples))
    lines += ["","On the matched fixture the selected arm took "
              f"{f(serial['selected']['forecast_us']+serial['selected']['update_us'],2)} µs per forecast/update pair "
              f"versus {f(serial['rank2']['forecast_us']+serial['rank2']['update_us'],2)} for dense rank two, "
              f"{f(serial['explicit']['forecast_us']+serial['explicit']['update_us'],2)} for explicit birth, "
              f"{f(serial['rank1']['forecast_us']+serial['rank1']['update_us'],2)} for rank one and "
              f"{f(serial['exact']['forecast_us']+serial['exact']['update_us'],2)} for exact growth. "
              "Each figure sums the two displayed phase medians. [Timing and traced allocation scope](timing.json)"]
    public=receipt["seattle"]
    if public is None:
        return "\n".join(lines)+"\n"
    p=public["policies"]
    names={"prior_ftrl":"FTRL","prior_additive4":"Warm additive four","prior_full_share":"Full shared bank"}
    lines += ["","## Seattle continuation","",
        f"The historical replay warmed on {public['warm']:,} eligible hours from the two pinned 2017–2022 editions, "
        f"then scored {public['scored']:,} hours in 2023–2024. Of {public['routes']} routes, "
        f"{public['born_routes']} opened and {public['censored_routes']} reached the horizon without a qualifying review. "
        f"Across routes, the gated heads updated {public['gate_score_entries']:,} exact score entries through local birth "
        f"or censoring and zero after birth. Selected trained its second factor on {public['after_birth_labels']:,} "
        f"subsequent labels. The three gates and cut paid the common pair filter construction when deployed individually, "
        f"as did the original exact grower. It cost {public['filter_s']:.3f} s for this router. "
        "Head commissioning and scored inference below exclude the common upstream FTRL/router when applicable. "
        "Forecast plus update is the median of paired timing passes. [Full public cost attribution](../evaluation/RESULTS.md)",""]
    lines.extend(table(["Policy","Head warm, s","Filter, s","Median forecast + update, µs/hour",
                        "Final state, B","Peak state, B","Traced warm peak, B","Scored peak above warm, B"],
        [(LABEL.get(a,names.get(a)),f(c["warm_s"],3),f(c["filter_s"],3),f(c["per_hour_us"],2),
          f(c["final_bytes"]) if c["final_bytes"] is not None else "≥"+f(c["lower_bound_bytes"]),
          f(c["peak_bytes"]),f(c["traced_warm"]),f(c["traced_scored"])) for a,c in p.items()]))
    lines += ["",f"Selected used {p['selected']['final_bytes']:,} persistent numerical bytes at the end, compared with "
              f"{p['rank2']['final_bytes']:,} for dense rank two, {p['explicit']['final_bytes']:,} for explicit birth, "
              f"{p['rank1']['final_bytes']:,} for rank one and {p['exact']['final_bytes']:,} for exact growth. "
              "The continued search on untriggered routes contributes work throughout the window. "
              "The selected head kept the exact-score tables and its endpoint assignment arrays after triggering on one route. "
              "[Public timing](../evaluation/timing.json) · [Public allocations](../evaluation/allocations.json)"]
    return "\n".join(lines)+"\n"


def seattle():
    names=("results.json","timing.json","allocations.json")
    if not all((PUBLIC/name).is_file() for name in names):
        return None
    r,t,m=(json.loads((PUBLIC/name).read_text()) for name in names)
    by_route={}
    for k, info in r["births"].items():
        cut=info["qualifying"]["local_visit"] if info["qualifying"] else info["scored_visits"]
        entries=cut*info["eligible_pairs"]
        by_route[k]=dict(labels_until_birth_or_censor=cut,after_birth_labels=info["scored_visits"]-cut,
                         censored=info["qualifying"] is None, exact_score_entries=entries)
    entries=sum(z["exact_score_entries"] for z in by_route.values())
    after=sum(z["after_birth_labels"] for z in by_route.values())
    for arm in GATED:
        work=r["final"][arm]
        assert work["exact_score_updates"]==entries and work["exact_sign_products"]==entries
        assert work["explicit_pair_updates" if arm=="explicit" else "second_factor_updates"]==after
    rows={}
    for arm in r["loss_nats"]:
        historical=arm in r["control_receipt"]["final"]
        w=(r["control_receipt"] if historical else r)["final"][arm]
        times=(t["historical_control_timing"] if historical else t)["summary"][arm]
        times={k:(v["median"] if isinstance(v,dict) else v) for k,v in times.items()}
        a=m["arms"].get(arm,{})
        rows[arm]=dict(warm_s=times["commission_s"],per_hour_us=times["total_us"],
            forecast_us=times["forecast_us"],update_us=times["update_us"],
            filter_s=t["filter_construction"]["construction_ns"]/1e9 if arm in (*GATED,"cut","exact") else 0,
            final_bytes=w.get("state_array_bytes"),lower_bound_bytes=w.get("state_array_bytes_lower_bound"),
            peak_bytes=w.get("peak_state_array_bytes"),traced_warm=a.get("warm_peak_above_start_bytes"),
            traced_scored=a.get("deployment_peak_above_postwarm_bytes"))
    return dict(warm=r["warm_n"],scored=r["n"],routes=len(by_route),born_routes=r["opened_routes"],
                censored_routes=r["censored_routes"],after_birth_labels=after,gate_score_entries=entries,
                filter_s=t["filter_construction"]["construction_ns"]/1e9,per_route=by_route,
                policies=rows,sha256={name:sha(PUBLIC/name) for name in names})


def main():
    source, bench = RESULTS/"controlled.json", HERE/"timing.json"
    d = json.loads(source.read_text())
    t = json.loads(bench.read_text())
    J,T,W = d["width"],d["visits"],d["warm"]
    assert t["model_lock_sha256"] == sha(HERE/"model_lock.json")
    record = dict(scope="Lifetime native counter reconciliation on the original registered seed streams. Counts "
                        "are reported in their native units. CPU timings are elapsed Python public calls under "
                        "the measured workload. Warm initializes the existing AB interaction for all laws.",
                  width=J, warm=W, scored=T, onset=d["onset"], sha256=dict(controlled=sha(source),time_fixture=sha(bench),
                    script=sha(Path(__file__))), fixture={k:t[k] for k in ("median","traced_allocations_bytes","scope","fixture_seed")},
                  conditions={},seattle=seattle())
    for law,group in d["conditions"].items():
        seeds = {}
        for row in group["seeds"]:
            arms = {a:per_arm(row,a,W,T,J) for a in d["policies"]}
            gates = gate_phases(row,arms,T,J*(J-1)//2,J,d["onset"])
            seeds[str(row["seed"])] = dict(arms=arms,gate_phases=gates)
        record["conditions"][law] = dict(seeds=seeds,gate_summary=conditional_summary([s["gate_phases"] for s in seeds.values()]),
            mean_per_seed={a:numeric_average([s["arms"][a] for s in seeds.values()]) for a in d["policies"]})
    (RESULTS/"resources.json").write_text(json.dumps(record,separators=(",",":"),allow_nan=False)+"\n")
    (HERE/"costs.md").write_text(text_report(record))
    print("Reconciled all 120 streams across ten arms with matched-fixture timing and allocation data.")


if __name__ == "__main__":
    main()
