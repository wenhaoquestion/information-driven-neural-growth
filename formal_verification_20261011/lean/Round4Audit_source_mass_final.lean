import Project.FiniteKLDistortion
import Project.FourStatePartitions
import Project.SourceMassHierarchy
set_option format.width 140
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
