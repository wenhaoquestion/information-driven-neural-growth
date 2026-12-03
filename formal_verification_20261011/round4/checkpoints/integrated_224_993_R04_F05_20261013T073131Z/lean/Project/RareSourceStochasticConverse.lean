import Project.FiniteChannels
import Project.FiniteNestedExtension

set_option autoImplicit false
set_option maxRecDepth 4000

noncomputable section
namespace Project.RareSourceStochasticConverse
open scoped BigOperators Topology
open Filter Project.FiniteKLDistortion Project.FiniteChannels Project.FiniteNestedExtension
open Project.RareSourceFamily Project.RareSourcePareto Project.RareSourceMixtures

variable {Y : Type*} [Fintype Y]

lemma partition_risk_pointwise (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ)
    (Q : Project.SourceMassHierarchy.Partition) :
    Project.SourceMassHierarchy.totalRisk p P Q =
      ∑ i,p i*Project.SourceMassHierarchy.entropy (centroid p P (Q.part i)) := by
  calc
    Project.SourceMassHierarchy.totalRisk p P Q =
        ∑ S ∈ Q.parts,∑ i ∈ S,p i*Project.SourceMassHierarchy.entropy (centroid p P S) := by
      unfold Project.SourceMassHierarchy.totalRisk mass
      simp_rw [Finset.sum_mul]
    _ = ∑ S ∈ Q.parts,∑ i ∈ S,p i*Project.SourceMassHierarchy.entropy (centroid p P (Q.part i)) := by
      apply Finset.sum_congr rfl
      intro S hS
      apply Finset.sum_congr rfl
      intro i hi
      rw [Q.part_eq_of_mem hS hi]
    _ = _ := Project.SourceMassHierarchy.partition_sum Q _

/-- Equality between an actual deterministic channel's conditional entropy
and the actual partition risk, even when some output labels are unused. -/
theorem deterministic_risk_eq_partition (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ)
    (hP : ∀ i,∑ y,P i y = 1) {k : ℕ} (f : Fin 4 → Fin k) :
    channelRisk p P (deterministic f) =
      Project.SourceMassHierarchy.totalRisk p P (functionPartition f) := by
  rw [deterministic_risk_pointwise p P f hP,partition_risk_pointwise]
  apply Finset.sum_congr rfl
  intro i _
  rw [functionPartition_part]
  apply congrArg (fun v : Y → ℝ => p i*Project.SourceMassHierarchy.entropy v)
  funext y
  rw [deterministic_joint_fiber,deterministic_mass_fiber p P f hP]
  rfl

abbrev Tables := (Fin 4 → Fin 3) × (Fin 3 → Fin 2)

def tableHierarchy (U : Tables) : Hierarchy := Classical.choose (function_table_extension U.1 U.2)

lemma tableHierarchy_refines (U : Tables) :
    (tableHierarchy U).val 1 ≤ functionPartition (U.2 ∘ U.1) ∧
    (tableHierarchy U).val 2 ≤ functionPartition U.1 :=
  Classical.choose_spec (function_table_extension U.1 U.2)

lemma tableHierarchy_risk (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ)
    (hp : ∀ i,0 < p i) (hP : ∀ i,IsDistribution (P i)) (U : Tables) :
    Project.SourceMassHierarchy.totalRisk p P ((tableHierarchy U).val 1) ≤
      channelRisk p P (deterministic (U.2 ∘ U.1)) ∧
    Project.SourceMassHierarchy.totalRisk p P ((tableHierarchy U).val 2) ≤
      channelRisk p P (deterministic U.1) := by
  have hc := tableHierarchy_refines U
  constructor
  · rw [deterministic_risk_eq_partition p P (fun i => (hP i).2),
      Project.SourceMassHierarchy.totalRisk_eq_baseline_add_distortion,
      Project.SourceMassHierarchy.totalRisk_eq_baseline_add_distortion]
    have hh := Project.SourceMassHierarchy.distortion_refinement_mono p P hp hP _ _ hc.1
    linarith only [hh]
  · rw [deterministic_risk_eq_partition p P (fun i => (hP i).2),
      Project.SourceMassHierarchy.totalRisk_eq_baseline_add_distortion,
      Project.SourceMassHierarchy.totalRisk_eq_baseline_add_distortion]
    have hh := Project.SourceMassHierarchy.distortion_refinement_mono p P hp hP _ _ hc.2
    linarith only [hh]

def stochasticObjective (L : ℝ) (K : Channel (Fin 4) (Fin 3)) (G : Channel (Fin 3) (Fin 2)) : ℝ :=
  max (channelRisk (sourceWeights L) (sourcePosteriors L) (compose K.val G.val) /
    Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 1)
    (channelRisk (sourceWeights L) (sourcePosteriors L) K.val /
    Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 2)

def stochasticPrice (L : ℝ) : ℝ :=
  sInf {v | ∃ K : Channel (Fin 4) (Fin 3), ∃ G : Channel (Fin 3) (Fin 2), stochasticObjective L K G = v}

/-- Every pair of arbitrary finite stochastic channels is compared with a
constructed probability distribution on actual complete hierarchies. -/
theorem stochastic_converse (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L)
    (K : Channel (Fin 4) (Fin 3)) (G : Channel (Fin 3) (Fin 2)) :
    mixedPrice L ≤ stochasticObjective L K G := by
  let μ : Tables → ℝ := pairTableWeight K.val G.val
  let ν : Hierarchy → ℝ := pushWeight μ tableHierarchy
  have hμ : ∀ U,0 ≤ μ U := pairTableWeight_nonnegative K G
  have hμsum : ∑ U,μ U = 1 := pairTableWeight_sum K G
  have hν : IsHierarchyDistribution ν := by
    constructor
    · exact pushWeight_nonnegative μ tableHierarchy hμ
    · rw [pushWeight_sum μ tableHierarchy,hμsum]
  have hp := family_weights_positive L hL
  have hP := (family_valid_for_large_parameter L hL).2.2.2.1
  have hrandom := random_function_risk_bounds (sourceWeights L) (sourcePosteriors L)
    (fun i => (hp i).le) (fun i y => (hP i).1 y) K G
  have hcoarse : (∑ U,μ U*Project.SourceMassHierarchy.totalRisk (sourceWeights L) (sourcePosteriors L)
      ((tableHierarchy U).val 1)) ≤ channelRisk (sourceWeights L) (sourcePosteriors L) (compose K.val G.val) := by
    apply le_trans _ hrandom.2
    exact Finset.sum_le_sum (fun U _ => mul_le_mul_of_nonneg_left
      (tableHierarchy_risk _ _ hp hP U).1 (hμ U))
  have hfine : (∑ U,μ U*Project.SourceMassHierarchy.totalRisk (sourceWeights L) (sourcePosteriors L)
      ((tableHierarchy U).val 2)) ≤ channelRisk (sourceWeights L) (sourcePosteriors L) K.val := by
    apply le_trans _ hrandom.1
    exact Finset.sum_le_sum (fun U _ => mul_le_mul_of_nonneg_left
      (tableHierarchy_risk _ _ hp hP U).2 (hμ U))
  have hcoarseRatio : (∑ H,ν H*levelRatio L H 1) ≤
      channelRisk (sourceWeights L) (sourcePosteriors L) (compose K.val G.val) /
        Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 1 := by
    rw [pushWeight_expectation μ tableHierarchy]
    unfold levelRatio
    simp_rw [← mul_div_assoc]
    rw [← Finset.sum_div]
    exact div_le_div_of_nonneg_right hcoarse (flat_total_positive L hL 1).le
  have hfineRatio : (∑ H,ν H*levelRatio L H 2) ≤
      channelRisk (sourceWeights L) (sourcePosteriors L) K.val /
        Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 2 := by
    rw [pushWeight_expectation μ tableHierarchy]
    unfold levelRatio
    simp_rw [← mul_div_assoc]
    rw [← Finset.sum_div]
    exact div_le_div_of_nonneg_right hfine (flat_total_positive L hL 2).le
  rw [mixed_price_eq L hL ho]
  exact (every_mixture_lower_bound L hL ho ν hν).trans (max_le_max hcoarseRatio hfineRatio)

/-- Full original random-function converse, with eventual source hypotheses discharged. -/
theorem eventual_stochastic_converse : ∀ᶠ L in atTop,
    ∀ K : Channel (Fin 4) (Fin 3), ∀ G : Channel (Fin 3) (Fin 2),
      mixedPrice L ≤ stochasticObjective L K G := by
  filter_upwards [eventually_ge_atTop (16:ℝ),eventual_cost_order] with L hL ho
  exact stochastic_converse L hL ho

lemma stochasticPrice_lower_bound (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L) :
    mixedPrice L ≤ stochasticPrice L := by
  let K : Channel (Fin 4) (Fin 3) := ⟨deterministic (fun _ => 0),deterministic_isDistribution _⟩
  let G : Channel (Fin 3) (Fin 2) := ⟨deterministic (fun _ => 0),deterministic_isDistribution _⟩
  unfold stochasticPrice
  have hm : stochasticObjective L K G ∈
      {v : ℝ | ∃ K : Channel (Fin 4) (Fin 3), ∃ G : Channel (Fin 3) (Fin 2), stochasticObjective L K G = v} :=
    ⟨K,G,rfl⟩
  apply le_csInf ⟨_,hm⟩
  rintro v ⟨K',G',rfl⟩
  exact stochastic_converse L hL ho K' G'

end Project.RareSourceStochasticConverse
