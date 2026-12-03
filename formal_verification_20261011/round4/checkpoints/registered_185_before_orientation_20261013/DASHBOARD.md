# Formalization audit dashboard

Source cutoff (UTC): 2026-10-11T19:51:17.294735+00:00

Global status: **partial**. Semantic denominator complete: **False**.

The registry contains **185 source records**. **11 complete source claims** are kernel-checked with faithful statement status; **173 source records** still require mathematical/formal work. Separately, **294 of 294 scoped Lean declarations** are kernel-checked and independently reviewed. Adding a sublemma does not reduce the unfinished source count. These are registry counts, not an exhaustive project denominator.

Initial discovery: 5293 hashed files, 1065 text sources and 5175 additional candidate locations. Candidates are not automatically distinct theorems.

## Status counts

| Status | Count |
|---|---:|
| kernel_checked_faithful | 11 |
| partially_formalized_source_claim | 19 |
| refuted_original_empirical_counterexample | 1 |
| refuted_original_pending_formal_counterexample | 1 |
| refuted_original_with_checked_counterexample | 1 |
| unformalized_source_statement | 152 |

Latest appended snapshot: **5937 files** at 2026-10-11T19:51:17.294735+00:00; original initial manifest preserved. Delta candidate locations: 429. Source records mapped into the current paper: 121.

## Versioned source claim deltas

The historical 179-record corpus is retained separately. Its current Round 4 state has 11 full source proofs, one checked refutation and 167 unfinished records. The accepted 2026-10-11 checkpoint remains unchanged at 4 full proofs, one refutation and 174 unfinished records.

- R04-T01-M007: 6 new records at 2026-10-13T04:20:44.274386+00:00; `round4/source_deltas/mechanism_20261013/claims.json`. Paper review is not kernel evidence.

Latest registered source-delta cutoff: 2026-10-13T04:20:44.274386+00:00. The earlier file-corpus cutoff above is historical; neither cutoff asserts semantic completeness.

## Family coverage

| Family | Records | Strict verified |
|---|---:|---:|
| F01: Finite representations and irreversible growth | 17 | 3 |
| F02: Realizable observation and splitting | 5 | 0 |
| F03: Sequential structural evidence | 10 | 0 |
| F04: Retained moments and released evidence | 6 | 0 |
| F05: Quadratic neural algebra and inference | 13 | 0 |
| F06: Information and query requirements | 18 | 0 |
| F07: Polynomial-curvature hierarchy rates | 53 | 0 |
| F08: Additive-risk and statistical pilot certificates | 18 | 0 |
| F09: Recent structure and Adam theory | 25 | 8 |
| F10: Experimental mathematical contracts | 20 | 0 |

Original extracted assertion environments: **6 of 118** complete. Additional manually registered derivations/contracts/corrections: **5 of 67** proved true in their full registered scope. Refuted original statements are reported separately; auxiliary declaration counts are not a completion fraction.

## Scoped Lean declarations

| Declaration | Source parent | Status |
|---|---|---|
| `Project.RetainedMoments.synthesis_pairing` | `F04-retained-theory-thm-ambiguity` | kernel_checked_faithful_scoped_declaration |
| `Project.RetainedMoments.pairing_abs_le` | `F04-retained-theory-thm-ambiguity` | kernel_checked_faithful_scoped_declaration |
| `Project.RetainedMoments.historical_rectangle` | `F04-retained-theory-adaptive-transfer-with-historical-uncertainty` | kernel_checked_faithful_scoped_declaration |
| `Project.RetainedMoments.approximate_reconstruction_bound` | `F04-retained-theory-thm-ambiguity` | kernel_checked_faithful_scoped_declaration |
| `Project.RetainedMoments.symmetric_ambiguity` | `F04-retained-theory-thm-ambiguity` | kernel_checked_faithful_scoped_declaration |
| `Project.RetainedMoments.zero_moment_ambiguity` | `F04-retained-theory-thm-ambiguity` | kernel_checked_faithful_scoped_declaration |
| `Project.RetainedMoments.indistinguishable_decision_impossible` | `F04-retained-theory-no-data-decision-obstruction` | kernel_checked_faithful_scoped_declaration |
| `Project.RetainedMoments.bernoulli_gain` | `F04-retained-theory-thm-ambiguity` | kernel_checked_faithful_scoped_declaration |
| `Project.RetainedMoments.residual_witness_gain` | `F04-retained-theory-thm-lower` | kernel_checked_faithful_scoped_declaration |
| `Project.RetainedMoments.residual_witness_feasible` | `F04-retained-theory-thm-lower` | kernel_checked_faithful_scoped_declaration |
| `Project.RetainedMoments.two_state_ambiguity_instance` | `F04-retained-theory-no-data-decision-obstruction` | kernel_checked_faithful_scoped_declaration |
| `Project.RetainedMoments.two_state_model_valid` | `F04-retained-theory-no-data-decision-obstruction` | kernel_checked_faithful_scoped_declaration |
| `Project.FiniteHierarchy.exists_le_of_weighted_le` | `F07-unequal-weights-endpoint-lem-ext-rounding` | kernel_checked_faithful_scoped_declaration |
| `Project.FiniteHierarchy.simultaneous_rounding` | `F07-unequal-weights-endpoint-lem-ext-rounding` | kernel_checked_faithful_scoped_declaration |
| `Project.FiniteHierarchy.jensen_gap_nonnegative` | `F01-sharp-source-mass-thm-mass-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.FiniteHierarchy.bregman_centroid_identity` | `F01-sharp-source-mass-thm-mass-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.FiniteHierarchy.quadratic_merge_identity` | `F01-sharp-source-mass-thm-mass-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.FiniteHierarchy.baseline_transfer` | `F01-sharp-source-mass-thm-mass-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.FiniteHierarchy.source_mass_balance` | `F01-sharp-source-mass-thm-mass-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.FiniteEvidence.brier_difference_factor` | `F03-theory-prop-movement` | kernel_checked_faithful_scoped_declaration |
| `Project.FiniteEvidence.bernoulli_gain` | `F03-theory-prop-movement` | kernel_checked_faithful_scoped_declaration |
| `Project.FiniteEvidence.bernoulli_variance` | `F03-theory-prop-movement` | kernel_checked_faithful_scoped_declaration |
| `Project.FiniteEvidence.variance_eq_centered` | `F03-theory-prop-movement` | kernel_checked_faithful_scoped_declaration |
| `Project.FiniteEvidence.variance_nonnegative` | `F03-theory-prop-movement` | kernel_checked_faithful_scoped_declaration |
| `Project.FiniteEvidence.movement_variance_decomposition` | `F03-theory-prop-movement` | kernel_checked_faithful_scoped_declaration |
| `Project.FiniteEvidence.noise_product_lower` | `F03-theory-prop-movement` | kernel_checked_faithful_scoped_declaration |
| `Project.FiniteEvidence.movement_variance_lower` | `F03-theory-prop-movement` | kernel_checked_faithful_scoped_declaration |
| `Project.FiniteEvidence.kl_le_chi_square` | `F03-theory-thm-movement-lower` | kernel_checked_faithful_scoped_declaration |
| `Project.FiniteEvidence.bernoulli_kl_upper` | `F03-theory-thm-movement-lower` | kernel_checked_faithful_scoped_declaration |
| `Project.PilotEnvelope.finiteMin_mono` | `F08-statistics-4` | kernel_checked_faithful_scoped_declaration |
| `Project.PilotEnvelope.finiteMax_mono` | `F08-statistics-4` | kernel_checked_faithful_scoped_declaration |
| `Project.PilotEnvelope.minmax_enclosure` | `F08-statistics-4` | kernel_checked_faithful_scoped_declaration |
| `Project.PilotEnvelope.finiteMax_translate` | `F08-statistics-4` | kernel_checked_faithful_scoped_declaration |
| `Project.PilotEnvelope.finiteMin_translate` | `F08-statistics-4` | kernel_checked_faithful_scoped_declaration |
| `Project.PilotEnvelope.minmax_lipschitz` | `F08-statistics-2` | kernel_checked_faithful_scoped_declaration |
| `Project.PilotEnvelope.rejection_requires_coverage_failure` | `F08-statistics-4` | kernel_checked_faithful_scoped_declaration |
| `Project.PilotEnvelope.moving_center_power_transfer` | `F08-statistics-5` | kernel_checked_faithful_scoped_declaration |
| `Project.PilotEnvelope.coverage_exponential_constant` | `F08-statistics-3` | kernel_checked_faithful_scoped_declaration |
| `Project.PilotEnvelope.count_exponential_constant` | `F08-statistics-3` | kernel_checked_faithful_scoped_declaration |
| `Project.PilotEnvelope.label_exponential_constant` | `F08-statistics-3` | kernel_checked_faithful_scoped_declaration |
| `Project.PilotEnvelope.coverage_error_constant` | `F08-statistics-3` | kernel_checked_faithful_scoped_declaration |
| `Project.PartitionEnumeration.canonicalRep_related` | `F08-statistics-1` | kernel_checked_faithful_scoped_declaration |
| `Project.PartitionEnumeration.canonicalRep_le` | `F08-statistics-1` | kernel_checked_faithful_scoped_declaration |
| `Project.PartitionEnumeration.canonicalRep_eq_of_related` | `F08-statistics-1` | kernel_checked_faithful_scoped_declaration |
| `Project.PartitionEnumeration.canonicalRep_fibers` | `F08-statistics-1` | kernel_checked_faithful_scoped_declaration |
| `Project.PartitionEnumeration.encoding_complete` | `F08-statistics-1` | kernel_checked_faithful_scoped_declaration |
| `Project.PartitionEnumeration.encoding_unique` | `F08-statistics-1` | kernel_checked_faithful_scoped_declaration |
| `Project.PartitionEnumeration.partition_count` | `F08-statistics-1` | kernel_checked_faithful_scoped_declaration |
| `Project.PartitionEnumeration.coarse_count` | `F08-statistics-1` | kernel_checked_faithful_scoped_declaration |
| `Project.PartitionEnumeration.fine_count` | `F08-statistics-1` | kernel_checked_faithful_scoped_declaration |
| `Project.PartitionEnumeration.hierarchy_count` | `F08-statistics-1` | kernel_checked_faithful_scoped_declaration |
| `Project.LogMoment.auxiliary_nonnegative` | `F01-sharp-source-mass-lem-log-moment` | kernel_checked_faithful_scoped_declaration |
| `Project.LogMoment.entropy_gap_nonnegative` | `F01-sharp-source-mass-lem-log-moment` | kernel_checked_faithful_scoped_declaration |
| `Project.LogMoment.scalar_logarithmic_moment` | `F01-sharp-source-mass-lem-log-moment` | kernel_checked_faithful_scoped_declaration |
| `Project.Errata.external_square_bound_false` | `F07-erratum-external-norm-line` | kernel_checked_faithful_scoped_declaration |
| `Project.Errata.corrected_square_bound` | `F07-erratum-external-norm-line` | kernel_checked_faithful_scoped_declaration |
| `Project.Errata.bounded_amplitude_not_normalized` | `F07-erratum-bounded-loss-fixed-scale` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.risk_den_pos` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.risk_nonneg` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.risk_pos` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.mixed_equals_deletion` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.threshold_pos` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.replacement_ratio_bound` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.threshold_antitone` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.strict_replacement_trap` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.full_replacement_risk` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.endpoint_increment` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.small_support_lower_bound` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.small_support_global_gap` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.mixed_risk_pos` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.compact_risk_zero` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.old_risk_zero` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.mixed_zero_iff` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.unique_global_counts` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.query_error_preserves_gap` | `F09-structural-recourse-prop-stability` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.coefficient_cauchy` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.coefficient_energy_lower_bound` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.coefficient_energy_attained` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.residualized_gram_minimum` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.crosses_old_count` | `F09-structural-recourse-thm-path` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.zero_risk_path_needs_union` | `F09-structural-recourse-thm-path` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.zero_risk_width_lower` | `F09-structural-recourse-thm-path` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.union_path_attains` | `F09-structural-recourse-thm-path` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.weighted_square` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.moment_ratio_step` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.secondMoment_nonneg` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.ratioEnvelope_nonneg` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.finite_moment_ratio` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.firstMoment_bound` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.secondMoment_floor` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.firstMoment_zero_future` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.initial_ratio_bound` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.finite_displacement` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.global_clipping_coordinate_bound` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.abs_adam_step` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.adam_step_ratio_bound` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.adam_step_floor_bound` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.finite_adam_coordinate_radius` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.finite_adam_canonical_radius` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.tanh_monotone` | `F09-adam-nonlinear-enclosure` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.product_lower` | `F09-adam-nonlinear-enclosure` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.product_upper` | `F09-adam-nonlinear-enclosure` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.bilinear_box` | `F09-adam-nonlinear-enclosure` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.affine_radius` | `F09-adam-nonlinear-enclosure` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.cross_entropy_box` | `F09-adam-nonlinear-enclosure` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.gapCE_eq_standard` | `F09-adam-nonlinear-enclosure` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.nonlinear_logit_enclosure` | `F09-adam-nonlinear-enclosure` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.nonlinear_loss_enclosure` | `F09-adam-nonlinear-enclosure` | kernel_checked_faithful_scoped_declaration |
| `Project.Network.cached_deletion` | `F10-interface-ablation` | kernel_checked_faithful_scoped_declaration |
| `Project.Network.zero_activation_birth` | `F10-interface-state` | kernel_checked_faithful_scoped_declaration |
| `Project.Network.duplicated_activation_split` | `F10-interface-state` | kernel_checked_faithful_scoped_declaration |
| `Project.Network.parameter_count` | `F10-interface-state` | kernel_checked_faithful_scoped_declaration |
| `Project.Network.deletion_count` | `F10-interface-state` | kernel_checked_faithful_scoped_declaration |
| `Project.Network.deletion_bytes` | `F10-interface-state` | kernel_checked_faithful_scoped_declaration |
| `Project.Network.cross_entropy_shift` | `F10-interface-forward` | kernel_checked_faithful_scoped_declaration |
| `Project.Network.deletion_competitiveness` | `F09-adam-threshold` | kernel_checked_faithful_scoped_declaration |
| `Project.Network.lower_bound_rejection` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Paired.common_shift_gain` | `F09-round3-C0` | kernel_checked_faithful_scoped_declaration |
| `Project.Paired.common_shift_order` | `F09-round3-C0` | kernel_checked_faithful_scoped_declaration |
| `Project.Paired.common_shift_statistic` | `F09-round3-C0` | kernel_checked_faithful_scoped_declaration |
| `Project.Paired.growth_statistic_interval` | `F09-round3-C4` | kernel_checked_faithful_scoped_declaration |
| `Project.Paired.growth_gate_endpoints` | `F09-round3-C4` | kernel_checked_faithful_scoped_declaration |
| `Project.Paired.refit_or_discard_regret` | `F09-round3-C5` | kernel_checked_faithful_scoped_declaration |
| `Project.Paired.improving_incumbent_preserves_discard` | `F09-round3-C5` | kernel_checked_faithful_scoped_declaration |
| `Project.Paired.consecutive_lipschitz` | `F09-round3-C3` | kernel_checked_faithful_scoped_declaration |
| `Project.Paired.sum_real_indices` | `F09-round3-C3` | kernel_checked_faithful_scoped_declaration |
| `Project.Paired.sum_increments` | `F09-round3-C3` | kernel_checked_faithful_scoped_declaration |
| `Project.Paired.paired_secant_remainder` | `F09-round3-C3` | kernel_checked_faithful_scoped_declaration |
| `Project.Paired.quadratic_secant_attains` | `F09-round3-C3` | kernel_checked_faithful_scoped_declaration |
| `Project.Paired.quadratic_second_difference` | `F09-round3-C3` | kernel_checked_faithful_scoped_declaration |
| `Project.Paired.common_shift_mean_score` | `F09-round3-C0` | kernel_checked_faithful_scoped_declaration |
| `Project.Paired.paired_interval_nonnegative` | `F09-round3-C3` | kernel_checked_faithful_scoped_declaration |
| `Project.Paired.quadratic_prefix_curvature` | `F09-round3-C3` | kernel_checked_faithful_scoped_declaration |
| `Project.Paired.prefix_curvature_estimate_counterexample` | `F09-round3-C3` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.energy_nonneg` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.energy_pos` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.continuous_energy` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.continuous_entropy` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.continuous_rootEntropy` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.energy_zero` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.entropy_zero` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.rootEntropy_zero` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.entropy_normalized` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.normalized_mean` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.entropy_nonneg_of_energy_pos` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.entropy_nonneg` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.logarithmic_second_moment` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.logPairing_sq_le` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.logPairing_regularized_bound` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.hasDerivAt_entropy_path` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.regularized_lipschitz_positive` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.lipschitz_positive` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.lipschitz_nonnegative_lower_bound` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.energy_eq_zero_iff` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.entropy_source_formula` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.EntropyPerturbation.square_root_entropy_perturbation` | `F01-sharp-source-mass-lem-entropy-lipschitz` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.norm_bound_implies_coordinate` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.endpoint_radius_of_coordinate_clip` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.endpoint_radius` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.globallyClipped_norm` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.endpoint_radius_of_global_clip` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.endpoint_zero` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.canonicalRadius_zero` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.deletionSlice_valid` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.deletionSlice_removed_count` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.deletedComplement_card` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.keepFromDeleted_image` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.deletionSlice_tensor_state` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.tensorLoss_eq_source` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.actual_adam_loss_enclosure` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.empiricalMean_mono` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.deletion_competitive_implies_threshold` | `F09-adam-threshold` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.deletion_threshold_iff` | `F09-adam-threshold` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.zero_deletion_threshold` | `F09-adam-threshold` | kernel_checked_faithful_scoped_declaration |
| `Project.Optimizer.finite_adam_deletion_full` | `F09-finite-adam-deletion-thm-bound` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.scale_pos` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.scale_sq` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.inner_from_coordinates` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.old_inner_old` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.old_inner_scaledNew` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.centered_indicator_inner` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.scaledNew_inner_scaledNew` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.new_inner_new` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.old_inner_new` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.vector_sum_apply` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.target_norm_sq` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.target_old_representation` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.target_scaledNew_representation` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.selected_sum` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.selected_square_sum` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.centered_selected_square_sum` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.old_residual_square_sum` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.scaledFit_old_coordinate` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.scaledFit_new_coordinate` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.scaled_energy_decomposition` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.coefficient_cauchy_on` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.coefficient_energy_on_lower_bound` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.coefficient_energy_on_attained` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.unitFit_eq_scaledFit` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.unitEnergy_eq_scaledEnergy` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.support_card_le` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.scaled_energy_lower_bound` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.scaled_energy_minimizer` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.unit_energy_minimizer` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.complete_new_energy_zero` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.unit_energy_attained_minimum` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.refitRisk_eq_mixedRisk` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.old_family_orthonormal` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.new_family_orthonormal` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.scale_div_eq_sqrt_ratio` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.target_new_representation` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.resident_card` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.every_resident_decomposes` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.objective_eq` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.old_objective` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.compact_objective` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.objective_increment` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.support_card_lt_of_ne_univ` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.strict_admissible_move` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.sharp_endpoint_objective` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.endpoint_tie` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.endpoint_improvement` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.pure_deletion_risk` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.pure_deletion_tie_at_one` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.compact_unique_global` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.pure_addition_risk_zero` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.single_old_deletion_cost` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.old_compact_objective_ratio` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.scale_gt_one` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.old_ne_new` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.dictionaryFeature_injective` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.dictionary_resident_card` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.strict_trap_iff` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.residentEnergy_pair` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.residentEnergy_eq` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.arbitrary_resident_minimum` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.residentObjective_eq` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.residentObjective_pair` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.arbitrary_resident_strict_trap` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.arbitrary_resident_compact_unique` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.resident_width_ratio` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.residentObjective_eq_infimum` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.threshold_le_one` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.compact_unique_in_strict_trap` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Geometry.arbitrary_resident_strict_trap_iff` | `F09-structural-recourse-thm-exchange` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.bregman_curvature` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.mass_pos` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.centroid_mem_interval` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.cellDistortion_eq_bregman` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.cell_comparison` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.partition_comparison` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.fiberPartition_parts` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.fiberPartition_card` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.fiberPartition_refines` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.canonicalLabel_surjective` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.canonicalPartition_card` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.canonicalPartition_refines` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.finiteMin_mul` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.finiteSup_mul` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.optimum_comparison` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.normalized_cost_comparison` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.hierarchy_comparison` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.squaredError_nonneg` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.bounded_curvature_full` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.one_cell_parts` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.GeneralLossCurvature.quadratic_source_nonvacuous` | `F01-general-losses-prop-gen-curvature` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Spectrum.block_factorization` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Spectrum.reversed_factors` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Spectrum.small_charpoly` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Spectrum.block_charpoly` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Spectrum.block_charpoly_factored` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Spectrum.block_roots` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Spectrum.selectedGram_eq_block` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Spectrum.cross_square` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Spectrum.selectedGram_charpoly` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Spectrum.selectedGram_roots` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Spectrum.selectedGram_pure` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Spectrum.selectedGram_pure_roots` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Spectrum.selectedGram_hasEigenvalue_iff` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Spectrum.full_union_roots` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.Structural.Spectrum.mixed_support_risk_and_spectrum` | `F09-structural-recourse-lem-risk` | kernel_checked_faithful_scoped_declaration |
| `Project.EndpointSelection.average_sub` | `F09-round3-C4` | kernel_checked_faithful_scoped_declaration |
| `Project.EndpointSelection.average_mono` | `F09-round3-C4` | kernel_checked_faithful_scoped_declaration |
| `Project.EndpointSelection.centered_sub` | `F09-round3-C4` | kernel_checked_faithful_scoped_declaration |
| `Project.EndpointSelection.centered_norm_sq` | `F09-round3-C4` | kernel_checked_faithful_scoped_declaration |
| `Project.EndpointSelection.centered_contraction` | `F09-round3-C4` | kernel_checked_faithful_scoped_declaration |
| `Project.EndpointSelection.standardError_source_formula` | `F09-round3-C4` | kernel_checked_faithful_scoped_declaration |
| `Project.EndpointSelection.standardError_nonneg` | `F09-round3-C4` | kernel_checked_faithful_scoped_declaration |
| `Project.EndpointSelection.standardError_lipschitz` | `F09-round3-C4` | kernel_checked_faithful_scoped_declaration |
| `Project.EndpointSelection.interval_coordinate_error` | `F09-round3-C4` | kernel_checked_faithful_scoped_declaration |
| `Project.EndpointSelection.interval_standardError_error` | `F09-round3-C4` | kernel_checked_faithful_scoped_declaration |
| `Project.EndpointSelection.endpoint_eligibility_intervals` | `F09-round3-C4` | kernel_checked_faithful_scoped_declaration |
| `Project.EndpointSelection.refit_or_discard_full` | `F09-round3-C5` | kernel_checked_faithful_scoped_declaration |
| `Project.EndpointSelection.source_controller_regret` | `F09-round3-C5` | kernel_checked_faithful_scoped_declaration |

## Limits of the current inventory

- The numbered-statement set is extracted and deduplicated, but is not the full claim denominator.
- Unnumbered derivations, inline mathematical assertions, archived variants, definitions, and program contracts are separately inventoried and remain to be semantically adjudicated.
- A source proof present in prose is not a kernel-checked proof.
- Round 3 inputs can change; append a source delta before making any completeness assertion.

## Unfinished registered claims

| ID | Source | Status |
|---|---|---|
| `F01-general-losses-thm-gen-endpoint` | `phase4/publication/finite/manuscript/general_losses.tex:50` | unformalized_source_statement |
| `F01-main-lem-flat` | `phase4/publication/finite/manuscript/main.tex:229` | unformalized_source_statement |
| `F01-main-thm-main` | `phase4/publication/finite/manuscript/main.tex:265` | unformalized_source_statement |
| `F01-main-lem-enumeration` | `phase4/publication/finite/manuscript/main.tex:321` | unformalized_source_statement |
| `F01-main-lem-asymptotics` | `phase4/publication/finite/manuscript/main.tex:336` | unformalized_source_statement |
| `F01-main-prop-pareto` | `phase4/publication/finite/manuscript/main.tex:404` | unformalized_source_statement |
| `F01-main-prop-randomized` | `phase4/publication/finite/manuscript/main.tex:455` | unformalized_source_statement |
| `F01-main-lem-stoch-lower` | `phase4/publication/finite/manuscript/main.tex:484` | unformalized_source_statement |
| `F01-main-prop-stoch-upper` | `phase4/publication/finite/manuscript/main.tex:518` | unformalized_source_statement |
| `F01-main-prop-robust` | `phase4/publication/finite/manuscript/main.tex:574` | unformalized_source_statement |
| `F01-main-prop-recourse` | `phase4/publication/finite/manuscript/main.tex:607` | unformalized_source_statement |
| `F01-sharp-source-mass-thm-mass-bound` | `phase4/publication/finite/manuscript/sharp_source_mass.tex:81` | partially_formalized_source_claim |
| `F01-sharp-source-mass-cor-sharp-mass-order` | `phase4/publication/finite/manuscript/sharp_source_mass.tex:177` | unformalized_source_statement |
| `F01-main-thm-mass-bound` | `manuscript/main.tex:556` | unformalized_source_statement |
| `F02-activation-observation-prop-axis-local-min` | `phase2/manuscript/activation_observation.tex:26` | unformalized_source_statement |
| `F02-activation-observation-thm-axis-observation` | `phase2/manuscript/activation_observation.tex:99` | unformalized_source_statement |
| `F02-activation-observation-thm-axis-samples` | `phase2/manuscript/activation_observation.tex:178` | unformalized_source_statement |
| `F02-high-order-thm-boundary` | `phase2/manuscript/high_order.tex:41` | unformalized_source_statement |
| `F02-high-order-prop-snr` | `phase2/manuscript/high_order.tex:147` | unformalized_source_statement |
| `F03-betting-theory-prop-betting-gate` | `phase3/manuscript/betting_theory.tex:27` | unformalized_source_statement |
| `F03-complementarity-complementary-actions-under-a-per-feature-charge` | `phase3/manuscript/complementarity.tex:15` | unformalized_source_statement |
| `F03-main-prop-gate` | `phase3/manuscript/main.tex:257` | unformalized_source_statement |
| `F03-theory-prop-movement` | `phase3/manuscript/theory.tex:30` | partially_formalized_source_claim |
| `F03-theory-prop-movement-upper` | `phase3/manuscript/theory.tex:67` | unformalized_source_statement |
| `F03-theory-lem-stopped-kl` | `phase3/manuscript/theory.tex:124` | unformalized_source_statement |
| `F03-theory-thm-movement-lower` | `phase3/manuscript/theory.tex:157` | partially_formalized_source_claim |
| `F03-theory-thm-reset-cost` | `phase3/manuscript/theory.tex:253` | unformalized_source_statement |
| `F03-theory-thm-shared-evidence` | `phase3/manuscript/theory.tex:344` | unformalized_source_statement |
| `F04-main-standard-conditional-validity-corollary` | `phase4/new_research/evidence/manuscript/main.tex:69` | unformalized_source_statement |
| `F04-retained-theory-thm-ambiguity` | `phase4/new_research/evidence/manuscript/retained_theory.tex:31` | partially_formalized_source_claim |
| `F04-retained-theory-no-data-decision-obstruction` | `phase4/new_research/evidence/manuscript/retained_theory.tex:56` | partially_formalized_source_claim |
| `F04-retained-theory-thm-upper` | `phase4/new_research/evidence/manuscript/retained_theory.tex:75` | unformalized_source_statement |
| `F04-retained-theory-thm-lower` | `phase4/new_research/evidence/manuscript/retained_theory.tex:104` | partially_formalized_source_claim |
| `F04-retained-theory-adaptive-transfer-with-historical-uncertainty` | `phase4/new_research/evidence/manuscript/retained_theory.tex:172` | partially_formalized_source_claim |
| `F05-nonlinear-projection-a-width-independent-approximation-obstruction` | `phase5/manuscript/nonlinear_projection.tex:15` | unformalized_source_statement |
| `F05-source-counterexample-prop-source-constant-preprocessing` | `phase5/manuscript/source_counterexample.tex:18` | unformalized_source_statement |
| `F05-theory-thm-quadratic-geometry` | `phase5/manuscript/theory.tex:47` | unformalized_source_statement |
| `F05-theory-thm-spectral-collapse` | `phase5/manuscript/theory.tex:89` | unformalized_source_statement |
| `F05-theory-rem-adaptive-counterexample` | `phase5/manuscript/theory.tex:159` | unformalized_source_statement |
| `F05-theory-thm-residual-variance` | `phase5/manuscript/theory.tex:180` | unformalized_source_statement |
| `F05-theory-cor-fresh-contraction` | `phase5/manuscript/theory.tex:273` | unformalized_source_statement |
| `F05-theory-thm-false-growth` | `phase5/manuscript/theory.tex:328` | unformalized_source_statement |
| `F05-theory-thm-threshold-oracle` | `phase5/manuscript/theory.tex:392` | unformalized_source_statement |
| `F05-theory-prop-p6-risk` | `phase6/manuscript/theory.tex:30` | unformalized_source_statement |
| `F06-finite-thm-equal-mass-smooth` | `phase7/manuscript/finite.tex:31` | unformalized_source_statement |
| `F06-finite-lem-equal-mass-costs` | `phase7/manuscript/finite.tex:81` | unformalized_source_statement |
| `F06-finite-lem-equal-mass-stochastic` | `phase7/manuscript/finite.tex:160` | unformalized_source_statement |
| `F06-information-prop-p7-log-forgetting` | `phase7/manuscript/information.tex:29` | unformalized_source_statement |
| `F06-information-prop-p7-basic-bounds` | `phase7/manuscript/information.tex:54` | unformalized_source_statement |
| `F06-information-prop-p7-birth` | `phase7/manuscript/information.tex:116` | unformalized_source_statement |
| `F06-information-prop-p7-counterexamples` | `phase7/manuscript/information.tex:162` | unformalized_source_statement |
| `F06-information-prop-p7-fitting-gaps` | `phase7/manuscript/information.tex:217` | unformalized_source_statement |
| `F06-information-prop-p7-chain-budget` | `phase7/manuscript/information.tex:261` | unformalized_source_statement |
| `F06-memory-thm-memory-canonical` | `phase7/manuscript/memory.tex:52` | unformalized_source_statement |
| `F06-memory-lem-memory-fullrank` | `phase7/manuscript/memory.tex:128` | unformalized_source_statement |
| `F06-memory-thm-memory-dimension` | `phase7/manuscript/memory.tex:172` | unformalized_source_statement |
| `F06-memory-prop-memory-linear` | `phase7/manuscript/memory.tex:230` | unformalized_source_statement |
| `F06-memory-lem-memory-stability` | `phase7/manuscript/memory.tex:308` | unformalized_source_statement |
| `F06-memory-thm-memory-bits` | `phase7/manuscript/memory.tex:325` | unformalized_source_statement |
| `F06-sketch-prop-sketch-transfer` | `phase7/manuscript/sketch.tex:23` | unformalized_source_statement |
| `F07-all-capacity-bound-lem-poly-h-new` | `phase8/research_20261007_v2/manuscript/all_capacity_bound.tex:22` | unformalized_source_statement |
| `F07-all-capacity-bound-thm-poly-allcap-new` | `phase8/research_20261007_v2/manuscript/all_capacity_bound.tex:104` | unformalized_source_statement |
| `F07-curvature-hierarchy-lem-identities` | `phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:121` | unformalized_source_statement |
| `F07-curvature-hierarchy-lem-flat` | `phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:140` | unformalized_source_statement |
| `F07-curvature-hierarchy-thm-main` | `phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:154` | unformalized_source_statement |
| `F07-curvature-hierarchy-thm-augmentation` | `phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:178` | unformalized_source_statement |
| `F07-curvature-hierarchy-lem-hilbert` | `phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:189` | unformalized_source_statement |
| `F07-curvature-hierarchy-prop-qt` | `phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:210` | unformalized_source_statement |
| `F07-curvature-hierarchy-thm-finiteorder` | `phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:238` | unformalized_source_statement |
| `F07-curvature-hierarchy-cor-analytic` | `phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:277` | unformalized_source_statement |
| `F07-curvature-hierarchy-thm-doubling` | `phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:292` | unformalized_source_statement |
| `F07-curvature-hierarchy-thm-monotone` | `phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:321` | unformalized_source_statement |
| `F07-curvature-hierarchy-prop-nondoubling` | `phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:361` | unformalized_source_statement |
| `F07-curvature-hierarchy-thm-endpoints` | `phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:378` | unformalized_source_statement |
| `F07-curvature-hierarchy-cor-necessary` | `phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:392` | unformalized_source_statement |
| `F07-curvature-hierarchy-lem-markov` | `phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:419` | unformalized_source_statement |
| `F07-curvature-hierarchy-thm-polyupper` | `phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:434` | unformalized_source_statement |
| `F07-curvature-hierarchy-thm-lower` | `phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:709` | unformalized_source_statement |
| `F07-fixed-quartet-thm-linearupper` | `phase8/research_20261007_v2/manuscript/fixed_quartet.tex:5` | unformalized_source_statement |
| `F07-fixed-quartet-cor-equalspacing` | `phase8/research_20261007_v2/manuscript/fixed_quartet.tex:95` | unformalized_source_statement |
| `F07-unequal-weights-endpoint-lem-ext-rounding` | `phase8/research_20261007_v2/manuscript/unequal_weights_endpoint.tex:44` | partially_formalized_source_claim |
| `F07-unequal-weights-endpoint-thm-ext-weightdegenerate` | `phase8/research_20261007_v2/manuscript/unequal_weights_endpoint.tex:229` | unformalized_source_statement |
| `F07-unequal-weights-endpoint-cor-ext-allcap` | `phase8/research_20261007_v2/manuscript/unequal_weights_endpoint.tex:291` | unformalized_source_statement |
| `F07-uniform-log-upper-thm-logupper` | `phase8/research_20261007_v2/manuscript/uniform_log_upper.tex:8` | unformalized_source_statement |
| `F07-coordinate-obstructions-the-inverse-logarithm-cannot-be-removed` | `phase9/research_20261007/manuscript/coordinate_obstructions.tex:126` | unformalized_source_statement |
| `F07-coordinate-obstructions-the-forward-quadratic-loss-cannot-gain-a-logarithm` | `phase9/research_20261007/manuscript/coordinate_obstructions.tex:156` | unformalized_source_statement |
| `F07-coordinate-obstructions-prop-coordinate-same-source` | `phase9/research_20261007/manuscript/coordinate_obstructions.tex:211` | unformalized_source_statement |
| `F07-endpoint-lower-thm-ext-weightdegenerate` | `phase9/research_20261007/manuscript/endpoint_lower.tex:168` | unformalized_source_statement |
| `F07-exact-polynomial-asymmetry-eq-p9-exact-lambda` | `phase9/research_20261007/manuscript/exact_polynomial_asymmetry.tex:24` | unformalized_source_statement |
| `F07-exact-polynomial-asymmetry-eq-p9-exact-asymmetry` | `phase9/research_20261007/manuscript/exact_polynomial_asymmetry.tex:76` | unformalized_source_statement |
| `F07-finite-indicator-bridge-thm-p9-bridge` | `phase9/research_20261007/manuscript/finite_indicator_bridge.tex:48` | unformalized_source_statement |
| `F07-finite-indicator-bridge-prop-p9-nontransfer` | `phase9/research_20261007/manuscript/finite_indicator_bridge.tex:121` | unformalized_source_statement |
| `F07-phase9-weighted-quartet-lem-identities` | `phase9/research_20261007/manuscript/phase9_weighted_quartet.tex:195` | unformalized_source_statement |
| `F07-phase9-weighted-quartet-lem-flat` | `phase9/research_20261007/manuscript/phase9_weighted_quartet.tex:243` | unformalized_source_statement |
| `F07-weighted-four-state-upper-thm-weighted-sharp` | `phase9/research_20261007/manuscript/weighted_four_state_upper.tex:14` | unformalized_source_statement |
| `F07-weighted-triple-caution-the-two-three-point-inequalities-alone-give-no-bound` | `phase9/research_20261007/manuscript/weighted_triple_caution.tex:8` | unformalized_source_statement |
| `F07-anchor-embedding-thm-embedding` | `phase10/research_20261007/manuscript/anchor_embedding.tex:11` | unformalized_source_statement |
| `F07-degree-upper-thm-degree` | `phase10/research_20261007/manuscript/degree_upper.tex:4` | unformalized_source_statement |
| `F07-degree-upper-stochastic-consequence-of-the-restriction-proof` | `phase10/research_20261007/manuscript/degree_upper.tex:47` | unformalized_source_statement |
| `F07-model-lem-flat` | `phase10/research_20261007/manuscript/model.tex:35` | unformalized_source_statement |
| `F07-model-lem-triple` | `phase10/research_20261007/manuscript/model.tex:75` | unformalized_source_statement |
| `F07-quartet-analytic-upper-prop-inherited` | `phase10/research_20261007/manuscript/quartet_analytic_upper.tex:12` | unformalized_source_statement |
| `F07-quartet-reduction-thm-reduction` | `phase10/research_20261007/manuscript/quartet_reduction.tex:4` | unformalized_source_statement |
| `F07-quartet-reduction-cor-envelope` | `phase10/research_20261007/manuscript/quartet_reduction.tex:85` | unformalized_source_statement |
| `F07-quartet-reduction-meaning-and-limits-of-exact` | `phase10/research_20261007/manuscript/quartet_reduction.tex:110` | unformalized_source_statement |
| `F07-stochastic-comparison-lem-ext-rounding` | `phase10/research_20261007/manuscript/stochastic_comparison.tex:17` | unformalized_source_statement |
| `F07-stochastic-comparison-lem-exact-budgets` | `phase10/research_20261007/manuscript/stochastic_comparison.tex:39` | unformalized_source_statement |
| `F09-structural-recourse-cor-condition` | `theory_line_20261011/manuscript/structural_recourse.tex:155` | unformalized_source_statement |
| `F09-structural-recourse-prop-stability` | `theory_line_20261011/manuscript/structural_recourse.tex:171` | partially_formalized_source_claim |
| `F09-structural-recourse-thm-path` | `theory_line_20261011/manuscript/structural_recourse.tex:218` | partially_formalized_source_claim |
| `F09-structural-recourse-prop-audit` | `theory_line_20261011/manuscript/structural_recourse.tex:321` | unformalized_source_statement |
| `F09-finite-adam-deletion-prop-state` | `theory_line_20261011/round2/manuscript/finite_adam_deletion.tex:104` | unformalized_source_statement |
| `F03-theory-stopped-kl-as-finite` | `phase4/publication/evidence/manuscript/theory.tex:123` | unformalized_source_statement |
| `F06-smooth-generator-thm-bounded-slope-historical` | `phase7/research/finite/smooth_generator_counterexample.tex:33` | unformalized_source_statement |
| `F07-weighted-triple-compatible-optimizer` | `phase9/research_20261007/research/adversarial/weighted_triple_obstruction.tex:8` | unformalized_source_statement |
| `F07-weighted-kernel-quantified-obstruction` | `phase9/research_20261007/research/degree_gap/obstruction_subtask/independent_kernel_verification.tex:110` | unformalized_source_statement |
| `F08-pilot-theory-1` | `additive_pilot_20261007/theory/FIRST_PASS_THEORY.md:7` | unformalized_source_statement |
| `F08-pilot-theory-2` | `additive_pilot_20261007/theory/FIRST_PASS_THEORY.md:28` | unformalized_source_statement |
| `F08-pilot-theory-3` | `additive_pilot_20261007/theory/FIRST_PASS_THEORY.md:47` | unformalized_source_statement |
| `F08-pilot-theory-4` | `additive_pilot_20261007/theory/FIRST_PASS_THEORY.md:84` | unformalized_source_statement |
| `F08-pilot-theory-5` | `additive_pilot_20261007/theory/FIRST_PASS_THEORY.md:154` | unformalized_source_statement |
| `F08-pilot-theory-6` | `additive_pilot_20261007/theory/FIRST_PASS_THEORY.md:184` | unformalized_source_statement |
| `F08-local-oracle-definition` | `additive_pilot_20261007/theory/LOCAL_GRADIENT_SUPPORT.md:5` | unformalized_source_statement |
| `F08-local-oracle-tail` | `additive_pilot_20261007/theory/LOCAL_GRADIENT_SUPPORT.md:16` | unformalized_source_statement |
| `F08-local-oracle-interval` | `additive_pilot_20261007/theory/LOCAL_GRADIENT_SUPPORT.md:84` | unformalized_source_statement |
| `F08-local-oracle-width` | `additive_pilot_20261007/theory/LOCAL_GRADIENT_SUPPORT.md:98` | unformalized_source_statement |
| `F08-statistics-1` | `additive_pilot_20261007/statistics/DERIVATION.md:5` | partially_formalized_source_claim |
| `F08-statistics-2` | `additive_pilot_20261007/statistics/DERIVATION.md:23` | partially_formalized_source_claim |
| `F08-statistics-3` | `additive_pilot_20261007/statistics/DERIVATION.md:35` | partially_formalized_source_claim |
| `F08-statistics-4` | `additive_pilot_20261007/statistics/DERIVATION.md:49` | partially_formalized_source_claim |
| `F08-statistics-5` | `additive_pilot_20261007/statistics/DERIVATION.md:61` | partially_formalized_source_claim |
| `F08-statistics-6` | `additive_pilot_20261007/statistics/DERIVATION.md:109` | unformalized_source_statement |
| `F08-statistics-7` | `additive_pilot_20261007/statistics/DERIVATION.md:123` | unformalized_source_statement |
| `F08-ideal-independent-proof` | `additive_pilot_20261007/theory/ideal_check/IDEAL_EXACT_PROOF_ZH.md:1` | unformalized_source_statement |
| `F05-p6-birth-and-direction` | `phase6/manuscript/theory.tex:81` | unformalized_source_statement |
| `F05-p6-auc` | `phase6/manuscript/theory.tex:132` | unformalized_source_statement |
| `F05-p6-iut` | `phase6/manuscript/theory.tex:172` | unformalized_source_statement |
| `F09-adam-threshold` | `theory_line_20261011/round2/manuscript/finite_adam_deletion.tex:38` | partially_formalized_source_claim |
| `F09-structural-target-scaling` | `theory_line_20261011/manuscript/structural_recourse.tex:200` | unformalized_source_statement |
| `F09-structural-reachability` | `theory_line_20261011/manuscript/structural_recourse.tex:203` | unformalized_source_statement |
| `F10-interface-forward` | `experiment_line_20261011/round3/FORMALIZATION_INTERFACE.md:19` | partially_formalized_source_claim |
| `F10-interface-state` | `experiment_line_20261011/round3/FORMALIZATION_INTERFACE.md:34` | partially_formalized_source_claim |
| `F10-interface-gradient` | `experiment_line_20261011/round3/FORMALIZATION_INTERFACE.md:52` | unformalized_source_statement |
| `F10-interface-streams` | `experiment_line_20261011/round3/FORMALIZATION_INTERFACE.md:74` | unformalized_source_statement |
| `F10-interface-ablation` | `experiment_line_20261011/round3/FORMALIZATION_INTERFACE.md:84` | partially_formalized_source_claim |
| `F10-interface-selection` | `experiment_line_20261011/round3/FORMALIZATION_INTERFACE.md:103` | unformalized_source_statement |
| `F10-interface-work` | `experiment_line_20261011/round3/FORMALIZATION_INTERFACE.md:119` | unformalized_source_statement |
| `F10-interface-discovery` | `experiment_line_20261011/round3/FORMALIZATION_INTERFACE.md:166` | unformalized_source_statement |
| `F10-code-forward` | `experiment_line_20261011/round2/code/controller.py:30` | unformalized_source_statement |
| `F10-code-losses` | `experiment_line_20261011/round2/code/controller.py:35` | unformalized_source_statement |
| `F10-code-gradients` | `experiment_line_20261011/round2/code/controller.py:42` | unformalized_source_statement |
| `F10-code-adam` | `experiment_line_20261011/round2/code/controller.py:47` | unformalized_source_statement |
| `F10-code-grow` | `experiment_line_20261011/round2/code/controller.py:56` | unformalized_source_statement |
| `F10-code-remove` | `experiment_line_20261011/round2/code/controller.py:66` | unformalized_source_statement |
| `F10-code-select_candidate` | `experiment_line_20261011/round2/code/controller.py:125` | unformalized_source_statement |
| `F10-code-train` | `experiment_line_20261011/round2/code/controller.py:93` | unformalized_source_statement |
| `F10-code-batches` | `experiment_line_20261011/round2/code/controller.py:101` | unformalized_source_statement |
| `F10-code-cached-ranking` | `experiment_line_20261011/round2/stage_a/code/cached_rank.py:56` | unformalized_source_statement |
| `F07-erratum-bounded-loss-fixed-scale` | `phase8/research_20261007_v2/PHASE8_DECISION_ZH.md:42` | refuted_original_pending_formal_counterexample |
| `F10-erratum-allocated-nonzero` | `experiment_line_20261011/REPORT.md:72` | refuted_original_empirical_counterexample |
| `F07-fixed-weight-comparison` | `phase8/research_20261007_v2/manuscript/unequal_weights_endpoint.tex:14` | unformalized_source_statement |
| `F07-endpoint-features-insufficient` | `phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex:406` | unformalized_source_statement |
| `F10-round3-fixed-training-search` | `experiment_line_20261011/round3/FORMALIZATION_INTERFACE.md:134` | unformalized_source_statement |
| `F09-round3-C1` | `theory_line_20261011/round3/FORMALIZATION_INTERFACE.md:39` | unformalized_source_statement |
| `F09-round3-C2` | `theory_line_20261011/round3/FORMALIZATION_INTERFACE.md:75` | unformalized_source_statement |
| `F09-round3-scope-correction` | `theory_line_20261011/round3/FORMALIZATION_INTERFACE.md:196` | unformalized_source_statement |
| `F06-sketch-fd-storage-corollary` | `phase7/manuscript/sketch.tex:41` | unformalized_source_statement |
| `F09-round4-C1` | `theory_line_20261011/round4/FORMALIZATION_INTERFACE.md:56` | unformalized_source_statement |
| `F09-round4-C2` | `theory_line_20261011/round4/FORMALIZATION_INTERFACE.md:90` | unformalized_source_statement |
| `F09-round4-C3` | `theory_line_20261011/round4/FORMALIZATION_INTERFACE.md:112` | unformalized_source_statement |
| `F09-round4-B1` | `theory_line_20261011/round4/FORMALIZATION_INTERFACE.md:139` | unformalized_source_statement |
| `F09-round4-B2` | `theory_line_20261011/round4/FORMALIZATION_INTERFACE.md:184` | unformalized_source_statement |
| `F09-round4-B3` | `theory_line_20261011/round4/FORMALIZATION_INTERFACE.md:207` | unformalized_source_statement |
