import Project.RareSourceStochasticUpper

set_option autoImplicit false
set_option maxHeartbeats 500000

noncomputable section
namespace Project.RareSourceMainRemainder
open scoped BigOperators Topology Asymptotics
open Filter Project.RareSourceFamily Project.RareSourcePartitions Project.RareSourceAsymptotics
open Project.RareSourcePareto Project.RareSourcePriceLimits

abbrev Partition := Project.SourceMassHierarchy.Partition

/-- Unique flat optimizer among all actual two-cell partitions. -/
theorem two_excess_minimizer_iff (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L)
    (Q : Partition) (hQ : Q.parts.card = 2) :
    Project.SourceMassHierarchy.distortion (sourceWeights L) (sourcePosteriors L) Q =
      Project.SourceMassHierarchy.flatOptimum (sourceWeights L) (sourcePosteriors L) 1 ↔
    Q = twoPartition 1 := by
  constructor
  · intro h
    obtain ⟨k,hk⟩ := twoPartition_complete Q hQ
    rw [hk,two_cost L hL,flat_two_eq L hL ho] at h
    have he : k=1 := by
      fin_cases k <;> dsimp at h ⊢ <;>
        first | rfl | linarith [ho.near_lt_triple,ho.near_lt_far,
          ho.triple_lt_anchor_rare,ho.near_lt_two_anchors]
    exact hk.trans (congrArg twoPartition he)
  · rintro rfl
    rw [two_cost L hL,flat_two_eq L hL ho]
    rfl

/-- Unique flat optimizer among all actual three-cell partitions. -/
theorem three_excess_minimizer_iff (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L)
    (Q : Partition) (hQ : Q.parts.card = 3) :
    Project.SourceMassHierarchy.distortion (sourceWeights L) (sourcePosteriors L) Q =
      Project.SourceMassHierarchy.flatOptimum (sourceWeights L) (sourcePosteriors L) 2 ↔
    Q = threePartition 4 := by
  constructor
  · intro h
    obtain ⟨k,hk⟩ := threePartition_complete Q hQ
    rw [hk,three_cost L hL,flat_three_eq L hL ho] at h
    have he : k=4 := by
      fin_cases k <;> dsimp at h ⊢ <;>
        first | rfl | linarith [ho.rare_lt_near,ho.near_lt_far,ho.near_lt_anchor]
    exact hk.trans (congrArg threePartition he)
  · rintro rfl
    rw [three_cost L hL,flat_three_eq L hL ho]
    rfl

theorem two_total_minimizer_iff (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L)
    (Q : Partition) (hQ : Q.parts.card = 2) :
    Project.SourceMassHierarchy.totalRisk (sourceWeights L) (sourcePosteriors L) Q =
      Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 1 ↔
    Q = twoPartition 1 := by
  rw [Project.SourceMassHierarchy.totalRisk_eq_baseline_add_distortion,
    Project.SourceMassHierarchy.flatTotalOptimum_eq,add_left_cancel_iff]
  exact two_excess_minimizer_iff L hL ho Q hQ

theorem three_total_minimizer_iff (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L)
    (Q : Partition) (hQ : Q.parts.card = 3) :
    Project.SourceMassHierarchy.totalRisk (sourceWeights L) (sourcePosteriors L) Q =
      Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 2 ↔
    Q = threePartition 4 := by
  rw [Project.SourceMassHierarchy.totalRisk_eq_baseline_add_distortion,
    Project.SourceMassHierarchy.flatTotalOptimum_eq,add_left_cancel_iff]
  exact three_excess_minimizer_iff L hL ho Q hQ

/-- The CostOrder hypotheses used in the finite algebra are derived eventually
from the actual noisy source family, rather than assumed in this source clause. -/
theorem eventual_unique_flat_minimizers : ∀ᶠ L in atTop,
    (∀ Q : Partition, Q.parts.card=2 →
      (Project.SourceMassHierarchy.totalRisk (sourceWeights L) (sourcePosteriors L) Q =
        Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 1 ↔
       Q=twoPartition 1)) ∧
    (∀ Q : Partition, Q.parts.card=3 →
      (Project.SourceMassHierarchy.totalRisk (sourceWeights L) (sourcePosteriors L) Q =
        Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 2 ↔
       Q=threePartition 4)) := by
  filter_upwards [eventual_cost_order,eventually_ge_atTop (16:ℝ)] with L ho hL
  exact ⟨two_total_minimizer_iff L hL ho,three_total_minimizer_iff L hL ho⟩

def excessLevelRatio (L : ℝ) (H : Hierarchy) (j : Fin 4) : ℝ :=
  Project.SourceMassHierarchy.distortion (sourceWeights L) (sourcePosteriors L) (H.val j) /
    Project.SourceMassHierarchy.flatOptimum (sourceWeights L) (sourcePosteriors L) j

/-- The original equation uses only capacities two and three, hence the
zero-distortion singleton endpoint never requires a ratio convention. -/
def excessObjective (L : ℝ) (H : Hierarchy) : ℝ :=
  max (excessLevelRatio L H 1) (excessLevelRatio L H 2)

def excessPrice (L : ℝ) : ℝ := Project.PilotEnvelope.finiteMin (excessObjective L)
def excessAlpha (L : ℝ) : ℝ := a L/r L
def excessBeta (L : ℝ) : ℝ := t L/(2*a L)

lemma excess_middle_positive (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L)
    (j : Fin 4) (hj : j=1 ∨ j=2) :
    0 < Project.SourceMassHierarchy.flatOptimum (sourceWeights L) (sourcePosteriors L) j := by
  rcases hj with rfl | rfl
  · rw [flat_two_eq L hL ho]
    have ha := ho.rare_pos.trans ho.rare_lt_near
    positivity
  · rw [flat_three_eq L hL ho]
    exact ho.rare_pos

lemma excess_ratio_ge_one (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L)
    (H : Hierarchy) (j : Fin 4) (hj : j=1 ∨ j=2) : 1 ≤ excessLevelRatio L H j := by
  apply (le_div_iff₀ (excess_middle_positive L hL ho j hj)).mpr
  rw [one_mul]
  exact Project.SourceMassHierarchy.flatOptimum_le (sourceWeights L) (sourcePosteriors L)
    j ⟨H.val j,H.property.1 j⟩

lemma excess_alpha_gt_one (L : ℝ) (ho : CostOrder L) : 1 < excessAlpha L :=
  (one_lt_div ho.rare_pos).mpr ho.rare_lt_near

lemma excess_beta_gt_one (L : ℝ) (ho : CostOrder L) : 1 < excessBeta L := by
  have ha := ho.rare_pos.trans ho.rare_lt_near
  exact (one_lt_div (by positivity)).mpr ho.near_lt_triple

/-- Derived dominance for actual complete hierarchies, cancelling the common
baseline from the already derived total-risk inequalities. -/
theorem excess_pareto_dominance (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L) (H : Hierarchy) :
    (1 ≤ excessLevelRatio L H 1 ∧ excessAlpha L ≤ excessLevelRatio L H 2) ∨
    (excessBeta L ≤ excessLevelRatio L H 1 ∧ 1 ≤ excessLevelRatio L H 2) := by
  have ha := ho.rare_pos.trans ho.rare_lt_near
  rcases hierarchy_pareto_dominance L hL ho H with hh | hh
  · left
    refine ⟨excess_ratio_ge_one L hL ho H 1 (Or.inl rfl),?_⟩
    have hd : 0 < baseline L+r L := add_pos (baseline_positive L hL) ho.rare_pos
    have hc := hh.2
    unfold alpha levelRatio at hc
    rw [flat_three_total_eq L hL ho,Project.SourceMassHierarchy.totalRisk_eq_baseline_add_distortion] at hc
    have hcost : a L ≤ Project.SourceMassHierarchy.distortion
        (sourceWeights L) (sourcePosteriors L) (H.val 2) := by
      have hc' := (div_le_div_iff_of_pos_right hd).mp hc
      change baseline L+a L ≤ baseline L+_ at hc'
      linarith
    unfold excessAlpha excessLevelRatio
    rw [flat_three_eq L hL ho]
    exact div_le_div_of_nonneg_right hcost ho.rare_pos.le
  · right
    refine ⟨?_,excess_ratio_ge_one L hL ho H 2 (Or.inr rfl)⟩
    have hd : 0 < baseline L+2*a L := add_pos (baseline_positive L hL) (by positivity)
    have hc := hh.1
    unfold beta levelRatio at hc
    rw [flat_two_total_eq L hL ho,Project.SourceMassHierarchy.totalRisk_eq_baseline_add_distortion] at hc
    have hcost : t L ≤ Project.SourceMassHierarchy.distortion
        (sourceWeights L) (sourcePosteriors L) (H.val 1) := by
      have hc' := (div_le_div_iff_of_pos_right hd).mp hc
      change baseline L+t L ≤ baseline L+_ at hc'
      linarith
    unfold excessBeta excessLevelRatio
    rw [flat_two_eq L hL ho]
    exact div_le_div_of_nonneg_right hcost (by positivity)

theorem excess_vectors_attained (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L) :
    (∃ H : Hierarchy, excessLevelRatio L H 1=1 ∧ excessLevelRatio L H 2=excessAlpha L) ∧
    (∃ H : Hierarchy, excessLevelRatio L H 1=excessBeta L ∧ excessLevelRatio L H 2=1) := by
  have ha : 0 < a L := ho.rare_pos.trans ho.rare_lt_near
  constructor
  · obtain ⟨H,h1,h2⟩ := near_hierarchy_exists
    refine ⟨H,?_,?_⟩
    · unfold excessLevelRatio
      rw [h1,two_cost L hL,flat_two_eq L hL ho]
      change (2*a L)/(2*a L)=1
      exact div_self (mul_pos (by norm_num) ha).ne'
    · unfold excessLevelRatio
      rw [h2,three_cost L hL,flat_three_eq L hL ho]
      rfl
  · obtain ⟨H,h1,h2⟩ := rare_hierarchy_exists
    refine ⟨H,?_,?_⟩
    · unfold excessLevelRatio
      rw [h1,two_cost L hL,flat_two_eq L hL ho]
      rfl
    · unfold excessLevelRatio
      rw [h2,three_cost L hL,flat_three_eq L hL ho]
      exact div_self ho.rare_pos.ne'

theorem excess_price_eq (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L) :
    excessPrice L = min (excessAlpha L) (excessBeta L) := by
  classical
  apply le_antisymm
  · apply le_min
    · obtain ⟨H,h1,h2⟩ := (excess_vectors_attained L hL ho).1
      have hh : excessPrice L ≤ excessObjective L H := by
        unfold excessPrice Project.PilotEnvelope.finiteMin
        exact Finset.inf'_le _ (Finset.mem_univ H)
      rw [excessObjective,h1,h2,max_eq_right (excess_alpha_gt_one L ho).le] at hh
      exact hh
    · obtain ⟨H,h1,h2⟩ := (excess_vectors_attained L hL ho).2
      have hh : excessPrice L ≤ excessObjective L H := by
        unfold excessPrice Project.PilotEnvelope.finiteMin
        exact Finset.inf'_le _ (Finset.mem_univ H)
      rw [excessObjective,h1,h2,max_eq_left (excess_beta_gt_one L ho).le] at hh
      exact hh
  · unfold excessPrice Project.PilotEnvelope.finiteMin
    apply Finset.le_inf'
    intro H _
    unfold excessObjective
    rcases excess_pareto_dominance L hL ho H with hh | hh
    · exact (min_le_left _ _).trans (hh.2.trans (le_max_right _ _))
    · exact (min_le_right _ _).trans (hh.1.trans (le_max_left _ _))

lemma excess_alpha_normalized_tendsto :
    Tendsto (fun L => excessAlpha L/Real.sqrt L) atTop (𝓝 deterministicCoefficient) := by
  have hlog : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hh := near_over_mass_sqrt_tendsto.div rareCost_over_mass_tendsto
    (show 2*Real.log 2 ≠ 0 by positivity)
  have hc : Real.sqrt (Real.log 2)/(2*Real.log 2) = deterministicCoefficient := by
    have hs := Real.sq_sqrt hlog.le
    have hp : Real.sqrt (Real.log 2) ≠ 0 := (Real.sqrt_pos.mpr hlog).ne'
    unfold deterministicCoefficient
    field_simp
    nlinarith
  have hh' : Tendsto (fun L => (a L/(rareWeight L*Real.sqrt L))/(r L/rareWeight L))
      atTop (𝓝 deterministicCoefficient) := by
    simpa only [Pi.div_apply,r,hc] using! hh
  apply hh'.congr'
  filter_upwards [eventually_ge_atTop (16:ℝ),eventual_cost_order] with L hL ho
  have hw : rareWeight L ≠ 0 := (Real.exp_pos (-L)).ne'
  have hs : Real.sqrt L ≠ 0 := (Real.sqrt_pos.mpr (by linarith)).ne'
  have hr := ho.rare_pos.ne'
  unfold excessAlpha
  field_simp

lemma excess_beta_normalized_tendsto :
    Tendsto (fun L => excessBeta L/Real.sqrt L) atTop (𝓝 deterministicCoefficient) := by
  have hlog : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hh := oneAnchorCost_normalized_tendsto.div (near_over_mass_sqrt_tendsto.const_mul 2)
    (show 2*Real.sqrt (Real.log 2) ≠ 0 by positivity)
  have hh' : Tendsto (fun L => (t L/(rareWeight L*L))/(2*a L/(rareWeight L*Real.sqrt L)))
      atTop (𝓝 deterministicCoefficient) := by
    simpa only [Pi.div_apply,← mul_div_assoc,t,deterministicCoefficient] using! hh
  apply hh'.congr'
  filter_upwards [eventually_ge_atTop (16:ℝ),eventual_cost_order] with L hL ho
  have hL0 : 0 < L := by linarith
  have hw : rareWeight L ≠ 0 := (Real.exp_pos (-L)).ne'
  have hs : Real.sqrt L ≠ 0 := (Real.sqrt_pos.mpr hL0).ne'
  have ha : a L ≠ 0 := (ho.rare_pos.trans ho.rare_lt_near).ne'
  have hsquare := Real.sq_sqrt hL0.le
  unfold excessBeta
  field_simp
  rw [hsquare]

theorem excess_price_normalized_tendsto :
    Tendsto (fun L => excessPrice L/Real.sqrt L) atTop (𝓝 deterministicCoefficient) := by
  have hh := excess_alpha_normalized_tendsto.min excess_beta_normalized_tendsto
  have hh' : Tendsto (fun L => min (excessAlpha L) (excessBeta L)/Real.sqrt L)
      atTop (𝓝 deterministicCoefficient) := by
    simpa only [min_self,min_div_div_right (Real.sqrt_nonneg _)] using hh
  apply hh'.congr'
  filter_upwards [eventually_ge_atTop (16:ℝ),eventual_cost_order] with L hL ho
  rw [excess_price_eq L hL ho]

/-- The source's deterministic asymptotic also holds for excess risk over all
complete hierarchies, with the same exact leading constant. -/
theorem excess_price_equivalent :
    excessPrice ~[atTop] (fun L => Real.sqrt L/(2*Real.sqrt (Real.log 2))) := by
  have hh := excess_price_normalized_tendsto.div_const deterministicCoefficient
  have hh' : Tendsto (fun L => excessPrice L/Real.sqrt L/deterministicCoefficient)
      atTop (𝓝 1) := by simpa only [div_self coefficient_positive.ne'] using hh
  apply Asymptotics.isEquivalent_of_tendsto_one
  convert hh' using 1
  ext L
  simp only [Pi.div_apply,deterministicCoefficient,div_eq_mul_inv,mul_inv_rev,inv_inv]
  ring

/-- Full original thm:main: both actual total-risk optima, unique flat
partitions for all sufficiently large L, and the all-hierarchy excess formula. -/
theorem rare_source_main_full :
    deterministicPrice ~[atTop] (fun L => Real.sqrt L/(2*Real.sqrt (Real.log 2))) ∧
    Project.RareSourceStochasticConverse.stochasticPrice ~[atTop]
      (fun L => Real.sqrt L/(4*Real.sqrt (Real.log 2))) ∧
    (∀ᶠ L in atTop,
      (∀ Q : Partition, Q.parts.card=2 →
        (Project.SourceMassHierarchy.totalRisk (sourceWeights L) (sourcePosteriors L) Q =
          Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 1 ↔
         Q=twoPartition 1)) ∧
      (∀ Q : Partition, Q.parts.card=3 →
        (Project.SourceMassHierarchy.totalRisk (sourceWeights L) (sourcePosteriors L) Q =
          Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 2 ↔
         Q=threePartition 4))) ∧
    excessPrice ~[atTop] (fun L => Real.sqrt L/(2*Real.sqrt (Real.log 2))) :=
  ⟨deterministic_price_equivalent,Project.RareSourceStochasticUpper.stochastic_price_equivalent,
    eventual_unique_flat_minimizers,excess_price_equivalent⟩

end Project.RareSourceMainRemainder
