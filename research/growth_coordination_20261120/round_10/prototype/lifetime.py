"""Derive lifetime work from native, per-seed accounting without refitting a model."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def lifetime(work, mode):
    warm = work["warm"]
    number = lambda key: work.get(key, 0)
    fit = lambda key: warm.get(key, 0)
    reads = number("forecast_bit_reads")+number("validation_bit_reads")+fit("fit_main_bit_reads")+fit("selection_main_bit_reads")
    pairs = number("served_pair_products")+number("shadow_pair_products")+fit("fit_pair_products")+fit("selection_pair_products")
    exact = number("exact_sign_products")
    warm_workspace = sum(fit(key) for key in ("selection_evidence_and_id_bytes", "selection_backbone_bytes", "buffered_warm_feature_bytes"))
    fields = {
        "warm_fit_rows":fit("fit_visits"), "warm_selection_rows":fit("selection_visits"),
        "warm_selection_pairs_ranked":fit("selection_ranked_pairs"),
        "warm_selection_model_predictions":fit("selection_parent_predictions"),
        "warm_fit_predictions":fit("fit_predictions"), "deployment_predictions":number("issued_predictions"),
        "base_scalar_reads_deployment":number("supplied_probability_reads"),
        "signed_features_materialized_including_update_validation":reads,
        "served_warm_pair_products":fit("fit_pair_products"), "served_deployment_pair_products":number("served_pair_products"),
        "selection_warm_pair_products":fit("selection_pair_products"), "confirmation_pair_products":number("shadow_pair_products"),
        "exact_pair_sign_products":exact, "pair_sign_product_operand_reads":2*(pairs+exact),
        "main_slope_updates":number("main_slope_updates")+fit("fit_main_slope_updates")+fit("selection_main_slope_updates"),
        "bias_updates":number("intercept_updates")+fit("fit_bias_updates")+fit("selection_bias_updates"),
        "main_scalar_accumulator_updates":number("accumulator_updates")+fit("fit_accumulator_updates")+fit("selection_accumulator_updates"),
        "served_pair_coefficient_updates":number("served_pair_coefficient_updates")+fit("fit_pair_coefficient_updates"),
        "warm_selection_evidence_additions":fit("selection_pair_offset_evidence_additions"),
        "warm_selection_offset_likelihoods":fit("selection_offset_likelihoods_evaluated"),
        "shadow_component_forecasts":number("shadow_component_forecasts"), "shadow_component_evidence_updates":number("shadow_evidence_updates"),
        "review_logsumexp_terms":number("review_logsumexp_terms"), "early_stop_logsumexp_terms":number("stop_logsumexp_terms"),
        "statistic_live_labels":number("statistic_live_labels"), "exact_ema_entries_updated":number("exact_score_updates"),
        "projection_dot_terms":number("projection_dot_terms"), "sketch_outer_products":number("sketch_outer_products"),
        "sketch_ema_entries_updated":number("sketch_coordinate_updates"), "decode_inner_product_terms":number("decode_dot_terms"),
        "nomination_pool_mask_entries_scanned":number("nomination_pool_mask_reads"), "nomination_pairs_ranked":number("ranked_pairs"),
        "schedule_membership_comparisons":number("schedule_membership_comparisons"),
        "permutation_ids_scanned":number("permutation_ids_scanned"), "permutation_ids_skipped":number("permutation_ids_skipped"),
        "skipped_resident_visits":number("skipped_resident_visits"), "stopped_capacity_visits":number("stopped_capacity_visits"),
        "state_array_bytes_at_end":number("state_array_bytes"), "peak_deployment_state_array_bytes":number("peak_state_array_bytes"),
        "optimizer_bytes_at_end":8*(work.get("optimizer_scalar_count", len(work.get("route_visits", {})))),
        "dictionary_id_bytes":number("dictionary_id_bytes"), "unserved_mask_bytes":number("unserved_mask_bytes"),
        "sketch_sign_bytes":number("sketch_sign_bytes"), "statistic_bytes":number("statistic_bytes"),
        "permutation_bytes":number("permutation_bytes"), "rank_workspace_bound_bytes":number("peak_nomination_workspace_bound_bytes"),
        "statistic_update_workspace_bound_bytes":number("statistic_update_workspace_bound_bytes"),
        "warm_selection_buffer_and_numeric_table_bytes":warm_workspace,
        "parameter_count_at_end":number("parameter_count")}
    for key in ("factor_projection_terms", "factor_norm_terms","factor_projection_squares","factor_gradient_coordinates",
                "factor_ridge_coordinates","factor_clip_coordinates","factor_accumulator_updates","factor_parameter_updates"):
        fields[key] = number(key)+fit("fit_"+key)
    if mode != "base":
        assert fields["warm_fit_rows"] == 384 and fields["deployment_predictions"] == 12288
        assert fields["main_slope_updates"] == 12*(12672+fields["warm_selection_rows"])
    return fields


def main():
    source = HERE/"results/controlled.json"
    data = json.loads(source.read_text())
    conditions = data.get("conditions", data.get("laws"))
    result = dict(controlled_sha256=digest(source), lifetime_script_sha256=digest(Path(__file__)),
        scope="Warm + deployment, per seed and policy. Work families overlap and have different units. "
              "Signed feature counts charge forecast materialization, update revalidation and both warm passes where applicable. "
              "Native work carries the constituent counters. Byte fields report explicit numeric arrays; operation-specific upper bounds "
              "cover named array payloads. Warm selection reports coexisting score, ID, backbone and replay-buffer payloads. "
              "Separate fixture timing profiles traced process allocations, including Python objects. No generator, logging or on-disk ledger work is charged to prediction.",
        conditions={})
    for law, group in conditions.items():
        by_arm = defaultdict(list)
        rows = {}
        for row in group["seeds"]:
            seed = str(row["seed"])
            rows[seed] = {k:lifetime(arm["work"],k) for k,arm in row["policies"].items()}
            for k,v in rows[seed].items():
                by_arm[k].append(v)
        result["conditions"][law] = dict(per_seed=rows, mean_per_seed={m:{k:mean(x[k] for x in vv) for k in vv[0]} for m,vv in by_arm.items()})
    (HERE/"results/lifetime.json").write_text(json.dumps(result,separators=(",",":"),allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
