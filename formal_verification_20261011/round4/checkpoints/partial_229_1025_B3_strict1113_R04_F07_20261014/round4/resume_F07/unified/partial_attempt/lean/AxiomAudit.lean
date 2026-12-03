import VerifyAll
set_option format.width 140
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
#check @Project.Optimizer.norm_bound_implies_coordinate
#print axioms Project.Optimizer.norm_bound_implies_coordinate
#check @Project.Optimizer.endpoint_radius_of_coordinate_clip
#print axioms Project.Optimizer.endpoint_radius_of_coordinate_clip
#check @Project.Optimizer.endpoint_radius
#print axioms Project.Optimizer.endpoint_radius
#check @Project.Optimizer.globallyClipped_norm
#print axioms Project.Optimizer.globallyClipped_norm
#check @Project.Optimizer.endpoint_radius_of_global_clip
#print axioms Project.Optimizer.endpoint_radius_of_global_clip
#check @Project.Optimizer.endpoint_zero
#print axioms Project.Optimizer.endpoint_zero
#check @Project.Optimizer.canonicalRadius_zero
#print axioms Project.Optimizer.canonicalRadius_zero
#check @Project.Optimizer.deletionSlice_valid
#print axioms Project.Optimizer.deletionSlice_valid
#check @Project.Optimizer.deletionSlice_removed_count
#print axioms Project.Optimizer.deletionSlice_removed_count
#check @Project.Optimizer.deletedComplement_card
#print axioms Project.Optimizer.deletedComplement_card
#check @Project.Optimizer.keepFromDeleted_image
#print axioms Project.Optimizer.keepFromDeleted_image
#check @Project.Optimizer.deletionSlice_tensor_state
#print axioms Project.Optimizer.deletionSlice_tensor_state
#check @Project.Optimizer.tensorLoss_eq_source
#print axioms Project.Optimizer.tensorLoss_eq_source
#check @Project.Optimizer.actual_adam_loss_enclosure
#print axioms Project.Optimizer.actual_adam_loss_enclosure
#check @Project.Optimizer.empiricalMean_mono
#print axioms Project.Optimizer.empiricalMean_mono
#check @Project.Optimizer.deletion_competitive_implies_threshold
#print axioms Project.Optimizer.deletion_competitive_implies_threshold
#check @Project.Optimizer.deletion_threshold_iff
#print axioms Project.Optimizer.deletion_threshold_iff
#check @Project.Optimizer.zero_deletion_threshold
#print axioms Project.Optimizer.zero_deletion_threshold
#check @Project.Optimizer.finite_adam_deletion_full
#print axioms Project.Optimizer.finite_adam_deletion_full
#check @Project.Optimizer.firstMoment_history
#print axioms Project.Optimizer.firstMoment_history
#check @Project.Optimizer.secondMoment_history
#print axioms Project.Optimizer.secondMoment_history
#check @Project.Optimizer.firstMoment_residual
#print axioms Project.Optimizer.firstMoment_residual
#check @Project.Optimizer.gradientNorm_add
#print axioms Project.Optimizer.gradientNorm_add
#check @Project.Optimizer.gradientNorm_reverse
#print axioms Project.Optimizer.gradientNorm_reverse
#check @Project.Optimizer.varianceHistory_norm
#print axioms Project.Optimizer.varianceHistory_norm
#check @Project.Optimizer.varianceHistory_residual
#print axioms Project.Optimizer.varianceHistory_residual
#check @Project.Optimizer.secondMoment_residual
#print axioms Project.Optimizer.secondMoment_residual
#check @Project.Optimizer.coupled_denominator_bounds
#print axioms Project.Optimizer.coupled_denominator_bounds
#check @Project.Optimizer.coupled_quotient_bound
#print axioms Project.Optimizer.coupled_quotient_bound
#check @Project.Optimizer.variableAdam_step_coupling
#print axioms Project.Optimizer.variableAdam_step_coupling
#check @Project.Optimizer.finite_displacement_upto
#print axioms Project.Optimizer.finite_displacement_upto
#check @Project.Optimizer.coupled_adam_full
#print axioms Project.Optimizer.coupled_adam_full
#check @Project.Optimizer.gradientNorm_scale
#print axioms Project.Optimizer.gradientNorm_scale
#check @Project.Optimizer.standardClip_eq_self
#print axioms Project.Optimizer.standardClip_eq_self
#check @Project.Optimizer.standardClip_norm
#print axioms Project.Optimizer.standardClip_norm
#check @Project.Optimizer.standardClip_coordinate
#print axioms Project.Optimizer.standardClip_coordinate
#check @Project.Optimizer.sharedCoordinateMap_contracts
#print axioms Project.Optimizer.sharedCoordinateMap_contracts
#check @Project.Optimizer.anchoredReplay_first
#print axioms Project.Optimizer.anchoredReplay_first
#check @Project.Optimizer.anchoredReplay_universal_residual
#print axioms Project.Optimizer.anchoredReplay_universal_residual
#check @Project.Optimizer.anchoredReplay_first_update
#print axioms Project.Optimizer.anchoredReplay_first_update
#check @Project.Optimizer.anchoredReplay_endpoint_bound
#print axioms Project.Optimizer.anchoredReplay_endpoint_bound
#check @Project.Optimizer.standardClip_source_formula
#print axioms Project.Optimizer.standardClip_source_formula
#check @Project.Optimizer.coupledStepRadius_zero
#print axioms Project.Optimizer.coupledStepRadius_zero
#check @Project.Optimizer.mapped_clipped_replay_full
#print axioms Project.Optimizer.mapped_clipped_replay_full
#check @Project.Optimizer.tanh_hasDerivAt
#print axioms Project.Optimizer.tanh_hasDerivAt
#check @Project.Optimizer.tanh_abs_sub_le
#print axioms Project.Optimizer.tanh_abs_sub_le
#check @Project.Optimizer.tanh_coupled_bounds
#print axioms Project.Optimizer.tanh_coupled_bounds
#check @Project.Optimizer.interval_absolute_bounds
#print axioms Project.Optimizer.interval_absolute_bounds
#check @Project.Optimizer.tanh_endpoint_bounds
#print axioms Project.Optimizer.tanh_endpoint_bounds
#check @Project.Optimizer.tanh_exact_radii_le_loose
#print axioms Project.Optimizer.tanh_exact_radii_le_loose
#check @Project.Optimizer.coupled_product_bound
#print axioms Project.Optimizer.coupled_product_bound
#check @Project.Optimizer.coupled_logit_bound
#print axioms Project.Optimizer.coupled_logit_bound
#check @Project.Optimizer.hiddenLogits_contrast
#print axioms Project.Optimizer.hiddenLogits_contrast
#check @Project.Optimizer.coupled_contrast_bound
#print axioms Project.Optimizer.coupled_contrast_bound
#check @Project.Optimizer.coupled_contrast_ce
#print axioms Project.Optimizer.coupled_contrast_ce
#check @Project.Optimizer.coupled_nonlinear_logit_error
#print axioms Project.Optimizer.coupled_nonlinear_logit_error
#check @Project.Optimizer.coupled_nonlinear_loss_full
#print axioms Project.Optimizer.coupled_nonlinear_loss_full
#check @Project.Optimizer.exact_endpoint_nonlinear_loss_full
#print axioms Project.Optimizer.exact_endpoint_nonlinear_loss_full
#check @Project.NeuralGradients.exp_sum_pos
#print axioms Project.NeuralGradients.exp_sum_pos
#check @Project.NeuralGradients.softmax_sum
#print axioms Project.NeuralGradients.softmax_sum
#check @Project.NeuralGradients.crossEntropy_hasDerivAt
#print axioms Project.NeuralGradients.crossEntropy_hasDerivAt
#check @Project.NeuralGradients.tanh_hasDerivAt
#print axioms Project.NeuralGradients.tanh_hasDerivAt
#check @Project.NeuralGradients.logits_hasDerivAt
#print axioms Project.NeuralGradients.logits_hasDerivAt
#check @Project.NeuralGradients.network_crossEntropy_hasDerivAt
#print axioms Project.NeuralGradients.network_crossEntropy_hasDerivAt
#check @Project.NeuralGradients.augmented_logits_eq
#print axioms Project.NeuralGradients.augmented_logits_eq
#check @Project.NeuralGradients.mean_sum_pairing
#print axioms Project.NeuralGradients.mean_sum_pairing
#check @Project.NeuralGradients.mean_double_sum_pairing
#print axioms Project.NeuralGradients.mean_double_sum_pairing
#check @Project.NeuralGradients.batchLoss_hasDerivAt
#print axioms Project.NeuralGradients.batchLoss_hasDerivAt
#check @Project.DuplicationGradients.duplicate_logits
#print axioms Project.DuplicationGradients.duplicate_logits
#check @Project.DuplicationGradients.duplicate_inputGradient
#print axioms Project.DuplicationGradients.duplicate_inputGradient
#check @Project.DuplicationGradients.duplicate_outputGradient
#print axioms Project.DuplicationGradients.duplicate_outputGradient
#check @Project.DuplicationGradients.duplicate_batchInputGradient
#print axioms Project.DuplicationGradients.duplicate_batchInputGradient
#check @Project.DuplicationGradients.duplicate_batchOutputGradient
#print axioms Project.DuplicationGradients.duplicate_batchOutputGradient
#check @Project.DuplicationGradients.duplicate_batchBiasGradient
#print axioms Project.DuplicationGradients.duplicate_batchBiasGradient
#check @Project.DuplicationGradients.repeated_weighted_squaredNorm
#print axioms Project.DuplicationGradients.repeated_weighted_squaredNorm
#check @Project.DuplicationGradients.repeated_ordinary_squaredNorm
#print axioms Project.DuplicationGradients.repeated_ordinary_squaredNorm
#check @Project.DuplicationGradients.duplication_gradient_clipping_identities
#print axioms Project.DuplicationGradients.duplication_gradient_clipping_identities
#check @Project.BirthStep.zero_birth_logits
#print axioms Project.BirthStep.zero_birth_logits
#check @Project.BirthStep.zero_birth_input_new
#print axioms Project.BirthStep.zero_birth_input_new
#check @Project.BirthStep.zero_birth_input_old
#print axioms Project.BirthStep.zero_birth_input_old
#check @Project.BirthStep.zero_birth_output_new
#print axioms Project.BirthStep.zero_birth_output_new
#check @Project.BirthStep.zero_birth_output_old
#print axioms Project.BirthStep.zero_birth_output_old
#check @Project.BirthStep.zero_birth_batch_input
#print axioms Project.BirthStep.zero_birth_batch_input
#check @Project.BirthStep.zero_birth_batch_output
#print axioms Project.BirthStep.zero_birth_batch_output
#check @Project.BirthStep.freshRatio_eq
#print axioms Project.BirthStep.freshRatio_eq
#check @Project.BirthStep.freshRatio_clipped
#print axioms Project.BirthStep.freshRatio_clipped
#check @Project.BirthStep.coefficient_upper
#print axioms Project.BirthStep.coefficient_upper
#check @Project.BirthStep.coefficient_lower
#print axioms Project.BirthStep.coefficient_lower
#check @Project.BirthStep.coefficient_nonneg
#print axioms Project.BirthStep.coefficient_nonneg
#check @Project.BirthStep.zero_birth_batch_input_old
#print axioms Project.BirthStep.zero_birth_batch_input_old
#check @Project.BirthStep.zero_birth_batch_output_old
#print axioms Project.BirthStep.zero_birth_batch_output_old
#check @Project.BirthStep.zero_birth_batch_bias
#print axioms Project.BirthStep.zero_birth_batch_bias
#check @Project.BirthStep.zero_birth_squaredNorm
#print axioms Project.BirthStep.zero_birth_squaredNorm
#check @Project.BirthStep.clipping_pos
#print axioms Project.BirthStep.clipping_pos
#check @Project.BirthStep.mul_phi
#print axioms Project.BirthStep.mul_phi
#check @Project.BirthStep.sum_append_direction
#print axioms Project.BirthStep.sum_append_direction
#check @Project.BirthStep.block_path_hasDerivAt
#print axioms Project.BirthStep.block_path_hasDerivAt
#check @Project.BirthStep.birth_loss_coefficient
#print axioms Project.BirthStep.birth_loss_coefficient
#check @Project.BirthStep.freshRatio_adamCoordinate
#print axioms Project.BirthStep.freshRatio_adamCoordinate
#check @Project.BirthStep.score_bounds
#print axioms Project.BirthStep.score_bounds
#check @Project.BirthStep.coefficient_limit
#print axioms Project.BirthStep.coefficient_limit
#check @Project.BirthStep.score_limit
#print axioms Project.BirthStep.score_limit
#check @Project.BirthStep.score_epsilon_limit
#print axioms Project.BirthStep.score_epsilon_limit
#check @Project.BirthStep.newborn_full_batch_first_step
#print axioms Project.BirthStep.newborn_full_batch_first_step
#check @Project.FrozenBirthLoss.zero_logits
#print axioms Project.FrozenBirthLoss.zero_logits
#check @Project.FrozenBirthLoss.zero_inputGradient
#print axioms Project.FrozenBirthLoss.zero_inputGradient
#check @Project.FrozenBirthLoss.mean_inputGradient
#print axioms Project.FrozenBirthLoss.mean_inputGradient
#check @Project.FrozenBirthLoss.fixed_logits_path_derivative
#print axioms Project.FrozenBirthLoss.fixed_logits_path_derivative
#check @Project.FrozenBirthLoss.fixed_logits_coefficient
#print axioms Project.FrozenBirthLoss.fixed_logits_coefficient
#check @Project.FrozenBirthLoss.zero_gradient_fresh_adam
#print axioms Project.FrozenBirthLoss.zero_gradient_fresh_adam
#check @Project.FrozenBirthLoss.zero_incoming_coordinate
#print axioms Project.FrozenBirthLoss.zero_incoming_coordinate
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
#check @Project.SoftmaxCurvature.mean_bounds
#print axioms Project.SoftmaxCurvature.mean_bounds
#check @Project.SoftmaxCurvature.variance_nonnegative
#print axioms Project.SoftmaxCurvature.variance_nonnegative
#check @Project.SoftmaxCurvature.variance_range_bound
#print axioms Project.SoftmaxCurvature.variance_range_bound
#check @Project.SoftmaxCurvature.mean_label_difference_bound
#print axioms Project.SoftmaxCurvature.mean_label_difference_bound
#check @Project.SoftmaxCurvature.softmax_nonnegative
#print axioms Project.SoftmaxCurvature.softmax_nonnegative
#check @Project.SoftmaxCurvature.softmax_linear_hasDerivAt
#print axioms Project.SoftmaxCurvature.softmax_linear_hasDerivAt
#check @Project.SoftmaxCurvature.mean_linear_hasDerivAt
#print axioms Project.SoftmaxCurvature.mean_linear_hasDerivAt
#check @Project.SoftmaxCurvature.loss_hasDerivAt
#print axioms Project.SoftmaxCurvature.loss_hasDerivAt
#check @Project.SoftmaxCurvature.loss_deriv
#print axioms Project.SoftmaxCurvature.loss_deriv
#check @Project.SoftmaxCurvature.loss_second_deriv
#print axioms Project.SoftmaxCurvature.loss_second_deriv
#check @Project.SoftmaxCurvature.directionalLoss_contDiff
#print axioms Project.SoftmaxCurvature.directionalLoss_contDiff
#check @Project.SoftmaxCurvature.tanh_contDiff
#print axioms Project.SoftmaxCurvature.tanh_contDiff
#check @Project.SoftmaxCurvature.tanh_slope_hasDerivAt
#print axioms Project.SoftmaxCurvature.tanh_slope_hasDerivAt
#check @Project.SoftmaxCurvature.tanh_second_bound
#print axioms Project.SoftmaxCurvature.tanh_second_bound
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
#check @Project.GeneralLossCurvature.bregman_curvature
#print axioms Project.GeneralLossCurvature.bregman_curvature
#check @Project.GeneralLossCurvature.mass_pos
#print axioms Project.GeneralLossCurvature.mass_pos
#check @Project.GeneralLossCurvature.centroid_mem_interval
#print axioms Project.GeneralLossCurvature.centroid_mem_interval
#check @Project.GeneralLossCurvature.cellDistortion_eq_bregman
#print axioms Project.GeneralLossCurvature.cellDistortion_eq_bregman
#check @Project.GeneralLossCurvature.cell_comparison
#print axioms Project.GeneralLossCurvature.cell_comparison
#check @Project.GeneralLossCurvature.partition_comparison
#print axioms Project.GeneralLossCurvature.partition_comparison
#check @Project.GeneralLossCurvature.fiberPartition_parts
#print axioms Project.GeneralLossCurvature.fiberPartition_parts
#check @Project.GeneralLossCurvature.fiberPartition_card
#print axioms Project.GeneralLossCurvature.fiberPartition_card
#check @Project.GeneralLossCurvature.fiberPartition_refines
#print axioms Project.GeneralLossCurvature.fiberPartition_refines
#check @Project.GeneralLossCurvature.canonicalLabel_surjective
#print axioms Project.GeneralLossCurvature.canonicalLabel_surjective
#check @Project.GeneralLossCurvature.canonicalPartition_card
#print axioms Project.GeneralLossCurvature.canonicalPartition_card
#check @Project.GeneralLossCurvature.canonicalPartition_refines
#print axioms Project.GeneralLossCurvature.canonicalPartition_refines
#check @Project.GeneralLossCurvature.finiteMin_mul
#print axioms Project.GeneralLossCurvature.finiteMin_mul
#check @Project.GeneralLossCurvature.finiteSup_mul
#print axioms Project.GeneralLossCurvature.finiteSup_mul
#check @Project.GeneralLossCurvature.optimum_comparison
#print axioms Project.GeneralLossCurvature.optimum_comparison
#check @Project.GeneralLossCurvature.normalized_cost_comparison
#print axioms Project.GeneralLossCurvature.normalized_cost_comparison
#check @Project.GeneralLossCurvature.hierarchy_comparison
#print axioms Project.GeneralLossCurvature.hierarchy_comparison
#check @Project.GeneralLossCurvature.squaredError_nonneg
#print axioms Project.GeneralLossCurvature.squaredError_nonneg
#check @Project.GeneralLossCurvature.bounded_curvature_full
#print axioms Project.GeneralLossCurvature.bounded_curvature_full
#check @Project.GeneralLossCurvature.one_cell_parts
#print axioms Project.GeneralLossCurvature.one_cell_parts
#check @Project.GeneralLossCurvature.quadratic_source_nonvacuous
#print axioms Project.GeneralLossCurvature.quadratic_source_nonvacuous
#check @Project.FrozenBirthRemainder.tanhLoss_hasDerivAt
#print axioms Project.FrozenBirthRemainder.tanhLoss_hasDerivAt
#check @Project.FrozenBirthRemainder.slope_hasDerivAt
#print axioms Project.FrozenBirthRemainder.slope_hasDerivAt
#check @Project.FrozenBirthRemainder.tanhLoss_deriv
#print axioms Project.FrozenBirthRemainder.tanhLoss_deriv
#check @Project.FrozenBirthRemainder.tanhLoss_second_deriv
#print axioms Project.FrozenBirthRemainder.tanhLoss_second_deriv
#check @Project.FrozenBirthRemainder.curvature_bound
#print axioms Project.FrozenBirthRemainder.curvature_bound
#check @Project.FrozenBirthRemainder.tanhLoss_contDiff
#print axioms Project.FrozenBirthRemainder.tanhLoss_contDiff
#check @Project.FrozenBirthRemainder.scalar_remainder
#print axioms Project.FrozenBirthRemainder.scalar_remainder
#check @Project.FrozenBirthRemainder.loss_eq_frozen
#print axioms Project.FrozenBirthRemainder.loss_eq_frozen
#check @Project.FrozenBirthRemainder.slope_zero
#print axioms Project.FrozenBirthRemainder.slope_zero
#check @Project.FrozenBirthRemainder.mean_slope_pairing
#print axioms Project.FrozenBirthRemainder.mean_slope_pairing
#check @Project.FrozenBirthRemainder.preAct_scaled
#print axioms Project.FrozenBirthRemainder.preAct_scaled
#check @Project.FrozenBirthRemainder.batch_remainder
#print axioms Project.FrozenBirthRemainder.batch_remainder
#check @Project.FrozenBirthRemainder.class_extrema_bounds
#print axioms Project.FrozenBirthRemainder.class_extrema_bounds
#check @Project.FrozenBirthRemainder.newborn_adam_remainder
#print axioms Project.FrozenBirthRemainder.newborn_adam_remainder
#check @Project.TanhSharpness.tanh_deriv_eq
#print axioms Project.TanhSharpness.tanh_deriv_eq
#check @Project.TanhSharpness.tanh_second_deriv_eq
#print axioms Project.TanhSharpness.tanh_second_deriv_eq
#check @Project.TanhSharpness.tanh_second_absolute_bound
#print axioms Project.TanhSharpness.tanh_second_absolute_bound
#check @Project.TanhSharpness.tanh_second_bound_attained
#print axioms Project.TanhSharpness.tanh_second_bound_attained
#check @Project.TanhSharpness.tanh_second_isGreatest
#print axioms Project.TanhSharpness.tanh_second_isGreatest
#check @Project.TanhSharpness.tanh_second_sup
#print axioms Project.TanhSharpness.tanh_second_sup
#check @Project.HessianRayleighBridge.hasDerivAt_affine_line
#print axioms Project.HessianRayleighBridge.hasDerivAt_affine_line
#check @Project.HessianRayleighBridge.second_deriv_affine_line
#print axioms Project.HessianRayleighBridge.second_deriv_affine_line
#check @Project.HessianRayleighBridge.symmetric_bilinear_norm_le
#print axioms Project.HessianRayleighBridge.symmetric_bilinear_norm_le
#check @Project.HessianRayleighBridge.hessian_norm_le_of_directional_second
#print axioms Project.HessianRayleighBridge.hessian_norm_le_of_directional_second
#check @Project.HessianRayleighBridge.hessian_norm_bound_on
#print axioms Project.HessianRayleighBridge.hessian_norm_bound_on
#check @Project.BirthGeneralRemainder.rankOneBilinear_apply
#print axioms Project.BirthGeneralRemainder.rankOneBilinear_apply
#check @Project.BirthGeneralRemainder.rankOneBilinear_norm
#print axioms Project.BirthGeneralRemainder.rankOneBilinear_norm
#check @Project.BirthGeneralRemainder.rankOne_operator_norm
#print axioms Project.BirthGeneralRemainder.rankOne_operator_norm
#check @Project.BirthGeneralRemainder.rankOneBilinear_operator
#print axioms Project.BirthGeneralRemainder.rankOneBilinear_operator
#check @Project.BirthGeneralRemainder.exampleLoss_hasFDerivAt
#print axioms Project.BirthGeneralRemainder.exampleLoss_hasFDerivAt
#check @Project.BirthGeneralRemainder.exampleLoss_fderiv
#print axioms Project.BirthGeneralRemainder.exampleLoss_fderiv
#check @Project.BirthGeneralRemainder.exampleLoss_fderiv_hasFDerivAt
#print axioms Project.BirthGeneralRemainder.exampleLoss_fderiv_hasFDerivAt
#check @Project.BirthGeneralRemainder.exampleLoss_hessian
#print axioms Project.BirthGeneralRemainder.exampleLoss_hessian
#check @Project.BirthGeneralRemainder.exampleLoss_hessian_apply
#print axioms Project.BirthGeneralRemainder.exampleLoss_hessian_apply
#check @Project.BirthGeneralRemainder.exampleLoss_hessian_norm
#print axioms Project.BirthGeneralRemainder.exampleLoss_hessian_norm
#check @Project.BirthGeneralRemainder.meanLoss_hasFDerivAt
#print axioms Project.BirthGeneralRemainder.meanLoss_hasFDerivAt
#check @Project.BirthGeneralRemainder.meanLoss_fderiv
#print axioms Project.BirthGeneralRemainder.meanLoss_fderiv
#check @Project.BirthGeneralRemainder.meanLoss_hessian
#print axioms Project.BirthGeneralRemainder.meanLoss_hessian
#check @Project.BirthGeneralRemainder.meanLoss_hessian_norm
#print axioms Project.BirthGeneralRemainder.meanLoss_hessian_norm
#check @Project.BirthGeneralRemainder.euclideanLoss_eq_mean
#print axioms Project.BirthGeneralRemainder.euclideanLoss_eq_mean
#check @Project.BirthGeneralRemainder.frozenLoss_hessian_norm
#print axioms Project.BirthGeneralRemainder.frozenLoss_hessian_norm
#check @Project.BirthGeneralRemainder.newborn_adam_full_B2
#print axioms Project.BirthGeneralRemainder.newborn_adam_full_B2
#check @Project.BirthSGDSpectral.gram_inner
#print axioms Project.BirthSGDSpectral.gram_inner
#check @Project.BirthSGDSpectral.quotient_bddAbove
#print axioms Project.BirthSGDSpectral.quotient_bddAbove
#check @Project.BirthSGDSpectral.coefficient_le_top
#print axioms Project.BirthSGDSpectral.coefficient_le_top
#check @Project.BirthSGDSpectral.top_is_eigenvalue
#print axioms Project.BirthSGDSpectral.top_is_eigenvalue
#check @Project.BirthSGDSpectral.eigenvalue_le_top
#print axioms Project.BirthSGDSpectral.eigenvalue_le_top
#check @Project.BirthSGDSpectral.top_direction_maximizes
#print axioms Project.BirthSGDSpectral.top_direction_maximizes
#check @Project.BirthSGDSpectral.exists_top_direction
#print axioms Project.BirthSGDSpectral.exists_top_direction
#check @Project.BirthSGDSpectral.newborn_sgd_derivative
#print axioms Project.BirthSGDSpectral.newborn_sgd_derivative
#check @Project.BirthSGDSpectral.coefficient_eq_norm
#print axioms Project.BirthSGDSpectral.coefficient_eq_norm
#check @Project.BirthSGDSpectral.gram_eq_transpose
#print axioms Project.BirthSGDSpectral.gram_eq_transpose
#check @Project.BirthSGDSpectral.matrix_top_direction_maximizes
#print axioms Project.BirthSGDSpectral.matrix_top_direction_maximizes
#check @Project.BirthSGDSpectral.single_newborn_sgd_derivative
#print axioms Project.BirthSGDSpectral.single_newborn_sgd_derivative
#check @Project.BirthSGDSpectral.source_sgd_spectral_maximum
#print axioms Project.BirthSGDSpectral.source_sgd_spectral_maximum
#check @Project.BirthSGDSpectral.fixed_logits_single_sgd_derivative
#print axioms Project.BirthSGDSpectral.fixed_logits_single_sgd_derivative
#check @Project.BirthSGDSpectral.fixed_logits_sgd_spectral_maximum
#print axioms Project.BirthSGDSpectral.fixed_logits_sgd_spectral_maximum
#check @Project.DuplicationConjugacy.rawGradient_embed
#print axioms Project.DuplicationConjugacy.rawGradient_embed
#check @Project.DuplicationConjugacy.norm_embedGradient
#print axioms Project.DuplicationConjugacy.norm_embedGradient
#check @Project.DuplicationConjugacy.clipping_embed
#print axioms Project.DuplicationConjugacy.clipping_embed
#check @Project.DuplicationConjugacy.nextSecond_nonnegative
#print axioms Project.DuplicationConjugacy.nextSecond_nonnegative
#check @Project.DuplicationConjugacy.denominator_positive
#print axioms Project.DuplicationConjugacy.denominator_positive
#check @Project.DuplicationConjugacy.inputCopy_first
#print axioms Project.DuplicationConjugacy.inputCopy_first
#check @Project.DuplicationConjugacy.inputCopy_second
#print axioms Project.DuplicationConjugacy.inputCopy_second
#check @Project.DuplicationConjugacy.inputCopy_denominator
#print axioms Project.DuplicationConjugacy.inputCopy_denominator
#check @Project.DuplicationConjugacy.coordinateStep_inputCopy
#print axioms Project.DuplicationConjugacy.coordinateStep_inputCopy
#check @Project.DuplicationConjugacy.coordinateStep_outputCopy
#print axioms Project.DuplicationConjugacy.coordinateStep_outputCopy
#check @Project.DuplicationConjugacy.positive_epsilon_denominators
#print axioms Project.DuplicationConjugacy.positive_epsilon_denominators
#check @Project.DuplicationConjugacy.applyGradient_embed
#print axioms Project.DuplicationConjugacy.applyGradient_embed
#check @Project.DuplicationConjugacy.update_embed
#print axioms Project.DuplicationConjugacy.update_embed
#check @Project.DuplicationConjugacy.applyGradient_variance
#print axioms Project.DuplicationConjugacy.applyGradient_variance
#check @Project.DuplicationConjugacy.embed_variance
#print axioms Project.DuplicationConjugacy.embed_variance
#check @Project.DuplicationConjugacy.train_variance
#print axioms Project.DuplicationConjugacy.train_variance
#check @Project.DuplicationConjugacy.embedded_denominators_positive
#print axioms Project.DuplicationConjugacy.embedded_denominators_positive
#check @Project.DuplicationConjugacy.finite_conjugacy_of_positive_denominators
#print axioms Project.DuplicationConjugacy.finite_conjugacy_of_positive_denominators
#check @Project.DuplicationConjugacy.inputCopy_injective
#print axioms Project.DuplicationConjugacy.inputCopy_injective
#check @Project.DuplicationConjugacy.outputCopy_injective
#print axioms Project.DuplicationConjugacy.outputCopy_injective
#check @Project.DuplicationConjugacy.embed_injective
#print axioms Project.DuplicationConjugacy.embed_injective
#check @Project.DuplicationConjugacy.embed_logits
#print axioms Project.DuplicationConjugacy.embed_logits
#check @Project.DuplicationConjugacy.embed_observations
#print axioms Project.DuplicationConjugacy.embed_observations
#check @Project.DuplicationConjugacy.finite_conjugacy
#print axioms Project.DuplicationConjugacy.finite_conjugacy
#check @Project.DuplicationConjugacy.finite_zero_epsilon_extension
#print axioms Project.DuplicationConjugacy.finite_zero_epsilon_extension
#check @Project.DuplicationConjugacy.finite_conjugacy_complete
#print axioms Project.DuplicationConjugacy.finite_conjugacy_complete
#check @Project.DuplicationConjugacy.duplication_conjugacy_full
#print axioms Project.DuplicationConjugacy.duplication_conjugacy_full
#check @Project.DuplicationConjugacy.norm_floor_conjugacy
#print axioms Project.DuplicationConjugacy.norm_floor_conjugacy
#check @Project.DuplicationConjugacy.local_bias_correction_positive
#print axioms Project.DuplicationConjugacy.local_bias_correction_positive
#check @Project.OrdinaryDuplicationWitness.tanh_positive
#print axioms Project.OrdinaryDuplicationWitness.tanh_positive
#check @Project.OrdinaryDuplicationWitness.hidden_bounds
#print axioms Project.OrdinaryDuplicationWitness.hidden_bounds
#check @Project.OrdinaryDuplicationWitness.residualSize_bounds
#print axioms Project.OrdinaryDuplicationWitness.residualSize_bounds
#check @Project.OrdinaryDuplicationWitness.incomingSize_bounds
#print axioms Project.OrdinaryDuplicationWitness.incomingSize_bounds
#check @Project.OrdinaryDuplicationWitness.fresh_parameter
#print axioms Project.OrdinaryDuplicationWitness.fresh_parameter
#check @Project.OrdinaryDuplicationWitness.fresh_denominator
#print axioms Project.OrdinaryDuplicationWitness.fresh_denominator
#check @Project.OrdinaryDuplicationWitness.fresh_step_negative
#print axioms Project.OrdinaryDuplicationWitness.fresh_step_negative
#check @Project.OrdinaryDuplicationWitness.fresh_step_positive
#print axioms Project.OrdinaryDuplicationWitness.fresh_step_positive
#check @Project.OrdinaryDuplicationWitness.signed_exp_sum
#print axioms Project.OrdinaryDuplicationWitness.signed_exp_sum
#check @Project.OrdinaryDuplicationWitness.signed_softmax_one
#print axioms Project.OrdinaryDuplicationWitness.signed_softmax_one
#check @Project.OrdinaryDuplicationWitness.signed_residual
#print axioms Project.OrdinaryDuplicationWitness.signed_residual
#check @Project.OrdinaryDuplicationWitness.initial_logits
#print axioms Project.OrdinaryDuplicationWitness.initial_logits
#check @Project.OrdinaryDuplicationWitness.initial_activation
#print axioms Project.OrdinaryDuplicationWitness.initial_activation
#check @Project.OrdinaryDuplicationWitness.initial_rawGradient
#print axioms Project.OrdinaryDuplicationWitness.initial_rawGradient
#check @Project.OrdinaryDuplicationWitness.duplicate_rawGradient
#print axioms Project.OrdinaryDuplicationWitness.duplicate_rawGradient
#check @Project.OrdinaryDuplicationWitness.gradient_sizes_below_one
#print axioms Project.OrdinaryDuplicationWitness.gradient_sizes_below_one
#check @Project.OrdinaryDuplicationWitness.ordinary_squared_norms
#print axioms Project.OrdinaryDuplicationWitness.ordinary_squared_norms
#check @Project.OrdinaryDuplicationWitness.ordinary_norms_below_five
#print axioms Project.OrdinaryDuplicationWitness.ordinary_norms_below_five
#check @Project.OrdinaryDuplicationWitness.clippedGradient_inactive
#print axioms Project.OrdinaryDuplicationWitness.clippedGradient_inactive
#check @Project.OrdinaryDuplicationWitness.clipping_inactive
#print axioms Project.OrdinaryDuplicationWitness.clipping_inactive
#check @Project.OrdinaryDuplicationWitness.all_gradients_nonzero
#print axioms Project.OrdinaryDuplicationWitness.all_gradients_nonzero
#check @Project.OrdinaryDuplicationWitness.inputCopy_fresh
#print axioms Project.OrdinaryDuplicationWitness.inputCopy_fresh
#check @Project.OrdinaryDuplicationWitness.outputCopy_fresh
#print axioms Project.OrdinaryDuplicationWitness.outputCopy_fresh
#check @Project.OrdinaryDuplicationWitness.original_parameters
#print axioms Project.OrdinaryDuplicationWitness.original_parameters
#check @Project.OrdinaryDuplicationWitness.duplicate_parameters
#print axioms Project.OrdinaryDuplicationWitness.duplicate_parameters
#check @Project.OrdinaryDuplicationWitness.positive_updated_denominators
#print axioms Project.OrdinaryDuplicationWitness.positive_updated_denominators
#check @Project.OrdinaryDuplicationWitness.symmetric_logits
#print axioms Project.OrdinaryDuplicationWitness.symmetric_logits
#check @Project.OrdinaryDuplicationWitness.updated_logits
#print axioms Project.OrdinaryDuplicationWitness.updated_logits
#check @Project.OrdinaryDuplicationWitness.exact_logit_departure
#print axioms Project.OrdinaryDuplicationWitness.exact_logit_departure
#check @Project.OrdinaryDuplicationWitness.signed_crossEntropy
#print axioms Project.OrdinaryDuplicationWitness.signed_crossEntropy
#check @Project.OrdinaryDuplicationWitness.binary_observation_strict
#print axioms Project.OrdinaryDuplicationWitness.binary_observation_strict
#check @Project.OrdinaryDuplicationWitness.singleton_evaluation
#print axioms Project.OrdinaryDuplicationWitness.singleton_evaluation
#check @Project.OrdinaryDuplicationWitness.probability_loss_departure
#print axioms Project.OrdinaryDuplicationWitness.probability_loss_departure
#check @Project.OrdinaryDuplicationWitness.ordinary_duplication_counterexample
#print axioms Project.OrdinaryDuplicationWitness.ordinary_duplication_counterexample
#check @Project.OrdinaryDuplicationWitness.finite_epsilon_incoming_obstruction
#print axioms Project.OrdinaryDuplicationWitness.finite_epsilon_incoming_obstruction
#check @Project.BirthWitnessGeometry.q₁_centered
#print axioms Project.BirthWitnessGeometry.q₁_centered
#check @Project.BirthWitnessGeometry.q₂_centered
#print axioms Project.BirthWitnessGeometry.q₂_centered
#check @Project.BirthWitnessGeometry.dot_symm
#print axioms Project.BirthWitnessGeometry.dot_symm
#check @Project.BirthWitnessGeometry.dot_linear_right
#print axioms Project.BirthWitnessGeometry.dot_linear_right
#check @Project.BirthWitnessGeometry.orthonormal
#print axioms Project.BirthWitnessGeometry.orthonormal
#check @Project.BirthWitnessGeometry.gradient_eq
#print axioms Project.BirthWitnessGeometry.gradient_eq
#check @Project.BirthWitnessGeometry.gradient_q₁
#print axioms Project.BirthWitnessGeometry.gradient_q₁
#check @Project.BirthWitnessGeometry.dot_vStar
#print axioms Project.BirthWitnessGeometry.dot_vStar
#check @Project.BirthWitnessGeometry.gradient_vStar
#print axioms Project.BirthWitnessGeometry.gradient_vStar
#check @Project.BirthWitnessGeometry.vStar_unit
#print axioms Project.BirthWitnessGeometry.vStar_unit
#check @Project.BirthWitnessGeometry.zero_softmax
#print axioms Project.BirthWitnessGeometry.zero_softmax
#check @Project.BirthWitnessGeometry.zero_residual
#print axioms Project.BirthWitnessGeometry.zero_residual
#check @Project.BirthWitnessGeometry.actual_moment
#print axioms Project.BirthWitnessGeometry.actual_moment
#check @Project.BirthWitnessGeometry.actual_incoming
#print axioms Project.BirthWitnessGeometry.actual_incoming
#check @Project.BirthWitnessGeometry.gradient_norms
#print axioms Project.BirthWitnessGeometry.gradient_norms
#check @Project.BirthWitnessGeometry.input_moment
#print axioms Project.BirthWitnessGeometry.input_moment
#check @Project.BirthWitnessGeometry.basis_expansion
#print axioms Project.BirthWitnessGeometry.basis_expansion
#check @Project.BirthWitnessGeometry.parseval
#print axioms Project.BirthWitnessGeometry.parseval
#check @Project.BirthWitnessGeometry.candidate_norms
#print axioms Project.BirthWitnessGeometry.candidate_norms
#check @Project.BirthWitnessModel.incoming_initial
#print axioms Project.BirthWitnessModel.incoming_initial
#check @Project.BirthWitnessModel.outgoing_initial
#print axioms Project.BirthWitnessModel.outgoing_initial
#check @Project.BirthWitnessModel.bias_initial
#print axioms Project.BirthWitnessModel.bias_initial
#check @Project.BirthWitnessModel.initial_logits
#print axioms Project.BirthWitnessModel.initial_logits
#check @Project.BirthWitnessModel.q₀_gradient
#print axioms Project.BirthWitnessModel.q₀_gradient
#check @Project.BirthWitnessModel.initial_rawGradient
#print axioms Project.BirthWitnessModel.initial_rawGradient
#check @Project.BirthWitnessModel.actual_gradient_norm
#print axioms Project.BirthWitnessModel.actual_gradient_norm
#check @Project.BirthWitnessModel.norms_below_five
#print axioms Project.BirthWitnessModel.norms_below_five
#check @Project.BirthWitnessModel.clipping_inactive
#print axioms Project.BirthWitnessModel.clipping_inactive
#check @Project.BirthWitnessModel.after_incoming
#print axioms Project.BirthWitnessModel.after_incoming
#check @Project.BirthWitnessModel.after_outgoing
#print axioms Project.BirthWitnessModel.after_outgoing
#check @Project.BirthWitnessModel.after_bias
#print axioms Project.BirthWitnessModel.after_bias
#check @Project.BirthWitnessModel.complete_step_loss
#print axioms Project.BirthWitnessModel.complete_step_loss
#check @Project.BirthWitnessModel.old_state_logits
#print axioms Project.BirthWitnessModel.old_state_logits
#check @Project.BirthWitnessModel.initial_extends_old
#print axioms Project.BirthWitnessModel.initial_extends_old
#check @Project.BirthWitnessModel.old_raw_gradient_zero
#print axioms Project.BirthWitnessModel.old_raw_gradient_zero
#check @Project.BirthWitnessModel.initial_coordinates
#print axioms Project.BirthWitnessModel.initial_coordinates
#check @Project.BirthWitnessModel.initial_variance
#print axioms Project.BirthWitnessModel.initial_variance
#check @Project.BirthWitnessModel.zero_old_and_outgoing_gradients
#print axioms Project.BirthWitnessModel.zero_old_and_outgoing_gradients
#check @Project.BirthWitnessModel.source_proposal_scale_one
#print axioms Project.BirthWitnessModel.source_proposal_scale_one
#check @Project.BirthWitnessModel.source_norm_floor_bounds
#print axioms Project.BirthWitnessModel.source_norm_floor_bounds
#check @Project.BirthWitnessModel.source_floor_factor_one
#print axioms Project.BirthWitnessModel.source_floor_factor_one
#check @Project.BirthWitnessModel.source_clipping_inactive
#print axioms Project.BirthWitnessModel.source_clipping_inactive
#check @Project.BirthWitnessModel.floor_after_eq_after
#print axioms Project.BirthWitnessModel.floor_after_eq_after
#check @Project.BirthWitnessModel.after_full_state
#print axioms Project.BirthWitnessModel.after_full_state
#check @Project.BirthWitnessModel.after_ages_and_clock
#print axioms Project.BirthWitnessModel.after_ages_and_clock
#check @Project.BirthWitnessModel.initial_evaluationCE
#print axioms Project.BirthWitnessModel.initial_evaluationCE
#check @Project.BirthWitnessBounds.width_values
#print axioms Project.BirthWitnessBounds.width_values
#check @Project.BirthWitnessBounds.width_squares
#print axioms Project.BirthWitnessBounds.width_squares
#check @Project.BirthWitnessBounds.width_positive
#print axioms Project.BirthWitnessBounds.width_positive
#check @Project.BirthWitnessBounds.candidate_intervals
#print axioms Project.BirthWitnessBounds.candidate_intervals
#check @Project.BirthWitnessBounds.curvature_bounds
#print axioms Project.BirthWitnessBounds.curvature_bounds
#check @Project.BirthWitnessBounds.l1_gradients
#print axioms Project.BirthWitnessBounds.l1_gradients
#check @Project.BirthWitnessBounds.epsilon_score_gap_lower
#print axioms Project.BirthWitnessBounds.epsilon_score_gap_lower
#check @Project.BirthWitnessBounds.positive_epsilon_score_gap
#print axioms Project.BirthWitnessBounds.positive_epsilon_score_gap
#check @Project.BirthWitnessBounds.phi_square_le_one
#print axioms Project.BirthWitnessBounds.phi_square_le_one
#check @Project.BirthWitnessBounds.update_norms
#print axioms Project.BirthWitnessBounds.update_norms
#check @Project.BirthWitnessBounds.initial_loss
#print axioms Project.BirthWitnessBounds.initial_loss
#check @Project.BirthWitnessBounds.actual_remainder
#print axioms Project.BirthWitnessBounds.actual_remainder
#check @Project.BirthWitnessBounds.combined_remainder_strict
#print axioms Project.BirthWitnessBounds.combined_remainder_strict
#check @Project.BirthWitnessBounds.frozen_loss_gap
#print axioms Project.BirthWitnessBounds.frozen_loss_gap
#check @Project.BirthWitnessBounds.complete_ordinary_adam_loss_gap
#print axioms Project.BirthWitnessBounds.complete_ordinary_adam_loss_gap
#check @Project.BirthWitnessBounds.class_range_eq_width
#print axioms Project.BirthWitnessBounds.class_range_eq_width
#check @Project.BirthWitnessBounds.class_range_values
#print axioms Project.BirthWitnessBounds.class_range_values
#check @Project.BirthWitnessBounds.curvature_exact
#print axioms Project.BirthWitnessBounds.curvature_exact
#check @Project.BirthWitnessBounds.source_hyperparameters
#print axioms Project.BirthWitnessBounds.source_hyperparameters
#check @Project.BirthWitnessBounds.source_denominators_positive
#print axioms Project.BirthWitnessBounds.source_denominators_positive
#check @Project.BirthWitnessBounds.source_complete_step_loss
#print axioms Project.BirthWitnessBounds.source_complete_step_loss
#check @Project.BirthWitnessBounds.source_adam_strict_CE_gap
#print axioms Project.BirthWitnessBounds.source_adam_strict_CE_gap
#check @Project.BirthWitnessSpectral.gram_formula
#print axioms Project.BirthWitnessSpectral.gram_formula
#check @Project.BirthWitnessSpectral.gram_basis
#print axioms Project.BirthWitnessSpectral.gram_basis
#check @Project.BirthWitnessSpectral.gram_projections
#print axioms Project.BirthWitnessSpectral.gram_projections
#check @Project.BirthWitnessSpectral.gram_eigenvalues
#print axioms Project.BirthWitnessSpectral.gram_eigenvalues
#check @Project.BirthWitnessSpectral.singular_values
#print axioms Project.BirthWitnessSpectral.singular_values
#check @Project.BirthWitnessSpectral.gradient_norm_formula
#print axioms Project.BirthWitnessSpectral.gradient_norm_formula
#check @Project.BirthWitnessSpectral.gradient_norm_max
#print axioms Project.BirthWitnessSpectral.gradient_norm_max
#check @Project.BirthWitnessSpectral.unique_top_direction
#print axioms Project.BirthWitnessSpectral.unique_top_direction
#check @Project.BirthWitnessSpectral.source_proposal_eq
#print axioms Project.BirthWitnessSpectral.source_proposal_eq
#check @Project.BirthWitnessSpectral.source_left_gram_eq
#print axioms Project.BirthWitnessSpectral.source_left_gram_eq
#check @Project.BirthWitnessSpectral.source_left_gram_singular_squares
#print axioms Project.BirthWitnessSpectral.source_left_gram_singular_squares
#check @Project.BirthWitnessSpectral.actual_gram
#print axioms Project.BirthWitnessSpectral.actual_gram
#check @Project.BirthWitnessSpectral.gram_energy
#print axioms Project.BirthWitnessSpectral.gram_energy
#check @Project.BirthWitnessSpectral.unit_top_gram_direction
#print axioms Project.BirthWitnessSpectral.unit_top_gram_direction
#check @Project.BirthWitnessSpectral.source_positive_singular_values
#print axioms Project.BirthWitnessSpectral.source_positive_singular_values
#check @Project.BirthWitnessSpectral.source_unique_top_direction
#print axioms Project.BirthWitnessSpectral.source_unique_top_direction
#check @Project.BirthWitnessSpectral.l1_formula
#print axioms Project.BirthWitnessSpectral.l1_formula
#check @Project.BirthWitnessSpectral.l1_unit_ball_bound
#print axioms Project.BirthWitnessSpectral.l1_unit_ball_bound
#check @Project.BirthWitnessSpectral.l1_vStar
#print axioms Project.BirthWitnessSpectral.l1_vStar
#check @Project.BirthWitnessSpectral.l1_unit_ball_optimum
#print axioms Project.BirthWitnessSpectral.l1_unit_ball_optimum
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
#check @Project.EndpointSelection.average_sub
#print axioms Project.EndpointSelection.average_sub
#check @Project.EndpointSelection.average_mono
#print axioms Project.EndpointSelection.average_mono
#check @Project.EndpointSelection.centered_sub
#print axioms Project.EndpointSelection.centered_sub
#check @Project.EndpointSelection.centered_norm_sq
#print axioms Project.EndpointSelection.centered_norm_sq
#check @Project.EndpointSelection.centered_contraction
#print axioms Project.EndpointSelection.centered_contraction
#check @Project.EndpointSelection.standardError_source_formula
#print axioms Project.EndpointSelection.standardError_source_formula
#check @Project.EndpointSelection.standardError_nonneg
#print axioms Project.EndpointSelection.standardError_nonneg
#check @Project.EndpointSelection.standardError_lipschitz
#print axioms Project.EndpointSelection.standardError_lipschitz
#check @Project.EndpointSelection.interval_coordinate_error
#print axioms Project.EndpointSelection.interval_coordinate_error
#check @Project.EndpointSelection.interval_standardError_error
#print axioms Project.EndpointSelection.interval_standardError_error
#check @Project.EndpointSelection.endpoint_eligibility_intervals
#print axioms Project.EndpointSelection.endpoint_eligibility_intervals
#check @Project.EndpointSelection.refit_or_discard_full
#print axioms Project.EndpointSelection.refit_or_discard_full
#check @Project.EndpointSelection.source_controller_regret
#print axioms Project.EndpointSelection.source_controller_regret
#check @Project.LogMoment.auxiliary_nonnegative
#print axioms Project.LogMoment.auxiliary_nonnegative
#check @Project.LogMoment.entropy_gap_nonnegative
#print axioms Project.LogMoment.entropy_gap_nonnegative
#check @Project.LogMoment.scalar_logarithmic_moment
#print axioms Project.LogMoment.scalar_logarithmic_moment
#check @Project.EntropyPerturbation.energy_nonneg
#print axioms Project.EntropyPerturbation.energy_nonneg
#check @Project.EntropyPerturbation.energy_pos
#print axioms Project.EntropyPerturbation.energy_pos
#check @Project.EntropyPerturbation.continuous_energy
#print axioms Project.EntropyPerturbation.continuous_energy
#check @Project.EntropyPerturbation.continuous_entropy
#print axioms Project.EntropyPerturbation.continuous_entropy
#check @Project.EntropyPerturbation.continuous_rootEntropy
#print axioms Project.EntropyPerturbation.continuous_rootEntropy
#check @Project.EntropyPerturbation.energy_zero
#print axioms Project.EntropyPerturbation.energy_zero
#check @Project.EntropyPerturbation.entropy_zero
#print axioms Project.EntropyPerturbation.entropy_zero
#check @Project.EntropyPerturbation.rootEntropy_zero
#print axioms Project.EntropyPerturbation.rootEntropy_zero
#check @Project.EntropyPerturbation.entropy_normalized
#print axioms Project.EntropyPerturbation.entropy_normalized
#check @Project.EntropyPerturbation.normalized_mean
#print axioms Project.EntropyPerturbation.normalized_mean
#check @Project.EntropyPerturbation.entropy_nonneg_of_energy_pos
#print axioms Project.EntropyPerturbation.entropy_nonneg_of_energy_pos
#check @Project.EntropyPerturbation.entropy_nonneg
#print axioms Project.EntropyPerturbation.entropy_nonneg
#check @Project.EntropyPerturbation.logarithmic_second_moment
#print axioms Project.EntropyPerturbation.logarithmic_second_moment
#check @Project.EntropyPerturbation.logPairing_sq_le
#print axioms Project.EntropyPerturbation.logPairing_sq_le
#check @Project.EntropyPerturbation.logPairing_regularized_bound
#print axioms Project.EntropyPerturbation.logPairing_regularized_bound
#check @Project.EntropyPerturbation.hasDerivAt_entropy_path
#print axioms Project.EntropyPerturbation.hasDerivAt_entropy_path
#check @Project.EntropyPerturbation.regularized_lipschitz_positive
#print axioms Project.EntropyPerturbation.regularized_lipschitz_positive
#check @Project.EntropyPerturbation.lipschitz_positive
#print axioms Project.EntropyPerturbation.lipschitz_positive
#check @Project.EntropyPerturbation.lipschitz_nonnegative_lower_bound
#print axioms Project.EntropyPerturbation.lipschitz_nonnegative_lower_bound
#check @Project.EntropyPerturbation.energy_eq_zero_iff
#print axioms Project.EntropyPerturbation.energy_eq_zero_iff
#check @Project.EntropyPerturbation.entropy_source_formula
#print axioms Project.EntropyPerturbation.entropy_source_formula
#check @Project.EntropyPerturbation.square_root_entropy_perturbation
#print axioms Project.EntropyPerturbation.square_root_entropy_perturbation
#check @Project.Errata.external_square_bound_false
#print axioms Project.Errata.external_square_bound_false
#check @Project.Errata.corrected_square_bound
#print axioms Project.Errata.corrected_square_bound
#check @Project.Errata.bounded_amplitude_not_normalized
#print axioms Project.Errata.bounded_amplitude_not_normalized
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
#check @Project.FiniteKLDistortion.scalar_hellinger
#print axioms Project.FiniteKLDistortion.scalar_hellinger
#check @Project.FiniteKLDistortion.scalar_kl_hellinger
#print axioms Project.FiniteKLDistortion.scalar_kl_hellinger
#check @Project.FiniteKLDistortion.kl_ge_hellinger
#print axioms Project.FiniteKLDistortion.kl_ge_hellinger
#check @Project.FiniteKLDistortion.kl_nonnegative
#print axioms Project.FiniteKLDistortion.kl_nonnegative
#check @Project.FiniteKLDistortion.kl_expansion
#print axioms Project.FiniteKLDistortion.kl_expansion
#check @Project.FiniteKLDistortion.mass_pos
#print axioms Project.FiniteKLDistortion.mass_pos
#check @Project.FiniteKLDistortion.centroid_nonnegative
#print axioms Project.FiniteKLDistortion.centroid_nonnegative
#check @Project.FiniteKLDistortion.centroid_isDistribution
#print axioms Project.FiniteKLDistortion.centroid_isDistribution
#check @Project.FiniteKLDistortion.centroid_dominates_member
#print axioms Project.FiniteKLDistortion.centroid_dominates_member
#check @Project.FiniteKLDistortion.centroid_dominated
#print axioms Project.FiniteKLDistortion.centroid_dominated
#check @Project.FiniteKLDistortion.centroid_mass
#print axioms Project.FiniteKLDistortion.centroid_mass
#check @Project.FiniteKLDistortion.centroid_identity
#print axioms Project.FiniteKLDistortion.centroid_identity
#check @Project.FiniteKLDistortion.kl_self
#print axioms Project.FiniteKLDistortion.kl_self
#check @Project.FiniteKLDistortion.cellDistortion_eq_kl
#print axioms Project.FiniteKLDistortion.cellDistortion_eq_kl
#check @Project.FiniteKLDistortion.cellDistortion_nonnegative
#print axioms Project.FiniteKLDistortion.cellDistortion_nonnegative
#check @Project.FiniteKLDistortion.centroid_minimizes
#print axioms Project.FiniteKLDistortion.centroid_minimizes
#check @Project.FiniteKLDistortion.normalizedWeights_sum
#print axioms Project.FiniteKLDistortion.normalizedWeights_sum
#check @Project.FiniteKLDistortion.labelDistortion_eq_entropy
#print axioms Project.FiniteKLDistortion.labelDistortion_eq_entropy
#check @Project.FiniteKLDistortion.labelDistortion_nonnegative
#print axioms Project.FiniteKLDistortion.labelDistortion_nonnegative
#check @Project.FiniteKLDistortion.mass_le_one
#print axioms Project.FiniteKLDistortion.mass_le_one
#check @Project.FiniteKLDistortion.normalizedWeights_lower_bound
#print axioms Project.FiniteKLDistortion.normalizedWeights_lower_bound
#check @Project.FiniteKLDistortion.label_root_perturbation
#print axioms Project.FiniteKLDistortion.label_root_perturbation
#check @Project.FiniteKLDistortion.root_sum_triangle
#print axioms Project.FiniteKLDistortion.root_sum_triangle
#check @Project.FiniteKLDistortion.cell_root_perturbation
#print axioms Project.FiniteKLDistortion.cell_root_perturbation
#check @Project.FiniteKLDistortion.hellinger_self
#print axioms Project.FiniteKLDistortion.hellinger_self
#check @Project.FiniteKLDistortion.cellDistortion_empty
#print axioms Project.FiniteKLDistortion.cellDistortion_empty
#check @Project.FiniteKLDistortion.cellDistortion_singleton
#print axioms Project.FiniteKLDistortion.cellDistortion_singleton
#check @Project.FiniteKLDistortion.cellDistortion_mono
#print axioms Project.FiniteKLDistortion.cellDistortion_mono
#check @Project.FiniteKLDistortion.replacePosterior_at
#print axioms Project.FiniteKLDistortion.replacePosterior_at
#check @Project.FiniteKLDistortion.replacePosterior_ne
#print axioms Project.FiniteKLDistortion.replacePosterior_ne
#check @Project.FiniteKLDistortion.replacePosterior_isDistribution
#print axioms Project.FiniteKLDistortion.replacePosterior_isDistribution
#check @Project.FiniteKLDistortion.replacement_root_perturbation
#print axioms Project.FiniteKLDistortion.replacement_root_perturbation
#check @Project.FiniteKLDistortion.weighted_square_lower_bound
#print axioms Project.FiniteKLDistortion.weighted_square_lower_bound
#check @Project.FiniteKLDistortion.pair_hellinger_lower_bound
#print axioms Project.FiniteKLDistortion.pair_hellinger_lower_bound
#check @Project.FiniteKLDistortion.smaller_weight_hellinger_bound
#print axioms Project.FiniteKLDistortion.smaller_weight_hellinger_bound
#check @Project.FiniteKLDistortion.artificial_cell_bound
#print axioms Project.FiniteKLDistortion.artificial_cell_bound
#check @Project.FiniteKLDistortion.enlarged_cell_bound
#print axioms Project.FiniteKLDistortion.enlarged_cell_bound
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
#check @Project.FourStatePartitions.pairPartition_parts
#print axioms Project.FourStatePartitions.pairPartition_parts
#check @Project.FourStatePartitions.pairPartition_card
#print axioms Project.FourStatePartitions.pairPartition_card
#check @Project.FourStatePartitions.pair_refines_iff
#print axioms Project.FourStatePartitions.pair_refines_iff
#check @Project.FourStatePartitions.eq_of_refines_card
#print axioms Project.FourStatePartitions.eq_of_refines_card
#check @Project.FourStatePartitions.exists_same_part
#print axioms Project.FourStatePartitions.exists_same_part
#check @Project.FourStatePartitions.three_cells_are_pair
#print axioms Project.FourStatePartitions.three_cells_are_pair
#check @Project.FourStatePartitions.two_has_three_refinement
#print axioms Project.FourStatePartitions.two_has_three_refinement
#check @Project.FourStatePartitions.top_card
#print axioms Project.FourStatePartitions.top_card
#check @Project.FourStatePartitions.complete_from_middle
#print axioms Project.FourStatePartitions.complete_from_middle
#check @Project.FourStatePartitions.two_parts_eq
#print axioms Project.FourStatePartitions.two_parts_eq
#check @Project.FourStatePartitions.cutPartition_parts
#print axioms Project.FourStatePartitions.cutPartition_parts
#check @Project.FourStatePartitions.cutPartition_card
#print axioms Project.FourStatePartitions.cutPartition_card
#check @Project.FourStatePartitions.regroup_exists
#print axioms Project.FourStatePartitions.regroup_exists
#check @Project.SourceMassHierarchy.partition_sum
#print axioms Project.SourceMassHierarchy.partition_sum
#check @Project.SourceMassHierarchy.distribution_le_one
#print axioms Project.SourceMassHierarchy.distribution_le_one
#check @Project.SourceMassHierarchy.entropy_nonnegative
#print axioms Project.SourceMassHierarchy.entropy_nonnegative
#check @Project.SourceMassHierarchy.baseline_nonnegative
#print axioms Project.SourceMassHierarchy.baseline_nonnegative
#check @Project.SourceMassHierarchy.distortion_nonnegative
#print axioms Project.SourceMassHierarchy.distortion_nonnegative
#check @Project.SourceMassHierarchy.totalRisk_eq_baseline_add_distortion
#print axioms Project.SourceMassHierarchy.totalRisk_eq_baseline_add_distortion
#check @Project.SourceMassHierarchy.flatOptimum_le
#print axioms Project.SourceMassHierarchy.flatOptimum_le
#check @Project.SourceMassHierarchy.flatOptimum_attained
#print axioms Project.SourceMassHierarchy.flatOptimum_attained
#check @Project.SourceMassHierarchy.flatOptimum_nonnegative
#print axioms Project.SourceMassHierarchy.flatOptimum_nonnegative
#check @Project.SourceMassHierarchy.flatTotalOptimum_eq
#print axioms Project.SourceMassHierarchy.flatTotalOptimum_eq
#check @Project.SourceMassHierarchy.distortion_eq_pointwise
#print axioms Project.SourceMassHierarchy.distortion_eq_pointwise
#check @Project.SourceMassHierarchy.distortion_refinement_mono
#print axioms Project.SourceMassHierarchy.distortion_refinement_mono
#check @Project.SourceMassHierarchy.massFactor_ge_two
#print axioms Project.SourceMassHierarchy.massFactor_ge_two
#check @Project.SourceMassHierarchy.source_gamma_le_one
#print axioms Project.SourceMassHierarchy.source_gamma_le_one
#check @Project.SourceMassHierarchy.distortion_le_whole_cell
#print axioms Project.SourceMassHierarchy.distortion_le_whole_cell
#check @Project.SourceMassHierarchy.choose_two_candidates
#print axioms Project.SourceMassHierarchy.choose_two_candidates
#check @Project.SourceMassHierarchy.totalRisk_bound_of_distortion
#print axioms Project.SourceMassHierarchy.totalRisk_bound_of_distortion
#check @Project.SourceMassHierarchy.distortion_two_parts
#print axioms Project.SourceMassHierarchy.distortion_two_parts
#check @Project.SourceMassHierarchy.distortion_pair_parts
#print axioms Project.SourceMassHierarchy.distortion_pair_parts
#check @Project.SourceMassHierarchy.regrouping_scalar_bound
#print axioms Project.SourceMassHierarchy.regrouping_scalar_bound
#check @Project.SourceMassHierarchy.regrouping_distortion_bound
#print axioms Project.SourceMassHierarchy.regrouping_distortion_bound
#check @Project.SourceMassHierarchy.minimum_pair_exists
#print axioms Project.SourceMassHierarchy.minimum_pair_exists
#check @Project.SourceMassHierarchy.source_mass_distortion_hierarchy
#print axioms Project.SourceMassHierarchy.source_mass_distortion_hierarchy
#check @Project.SourceMassHierarchy.source_mass_bound
#print axioms Project.SourceMassHierarchy.source_mass_bound
#check @Project.RareSourceFamily.bernoulli_isDistribution
#print axioms Project.RareSourceFamily.bernoulli_isDistribution
#check @Project.RareSourceFamily.bernoulli_entropy
#print axioms Project.RareSourceFamily.bernoulli_entropy
#check @Project.RareSourceFamily.cell_entropy_identity
#print axioms Project.RareSourceFamily.cell_entropy_identity
#check @Project.RareSourceFamily.bernoulli_centroid
#print axioms Project.RareSourceFamily.bernoulli_centroid
#check @Project.RareSourceFamily.binary_cell_distortion
#print axioms Project.RareSourceFamily.binary_cell_distortion
#check @Project.RareSourceFamily.weights_sum
#print axioms Project.RareSourceFamily.weights_sum
#check @Project.RareSourceFamily.weights_positive
#print axioms Project.RareSourceFamily.weights_positive
#check @Project.RareSourceFamily.posteriors_isDistribution
#print axioms Project.RareSourceFamily.posteriors_isDistribution
#check @Project.RareSourceFamily.posterior_full_support
#print axioms Project.RareSourceFamily.posterior_full_support
#check @Project.RareSourceFamily.sourceWeights_sum
#print axioms Project.RareSourceFamily.sourceWeights_sum
#check @Project.RareSourceFamily.source_baseline
#print axioms Project.RareSourceFamily.source_baseline
#check @Project.RareSourceFamily.source_label_marginal
#print axioms Project.RareSourceFamily.source_label_marginal
#check @Project.RareSourceFamily.cell_pair
#print axioms Project.RareSourceFamily.cell_pair
#check @Project.RareSourceFamily.merge_comm
#print axioms Project.RareSourceFamily.merge_comm
#check @Project.RareSourceFamily.merge_complement
#print axioms Project.RareSourceFamily.merge_complement
#check @Project.RareSourceFamily.symmetric_merge
#print axioms Project.RareSourceFamily.symmetric_merge
#check @Project.RareSourceFamily.pair_near_left
#print axioms Project.RareSourceFamily.pair_near_left
#check @Project.RareSourceFamily.pair_near_right
#print axioms Project.RareSourceFamily.pair_near_right
#check @Project.RareSourceFamily.pair_far_left
#print axioms Project.RareSourceFamily.pair_far_left
#check @Project.RareSourceFamily.pair_far_right
#print axioms Project.RareSourceFamily.pair_far_right
#check @Project.RareSourceFamily.pair_rare
#print axioms Project.RareSourceFamily.pair_rare
#check @Project.RareSourceFamily.pair_anchors
#print axioms Project.RareSourceFamily.pair_anchors
#check @Project.RareSourceFamily.family_valid_for_large_parameter
#print axioms Project.RareSourceFamily.family_valid_for_large_parameter
#check @Project.RareSourceFamily.rare_mass_is_actual_minimum
#print axioms Project.RareSourceFamily.rare_mass_is_actual_minimum
#check @Project.RareSourceFamily.binary_entropy_remainder
#print axioms Project.RareSourceFamily.binary_entropy_remainder
#check @Project.RareSourceFamily.mass_entropy_remainder
#print axioms Project.RareSourceFamily.mass_entropy_remainder
#check @Project.RareSourceFamily.three_cell_cost_classification
#print axioms Project.RareSourceFamily.three_cell_cost_classification
#check @Project.RareSourceFamily.flat_three_eq_rare
#print axioms Project.RareSourceFamily.flat_three_eq_rare
#check @Project.RareSourceFamily.rareWeight_tendsto
#print axioms Project.RareSourceFamily.rareWeight_tendsto
#check @Project.RareSourceFamily.noise_tendsto
#print axioms Project.RareSourceFamily.noise_tendsto
#check @Project.RareSourceFamily.interior_tendsto
#print axioms Project.RareSourceFamily.interior_tendsto
#check @Project.RareSourceFamily.anchorWeight_tendsto
#print axioms Project.RareSourceFamily.anchorWeight_tendsto
#check @Project.RareSourceFamily.rareCost_over_mass_tendsto
#print axioms Project.RareSourceFamily.rareCost_over_mass_tendsto
#check @Project.RareSourceFamily.anchorCost_tendsto
#print axioms Project.RareSourceFamily.anchorCost_tendsto
#check @Project.RareSourceFamily.noise_entropy_over_mass_tendsto
#print axioms Project.RareSourceFamily.noise_entropy_over_mass_tendsto
#check @Project.RareSourceFamily.baseline_over_mass_tendsto
#print axioms Project.RareSourceFamily.baseline_over_mass_tendsto
#check @Project.RareSourceFamily.twoCellRepresentatives_card
#print axioms Project.RareSourceFamily.twoCellRepresentatives_card
#check @Project.RareSourceFamily.representative_complete
#print axioms Project.RareSourceFamily.representative_complete
#check @Project.RareSourceFamily.two_cells_are_canonical_cuts
#print axioms Project.RareSourceFamily.two_cells_are_canonical_cuts
#check @Project.RareSourceFamily.cell_triple
#print axioms Project.RareSourceFamily.cell_triple
#check @Project.RareSourceFamily.tripleMerge_complement
#print axioms Project.RareSourceFamily.tripleMerge_complement
#check @Project.RareSourceFamily.tripleMerge_rotate
#print axioms Project.RareSourceFamily.tripleMerge_rotate
#check @Project.RareSourceFamily.tripleMerge_swap
#print axioms Project.RareSourceFamily.tripleMerge_swap
#check @Project.RareSourceFamily.triple_one_anchor_algebra
#print axioms Project.RareSourceFamily.triple_one_anchor_algebra
#check @Project.RareSourceFamily.triple_two_anchors_algebra
#print axioms Project.RareSourceFamily.triple_two_anchors_algebra
#check @Project.RareSourceFamily.triple_one_anchor_left
#print axioms Project.RareSourceFamily.triple_one_anchor_left
#check @Project.RareSourceFamily.triple_one_anchor_right
#print axioms Project.RareSourceFamily.triple_one_anchor_right
#check @Project.RareSourceFamily.triple_two_anchors_left
#print axioms Project.RareSourceFamily.triple_two_anchors_left
#check @Project.RareSourceFamily.triple_two_anchors_right
#print axioms Project.RareSourceFamily.triple_two_anchors_right
#check @Project.RareSourcePartitions.twoRepresentative_nonempty
#print axioms Project.RareSourcePartitions.twoRepresentative_nonempty
#check @Project.RareSourcePartitions.twoRepresentative_complement_nonempty
#print axioms Project.RareSourcePartitions.twoRepresentative_complement_nonempty
#check @Project.RareSourcePartitions.twoPartition_parts
#print axioms Project.RareSourcePartitions.twoPartition_parts
#check @Project.RareSourcePartitions.twoPartition_card
#print axioms Project.RareSourcePartitions.twoPartition_card
#check @Project.RareSourcePartitions.twoPartition_complete
#print axioms Project.RareSourcePartitions.twoPartition_complete
#check @Project.RareSourcePartitions.twoPartition_injective
#print axioms Project.RareSourcePartitions.twoPartition_injective
#check @Project.RareSourcePartitions.two_level_card
#print axioms Project.RareSourcePartitions.two_level_card
#check @Project.RareSourcePartitions.threePairs_distinct
#print axioms Project.RareSourcePartitions.threePairs_distinct
#check @Project.RareSourcePartitions.threePartition_card
#print axioms Project.RareSourcePartitions.threePartition_card
#check @Project.RareSourcePartitions.threePartition_complete
#print axioms Project.RareSourcePartitions.threePartition_complete
#check @Project.RareSourcePartitions.threePartition_injective
#print axioms Project.RareSourcePartitions.threePartition_injective
#check @Project.RareSourcePartitions.three_level_card
#print axioms Project.RareSourcePartitions.three_level_card
#check @Project.RareSourcePartitions.threePartition_cost
#print axioms Project.RareSourcePartitions.threePartition_cost
#check @Project.RareSourcePartitions.twoPartition_cost
#print axioms Project.RareSourcePartitions.twoPartition_cost
#check @Project.RareSourcePartitions.complete_partition_enumeration
#print axioms Project.RareSourcePartitions.complete_partition_enumeration
#check @Project.RareSourceAsymptotics.convergent_div_parameter
#print axioms Project.RareSourceAsymptotics.convergent_div_parameter
#check @Project.RareSourceAsymptotics.mass_entropy_leading_limit
#print axioms Project.RareSourceAsymptotics.mass_entropy_leading_limit
#check @Project.RareSourceAsymptotics.scaled_mean_log_limit
#print axioms Project.RareSourceAsymptotics.scaled_mean_log_limit
#check @Project.RareSourceAsymptotics.interior_times_parameter
#print axioms Project.RareSourceAsymptotics.interior_times_parameter
#check @Project.RareSourceAsymptotics.interior_times_parameter_tendsto
#print axioms Project.RareSourceAsymptotics.interior_times_parameter_tendsto
#check @Project.RareSourceAsymptotics.log_interior_over_parameter_tendsto
#print axioms Project.RareSourceAsymptotics.log_interior_over_parameter_tendsto
#check @Project.RareSourceAsymptotics.eventual_parameter_bounds
#print axioms Project.RareSourceAsymptotics.eventual_parameter_bounds
#check @Project.RareSourceAsymptotics.eventual_interior_pos
#print axioms Project.RareSourceAsymptotics.eventual_interior_pos
#check @Project.RareSourceAsymptotics.rareWeight_over_interior_tendsto
#print axioms Project.RareSourceAsymptotics.rareWeight_over_interior_tendsto
#check @Project.RareSourceAsymptotics.pairTotalMass_tendsto
#print axioms Project.RareSourceAsymptotics.pairTotalMass_tendsto
#check @Project.RareSourceAsymptotics.tripleTotalMass_tendsto
#print axioms Project.RareSourceAsymptotics.tripleTotalMass_tendsto
#check @Project.RareSourceAsymptotics.nearMass_scale_tendsto
#print axioms Project.RareSourceAsymptotics.nearMass_scale_tendsto
#check @Project.RareSourceAsymptotics.farMass_scale_tendsto
#print axioms Project.RareSourceAsymptotics.farMass_scale_tendsto
#check @Project.RareSourceAsymptotics.tripleMass_scale_tendsto
#print axioms Project.RareSourceAsymptotics.tripleMass_scale_tendsto
#check @Project.RareSourceAsymptotics.nearMass_valid
#print axioms Project.RareSourceAsymptotics.nearMass_valid
#check @Project.RareSourceAsymptotics.farMass_valid
#print axioms Project.RareSourceAsymptotics.farMass_valid
#check @Project.RareSourceAsymptotics.tripleMass_valid
#print axioms Project.RareSourceAsymptotics.tripleMass_valid
#check @Project.RareSourceAsymptotics.near_entropy_leading_limit
#print axioms Project.RareSourceAsymptotics.near_entropy_leading_limit
#check @Project.RareSourceAsymptotics.far_entropy_leading_limit
#print axioms Project.RareSourceAsymptotics.far_entropy_leading_limit
#check @Project.RareSourceAsymptotics.triple_entropy_leading_limit
#print axioms Project.RareSourceAsymptotics.triple_entropy_leading_limit
#check @Project.RareSourceAsymptotics.removedEntropy_over_mass_tendsto
#print axioms Project.RareSourceAsymptotics.removedEntropy_over_mass_tendsto
#check @Project.RareSourceAsymptotics.removedEntropy_over_mass_parameter_tendsto
#print axioms Project.RareSourceAsymptotics.removedEntropy_over_mass_parameter_tendsto
#check @Project.RareSourceAsymptotics.removedEntropy_over_near_scale_tendsto
#print axioms Project.RareSourceAsymptotics.removedEntropy_over_near_scale_tendsto
#check @Project.RareSourceAsymptotics.nearCost_normalized_tendsto
#print axioms Project.RareSourceAsymptotics.nearCost_normalized_tendsto
#check @Project.RareSourceAsymptotics.farCost_normalized_tendsto
#print axioms Project.RareSourceAsymptotics.farCost_normalized_tendsto
#check @Project.RareSourceAsymptotics.oneAnchorCost_normalized_tendsto
#print axioms Project.RareSourceAsymptotics.oneAnchorCost_normalized_tendsto
#check @Project.RareSourceAsymptotics.twoAnchorCost_difference_bounds
#print axioms Project.RareSourceAsymptotics.twoAnchorCost_difference_bounds
#check @Project.RareSourceAsymptotics.twoAnchorCost_tendsto
#print axioms Project.RareSourceAsymptotics.twoAnchorCost_tendsto
#check @Project.RareSourceAsymptotics.rareCost_normalized_tendsto
#print axioms Project.RareSourceAsymptotics.rareCost_normalized_tendsto
#check @Project.RareSourceAsymptotics.six_costs_and_baseline
#print axioms Project.RareSourceAsymptotics.six_costs_and_baseline
#check @Project.RareSourcePareto.eventually_lt_of_scaled_limits
#print axioms Project.RareSourcePareto.eventually_lt_of_scaled_limits
#check @Project.RareSourcePareto.mass_parameter_tendsto_zero
#print axioms Project.RareSourcePareto.mass_parameter_tendsto_zero
#check @Project.RareSourcePareto.eventual_mass_parameter_pos
#print axioms Project.RareSourcePareto.eventual_mass_parameter_pos
#check @Project.RareSourcePareto.eventual_near_scale_pos
#print axioms Project.RareSourcePareto.eventual_near_scale_pos
#check @Project.RareSourcePareto.near_over_mass_parameter_tendsto
#print axioms Project.RareSourcePareto.near_over_mass_parameter_tendsto
#check @Project.RareSourcePareto.rare_over_near_scale_tendsto
#print axioms Project.RareSourcePareto.rare_over_near_scale_tendsto
#check @Project.RareSourcePareto.near_tendsto_zero
#print axioms Project.RareSourcePareto.near_tendsto_zero
#check @Project.RareSourcePareto.rare_tendsto_zero
#print axioms Project.RareSourcePareto.rare_tendsto_zero
#check @Project.RareSourcePareto.one_anchor_tendsto_zero
#print axioms Project.RareSourcePareto.one_anchor_tendsto_zero
#check @Project.RareSourcePareto.eventual_cost_order
#print axioms Project.RareSourcePareto.eventual_cost_order
#check @Project.RareSourcePareto.twoPartition_part
#print axioms Project.RareSourcePareto.twoPartition_part
#check @Project.RareSourcePareto.rare_pair_refines_two_iff
#print axioms Project.RareSourcePareto.rare_pair_refines_two_iff
#check @Project.RareSourcePareto.near_pair_refines_near_cut
#print axioms Project.RareSourcePareto.near_pair_refines_near_cut
#check @Project.RareSourcePareto.near_hierarchy_exists
#print axioms Project.RareSourcePareto.near_hierarchy_exists
#check @Project.RareSourcePareto.rare_hierarchy_exists
#print axioms Project.RareSourcePareto.rare_hierarchy_exists
#check @Project.RareSourcePareto.family_weights_positive
#print axioms Project.RareSourcePareto.family_weights_positive
#check @Project.RareSourcePareto.family_anchor_positive
#print axioms Project.RareSourcePareto.family_anchor_positive
#check @Project.RareSourcePareto.two_cost
#print axioms Project.RareSourcePareto.two_cost
#check @Project.RareSourcePareto.three_cost
#print axioms Project.RareSourcePareto.three_cost
#check @Project.RareSourcePareto.baseline_positive
#print axioms Project.RareSourcePareto.baseline_positive
#check @Project.RareSourcePareto.flat_two_eq
#print axioms Project.RareSourcePareto.flat_two_eq
#check @Project.RareSourcePareto.flat_three_eq
#print axioms Project.RareSourcePareto.flat_three_eq
#check @Project.RareSourcePareto.flat_two_total_eq
#print axioms Project.RareSourcePareto.flat_two_total_eq
#check @Project.RareSourcePareto.flat_three_total_eq
#print axioms Project.RareSourcePareto.flat_three_total_eq
#check @Project.RareSourcePareto.flat_total_positive
#print axioms Project.RareSourcePareto.flat_total_positive
#check @Project.RareSourcePareto.levelRatio_ge_one
#print axioms Project.RareSourcePareto.levelRatio_ge_one
#check @Project.RareSourcePareto.one_cell_unique
#print axioms Project.RareSourcePareto.one_cell_unique
#check @Project.RareSourcePareto.four_cells_unique
#print axioms Project.RareSourcePareto.four_cells_unique
#check @Project.RareSourcePareto.endpoint_ratio
#print axioms Project.RareSourcePareto.endpoint_ratio
#check @Project.RareSourcePareto.objective_middle_levels
#print axioms Project.RareSourcePareto.objective_middle_levels
#check @Project.RareSourcePareto.alpha_gt_one
#print axioms Project.RareSourcePareto.alpha_gt_one
#check @Project.RareSourcePareto.beta_gt_one
#print axioms Project.RareSourcePareto.beta_gt_one
#check @Project.RareSourcePareto.hierarchy_pareto_dominance
#print axioms Project.RareSourcePareto.hierarchy_pareto_dominance
#check @Project.RareSourcePareto.pareto_vectors_attained
#print axioms Project.RareSourcePareto.pareto_vectors_attained
#check @Project.RareSourcePareto.deterministic_price_eq
#print axioms Project.RareSourcePareto.deterministic_price_eq
#check @Project.RareSourcePareto.eventual_exact_pareto
#print axioms Project.RareSourcePareto.eventual_exact_pareto
#check @Project.RareSourcePriceLimits.coefficient_positive
#print axioms Project.RareSourcePriceLimits.coefficient_positive
#check @Project.RareSourcePriceLimits.baseline_over_mass_sqrt_tendsto
#print axioms Project.RareSourcePriceLimits.baseline_over_mass_sqrt_tendsto
#check @Project.RareSourcePriceLimits.baseline_over_mass_parameter_tendsto
#print axioms Project.RareSourcePriceLimits.baseline_over_mass_parameter_tendsto
#check @Project.RareSourcePriceLimits.near_over_mass_sqrt_tendsto
#print axioms Project.RareSourcePriceLimits.near_over_mass_sqrt_tendsto
#check @Project.RareSourcePriceLimits.alpha_normalized_tendsto
#print axioms Project.RareSourcePriceLimits.alpha_normalized_tendsto
#check @Project.RareSourcePriceLimits.beta_normalized_tendsto
#print axioms Project.RareSourcePriceLimits.beta_normalized_tendsto
#check @Project.RareSourcePriceLimits.deterministic_price_normalized_tendsto
#print axioms Project.RareSourcePriceLimits.deterministic_price_normalized_tendsto
#check @Project.RareSourcePriceLimits.deterministic_price_equivalent
#print axioms Project.RareSourcePriceLimits.deterministic_price_equivalent
#check @Project.RareSourcePriceLimits.deterministic_price_tendsto_atTop
#print axioms Project.RareSourcePriceLimits.deterministic_price_tendsto_atTop
#check @Project.RareSourceMixtures.supporting_line
#print axioms Project.RareSourceMixtures.supporting_line
#check @Project.RareSourceMixtures.every_mixture_lower_bound
#print axioms Project.RareSourceMixtures.every_mixture_lower_bound
#check @Project.RareSourceMixtures.mixture_attained
#print axioms Project.RareSourceMixtures.mixture_attained
#check @Project.RareSourceMixtures.mixed_price_eq
#print axioms Project.RareSourceMixtures.mixed_price_eq
#check @Project.RareSourceMixtures.mixture_value_normalized_tendsto
#print axioms Project.RareSourceMixtures.mixture_value_normalized_tendsto
#check @Project.RareSourceMixtures.randomized_hierarchy_value
#print axioms Project.RareSourceMixtures.randomized_hierarchy_value
#check @Project.FiniteChannels.vectorMass_nonnegative
#print axioms Project.FiniteChannels.vectorMass_nonnegative
#check @Project.FiniteChannels.vector_zero_of_mass_zero
#print axioms Project.FiniteChannels.vector_zero_of_mass_zero
#check @Project.FiniteChannels.entropyMass_zero
#print axioms Project.FiniteChannels.entropyMass_zero
#check @Project.FiniteChannels.entropy_concavity
#print axioms Project.FiniteChannels.entropy_concavity
#check @Project.FiniteChannels.entropyMass_scale
#print axioms Project.FiniteChannels.entropyMass_scale
#check @Project.FiniteChannels.entropyMass_sum
#print axioms Project.FiniteChannels.entropyMass_sum
#check @Project.FiniteChannels.compose_isDistribution
#print axioms Project.FiniteChannels.compose_isDistribution
#check @Project.FiniteChannels.tableWeight_nonnegative
#print axioms Project.FiniteChannels.tableWeight_nonnegative
#check @Project.FiniteChannels.tableWeight_sum
#print axioms Project.FiniteChannels.tableWeight_sum
#check @Project.FiniteChannels.channel_mixture_risk
#print axioms Project.FiniteChannels.channel_mixture_risk
#check @Project.FiniteChannels.table_expectation
#print axioms Project.FiniteChannels.table_expectation
#check @Project.FiniteChannels.deterministic_isDistribution
#print axioms Project.FiniteChannels.deterministic_isDistribution
#check @Project.FiniteChannels.table_reproduces
#print axioms Project.FiniteChannels.table_reproduces
#check @Project.FiniteChannels.pairTableWeight_nonnegative
#print axioms Project.FiniteChannels.pairTableWeight_nonnegative
#check @Project.FiniteChannels.pairTableWeight_sum
#print axioms Project.FiniteChannels.pairTableWeight_sum
#check @Project.FiniteChannels.pair_fine_reproduces
#print axioms Project.FiniteChannels.pair_fine_reproduces
#check @Project.FiniteChannels.pair_coarse_reproduces
#print axioms Project.FiniteChannels.pair_coarse_reproduces
#check @Project.FiniteChannels.pair_joint_reproduces
#print axioms Project.FiniteChannels.pair_joint_reproduces
#check @Project.FiniteChannels.random_function_risk_bounds
#print axioms Project.FiniteChannels.random_function_risk_bounds
#check @Project.FiniteChannels.output_mass
#print axioms Project.FiniteChannels.output_mass
#check @Project.FiniteChannels.deterministic_risk_pointwise
#print axioms Project.FiniteChannels.deterministic_risk_pointwise
#check @Project.FiniteChannels.deterministic_joint_fiber
#print axioms Project.FiniteChannels.deterministic_joint_fiber
#check @Project.FiniteChannels.deterministic_mass_fiber
#print axioms Project.FiniteChannels.deterministic_mass_fiber
#check @Project.FiniteChannels.pushWeight_nonnegative
#print axioms Project.FiniteChannels.pushWeight_nonnegative
#check @Project.FiniteChannels.pushWeight_sum
#print axioms Project.FiniteChannels.pushWeight_sum
#check @Project.FiniteChannels.pushWeight_expectation
#print axioms Project.FiniteChannels.pushWeight_expectation
#check @Project.FiniteNestedExtension.functionPartition_parts
#print axioms Project.FiniteNestedExtension.functionPartition_parts
#check @Project.FiniteNestedExtension.functionPartition_card_le
#print axioms Project.FiniteNestedExtension.functionPartition_card_le
#check @Project.FiniteNestedExtension.functionPartition_part
#print axioms Project.FiniteNestedExtension.functionPartition_part
#check @Project.FiniteNestedExtension.functionPartition_comp_refines
#print axioms Project.FiniteNestedExtension.functionPartition_comp_refines
#check @Project.FiniteNestedExtension.pair_has_two_coarsening
#print axioms Project.FiniteNestedExtension.pair_has_two_coarsening
#check @Project.FiniteNestedExtension.extend_nested_budgets
#print axioms Project.FiniteNestedExtension.extend_nested_budgets
#check @Project.FiniteNestedExtension.function_table_extension
#print axioms Project.FiniteNestedExtension.function_table_extension
#check @Project.RareSourceStochasticConverse.partition_risk_pointwise
#print axioms Project.RareSourceStochasticConverse.partition_risk_pointwise
#check @Project.RareSourceStochasticConverse.deterministic_risk_eq_partition
#print axioms Project.RareSourceStochasticConverse.deterministic_risk_eq_partition
#check @Project.RareSourceStochasticConverse.tableHierarchy_refines
#print axioms Project.RareSourceStochasticConverse.tableHierarchy_refines
#check @Project.RareSourceStochasticConverse.tableHierarchy_risk
#print axioms Project.RareSourceStochasticConverse.tableHierarchy_risk
#check @Project.RareSourceStochasticConverse.stochastic_converse
#print axioms Project.RareSourceStochasticConverse.stochastic_converse
#check @Project.RareSourceStochasticConverse.eventual_stochastic_converse
#print axioms Project.RareSourceStochasticConverse.eventual_stochastic_converse
#check @Project.RareSourceStochasticConverse.stochasticPrice_lower_bound
#print axioms Project.RareSourceStochasticConverse.stochasticPrice_lower_bound
#check @Project.HierarchyChannels.partitionLabel_eq_iff
#print axioms Project.HierarchyChannels.partitionLabel_eq_iff
#check @Project.HierarchyChannels.partitionLabel_surjective
#print axioms Project.HierarchyChannels.partitionLabel_surjective
#check @Project.HierarchyChannels.label_partition_part
#print axioms Project.HierarchyChannels.label_partition_part
#check @Project.HierarchyChannels.label_partition_eq
#print axioms Project.HierarchyChannels.label_partition_eq
#check @Project.HierarchyChannels.coarse_part_constant
#print axioms Project.HierarchyChannels.coarse_part_constant
#check @Project.HierarchyChannels.nested_partition_channels
#print axioms Project.HierarchyChannels.nested_partition_channels
#check @Project.HierarchyChannels.compose_deterministic
#print axioms Project.HierarchyChannels.compose_deterministic
#check @Project.HierarchyChannels.hierarchy_realized_by_channels
#print axioms Project.HierarchyChannels.hierarchy_realized_by_channels
#check @Project.HierarchyChannels.entropyMass_nonnegative
#print axioms Project.HierarchyChannels.entropyMass_nonnegative
#check @Project.HierarchyChannels.channelRisk_nonnegative
#print axioms Project.HierarchyChannels.channelRisk_nonnegative
#check @Project.FiniteTargetRelabeling.entropy_relabel
#print axioms Project.FiniteTargetRelabeling.entropy_relabel
#check @Project.FiniteTargetRelabeling.totalRisk_relabel
#print axioms Project.FiniteTargetRelabeling.totalRisk_relabel
#check @Project.FiniteTargetRelabeling.flatTotalOptimum_relabel
#print axioms Project.FiniteTargetRelabeling.flatTotalOptimum_relabel
#check @Project.FiniteTargetRelabeling.entropyMass_relabel
#print axioms Project.FiniteTargetRelabeling.entropyMass_relabel
#check @Project.FiniteTargetRelabeling.channelRisk_relabel
#print axioms Project.FiniteTargetRelabeling.channelRisk_relabel
#check @Project.OrthogonalBirthControl.orthogonal_pairing
#print axioms Project.OrthogonalBirthControl.orthogonal_pairing
#check @Project.OrthogonalBirthControl.rotate_squaredNorm
#print axioms Project.OrthogonalBirthControl.rotate_squaredNorm
#check @Project.OrthogonalBirthControl.incoming_rotate
#print axioms Project.OrthogonalBirthControl.incoming_rotate
#check @Project.OrthogonalBirthControl.rotate_projector
#print axioms Project.OrthogonalBirthControl.rotate_projector
#check @Project.OrthogonalBirthControl.birth_incomingParameters
#print axioms Project.OrthogonalBirthControl.birth_incomingParameters
#check @Project.OrthogonalBirthControl.birth_outgoingParameters
#print axioms Project.OrthogonalBirthControl.birth_outgoingParameters
#check @Project.OrthogonalBirthControl.birth_logits
#print axioms Project.OrthogonalBirthControl.birth_logits
#check @Project.OrthogonalBirthControl.birth_rawGradient
#print axioms Project.OrthogonalBirthControl.birth_rawGradient
#check @Project.OrthogonalBirthControl.newGradient_rotate
#print axioms Project.OrthogonalBirthControl.newGradient_rotate
#check @Project.OrthogonalBirthControl.birth_norm
#print axioms Project.OrthogonalBirthControl.birth_norm
#check @Project.OrthogonalBirthControl.birth_norm_rotate
#print axioms Project.OrthogonalBirthControl.birth_norm_rotate
#check @Project.OrthogonalBirthControl.alpha_positive
#print axioms Project.OrthogonalBirthControl.alpha_positive
#check @Project.OrthogonalBirthControl.alpha_rotate
#print axioms Project.OrthogonalBirthControl.alpha_rotate
#check @Project.OrthogonalBirthControl.old_first_step
#print axioms Project.OrthogonalBirthControl.old_first_step
#check @Project.OrthogonalBirthControl.old_first_step_rotate
#print axioms Project.OrthogonalBirthControl.old_first_step_rotate
#check @Project.OrthogonalBirthControl.coordinateStep_parameter
#print axioms Project.OrthogonalBirthControl.coordinateStep_parameter
#check @Project.OrthogonalBirthControl.normalized_fresh
#print axioms Project.OrthogonalBirthControl.normalized_fresh
#check @Project.OrthogonalBirthControl.normalized_fresh_clipped
#print axioms Project.OrthogonalBirthControl.normalized_fresh_clipped
#check @Project.OrthogonalBirthControl.applyGradient_loss_derivative
#print axioms Project.OrthogonalBirthControl.applyGradient_loss_derivative
#check @Project.OrthogonalBirthControl.birth_pairing
#print axioms Project.OrthogonalBirthControl.birth_pairing
#check @Project.OrthogonalBirthControl.full_step_loss_derivative
#print axioms Project.OrthogonalBirthControl.full_step_loss_derivative
#check @Project.OrthogonalBirthControl.full_step_difference_derivative
#print axioms Project.OrthogonalBirthControl.full_step_difference_derivative
#check @Project.OrthogonalBirthControl.newborn_first_step
#print axioms Project.OrthogonalBirthControl.newborn_first_step
#check @Project.OrthogonalBirthControl.birth_variance
#print axioms Project.OrthogonalBirthControl.birth_variance
#check @Project.OrthogonalBirthControl.local_correction_positive
#print axioms Project.OrthogonalBirthControl.local_correction_positive
#check @Project.OrthogonalBirthControl.initial_step_loss
#print axioms Project.OrthogonalBirthControl.initial_step_loss
#check @Project.OrthogonalBirthControl.orthogonal_birth_full
#print axioms Project.OrthogonalBirthControl.orthogonal_birth_full
#check @Project.OrthogonalBirthControl.blockScore_epsilon_limit
#print axioms Project.OrthogonalBirthControl.blockScore_epsilon_limit
#check @Project.OrthogonalBirthControl.blockScore_signed_permutation
#print axioms Project.OrthogonalBirthControl.blockScore_signed_permutation
#check @Project.OrthogonalBirthControl.zero_block_orientation
#print axioms Project.OrthogonalBirthControl.zero_block_orientation
#check @Project.OrthogonalBirthControl.rotated_scaled_frame_gram
#print axioms Project.OrthogonalBirthControl.rotated_scaled_frame_gram
#check @Project.OrthogonalBirthControl.scaled_frame_gram
#print axioms Project.OrthogonalBirthControl.scaled_frame_gram
#check @Project.OrthogonalBirthControl.newGradient_scaled
#print axioms Project.OrthogonalBirthControl.newGradient_scaled
#check @Project.OrthogonalBirthControl.rotate_scaled_frame
#print axioms Project.OrthogonalBirthControl.rotate_scaled_frame
#check @Project.OrthogonalBirthControl.scaled_frame_row_norm
#print axioms Project.OrthogonalBirthControl.scaled_frame_row_norm
#check @Project.OrthogonalBirthControl.rotate_linear_combinations
#print axioms Project.OrthogonalBirthControl.rotate_linear_combinations
#check @Project.OrthogonalBirthControl.positive_gap_small_rate
#print axioms Project.OrthogonalBirthControl.positive_gap_small_rate
#check @Project.OrthogonalBirthRemainder.frame_pairing
#print axioms Project.OrthogonalBirthRemainder.frame_pairing
#check @Project.OrthogonalBirthRemainder.coordinate_range_sq
#print axioms Project.OrthogonalBirthRemainder.coordinate_range_sq
#check @Project.OrthogonalBirthRemainder.classRange_sq
#print axioms Project.OrthogonalBirthRemainder.classRange_sq
#check @Project.OrthogonalBirthRemainder.variance_euclidean_bound
#print axioms Project.OrthogonalBirthRemainder.variance_euclidean_bound
#check @Project.OrthogonalBirthRemainder.frame_column_range
#print axioms Project.OrthogonalBirthRemainder.frame_column_range
#check @Project.OrthogonalBirthRemainder.frame_residual_bound
#print axioms Project.OrthogonalBirthRemainder.frame_residual_bound
#check @Project.OrthogonalBirthRemainder.blockLogits_hasDerivAt
#print axioms Project.OrthogonalBirthRemainder.blockLogits_hasDerivAt
#check @Project.OrthogonalBirthRemainder.logitSlope_hasDerivAt
#print axioms Project.OrthogonalBirthRemainder.logitSlope_hasDerivAt
#check @Project.OrthogonalBirthRemainder.softmax_path_hasDerivAt
#print axioms Project.OrthogonalBirthRemainder.softmax_path_hasDerivAt
#check @Project.OrthogonalBirthRemainder.blockLoss_hasDerivAt
#print axioms Project.OrthogonalBirthRemainder.blockLoss_hasDerivAt
#check @Project.OrthogonalBirthRemainder.blockSlope_hasDerivAt
#print axioms Project.OrthogonalBirthRemainder.blockSlope_hasDerivAt
#check @Project.OrthogonalBirthRemainder.blockLoss_second_deriv
#print axioms Project.OrthogonalBirthRemainder.blockLoss_second_deriv
#check @Project.OrthogonalBirthRemainder.logitSlope_norm
#print axioms Project.OrthogonalBirthRemainder.logitSlope_norm
#check @Project.OrthogonalBirthRemainder.curvature_expansion
#print axioms Project.OrthogonalBirthRemainder.curvature_expansion
#check @Project.OrthogonalBirthRemainder.blockCurvature_bound
#print axioms Project.OrthogonalBirthRemainder.blockCurvature_bound
#check @Project.OrthogonalBirthRemainder.blockLoss_contDiff
#print axioms Project.OrthogonalBirthRemainder.blockLoss_contDiff
#check @Project.OrthogonalBirthRemainder.lineLoss_eq
#print axioms Project.OrthogonalBirthRemainder.lineLoss_eq
#check @Project.OrthogonalBirthRemainder.lineLoss_hasDerivAt
#print axioms Project.OrthogonalBirthRemainder.lineLoss_hasDerivAt
#check @Project.OrthogonalBirthRemainder.lineSlope_hasDerivAt
#print axioms Project.OrthogonalBirthRemainder.lineSlope_hasDerivAt
#check @Project.OrthogonalBirthRemainder.lineLoss_second_deriv
#print axioms Project.OrthogonalBirthRemainder.lineLoss_second_deriv
#check @Project.OrthogonalBirthRemainder.lineLoss_contDiff
#print axioms Project.OrthogonalBirthRemainder.lineLoss_contDiff
#check @Project.OrthogonalBirthRemainder.preactivation_norm_bound
#print axioms Project.OrthogonalBirthRemainder.preactivation_norm_bound
#check @Project.OrthogonalBirthRemainder.lineCurvature_bound
#print axioms Project.OrthogonalBirthRemainder.lineCurvature_bound
#check @Project.OrthogonalBirthRemainder.lineLoss_remainder
#print axioms Project.OrthogonalBirthRemainder.lineLoss_remainder
#check @Project.OrthogonalBirthRemainder.fresh_direction_remainder
#print axioms Project.OrthogonalBirthRemainder.fresh_direction_remainder
#check @Project.OrthogonalBirthRemainder.newborn_block_adam_remainder
#print axioms Project.OrthogonalBirthRemainder.newborn_block_adam_remainder
#check @Project.OrthogonalBirthRemainder.frame_rotate
#print axioms Project.OrthogonalBirthRemainder.frame_rotate
#check @Project.OrthogonalBirthRemainder.euclideanLoss_contDiff
#print axioms Project.OrthogonalBirthRemainder.euclideanLoss_contDiff
#check @Project.OrthogonalBirthRemainder.euclideanLoss_line
#print axioms Project.OrthogonalBirthRemainder.euclideanLoss_line
#check @Project.OrthogonalBirthRemainder.squaredNorm_euclidean
#print axioms Project.OrthogonalBirthRemainder.squaredNorm_euclidean
#check @Project.OrthogonalBirthRemainder.softmax_hessian_norm
#print axioms Project.OrthogonalBirthRemainder.softmax_hessian_norm
#check @Project.OrthogonalBirthRemainder.newborn_block_hessian_norm
#print axioms Project.OrthogonalBirthRemainder.newborn_block_hessian_norm
#check @Project.OrthogonalBirthRemainder.rotated_newborn_adam_remainder
#print axioms Project.OrthogonalBirthRemainder.rotated_newborn_adam_remainder
#check @Project.RareSourceStochasticEncoder.halfEncoder_isDistribution
#print axioms Project.RareSourceStochasticEncoder.halfEncoder_isDistribution
#check @Project.RareSourceStochasticEncoder.composed_encoder
#print axioms Project.RareSourceStochasticEncoder.composed_encoder
#check @Project.RareSourceStochasticEncoder.entropyMass_bernoulli
#print axioms Project.RareSourceStochasticEncoder.entropyMass_bernoulli
#check @Project.RareSourceStochasticEncoder.entropyMass_binary
#print axioms Project.RareSourceStochasticEncoder.entropyMass_binary
#check @Project.RareSourceStochasticEncoder.entropyMass_binary_complement
#print axioms Project.RareSourceStochasticEncoder.entropyMass_binary_complement
#check @Project.RareSourceStochasticEncoder.fine_joint_zero
#print axioms Project.RareSourceStochasticEncoder.fine_joint_zero
#check @Project.RareSourceStochasticEncoder.fine_joint_middle
#print axioms Project.RareSourceStochasticEncoder.fine_joint_middle
#check @Project.RareSourceStochasticEncoder.fine_joint_right
#print axioms Project.RareSourceStochasticEncoder.fine_joint_right
#check @Project.RareSourceStochasticEncoder.coarse_joint_left
#print axioms Project.RareSourceStochasticEncoder.coarse_joint_left
#check @Project.RareSourceStochasticEncoder.coarse_joint_right
#print axioms Project.RareSourceStochasticEncoder.coarse_joint_right
#check @Project.RareSourceStochasticEncoder.fine_risk_formula
#print axioms Project.RareSourceStochasticEncoder.fine_risk_formula
#check @Project.RareSourceStochasticEncoder.coarse_risk_formula
#print axioms Project.RareSourceStochasticEncoder.coarse_risk_formula
#check @Project.RareSourceStochasticEncoder.rightMass_tendsto
#print axioms Project.RareSourceStochasticEncoder.rightMass_tendsto
#check @Project.RareSourceStochasticEncoder.leftMass_tendsto
#print axioms Project.RareSourceStochasticEncoder.leftMass_tendsto
#check @Project.RareSourceStochasticEncoder.rightFailure_scale_tendsto
#print axioms Project.RareSourceStochasticEncoder.rightFailure_scale_tendsto
#check @Project.RareSourceStochasticEncoder.leftPositive_scale_tendsto
#print axioms Project.RareSourceStochasticEncoder.leftPositive_scale_tendsto
#check @Project.RareSourceStochasticEncoder.rightFailure_valid
#print axioms Project.RareSourceStochasticEncoder.rightFailure_valid
#check @Project.RareSourceStochasticEncoder.leftPositive_valid
#print axioms Project.RareSourceStochasticEncoder.leftPositive_valid
#check @Project.RareSourceStochasticEncoder.rightRisk_leading_limit
#print axioms Project.RareSourceStochasticEncoder.rightRisk_leading_limit
#check @Project.RareSourceStochasticEncoder.leftRisk_leading_limit
#print axioms Project.RareSourceStochasticEncoder.leftRisk_leading_limit
#check @Project.RareSourceStochasticEncoder.singletonRisk_negligible
#print axioms Project.RareSourceStochasticEncoder.singletonRisk_negligible
#check @Project.RareSourceStochasticEncoder.middleRisk_negligible
#print axioms Project.RareSourceStochasticEncoder.middleRisk_negligible
#check @Project.RareSourceStochasticEncoder.fine_risk_leading_limit
#print axioms Project.RareSourceStochasticEncoder.fine_risk_leading_limit
#check @Project.RareSourceStochasticEncoder.rightRisk_coarse_negligible
#print axioms Project.RareSourceStochasticEncoder.rightRisk_coarse_negligible
#check @Project.RareSourceStochasticEncoder.coarse_risk_leading_limit
#print axioms Project.RareSourceStochasticEncoder.coarse_risk_leading_limit
#check @Project.RareSourceStochasticUpper.fine_risk_over_mass_sqrt_tendsto
#print axioms Project.RareSourceStochasticUpper.fine_risk_over_mass_sqrt_tendsto
#check @Project.RareSourceStochasticUpper.fine_ratio_normalized_tendsto
#print axioms Project.RareSourceStochasticUpper.fine_ratio_normalized_tendsto
#check @Project.RareSourceStochasticUpper.coarse_ratio_normalized_tendsto
#print axioms Project.RareSourceStochasticUpper.coarse_ratio_normalized_tendsto
#check @Project.RareSourceStochasticUpper.encoder_objective_normalized_tendsto
#print axioms Project.RareSourceStochasticUpper.encoder_objective_normalized_tendsto
#check @Project.RareSourceStochasticUpper.matching_stochastic_construction
#print axioms Project.RareSourceStochasticUpper.matching_stochastic_construction
#check @Project.RareSourceStochasticUpper.stochasticPrice_upper_bound
#print axioms Project.RareSourceStochasticUpper.stochasticPrice_upper_bound
#check @Project.RareSourceStochasticUpper.stochastic_price_normalized_tendsto
#print axioms Project.RareSourceStochasticUpper.stochastic_price_normalized_tendsto
#check @Project.RareSourceStochasticUpper.stochastic_price_equivalent
#print axioms Project.RareSourceStochasticUpper.stochastic_price_equivalent
#check @Project.RareSourceMainRemainder.two_excess_minimizer_iff
#print axioms Project.RareSourceMainRemainder.two_excess_minimizer_iff
#check @Project.RareSourceMainRemainder.three_excess_minimizer_iff
#print axioms Project.RareSourceMainRemainder.three_excess_minimizer_iff
#check @Project.RareSourceMainRemainder.two_total_minimizer_iff
#print axioms Project.RareSourceMainRemainder.two_total_minimizer_iff
#check @Project.RareSourceMainRemainder.three_total_minimizer_iff
#print axioms Project.RareSourceMainRemainder.three_total_minimizer_iff
#check @Project.RareSourceMainRemainder.eventual_unique_flat_minimizers
#print axioms Project.RareSourceMainRemainder.eventual_unique_flat_minimizers
#check @Project.RareSourceMainRemainder.excess_middle_positive
#print axioms Project.RareSourceMainRemainder.excess_middle_positive
#check @Project.RareSourceMainRemainder.excess_ratio_ge_one
#print axioms Project.RareSourceMainRemainder.excess_ratio_ge_one
#check @Project.RareSourceMainRemainder.excess_alpha_gt_one
#print axioms Project.RareSourceMainRemainder.excess_alpha_gt_one
#check @Project.RareSourceMainRemainder.excess_beta_gt_one
#print axioms Project.RareSourceMainRemainder.excess_beta_gt_one
#check @Project.RareSourceMainRemainder.excess_pareto_dominance
#print axioms Project.RareSourceMainRemainder.excess_pareto_dominance
#check @Project.RareSourceMainRemainder.excess_vectors_attained
#print axioms Project.RareSourceMainRemainder.excess_vectors_attained
#check @Project.RareSourceMainRemainder.excess_price_eq
#print axioms Project.RareSourceMainRemainder.excess_price_eq
#check @Project.RareSourceMainRemainder.excess_alpha_normalized_tendsto
#print axioms Project.RareSourceMainRemainder.excess_alpha_normalized_tendsto
#check @Project.RareSourceMainRemainder.excess_beta_normalized_tendsto
#print axioms Project.RareSourceMainRemainder.excess_beta_normalized_tendsto
#check @Project.RareSourceMainRemainder.excess_price_normalized_tendsto
#print axioms Project.RareSourceMainRemainder.excess_price_normalized_tendsto
#check @Project.RareSourceMainRemainder.excess_price_equivalent
#print axioms Project.RareSourceMainRemainder.excess_price_equivalent
#check @Project.RareSourceMainRemainder.rare_source_main_full
#print axioms Project.RareSourceMainRemainder.rare_source_main_full
#check @Project.RareSourceParametricEncoder.parameterEncoder_isDistribution
#print axioms Project.RareSourceParametricEncoder.parameterEncoder_isDistribution
#check @Project.RareSourceParametricEncoder.composed_encoder
#print axioms Project.RareSourceParametricEncoder.composed_encoder
#check @Project.RareSourceParametricEncoder.fine_joint_zero
#print axioms Project.RareSourceParametricEncoder.fine_joint_zero
#check @Project.RareSourceParametricEncoder.fine_joint_middle
#print axioms Project.RareSourceParametricEncoder.fine_joint_middle
#check @Project.RareSourceParametricEncoder.fine_joint_right
#print axioms Project.RareSourceParametricEncoder.fine_joint_right
#check @Project.RareSourceParametricEncoder.coarse_joint_left
#print axioms Project.RareSourceParametricEncoder.coarse_joint_left
#check @Project.RareSourceParametricEncoder.coarse_joint_right
#print axioms Project.RareSourceParametricEncoder.coarse_joint_right
#check @Project.RareSourceParametricEncoder.fine_risk_formula
#print axioms Project.RareSourceParametricEncoder.fine_risk_formula
#check @Project.RareSourceParametricEncoder.coarse_risk_formula
#print axioms Project.RareSourceParametricEncoder.coarse_risk_formula
#check @Project.RareSourceParametricEncoder.rightMass_tendsto
#print axioms Project.RareSourceParametricEncoder.rightMass_tendsto
#check @Project.RareSourceParametricEncoder.leftMass_tendsto
#print axioms Project.RareSourceParametricEncoder.leftMass_tendsto
#check @Project.RareSourceParametricEncoder.rightFailure_scale_tendsto
#print axioms Project.RareSourceParametricEncoder.rightFailure_scale_tendsto
#check @Project.RareSourceParametricEncoder.leftPositive_scale_tendsto
#print axioms Project.RareSourceParametricEncoder.leftPositive_scale_tendsto
#check @Project.RareSourceParametricEncoder.rightFailure_valid
#print axioms Project.RareSourceParametricEncoder.rightFailure_valid
#check @Project.RareSourceParametricEncoder.leftPositive_valid
#print axioms Project.RareSourceParametricEncoder.leftPositive_valid
#check @Project.RareSourceParametricEncoder.rightRisk_leading_limit
#print axioms Project.RareSourceParametricEncoder.rightRisk_leading_limit
#check @Project.RareSourceParametricEncoder.leftRisk_leading_limit
#print axioms Project.RareSourceParametricEncoder.leftRisk_leading_limit
#check @Project.RareSourceParametricEncoder.middlePosterior_tendsto
#print axioms Project.RareSourceParametricEncoder.middlePosterior_tendsto
#check @Project.RareSourceParametricEncoder.middleRisk_over_mass_tendsto
#print axioms Project.RareSourceParametricEncoder.middleRisk_over_mass_tendsto
#check @Project.RareSourceParametricEncoder.middleRisk_isBigO
#print axioms Project.RareSourceParametricEncoder.middleRisk_isBigO
#check @Project.RareSourceParametricEncoder.singletonRisk_isBigO
#print axioms Project.RareSourceParametricEncoder.singletonRisk_isBigO
#check @Project.RareSourceParametricEncoder.middleRisk_negligible
#print axioms Project.RareSourceParametricEncoder.middleRisk_negligible
#check @Project.RareSourceParametricEncoder.fine_risk_leading_limit
#print axioms Project.RareSourceParametricEncoder.fine_risk_leading_limit
#check @Project.RareSourceParametricEncoder.rightRisk_coarse_negligible
#print axioms Project.RareSourceParametricEncoder.rightRisk_coarse_negligible
#check @Project.RareSourceParametricEncoder.coarse_risk_leading_limit
#print axioms Project.RareSourceParametricEncoder.coarse_risk_leading_limit
#check @Project.RareSourceParametricEncoder.rightRisk_isBigO
#print axioms Project.RareSourceParametricEncoder.rightRisk_isBigO
#check @Project.RareSourceParametricEncoder.fine_risk_equivalent
#print axioms Project.RareSourceParametricEncoder.fine_risk_equivalent
#check @Project.RareSourceParametricEncoder.coarse_risk_equivalent
#print axioms Project.RareSourceParametricEncoder.coarse_risk_equivalent
#check @Project.RareSourceParametricRatios.parameterEncoder_half
#print axioms Project.RareSourceParametricRatios.parameterEncoder_half
#check @Project.RareSourceParametricRatios.fine_risk_over_mass_sqrt_tendsto
#print axioms Project.RareSourceParametricRatios.fine_risk_over_mass_sqrt_tendsto
#check @Project.RareSourceParametricRatios.fine_ratio_normalized_tendsto
#print axioms Project.RareSourceParametricRatios.fine_ratio_normalized_tendsto
#check @Project.RareSourceParametricRatios.coarse_ratio_normalized_tendsto
#print axioms Project.RareSourceParametricRatios.coarse_ratio_normalized_tendsto
#check @Project.RareSourceParametricRatios.fine_ratio_equivalent
#print axioms Project.RareSourceParametricRatios.fine_ratio_equivalent
#check @Project.RareSourceParametricRatios.coarse_ratio_equivalent
#print axioms Project.RareSourceParametricRatios.coarse_ratio_equivalent
#check @Project.RareSourceRecourse.recoveryError_lower
#print axioms Project.RareSourceRecourse.recoveryError_lower
#check @Project.RareSourceRecourse.recoveryError_attained
#print axioms Project.RareSourceRecourse.recoveryError_attained
#check @Project.RareSourceRecourse.recourse_eq
#print axioms Project.RareSourceRecourse.recourse_eq
#check @Project.RareSourceRecourse.label_joint
#print axioms Project.RareSourceRecourse.label_joint
#check @Project.RareSourceRecourse.entropyMass_pure_left
#print axioms Project.RareSourceRecourse.entropyMass_pure_left
#check @Project.RareSourceRecourse.entropyMass_pure_right
#print axioms Project.RareSourceRecourse.entropyMass_pure_right
#check @Project.RareSourceRecourse.entropyMass_equal_pair
#print axioms Project.RareSourceRecourse.entropyMass_equal_pair
#check @Project.RareSourceRecourse.conditionalLabelEntropy_eq
#print axioms Project.RareSourceRecourse.conditionalLabelEntropy_eq
#check @Project.RareSourceRecourse.old_partition_eq
#print axioms Project.RareSourceRecourse.old_partition_eq
#check @Project.RareSourceRecourse.fine_partition_eq
#print axioms Project.RareSourceRecourse.fine_partition_eq
#check @Project.RareSourceRecourse.split_partition_eq
#print axioms Project.RareSourceRecourse.split_partition_eq
#check @Project.RareSourceRecourse.split_refines_old
#print axioms Project.RareSourceRecourse.split_refines_old
#check @Project.RareSourceRecourse.fine_is_one_reassignment
#print axioms Project.RareSourceRecourse.fine_is_one_reassignment
#check @Project.RareSourceRecourse.reassigned_mass
#print axioms Project.RareSourceRecourse.reassigned_mass
#check @Project.RareSourceRecourse.eventual_exact_recourse
#print axioms Project.RareSourceRecourse.eventual_exact_recourse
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
#check @Project.SourceMassCorollaries.logarithmic_factor_dominates
#print axioms Project.SourceMassCorollaries.logarithmic_factor_dominates
#check @Project.SourceMassCorollaries.historical_source_mass_bound
#print axioms Project.SourceMassCorollaries.historical_source_mass_bound
#check @Project.SourceMassEnvelope.canonicalSource_preserves_risks
#print axioms Project.SourceMassEnvelope.canonicalSource_preserves_risks
#check @Project.SourceMassEnvelope.admissible_nonempty
#print axioms Project.SourceMassEnvelope.admissible_nonempty
#check @Project.SourceMassEnvelope.deterministicPrice_le
#print axioms Project.SourceMassEnvelope.deterministicPrice_le
#check @Project.SourceMassEnvelope.deterministicPrice_attained
#print axioms Project.SourceMassEnvelope.deterministicPrice_attained
#check @Project.SourceMassEnvelope.stochasticObjective_nonnegative
#print axioms Project.SourceMassEnvelope.stochasticObjective_nonnegative
#check @Project.SourceMassEnvelope.stochastic_values_bddBelow
#print axioms Project.SourceMassEnvelope.stochastic_values_bddBelow
#check @Project.SourceMassEnvelope.stochasticPrice_le
#print axioms Project.SourceMassEnvelope.stochasticPrice_le
#check @Project.SourceMassEnvelope.stochastic_le_deterministic
#print axioms Project.SourceMassEnvelope.stochastic_le_deterministic
#check @Project.SourceMassEnvelope.deterministicPrice_mass_bound
#print axioms Project.SourceMassEnvelope.deterministicPrice_mass_bound
#check @Project.SourceMassEnvelope.stochasticPrice_mass_bound
#print axioms Project.SourceMassEnvelope.stochasticPrice_mass_bound
#check @Project.SourceMassEnvelope.deterministic_values_bddAbove
#print axioms Project.SourceMassEnvelope.deterministic_values_bddAbove
#check @Project.SourceMassEnvelope.stochastic_values_bddAbove
#print axioms Project.SourceMassEnvelope.stochastic_values_bddAbove
#check @Project.SourceMassEnvelope.deterministicPrice_le_envelope
#print axioms Project.SourceMassEnvelope.deterministicPrice_le_envelope
#check @Project.SourceMassEnvelope.stochasticPrice_le_envelope
#print axioms Project.SourceMassEnvelope.stochasticPrice_le_envelope
#check @Project.SourceMassEnvelope.deterministicEnvelope_mass_bound
#print axioms Project.SourceMassEnvelope.deterministicEnvelope_mass_bound
#check @Project.SourceMassEnvelope.stochasticEnvelope_mass_bound
#print axioms Project.SourceMassEnvelope.stochasticEnvelope_mass_bound
#check @Project.SourceMassEnvelope.rareSource_admissible
#print axioms Project.SourceMassEnvelope.rareSource_admissible
#check @Project.SourceMassEnvelope.rareSource_deterministicPrice
#print axioms Project.SourceMassEnvelope.rareSource_deterministicPrice
#check @Project.SourceMassEnvelope.rareSource_stochasticPrice
#print axioms Project.SourceMassEnvelope.rareSource_stochasticPrice
#check @Project.SourceMassSharpOrder.massFactor_sqrt_log_bound
#print axioms Project.SourceMassSharpOrder.massFactor_sqrt_log_bound
#check @Project.SourceMassSharpOrder.family_lower_bounds
#print axioms Project.SourceMassSharpOrder.family_lower_bounds
#check @Project.SourceMassSharpOrder.rare_mass_log_inverse
#print axioms Project.SourceMassSharpOrder.rare_mass_log_inverse
#check @Project.SourceMassSharpOrder.log_inverse_ge_of_le_exp
#print axioms Project.SourceMassSharpOrder.log_inverse_ge_of_le_exp
#check @Project.SourceMassSharpOrder.sharp_source_mass_order
#print axioms Project.SourceMassSharpOrder.sharp_source_mass_order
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
#check @Project.Structural.Geometry.scale_pos
#print axioms Project.Structural.Geometry.scale_pos
#check @Project.Structural.Geometry.scale_sq
#print axioms Project.Structural.Geometry.scale_sq
#check @Project.Structural.Geometry.inner_from_coordinates
#print axioms Project.Structural.Geometry.inner_from_coordinates
#check @Project.Structural.Geometry.old_inner_old
#print axioms Project.Structural.Geometry.old_inner_old
#check @Project.Structural.Geometry.old_inner_scaledNew
#print axioms Project.Structural.Geometry.old_inner_scaledNew
#check @Project.Structural.Geometry.centered_indicator_inner
#print axioms Project.Structural.Geometry.centered_indicator_inner
#check @Project.Structural.Geometry.scaledNew_inner_scaledNew
#print axioms Project.Structural.Geometry.scaledNew_inner_scaledNew
#check @Project.Structural.Geometry.new_inner_new
#print axioms Project.Structural.Geometry.new_inner_new
#check @Project.Structural.Geometry.old_inner_new
#print axioms Project.Structural.Geometry.old_inner_new
#check @Project.Structural.Geometry.vector_sum_apply
#print axioms Project.Structural.Geometry.vector_sum_apply
#check @Project.Structural.Geometry.target_norm_sq
#print axioms Project.Structural.Geometry.target_norm_sq
#check @Project.Structural.Geometry.target_old_representation
#print axioms Project.Structural.Geometry.target_old_representation
#check @Project.Structural.Geometry.target_scaledNew_representation
#print axioms Project.Structural.Geometry.target_scaledNew_representation
#check @Project.Structural.Geometry.selected_sum
#print axioms Project.Structural.Geometry.selected_sum
#check @Project.Structural.Geometry.selected_square_sum
#print axioms Project.Structural.Geometry.selected_square_sum
#check @Project.Structural.Geometry.centered_selected_square_sum
#print axioms Project.Structural.Geometry.centered_selected_square_sum
#check @Project.Structural.Geometry.old_residual_square_sum
#print axioms Project.Structural.Geometry.old_residual_square_sum
#check @Project.Structural.Geometry.scaledFit_old_coordinate
#print axioms Project.Structural.Geometry.scaledFit_old_coordinate
#check @Project.Structural.Geometry.scaledFit_new_coordinate
#print axioms Project.Structural.Geometry.scaledFit_new_coordinate
#check @Project.Structural.Geometry.scaled_energy_decomposition
#print axioms Project.Structural.Geometry.scaled_energy_decomposition
#check @Project.Structural.Geometry.coefficient_cauchy_on
#print axioms Project.Structural.Geometry.coefficient_cauchy_on
#check @Project.Structural.Geometry.coefficient_energy_on_lower_bound
#print axioms Project.Structural.Geometry.coefficient_energy_on_lower_bound
#check @Project.Structural.Geometry.coefficient_energy_on_attained
#print axioms Project.Structural.Geometry.coefficient_energy_on_attained
#check @Project.Structural.Geometry.unitFit_eq_scaledFit
#print axioms Project.Structural.Geometry.unitFit_eq_scaledFit
#check @Project.Structural.Geometry.unitEnergy_eq_scaledEnergy
#print axioms Project.Structural.Geometry.unitEnergy_eq_scaledEnergy
#check @Project.Structural.Geometry.support_card_le
#print axioms Project.Structural.Geometry.support_card_le
#check @Project.Structural.Geometry.scaled_energy_lower_bound
#print axioms Project.Structural.Geometry.scaled_energy_lower_bound
#check @Project.Structural.Geometry.scaled_energy_minimizer
#print axioms Project.Structural.Geometry.scaled_energy_minimizer
#check @Project.Structural.Geometry.unit_energy_minimizer
#print axioms Project.Structural.Geometry.unit_energy_minimizer
#check @Project.Structural.Geometry.complete_new_energy_zero
#print axioms Project.Structural.Geometry.complete_new_energy_zero
#check @Project.Structural.Geometry.unit_energy_attained_minimum
#print axioms Project.Structural.Geometry.unit_energy_attained_minimum
#check @Project.Structural.Geometry.refitRisk_eq_mixedRisk
#print axioms Project.Structural.Geometry.refitRisk_eq_mixedRisk
#check @Project.Structural.Geometry.old_family_orthonormal
#print axioms Project.Structural.Geometry.old_family_orthonormal
#check @Project.Structural.Geometry.new_family_orthonormal
#print axioms Project.Structural.Geometry.new_family_orthonormal
#check @Project.Structural.Geometry.scale_div_eq_sqrt_ratio
#print axioms Project.Structural.Geometry.scale_div_eq_sqrt_ratio
#check @Project.Structural.Geometry.target_new_representation
#print axioms Project.Structural.Geometry.target_new_representation
#check @Project.Structural.Geometry.resident_card
#print axioms Project.Structural.Geometry.resident_card
#check @Project.Structural.Geometry.every_resident_decomposes
#print axioms Project.Structural.Geometry.every_resident_decomposes
#check @Project.Structural.Geometry.objective_eq
#print axioms Project.Structural.Geometry.objective_eq
#check @Project.Structural.Geometry.old_objective
#print axioms Project.Structural.Geometry.old_objective
#check @Project.Structural.Geometry.compact_objective
#print axioms Project.Structural.Geometry.compact_objective
#check @Project.Structural.Geometry.objective_increment
#print axioms Project.Structural.Geometry.objective_increment
#check @Project.Structural.Geometry.support_card_lt_of_ne_univ
#print axioms Project.Structural.Geometry.support_card_lt_of_ne_univ
#check @Project.Structural.Geometry.strict_admissible_move
#print axioms Project.Structural.Geometry.strict_admissible_move
#check @Project.Structural.Geometry.sharp_endpoint_objective
#print axioms Project.Structural.Geometry.sharp_endpoint_objective
#check @Project.Structural.Geometry.endpoint_tie
#print axioms Project.Structural.Geometry.endpoint_tie
#check @Project.Structural.Geometry.endpoint_improvement
#print axioms Project.Structural.Geometry.endpoint_improvement
#check @Project.Structural.Geometry.pure_deletion_risk
#print axioms Project.Structural.Geometry.pure_deletion_risk
#check @Project.Structural.Geometry.pure_deletion_tie_at_one
#print axioms Project.Structural.Geometry.pure_deletion_tie_at_one
#check @Project.Structural.Geometry.compact_unique_global
#print axioms Project.Structural.Geometry.compact_unique_global
#check @Project.Structural.Geometry.pure_addition_risk_zero
#print axioms Project.Structural.Geometry.pure_addition_risk_zero
#check @Project.Structural.Geometry.single_old_deletion_cost
#print axioms Project.Structural.Geometry.single_old_deletion_cost
#check @Project.Structural.Geometry.old_compact_objective_ratio
#print axioms Project.Structural.Geometry.old_compact_objective_ratio
#check @Project.Structural.Geometry.scale_gt_one
#print axioms Project.Structural.Geometry.scale_gt_one
#check @Project.Structural.Geometry.old_ne_new
#print axioms Project.Structural.Geometry.old_ne_new
#check @Project.Structural.Geometry.dictionaryFeature_injective
#print axioms Project.Structural.Geometry.dictionaryFeature_injective
#check @Project.Structural.Geometry.dictionary_resident_card
#print axioms Project.Structural.Geometry.dictionary_resident_card
#check @Project.Structural.Geometry.strict_trap_iff
#print axioms Project.Structural.Geometry.strict_trap_iff
#check @Project.Structural.Geometry.residentEnergy_pair
#print axioms Project.Structural.Geometry.residentEnergy_pair
#check @Project.Structural.Geometry.residentEnergy_eq
#print axioms Project.Structural.Geometry.residentEnergy_eq
#check @Project.Structural.Geometry.arbitrary_resident_minimum
#print axioms Project.Structural.Geometry.arbitrary_resident_minimum
#check @Project.Structural.Geometry.residentObjective_eq
#print axioms Project.Structural.Geometry.residentObjective_eq
#check @Project.Structural.Geometry.residentObjective_pair
#print axioms Project.Structural.Geometry.residentObjective_pair
#check @Project.Structural.Geometry.arbitrary_resident_strict_trap
#print axioms Project.Structural.Geometry.arbitrary_resident_strict_trap
#check @Project.Structural.Geometry.arbitrary_resident_compact_unique
#print axioms Project.Structural.Geometry.arbitrary_resident_compact_unique
#check @Project.Structural.Geometry.resident_width_ratio
#print axioms Project.Structural.Geometry.resident_width_ratio
#check @Project.Structural.Geometry.residentObjective_eq_infimum
#print axioms Project.Structural.Geometry.residentObjective_eq_infimum
#check @Project.Structural.Geometry.threshold_le_one
#print axioms Project.Structural.Geometry.threshold_le_one
#check @Project.Structural.Geometry.compact_unique_in_strict_trap
#print axioms Project.Structural.Geometry.compact_unique_in_strict_trap
#check @Project.Structural.Geometry.arbitrary_resident_strict_trap_iff
#print axioms Project.Structural.Geometry.arbitrary_resident_strict_trap_iff
#check @Project.Structural.AtomicFrontier.oneChange_counts
#print axioms Project.Structural.AtomicFrontier.oneChange_counts
#check @Project.Structural.AtomicFrontier.path_counts
#print axioms Project.Structural.AtomicFrontier.path_counts
#check @Project.Structural.AtomicFrontier.supportRisk_formula
#print axioms Project.Structural.AtomicFrontier.supportRisk_formula
#check @Project.Structural.AtomicFrontier.count_risk_nonneg
#print axioms Project.Structural.AtomicFrontier.count_risk_nonneg
#check @Project.Structural.AtomicFrontier.supportRisk_nonneg
#print axioms Project.Structural.AtomicFrontier.supportRisk_nonneg
#check @Project.Structural.AtomicFrontier.count_risk_antitone_new
#print axioms Project.Structural.AtomicFrontier.count_risk_antitone_new
#check @Project.Structural.AtomicFrontier.cuts_nonempty
#print axioms Project.Structural.AtomicFrontier.cuts_nonempty
#check @Project.Structural.AtomicFrontier.path_lower_bound
#print axioms Project.Structural.AtomicFrontier.path_lower_bound
#check @Project.Structural.AtomicFrontier.initialFeatures_mem
#print axioms Project.Structural.AtomicFrontier.initialFeatures_mem
#check @Project.Structural.AtomicFrontier.initialFeatures_card
#print axioms Project.Structural.AtomicFrontier.initialFeatures_card
#check @Project.Structural.AtomicFrontier.initialFeatures_full
#print axioms Project.Structural.AtomicFrontier.initialFeatures_full
#check @Project.Structural.AtomicFrontier.initialFeatures_zero
#print axioms Project.Structural.AtomicFrontier.initialFeatures_zero
#check @Project.Structural.AtomicFrontier.initialFeatures_succ
#print axioms Project.Structural.AtomicFrontier.initialFeatures_succ
#check @Project.Structural.AtomicFrontier.countSupport_card
#print axioms Project.Structural.AtomicFrontier.countSupport_card
#check @Project.Structural.AtomicFrontier.countSupport_risk
#print axioms Project.Structural.AtomicFrontier.countSupport_risk
#check @Project.Structural.AtomicFrontier.countSupport_add_old
#print axioms Project.Structural.AtomicFrontier.countSupport_add_old
#check @Project.Structural.AtomicFrontier.countSupport_add_new
#print axioms Project.Structural.AtomicFrontier.countSupport_add_new
#check @Project.Structural.AtomicFrontier.oneChange_symm
#print axioms Project.Structural.AtomicFrontier.oneChange_symm
#check @Project.Structural.AtomicFrontier.countSupport_step
#print axioms Project.Structural.AtomicFrontier.countSupport_step
#check @Project.Structural.AtomicFrontier.staircase_counts
#print axioms Project.Structural.AtomicFrontier.staircase_counts
#check @Project.Structural.AtomicFrontier.frontier_nonneg
#print axioms Project.Structural.AtomicFrontier.frontier_nonneg
#check @Project.Structural.AtomicFrontier.staircase_peak_le
#print axioms Project.Structural.AtomicFrontier.staircase_peak_le
#check @Project.Structural.AtomicFrontier.atomic_frontier_isLeast
#print axioms Project.Structural.AtomicFrontier.atomic_frontier_isLeast
#check @Project.Structural.AtomicFrontier.atomic_barrier_eq_frontier
#print axioms Project.Structural.AtomicFrontier.atomic_barrier_eq_frontier
#check @Project.Structural.AtomicFrontier.unionSupportPath_zero
#print axioms Project.Structural.AtomicFrontier.unionSupportPath_zero
#check @Project.Structural.AtomicFrontier.unionSupportPath_peak
#print axioms Project.Structural.AtomicFrontier.unionSupportPath_peak
#check @Project.Structural.AtomicFrontier.atomic_barrier_zero
#print axioms Project.Structural.AtomicFrontier.atomic_barrier_zero
#check @Project.Structural.AtomicFrontier.zero_risk_path_iff_width
#print axioms Project.Structural.AtomicFrontier.zero_risk_path_iff_width
#check @Project.Structural.AtomicFrontier.reciprocal_risk
#print axioms Project.Structural.AtomicFrontier.reciprocal_risk
#check @Project.Structural.AtomicFrontier.cut_reciprocal
#print axioms Project.Structural.AtomicFrontier.cut_reciprocal
#check @Project.Structural.AtomicFrontier.q_cut_bijection
#print axioms Project.Structural.AtomicFrontier.q_cut_bijection
#check @Project.Structural.AtomicFrontier.frontier_closed_form
#print axioms Project.Structural.AtomicFrontier.frontier_closed_form
#check @Project.Structural.AtomicFrontier.atomic_barrier_closed_form
#print axioms Project.Structural.AtomicFrontier.atomic_barrier_closed_form
#check @Project.Structural.AtomicFrontier.last_gap_exact_positive
#print axioms Project.Structural.AtomicFrontier.last_gap_exact_positive
#check @Project.Structural.AtomicFrontier.atomic_path_barrier_full
#print axioms Project.Structural.AtomicFrontier.atomic_path_barrier_full
#check @Project.Structural.Spectrum.block_factorization
#print axioms Project.Structural.Spectrum.block_factorization
#check @Project.Structural.Spectrum.reversed_factors
#print axioms Project.Structural.Spectrum.reversed_factors
#check @Project.Structural.Spectrum.small_charpoly
#print axioms Project.Structural.Spectrum.small_charpoly
#check @Project.Structural.Spectrum.block_charpoly
#print axioms Project.Structural.Spectrum.block_charpoly
#check @Project.Structural.Spectrum.block_charpoly_factored
#print axioms Project.Structural.Spectrum.block_charpoly_factored
#check @Project.Structural.Spectrum.block_roots
#print axioms Project.Structural.Spectrum.block_roots
#check @Project.Structural.Spectrum.selectedGram_eq_block
#print axioms Project.Structural.Spectrum.selectedGram_eq_block
#check @Project.Structural.Spectrum.cross_square
#print axioms Project.Structural.Spectrum.cross_square
#check @Project.Structural.Spectrum.selectedGram_charpoly
#print axioms Project.Structural.Spectrum.selectedGram_charpoly
#check @Project.Structural.Spectrum.selectedGram_roots
#print axioms Project.Structural.Spectrum.selectedGram_roots
#check @Project.Structural.Spectrum.selectedGram_pure
#print axioms Project.Structural.Spectrum.selectedGram_pure
#check @Project.Structural.Spectrum.selectedGram_pure_roots
#print axioms Project.Structural.Spectrum.selectedGram_pure_roots
#check @Project.Structural.Spectrum.selectedGram_hasEigenvalue_iff
#print axioms Project.Structural.Spectrum.selectedGram_hasEigenvalue_iff
#check @Project.Structural.Spectrum.full_union_roots
#print axioms Project.Structural.Spectrum.full_union_roots
#check @Project.Structural.Spectrum.mixed_support_risk_and_spectrum
#print axioms Project.Structural.Spectrum.mixed_support_risk_and_spectrum
