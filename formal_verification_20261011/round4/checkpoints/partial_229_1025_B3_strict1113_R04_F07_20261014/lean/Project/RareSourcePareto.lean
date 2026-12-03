import Project.RareSourceAsymptotics

set_option autoImplicit false
set_option maxRecDepth 4000

noncomputable section
namespace Project.RareSourcePareto
open scoped BigOperators Topology Asymptotics
open Filter Project.RareSourceFamily Project.RareSourcePartitions Project.RareSourceAsymptotics

abbrev Partition := Project.SourceMassHierarchy.Partition
abbrev Hierarchy := Project.SourceMassHierarchy.Hierarchy

def a (L : ℝ) := nearCost (anchorWeight L) (rareWeight L) (noise L) (interior L)
def b (L : ℝ) := farCost (anchorWeight L) (rareWeight L) (noise L) (interior L)
def r (L : ℝ) := rareCost (rareWeight L) (interior L)
def q (L : ℝ) := anchorCost (anchorWeight L) (noise L)
def t (L : ℝ) := oneAnchorCost (anchorWeight L) (rareWeight L) (noise L) (interior L)
def u (L : ℝ) := twoAnchorCost (anchorWeight L) (rareWeight L) (noise L) (interior L)
def baseline (L : ℝ) := Project.SourceMassHierarchy.baseline (sourceWeights L) (sourcePosteriors L)

def alpha (L : ℝ) := (baseline L+a L)/(baseline L+r L)
def beta (L : ℝ) := (baseline L+t L)/(baseline L+2*a L)

def levelRatio (L : ℝ) (H : Hierarchy) (j : Fin 4) : ℝ :=
  Project.SourceMassHierarchy.totalRisk (sourceWeights L) (sourcePosteriors L) (H.val j) /
    Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) j

/-- The original objective includes all four capacities. Endpoint removal is a
separate theorem to be derived from uniqueness of the one- and four-cell levels. -/
def hierarchyObjective (L : ℝ) (H : Hierarchy) : ℝ :=
  max (max (levelRatio L H 0) (levelRatio L H 1)) (max (levelRatio L H 2) (levelRatio L H 3))

def deterministicPrice (L : ℝ) : ℝ :=
  Project.PilotEnvelope.finiteMin (hierarchyObjective L)

structure CostOrder (L : ℝ) : Prop where
  rare_pos : 0 < r L
  rare_lt_near : r L < a L
  near_lt_far : a L < b L
  near_lt_anchor : a L < q L
  near_lt_triple : 2*a L < t L
  triple_lt_anchor_rare : t L < q L+r L
  near_lt_two_anchors : 2*a L < u L

lemma eventually_lt_of_scaled_limits (f g s : ℝ → ℝ) {x y : ℝ} (hxy : x < y)
    (hf : Tendsto (fun L => f L/s L) atTop (𝓝 x))
    (hg : Tendsto (fun L => g L/s L) atTop (𝓝 y))
    (hs : ∀ᶠ L in atTop, 0 < s L) : ∀ᶠ L in atTop, f L < g L := by
  filter_upwards [hs,(hg.sub hf).eventually_const_lt (sub_pos.mpr hxy)] with L hsL h
  exact (div_lt_div_iff_of_pos_right hsL).mp (by linarith)

lemma mass_parameter_tendsto_zero : Tendsto (fun L => rareWeight L*L) atTop (𝓝 0) := by
  simpa [rareWeight,mul_comm] using Real.tendsto_pow_mul_exp_neg_atTop_nhds_zero 1

lemma eventual_mass_parameter_pos : ∀ᶠ L in atTop, 0 < rareWeight L*L := by
  filter_upwards [eventually_gt_atTop (0:ℝ)] with L hL
  exact mul_pos (Real.exp_pos _) hL

lemma eventual_near_scale_pos : ∀ᶠ L in atTop, 0 < rareWeight L*interior L*L := by
  filter_upwards [eventually_gt_atTop (0:ℝ),eventual_interior_pos] with L hL hδ
  exact mul_pos (mul_pos (Real.exp_pos _) hδ) hL

lemma near_over_mass_parameter_tendsto :
    Tendsto (fun L => a L/(rareWeight L*L)) atTop (𝓝 0) := by
  have hh := nearCost_normalized_tendsto.mul interior_tendsto
  have hh' : Tendsto (fun L => (a L/(rareWeight L*interior L*L))*interior L) atTop (𝓝 0) := by
    simpa [a] using hh
  apply hh'.congr'
  filter_upwards [eventual_interior_pos] with L hδ
  field_simp [hδ.ne']

lemma rare_over_near_scale_tendsto :
    Tendsto (fun L => r L/(rareWeight L*interior L*L)) atTop (𝓝 0) := by
  have hh := rareCost_over_mass_tendsto.mul
    (tendsto_inv_atTop_zero.comp interior_times_parameter_tendsto)
  simpa only [r,Function.comp_def,div_eq_mul_inv,mul_inv_rev,mul_assoc,mul_left_comm,mul_comm,mul_zero,zero_mul] using hh

lemma near_tendsto_zero : Tendsto a atTop (𝓝 0) := by
  have hh := near_over_mass_parameter_tendsto.mul mass_parameter_tendsto_zero
  have hh' : Tendsto (fun L => (a L/(rareWeight L*L))*(rareWeight L*L)) atTop (𝓝 0) := by simpa using hh
  apply hh'.congr'
  filter_upwards [eventual_mass_parameter_pos] with L hL
  exact div_mul_cancel₀ _ hL.ne'

lemma rare_tendsto_zero : Tendsto r atTop (𝓝 0) := by
  have hh := rareCost_over_mass_tendsto.mul rareWeight_tendsto
  have hh' : Tendsto (fun L => (r L/rareWeight L)*rareWeight L) atTop (𝓝 0) := by simpa [r] using hh
  apply hh'.congr
  intro L
  exact div_mul_cancel₀ _ (Real.exp_pos (-L)).ne'

lemma one_anchor_tendsto_zero : Tendsto t atTop (𝓝 0) := by
  have hh := oneAnchorCost_normalized_tendsto.mul mass_parameter_tendsto_zero
  have hh' : Tendsto (fun L => (t L/(rareWeight L*L))*(rareWeight L*L)) atTop (𝓝 0) := by simpa [t] using hh
  apply hh'.congr'
  filter_upwards [eventual_mass_parameter_pos] with L hL
  exact div_mul_cancel₀ _ hL.ne'

lemma eventual_cost_order : ∀ᶠ L in atTop, CostOrder L := by
  have hlog : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hra : ∀ᶠ L in atTop, r L < a L :=
    eventually_lt_of_scaled_limits r a (fun L => rareWeight L*interior L*L) (x:=0) (y:=1) (by norm_num)
      rare_over_near_scale_tendsto nearCost_normalized_tendsto eventual_near_scale_pos
  have hab : ∀ᶠ L in atTop, a L < b L :=
    eventually_lt_of_scaled_limits a b (fun L => rareWeight L*L) (x:=0) (y:=1) (by norm_num)
      near_over_mass_parameter_tendsto farCost_normalized_tendsto eventual_mass_parameter_pos
  have hat : ∀ᶠ L in atTop, 2*a L < t L :=
    eventually_lt_of_scaled_limits (fun L => 2*a L) t (fun L => rareWeight L*L) (x:=0) (y:=1) (by norm_num)
      (by simpa only [mul_div_assoc,mul_zero] using near_over_mass_parameter_tendsto.const_mul 2)
      oneAnchorCost_normalized_tendsto eventual_mass_parameter_pos
  have haq := (anchorCost_tendsto.sub near_tendsto_zero).eventually_const_lt (show (0:ℝ) < Real.log 2-0 by simpa using hlog)
  have htu := ((anchorCost_tendsto.add rare_tendsto_zero).sub one_anchor_tendsto_zero).eventually_const_lt (show (0:ℝ) < Real.log 2+0-0 by simpa using hlog)
  have hau := (twoAnchorCost_tendsto.sub (near_tendsto_zero.const_mul 2)).eventually_const_lt (show (0:ℝ) < Real.log 2-2*0 by simpa using hlog)
  have hrpos := rareCost_over_mass_tendsto.eventually_const_lt (show 0 < 2*Real.log 2 by positivity)
  filter_upwards [hra,hab,hat,haq,htu,hau,hrpos] with L hra hab hat haq htu hau hrpos
  have hw : 0 < rareWeight L := Real.exp_pos _
  have hr : 0 < r L := by
    have hh := mul_pos hrpos hw
    change 0 < rareCost (rareWeight L) (Project.RareSourceFamily.interior L)
    simpa only [div_mul_cancel₀ _ hw.ne'] using hh
  refine ⟨hr,hra,hab,?_,hat,?_,?_⟩
  · change 0 < q L-a L at haq
    linarith
  · change 0 < q L+r L-t L at htu
    linarith
  · change 0 < u L-2*a L at hau
    linarith

lemma twoPartition_part (k : Fin 7) (i : Fin 4) :
    (twoPartition k).part i = if i ∈ twoRepresentatives k then twoRepresentatives k
      else Finset.univ \ twoRepresentatives k := by
  by_cases hi : i ∈ twoRepresentatives k
  · rw [ite_eq_left hi]
    exact (twoPartition k).part_eq_of_mem (by rw [twoPartition_parts]; simp) hi
  · rw [ite_eq_right hi]
    exact (twoPartition k).part_eq_of_mem (by rw [twoPartition_parts]; simp) (by simp [hi])

lemma rare_pair_refines_two_iff (k : Fin 7) :
    threePartition 4 ≤ twoPartition k ↔ k = 0 ∨ k = 3 ∨ k = 4 := by
  change Project.FourStatePartitions.pairPartition 1 2 (by decide) ≤ twoPartition k ↔ _
  rw [Project.FourStatePartitions.pair_refines_iff,twoPartition_part,twoPartition_part]
  fin_cases k <;> decide +kernel

lemma near_pair_refines_near_cut : threePartition 0 ≤ twoPartition 1 := by
  change Project.FourStatePartitions.pairPartition 0 1 (by decide) ≤ twoPartition 1
  rw [Project.FourStatePartitions.pair_refines_iff,twoPartition_part,twoPartition_part]
  decide +kernel

lemma near_hierarchy_exists : ∃ H : Hierarchy,
    H.val 1 = twoPartition 1 ∧ H.val 2 = threePartition 0 :=
  Project.FourStatePartitions.complete_from_middle _ _ (twoPartition_card 1)
    (threePartition_card 0) near_pair_refines_near_cut

lemma rare_hierarchy_exists : ∃ H : Hierarchy,
    H.val 1 = twoPartition 0 ∧ H.val 2 = threePartition 4 :=
  Project.FourStatePartitions.complete_from_middle _ _ (twoPartition_card 0)
    (threePartition_card 4) ((rare_pair_refines_two_iff 0).mpr (by simp))


lemma family_weights_positive (L : ℝ) (hL : 16 ≤ L) : ∀ i, 0 < sourceWeights L i := by
  have hh := family_valid_for_large_parameter L hL
  exact fun i => hh.2.1.trans_le (hh.1 i)

lemma family_anchor_positive (L : ℝ) (hL : 16 ≤ L) : 0 < anchorWeight L :=
  family_weights_positive L hL 0

lemma two_cost (L : ℝ) (hL : 16 ≤ L) (k : Fin 7) :
    Project.SourceMassHierarchy.distortion (sourceWeights L) (sourcePosteriors L) (twoPartition k) =
      ![t L,2*a L,2*b L,q L+r L,t L,u L,u L] k :=
  twoPartition_cost _ _ _ _ (family_anchor_positive L hL) (Real.exp_pos _) k

lemma three_cost (L : ℝ) (hL : 16 ≤ L) (k : Fin 6) :
    Project.SourceMassHierarchy.distortion (sourceWeights L) (sourcePosteriors L) (threePartition k) =
      ![a L,a L,b L,b L,r L,q L] k :=
  threePartition_cost _ _ _ _ (family_anchor_positive L hL) (Real.exp_pos _) k

lemma baseline_positive (L : ℝ) (hL : 16 ≤ L) : 0 < baseline L := by
  have hv := family_valid_for_large_parameter L hL
  have hc := family_anchor_positive L hL
  have hw := hv.2.1
  have hε0 : 0 < noise L := sq_pos_of_pos hw
  have hε1 : noise L < 1 := by
    have hh := hv.2.2.1 0 1
    change 0 < anchorWeight L * (1-noise L) at hh
    nlinarith
  have hδ0 : 0 ≤ interior L := (hv.2.2.2.1 1).1 0
  have hδ1 : interior L ≤ 1 := by
    have hh := (hv.2.2.2.1 1).1 1
    change 0 ≤ 1-interior L at hh
    linarith
  have he := Real.binEntropy_pos hε0 hε1
  have hd := Real.binEntropy_nonneg hδ0 hδ1
  unfold baseline sourceWeights sourcePosteriors
  rw [source_baseline]
  exact add_pos_of_pos_of_nonneg (mul_pos (by positivity) he) (mul_nonneg (by positivity) hd)

lemma flat_two_eq (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L) :
    Project.SourceMassHierarchy.flatOptimum (sourceWeights L) (sourcePosteriors L) 1 = 2*a L := by
  have hc := family_anchor_positive L hL
  have hw : 0 < rareWeight L := Real.exp_pos _
  have hall (k : Fin 7) : 2*a L ≤ Project.SourceMassHierarchy.distortion
      (sourceWeights L) (sourcePosteriors L) (twoPartition k) := by
    rw [two_cost L hL]
    fin_cases k <;> dsimp <;>
      linarith [ho.near_lt_triple,ho.near_lt_far,ho.triple_lt_anchor_rare,ho.near_lt_two_anchors]
  apply le_antisymm
  · have hh := Project.SourceMassHierarchy.flatOptimum_le (sourceWeights L) (sourcePosteriors L) 1
      ⟨twoPartition 1,twoPartition_card 1⟩
    rw [two_cost L hL] at hh
    exact hh
  · obtain ⟨Q,hQ⟩ := Project.SourceMassHierarchy.flatOptimum_attained (sourceWeights L) (sourcePosteriors L) 1
    obtain ⟨k,hk⟩ := twoPartition_complete Q.val Q.property
    rw [← hQ,hk]
    exact hall k

lemma flat_three_eq (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L) :
    Project.SourceMassHierarchy.flatOptimum (sourceWeights L) (sourcePosteriors L) 2 = r L :=
  flat_three_eq_rare _ _ _ _ (family_anchor_positive L hL) (Real.exp_pos _)
    ho.rare_lt_near.le (ho.rare_lt_near.trans ho.near_lt_far).le
    (ho.rare_lt_near.trans ho.near_lt_anchor).le

lemma flat_two_total_eq (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L) :
    Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 1 =
      baseline L+2*a L := by
  rw [Project.SourceMassHierarchy.flatTotalOptimum_eq,flat_two_eq L hL ho]
  rfl

lemma flat_three_total_eq (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L) :
    Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 2 =
      baseline L+r L := by
  rw [Project.SourceMassHierarchy.flatTotalOptimum_eq,flat_three_eq L hL ho]
  rfl

lemma flat_total_positive (L : ℝ) (hL : 16 ≤ L) (j : Fin 4) :
    0 < Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) j := by
  rw [Project.SourceMassHierarchy.flatTotalOptimum_eq]
  exact add_pos_of_pos_of_nonneg (baseline_positive L hL)
    (Project.SourceMassHierarchy.flatOptimum_nonnegative _ _ (family_weights_positive L hL)
      (family_valid_for_large_parameter L hL).2.2.2.1 j)

lemma levelRatio_ge_one (L : ℝ) (hL : 16 ≤ L) (H : Hierarchy) (j : Fin 4) :
    1 ≤ levelRatio L H j := by
  apply (le_div_iff₀ (flat_total_positive L hL j)).mpr
  rw [one_mul,Project.SourceMassHierarchy.flatTotalOptimum_eq,
    Project.SourceMassHierarchy.totalRisk_eq_baseline_add_distortion]
  have hh := Project.SourceMassHierarchy.flatOptimum_le (sourceWeights L) (sourcePosteriors L) j ⟨H.val j,H.property.1 j⟩
  linarith only [hh]

lemma one_cell_unique (Q : Partition) (hQ : Q.parts.card = 1) : Q = ⊤ :=
  Project.FourStatePartitions.eq_of_refines_card Q ⊤ le_top
    (hQ.trans Project.FourStatePartitions.top_card.symm)

lemma four_cells_unique (Q : Partition) (hQ : Q.parts.card = 4) : Q = ⊥ := by
  apply (Project.FourStatePartitions.eq_of_refines_card ⊥ Q bot_le ?_).symm
  simpa using hQ.symm

lemma endpoint_ratio (L : ℝ) (hL : 16 ≤ L) (H : Hierarchy) (j : Fin 4)
    (hj : j = 0 ∨ j = 3) : levelRatio L H j = 1 := by
  have hsame (Q : Project.SourceMassHierarchy.AtLevel j) : Q.val = H.val j := by
    rcases hj with rfl | rfl
    · exact (one_cell_unique Q.val Q.property).trans (one_cell_unique (H.val 0) (H.property.1 0)).symm
    · exact (four_cells_unique Q.val Q.property).trans (four_cells_unique (H.val 3) (H.property.1 3)).symm
  have he : Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) j =
      Project.SourceMassHierarchy.totalRisk (sourceWeights L) (sourcePosteriors L) (H.val j) := by
    obtain ⟨Q,hQ⟩ := Project.SourceMassHierarchy.flatOptimum_attained (sourceWeights L) (sourcePosteriors L) j
    rw [Project.SourceMassHierarchy.flatTotalOptimum_eq,← hQ,hsame Q,
      Project.SourceMassHierarchy.totalRisk_eq_baseline_add_distortion]
  unfold levelRatio
  rw [← he]
  exact div_self (flat_total_positive L hL j).ne'

lemma objective_middle_levels (L : ℝ) (hL : 16 ≤ L) (H : Hierarchy) :
    hierarchyObjective L H = max (levelRatio L H 1) (levelRatio L H 2) := by
  unfold hierarchyObjective
  rw [endpoint_ratio L hL H 0 (Or.inl rfl),endpoint_ratio L hL H 3 (Or.inr rfl),
    max_eq_right (levelRatio_ge_one L hL H 1),max_eq_left (levelRatio_ge_one L hL H 2)]

lemma alpha_gt_one (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L) : 1 < alpha L := by
  have hd : 0 < baseline L+r L := add_pos (baseline_positive L hL) ho.rare_pos
  exact (one_lt_div hd).mpr (by linarith [ho.rare_lt_near])

lemma beta_gt_one (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L) : 1 < beta L := by
  have ha := ho.rare_pos.trans ho.rare_lt_near
  have hd : 0 < baseline L+2*a L := add_pos (baseline_positive L hL) (by positivity)
  exact (one_lt_div hd).mpr (by linarith [ho.near_lt_triple])

/-- Actual nested partitions force the rare-pair merger to coarsen to one of
three specified cuts. Every other three-cell partition pays at least the near cost. -/
theorem hierarchy_pareto_dominance (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L) (H : Hierarchy) :
    (1 ≤ levelRatio L H 1 ∧ alpha L ≤ levelRatio L H 2) ∨
    (beta L ≤ levelRatio L H 1 ∧ 1 ≤ levelRatio L H 2) := by
  have hc := family_anchor_positive L hL
  have hw : 0 < rareWeight L := Real.exp_pos _
  obtain ⟨k,hk⟩ := threePartition_complete (H.val 2) (H.property.1 2)
  by_cases he : k = 4
  · right
    refine ⟨?_,levelRatio_ge_one L hL H 2⟩
    obtain ⟨i,hi⟩ := twoPartition_complete (H.val 1) (H.property.1 1)
    have href := H.property.2 1 2 (by decide)
    rw [hk,he,hi] at href
    have hindices := (rare_pair_refines_two_iff i).mp href
    have hcost : t L ≤ Project.SourceMassHierarchy.distortion (sourceWeights L) (sourcePosteriors L) (H.val 1) := by
      rw [hi,two_cost L hL]
      rcases hindices with rfl | rfl | rfl
      · exact le_rfl
      · exact ho.triple_lt_anchor_rare.le
      · exact le_rfl
    unfold beta levelRatio
    rw [flat_two_total_eq L hL ho,Project.SourceMassHierarchy.totalRisk_eq_baseline_add_distortion]
    exact div_le_div_of_nonneg_right (by change baseline L+_ ≤ baseline L+_; linarith)
      (by rw [← flat_two_total_eq L hL ho]; exact (flat_total_positive L hL 1).le)
  · left
    refine ⟨levelRatio_ge_one L hL H 1,?_⟩
    have hcost : a L ≤ Project.SourceMassHierarchy.distortion (sourceWeights L) (sourcePosteriors L) (H.val 2) := by
      rw [hk,three_cost L hL]
      fin_cases k <;> dsimp at he ⊢ <;>
        first | exact le_rfl | exact ho.near_lt_far.le | exact ho.near_lt_anchor.le | exact False.elim (he rfl)
    unfold alpha levelRatio
    rw [flat_three_total_eq L hL ho,Project.SourceMassHierarchy.totalRisk_eq_baseline_add_distortion]
    exact div_le_div_of_nonneg_right (by change baseline L+_ ≤ baseline L+_; linarith)
      (by rw [← flat_three_total_eq L hL ho]; exact (flat_total_positive L hL 2).le)

lemma pareto_vectors_attained (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L) :
    (∃ H : Hierarchy, levelRatio L H 1 = 1 ∧ levelRatio L H 2 = alpha L) ∧
    (∃ H : Hierarchy, levelRatio L H 1 = beta L ∧ levelRatio L H 2 = 1) := by
  have hc := family_anchor_positive L hL
  have hw : 0 < rareWeight L := Real.exp_pos _
  have h2 := flat_total_positive L hL 1
  have h3 := flat_total_positive L hL 2
  rw [flat_two_total_eq L hL ho] at h2
  rw [flat_three_total_eq L hL ho] at h3
  constructor
  · obtain ⟨H,hH1,hH2⟩ := near_hierarchy_exists
    refine ⟨H,?_,?_⟩
    · unfold levelRatio
      rw [hH1,flat_two_total_eq L hL ho,Project.SourceMassHierarchy.totalRisk_eq_baseline_add_distortion,
        two_cost L hL]
      exact div_self h2.ne'
    · unfold levelRatio
      rw [hH2,flat_three_total_eq L hL ho,Project.SourceMassHierarchy.totalRisk_eq_baseline_add_distortion,
        three_cost L hL]
      rfl
  · obtain ⟨H,hH1,hH2⟩ := rare_hierarchy_exists
    refine ⟨H,?_,?_⟩
    · unfold levelRatio
      rw [hH1,flat_two_total_eq L hL ho,Project.SourceMassHierarchy.totalRisk_eq_baseline_add_distortion,
        two_cost L hL]
      rfl
    · unfold levelRatio
      rw [hH2,flat_three_total_eq L hL ho,Project.SourceMassHierarchy.totalRisk_eq_baseline_add_distortion,
        three_cost L hL]
      exact div_self h3.ne'

/-- The exact optimum is over every complete four-level hierarchy, with no
assumption that a candidate frontier exhausts the feasible model. -/
theorem deterministic_price_eq (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L) :
    deterministicPrice L = min (alpha L) (beta L) := by
  classical
  apply le_antisymm
  · apply le_min
    · obtain ⟨H,h1,h2⟩ := (pareto_vectors_attained L hL ho).1
      have hh : deterministicPrice L ≤ hierarchyObjective L H := by
        unfold deterministicPrice Project.PilotEnvelope.finiteMin
        exact Finset.inf'_le _ (Finset.mem_univ H)
      rw [objective_middle_levels L hL H,h1,h2,max_eq_right (alpha_gt_one L hL ho).le] at hh
      exact hh
    · obtain ⟨H,h1,h2⟩ := (pareto_vectors_attained L hL ho).2
      have hh : deterministicPrice L ≤ hierarchyObjective L H := by
        unfold deterministicPrice Project.PilotEnvelope.finiteMin
        exact Finset.inf'_le _ (Finset.mem_univ H)
      rw [objective_middle_levels L hL H,h1,h2,max_eq_left (beta_gt_one L hL ho).le] at hh
      exact hh
  · unfold deterministicPrice Project.PilotEnvelope.finiteMin
    apply Finset.le_inf'
    intro H _
    rw [objective_middle_levels L hL H]
    rcases hierarchy_pareto_dominance L hL ho H with hh | hh
    · exact (min_le_left _ _).trans (hh.2.trans (le_max_right _ _))
    · exact (min_le_right _ _).trans (hh.1.trans (le_max_left _ _))

/-- Full original eventual Pareto proposition: actual flat minima, dominance,
attainment, and the minimum over all deterministic complete hierarchies. -/
theorem eventual_exact_pareto : ∀ᶠ L in atTop,
    Project.SourceMassHierarchy.flatOptimum (sourceWeights L) (sourcePosteriors L) 1 = 2*a L ∧
    Project.SourceMassHierarchy.flatOptimum (sourceWeights L) (sourcePosteriors L) 2 = r L ∧
    deterministicPrice L = min (alpha L) (beta L) ∧
    (∀ H : Hierarchy,
      (1 ≤ levelRatio L H 1 ∧ alpha L ≤ levelRatio L H 2) ∨
      (beta L ≤ levelRatio L H 1 ∧ 1 ≤ levelRatio L H 2)) ∧
    (∃ H : Hierarchy, levelRatio L H 1 = 1 ∧ levelRatio L H 2 = alpha L) ∧
    (∃ H : Hierarchy, levelRatio L H 1 = beta L ∧ levelRatio L H 2 = 1) := by
  filter_upwards [eventual_cost_order,eventually_ge_atTop (16:ℝ)] with L ho hL
  exact ⟨flat_two_eq L hL ho,flat_three_eq L hL ho,deterministic_price_eq L hL ho,
    hierarchy_pareto_dominance L hL ho,(pareto_vectors_attained L hL ho).1,
    (pareto_vectors_attained L hL ho).2⟩

end Project.RareSourcePareto
