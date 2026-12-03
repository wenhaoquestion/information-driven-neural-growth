import VerifyAll
set_option format.width 140
#check @Project.Errata.external_square_bound_false
#print axioms Project.Errata.external_square_bound_false
#check @Project.Errata.corrected_square_bound
#print axioms Project.Errata.corrected_square_bound
#check @Project.Errata.bounded_amplitude_not_normalized
#print axioms Project.Errata.bounded_amplitude_not_normalized
#check @Project.FiniteEvidence.brier_difference_factor
#print axioms Project.FiniteEvidence.brier_difference_factor
#check @Project.FiniteEvidence.bernoulli_gain
#print axioms Project.FiniteEvidence.bernoulli_gain
#check @Project.FiniteEvidence.bernoulli_variance
#print axioms Project.FiniteEvidence.bernoulli_variance
#check @Project.FiniteEvidence.variance_eq_centered
#print axioms Project.FiniteEvidence.variance_eq_centered
#check @Project.FiniteEvidence.variance_nonnegative
#print axioms Project.FiniteEvidence.variance_nonnegative
#check @Project.FiniteEvidence.movement_variance_decomposition
#print axioms Project.FiniteEvidence.movement_variance_decomposition
#check @Project.FiniteEvidence.noise_product_lower
#print axioms Project.FiniteEvidence.noise_product_lower
#check @Project.FiniteEvidence.movement_variance_lower
#print axioms Project.FiniteEvidence.movement_variance_lower
#check @Project.FiniteEvidence.kl_le_chi_square
#print axioms Project.FiniteEvidence.kl_le_chi_square
#check @Project.FiniteEvidence.bernoulli_kl_upper
#print axioms Project.FiniteEvidence.bernoulli_kl_upper
#check @Project.FiniteHierarchy.exists_le_of_weighted_le
#print axioms Project.FiniteHierarchy.exists_le_of_weighted_le
#check @Project.FiniteHierarchy.simultaneous_rounding
#print axioms Project.FiniteHierarchy.simultaneous_rounding
#check @Project.FiniteHierarchy.jensen_gap_nonnegative
#print axioms Project.FiniteHierarchy.jensen_gap_nonnegative
#check @Project.FiniteHierarchy.bregman_centroid_identity
#print axioms Project.FiniteHierarchy.bregman_centroid_identity
#check @Project.FiniteHierarchy.quadratic_merge_identity
#print axioms Project.FiniteHierarchy.quadratic_merge_identity
#check @Project.FiniteHierarchy.baseline_transfer
#print axioms Project.FiniteHierarchy.baseline_transfer
#check @Project.FiniteHierarchy.source_mass_balance
#print axioms Project.FiniteHierarchy.source_mass_balance
#check @Project.LogMoment.auxiliary_nonnegative
#print axioms Project.LogMoment.auxiliary_nonnegative
#check @Project.LogMoment.entropy_gap_nonnegative
#print axioms Project.LogMoment.entropy_gap_nonnegative
#check @Project.LogMoment.scalar_logarithmic_moment
#print axioms Project.LogMoment.scalar_logarithmic_moment
#check @Project.Network.cached_deletion
#print axioms Project.Network.cached_deletion
#check @Project.Network.zero_activation_birth
#print axioms Project.Network.zero_activation_birth
#check @Project.Network.duplicated_activation_split
#print axioms Project.Network.duplicated_activation_split
#check @Project.Network.parameter_count
#print axioms Project.Network.parameter_count
#check @Project.Network.deletion_count
#print axioms Project.Network.deletion_count
#check @Project.Network.deletion_bytes
#print axioms Project.Network.deletion_bytes
#check @Project.Network.cross_entropy_shift
#print axioms Project.Network.cross_entropy_shift
#check @Project.Network.deletion_competitiveness
#print axioms Project.Network.deletion_competitiveness
#check @Project.Network.lower_bound_rejection
#print axioms Project.Network.lower_bound_rejection
#check @Project.Optimizer.tanh_monotone
#print axioms Project.Optimizer.tanh_monotone
#check @Project.Optimizer.product_lower
#print axioms Project.Optimizer.product_lower
#check @Project.Optimizer.product_upper
#print axioms Project.Optimizer.product_upper
#check @Project.Optimizer.bilinear_box
#print axioms Project.Optimizer.bilinear_box
#check @Project.Optimizer.affine_radius
#print axioms Project.Optimizer.affine_radius
#check @Project.Optimizer.cross_entropy_box
#print axioms Project.Optimizer.cross_entropy_box
#check @Project.Optimizer.gapCE_eq_standard
#print axioms Project.Optimizer.gapCE_eq_standard
#check @Project.Optimizer.nonlinear_logit_enclosure
#print axioms Project.Optimizer.nonlinear_logit_enclosure
#check @Project.Optimizer.nonlinear_loss_enclosure
#print axioms Project.Optimizer.nonlinear_loss_enclosure
#check @Project.Optimizer.weighted_square
#print axioms Project.Optimizer.weighted_square
#check @Project.Optimizer.moment_ratio_step
#print axioms Project.Optimizer.moment_ratio_step
#check @Project.Optimizer.secondMoment_nonneg
#print axioms Project.Optimizer.secondMoment_nonneg
#check @Project.Optimizer.ratioEnvelope_nonneg
#print axioms Project.Optimizer.ratioEnvelope_nonneg
#check @Project.Optimizer.finite_moment_ratio
#print axioms Project.Optimizer.finite_moment_ratio
#check @Project.Optimizer.firstMoment_bound
#print axioms Project.Optimizer.firstMoment_bound
#check @Project.Optimizer.secondMoment_floor
#print axioms Project.Optimizer.secondMoment_floor
#check @Project.Optimizer.firstMoment_zero_future
#print axioms Project.Optimizer.firstMoment_zero_future
#check @Project.Optimizer.initial_ratio_bound
#print axioms Project.Optimizer.initial_ratio_bound
#check @Project.Optimizer.finite_displacement
#print axioms Project.Optimizer.finite_displacement
#check @Project.Optimizer.global_clipping_coordinate_bound
#print axioms Project.Optimizer.global_clipping_coordinate_bound
#check @Project.Optimizer.abs_adam_step
#print axioms Project.Optimizer.abs_adam_step
#check @Project.Optimizer.adam_step_ratio_bound
#print axioms Project.Optimizer.adam_step_ratio_bound
#check @Project.Optimizer.adam_step_floor_bound
#print axioms Project.Optimizer.adam_step_floor_bound
#check @Project.Optimizer.finite_adam_coordinate_radius
#print axioms Project.Optimizer.finite_adam_coordinate_radius
#check @Project.Optimizer.finite_adam_canonical_radius
#print axioms Project.Optimizer.finite_adam_canonical_radius
#check @Project.PartitionEnumeration.canonicalRep_related
#print axioms Project.PartitionEnumeration.canonicalRep_related
#check @Project.PartitionEnumeration.canonicalRep_le
#print axioms Project.PartitionEnumeration.canonicalRep_le
#check @Project.PartitionEnumeration.canonicalRep_eq_of_related
#print axioms Project.PartitionEnumeration.canonicalRep_eq_of_related
#check @Project.PartitionEnumeration.canonicalRep_fibers
#print axioms Project.PartitionEnumeration.canonicalRep_fibers
#check @Project.PartitionEnumeration.encoding_complete
#print axioms Project.PartitionEnumeration.encoding_complete
#check @Project.PartitionEnumeration.encoding_unique
#print axioms Project.PartitionEnumeration.encoding_unique
#check @Project.PartitionEnumeration.partition_count
#print axioms Project.PartitionEnumeration.partition_count
#check @Project.PartitionEnumeration.coarse_count
#print axioms Project.PartitionEnumeration.coarse_count
#check @Project.PartitionEnumeration.fine_count
#print axioms Project.PartitionEnumeration.fine_count
#check @Project.PartitionEnumeration.hierarchy_count
#print axioms Project.PartitionEnumeration.hierarchy_count
#check @Project.PilotEnvelope.finiteMin_mono
#print axioms Project.PilotEnvelope.finiteMin_mono
#check @Project.PilotEnvelope.finiteMax_mono
#print axioms Project.PilotEnvelope.finiteMax_mono
#check @Project.PilotEnvelope.minmax_enclosure
#print axioms Project.PilotEnvelope.minmax_enclosure
#check @Project.PilotEnvelope.finiteMax_translate
#print axioms Project.PilotEnvelope.finiteMax_translate
#check @Project.PilotEnvelope.finiteMin_translate
#print axioms Project.PilotEnvelope.finiteMin_translate
#check @Project.PilotEnvelope.minmax_lipschitz
#print axioms Project.PilotEnvelope.minmax_lipschitz
#check @Project.PilotEnvelope.rejection_requires_coverage_failure
#print axioms Project.PilotEnvelope.rejection_requires_coverage_failure
#check @Project.PilotEnvelope.moving_center_power_transfer
#print axioms Project.PilotEnvelope.moving_center_power_transfer
#check @Project.PilotEnvelope.coverage_exponential_constant
#print axioms Project.PilotEnvelope.coverage_exponential_constant
#check @Project.PilotEnvelope.count_exponential_constant
#print axioms Project.PilotEnvelope.count_exponential_constant
#check @Project.PilotEnvelope.label_exponential_constant
#print axioms Project.PilotEnvelope.label_exponential_constant
#check @Project.PilotEnvelope.coverage_error_constant
#print axioms Project.PilotEnvelope.coverage_error_constant
#check @Project.RetainedMoments.synthesis_pairing
#print axioms Project.RetainedMoments.synthesis_pairing
#check @Project.RetainedMoments.pairing_abs_le
#print axioms Project.RetainedMoments.pairing_abs_le
#check @Project.RetainedMoments.historical_rectangle
#print axioms Project.RetainedMoments.historical_rectangle
#check @Project.RetainedMoments.approximate_reconstruction_bound
#print axioms Project.RetainedMoments.approximate_reconstruction_bound
#check @Project.RetainedMoments.symmetric_ambiguity
#print axioms Project.RetainedMoments.symmetric_ambiguity
#check @Project.RetainedMoments.zero_moment_ambiguity
#print axioms Project.RetainedMoments.zero_moment_ambiguity
#check @Project.RetainedMoments.indistinguishable_decision_impossible
#print axioms Project.RetainedMoments.indistinguishable_decision_impossible
#check @Project.RetainedMoments.bernoulli_gain
#print axioms Project.RetainedMoments.bernoulli_gain
#check @Project.RetainedMoments.residual_witness_gain
#print axioms Project.RetainedMoments.residual_witness_gain
#check @Project.RetainedMoments.residual_witness_feasible
#print axioms Project.RetainedMoments.residual_witness_feasible
#check @Project.RetainedMoments.two_state_ambiguity_instance
#print axioms Project.RetainedMoments.two_state_ambiguity_instance
#check @Project.RetainedMoments.two_state_model_valid
#print axioms Project.RetainedMoments.two_state_model_valid
#check @Project.Structural.risk_den_pos
#print axioms Project.Structural.risk_den_pos
#check @Project.Structural.risk_nonneg
#print axioms Project.Structural.risk_nonneg
#check @Project.Structural.risk_pos
#print axioms Project.Structural.risk_pos
#check @Project.Structural.mixed_equals_deletion
#print axioms Project.Structural.mixed_equals_deletion
#check @Project.Structural.threshold_pos
#print axioms Project.Structural.threshold_pos
#check @Project.Structural.replacement_ratio_bound
#print axioms Project.Structural.replacement_ratio_bound
#check @Project.Structural.threshold_antitone
#print axioms Project.Structural.threshold_antitone
#check @Project.Structural.strict_replacement_trap
#print axioms Project.Structural.strict_replacement_trap
#check @Project.Structural.full_replacement_risk
#print axioms Project.Structural.full_replacement_risk
#check @Project.Structural.endpoint_increment
#print axioms Project.Structural.endpoint_increment
#check @Project.Structural.small_support_lower_bound
#print axioms Project.Structural.small_support_lower_bound
#check @Project.Structural.small_support_global_gap
#print axioms Project.Structural.small_support_global_gap
#check @Project.Structural.mixed_risk_pos
#print axioms Project.Structural.mixed_risk_pos
#check @Project.Structural.compact_risk_zero
#print axioms Project.Structural.compact_risk_zero
#check @Project.Structural.old_risk_zero
#print axioms Project.Structural.old_risk_zero
#check @Project.Structural.mixed_zero_iff
#print axioms Project.Structural.mixed_zero_iff
#check @Project.Structural.unique_global_counts
#print axioms Project.Structural.unique_global_counts
#check @Project.Structural.query_error_preserves_gap
#print axioms Project.Structural.query_error_preserves_gap
#check @Project.Structural.crosses_old_count
#print axioms Project.Structural.crosses_old_count
#check @Project.Structural.zero_risk_path_needs_union
#print axioms Project.Structural.zero_risk_path_needs_union
#check @Project.Structural.zero_risk_width_lower
#print axioms Project.Structural.zero_risk_width_lower
#check @Project.Structural.union_path_attains
#print axioms Project.Structural.union_path_attains
#check @Project.Structural.coefficient_cauchy
#print axioms Project.Structural.coefficient_cauchy
#check @Project.Structural.coefficient_energy_lower_bound
#print axioms Project.Structural.coefficient_energy_lower_bound
#check @Project.Structural.coefficient_energy_attained
#print axioms Project.Structural.coefficient_energy_attained
#check @Project.Structural.residualized_gram_minimum
#print axioms Project.Structural.residualized_gram_minimum
#check @Project.Paired.common_shift_gain
#print axioms Project.Paired.common_shift_gain
#check @Project.Paired.common_shift_order
#print axioms Project.Paired.common_shift_order
#check @Project.Paired.common_shift_statistic
#print axioms Project.Paired.common_shift_statistic
#check @Project.Paired.growth_statistic_interval
#print axioms Project.Paired.growth_statistic_interval
#check @Project.Paired.growth_gate_endpoints
#print axioms Project.Paired.growth_gate_endpoints
#check @Project.Paired.refit_or_discard_regret
#print axioms Project.Paired.refit_or_discard_regret
#check @Project.Paired.improving_incumbent_preserves_discard
#print axioms Project.Paired.improving_incumbent_preserves_discard
#check @Project.Paired.consecutive_lipschitz
#print axioms Project.Paired.consecutive_lipschitz
#check @Project.Paired.sum_real_indices
#print axioms Project.Paired.sum_real_indices
#check @Project.Paired.sum_increments
#print axioms Project.Paired.sum_increments
#check @Project.Paired.paired_secant_remainder
#print axioms Project.Paired.paired_secant_remainder
#check @Project.Paired.quadratic_secant_attains
#print axioms Project.Paired.quadratic_secant_attains
#check @Project.Paired.quadratic_second_difference
#print axioms Project.Paired.quadratic_second_difference
#check @Project.Paired.common_shift_mean_score
#print axioms Project.Paired.common_shift_mean_score
#check @Project.Paired.paired_interval_nonnegative
#print axioms Project.Paired.paired_interval_nonnegative
#check @Project.Paired.quadratic_prefix_curvature
#print axioms Project.Paired.quadratic_prefix_curvature
#check @Project.Paired.prefix_curvature_estimate_counterexample
#print axioms Project.Paired.prefix_curvature_estimate_counterexample
