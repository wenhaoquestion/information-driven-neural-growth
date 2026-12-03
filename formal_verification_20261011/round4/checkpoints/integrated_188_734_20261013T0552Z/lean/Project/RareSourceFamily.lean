import Project.SourceMassHierarchy
import Mathlib.Analysis.SpecialFunctions.BinaryEntropy
import Mathlib.Analysis.Asymptotics.AsymptoticEquivalent

set_option autoImplicit false

/-!
The concrete rare-source family from the four-state obstruction. This module
builds the actual binary posterior model before any asymptotic conclusion.
Source parameters: w=exp(-L), epsilon=w^2, delta=sqrt(log 2/L), c=(1-2w)/2.
-/
noncomputable section
namespace Project.RareSourceFamily
open scoped BigOperators Topology
open Filter
open Project.FiniteKLDistortion

abbrev Partition := Project.SourceMassHierarchy.Partition

def bernoulli (x : ℝ) : Fin 2 → ℝ := ![x,1-x]
def weights (c w : ℝ) : Fin 4 → ℝ := ![c,w,w,c]
def locations (ε δ : ℝ) : Fin 4 → ℝ := ![ε,δ,1-δ,1-ε]
def posteriors (ε δ : ℝ) (i : Fin 4) : Fin 2 → ℝ := bernoulli (locations ε δ i)

def rareWeight (L : ℝ) : ℝ := Real.exp (-L)
def noise (L : ℝ) : ℝ := (rareWeight L)^2
def interior (L : ℝ) : ℝ := Real.sqrt (Real.log 2/L)
def anchorWeight (L : ℝ) : ℝ := (1-2*rareWeight L)/2

def sourceWeights (L : ℝ) : Fin 4 → ℝ := weights (anchorWeight L) (rareWeight L)
def sourcePosteriors (L : ℝ) : Fin 4 → Fin 2 → ℝ := posteriors (noise L) (interior L)

def merge (α β s t : ℝ) : ℝ :=
  (α+β)*Real.binEntropy ((α*s+β*t)/(α+β)) - α*Real.binEntropy s - β*Real.binEntropy t

def nearCost (c w ε δ : ℝ) : ℝ := merge c w ε δ
def farCost (c w ε δ : ℝ) : ℝ := merge c w ε (1-δ)
def rareCost (w δ : ℝ) : ℝ := 2*w*(Real.log 2-Real.binEntropy δ)
def anchorCost (c ε : ℝ) : ℝ := 2*c*(Real.log 2-Real.binEntropy ε)
def oneAnchorCost (c w ε δ : ℝ) : ℝ := rareCost w δ + merge c (2*w) ε (1/2)
def twoAnchorCost (c w ε δ : ℝ) : ℝ := anchorCost c ε + merge (2*c) w (1/2) δ

lemma bernoulli_isDistribution (x : ℝ) (hx : 0 ≤ x) (hx1 : x ≤ 1) :
    IsDistribution (bernoulli x) := by
  constructor
  · intro y
    fin_cases y <;> simp [bernoulli] <;> linarith
  · simp [bernoulli, Fin.sum_univ_two]

lemma bernoulli_entropy (x : ℝ) :
    Project.SourceMassHierarchy.entropy (bernoulli x) = Real.binEntropy x := by
  simp [Project.SourceMassHierarchy.entropy, bernoulli, Fin.sum_univ_two,
    xlog, Real.binEntropy, Real.log_inv]
  ring

lemma cell_entropy_identity {I Y : Type*} [Fintype Y]
    (p : I → ℝ) (P : I → Y → ℝ) (S : Finset I) :
    cellDistortion p P S = mass p S * Project.SourceMassHierarchy.entropy (centroid p P S) -
      ∑ i ∈ S, p i * Project.SourceMassHierarchy.entropy (P i) := by
  unfold cellDistortion labelDistortion Project.SourceMassHierarchy.entropy
  simp_rw [Finset.sum_sub_distrib, mul_neg, Finset.mul_sum]
  rw [Finset.sum_comm]
  simp_rw [Finset.sum_neg_distrib]
  ring

lemma bernoulli_centroid {I : Type*} (p η : I → ℝ) (S : Finset I)
    (hm : mass p S ≠ 0) :
    centroid p (fun i => bernoulli (η i)) S =
      bernoulli ((∑ i ∈ S, p i*η i)/mass p S) := by
  funext y
  fin_cases y
  · simp [centroid, moment, bernoulli]
  · change (∑ i ∈ S, p i*(1-η i))/mass p S =
      1-(∑ i ∈ S, p i*η i)/mass p S
    simp_rw [mul_sub, mul_one, Finset.sum_sub_distrib]
    change (mass p S - ∑ i ∈ S, p i*η i)/mass p S =
      1 - (∑ i ∈ S, p i*η i)/mass p S
    field_simp

lemma binary_cell_distortion {I : Type*} (p η : I → ℝ) (S : Finset I)
    (hm : mass p S ≠ 0) :
    cellDistortion p (fun i => bernoulli (η i)) S =
      mass p S * Real.binEntropy ((∑ i ∈ S, p i*η i)/mass p S) -
        ∑ i ∈ S, p i*Real.binEntropy (η i) := by
  rw [cell_entropy_identity, bernoulli_centroid p η S hm, bernoulli_entropy]
  simp_rw [bernoulli_entropy]

lemma weights_sum (c w : ℝ) : (∑ i, weights c w i) = 2*c+2*w := by
  simp [weights, Fin.sum_univ_succ]
  ring

lemma weights_positive (c w : ℝ) (hc : 0 < c) (hw : 0 < w) :
    ∀ i, 0 < weights c w i := by
  intro i
  fin_cases i <;> simp [weights, hc, hw]

lemma posteriors_isDistribution (ε δ : ℝ) (hε : 0 ≤ ε) (hε1 : ε ≤ 1)
    (hδ : 0 ≤ δ) (hδ1 : δ ≤ 1) : ∀ i, IsDistribution (posteriors ε δ i) := by
  intro i
  apply bernoulli_isDistribution
  · fin_cases i <;> simp [locations] <;> linarith
  · fin_cases i <;> simp [locations] <;> linarith

lemma posterior_full_support (ε δ : ℝ) (hε : 0 < ε) (hε1 : ε < 1)
    (hδ : 0 < δ) (hδ1 : δ < 1) : ∀ i y, 0 < posteriors ε δ i y := by
  intro i y
  fin_cases i <;> fin_cases y <;> simp [posteriors, locations, bernoulli] <;> linarith

lemma sourceWeights_sum (L : ℝ) : ∑ i, sourceWeights L i = 1 := by
  rw [sourceWeights, weights_sum]
  unfold anchorWeight
  ring

lemma source_baseline (c w ε δ : ℝ) :
    Project.SourceMassHierarchy.baseline (weights c w) (posteriors ε δ) =
      2*c*Real.binEntropy ε + 2*w*Real.binEntropy δ := by
  unfold Project.SourceMassHierarchy.baseline posteriors
  simp_rw [bernoulli_entropy]
  simp [weights, locations, Fin.sum_univ_succ]
  ring

lemma source_label_marginal (c w ε δ : ℝ) (hnorm : 2*c+2*w = 1) :
    ∑ i, weights c w i * posteriors ε δ i 0 = 1/2 := by
  simp [weights, posteriors, locations, bernoulli, Fin.sum_univ_succ]
  nlinarith

lemma cell_pair (c w ε δ : ℝ) (hc : 0 < c) (hw : 0 < w) (i j : Fin 4) (hij : i ≠ j) :
    cellDistortion (weights c w) (posteriors ε δ) {i,j} =
      merge (weights c w i) (weights c w j) (locations ε δ i) (locations ε δ j) := by
  have hm : mass (weights c w) {i,j} ≠ 0 :=
    (mass_pos _ _ (weights_positive c w hc hw) (by simp)).ne'
  rw [show posteriors ε δ = (fun i => bernoulli (locations ε δ i)) from rfl,
    binary_cell_distortion _ _ _ hm]
  simp [mass, hij, merge]
  ring

lemma merge_comm (α β s t : ℝ) : merge α β s t = merge β α t s := by
  unfold merge
  rw [add_comm β α, add_comm (β*t) (α*s)]
  ring

lemma merge_complement (α β s t : ℝ) (h : α+β ≠ 0) :
    merge α β (1-s) (1-t) = merge α β s t := by
  have he : (α*(1-s)+β*(1-t))/(α+β) = 1-(α*s+β*t)/(α+β) := by
    field_simp; ring
  simp [merge, he]

lemma symmetric_merge (α x : ℝ) (hα : α ≠ 0) :
    merge α α x (1-x) = 2*α*(Real.log 2-Real.binEntropy x) := by
  have he : (α*x+α*(1-x))/(α+α) = (2:ℝ)⁻¹ := by field_simp; ring
  rw [merge, he, Real.binEntropy_two_inv, Real.binEntropy_one_sub]
  ring

lemma pair_near_left (c w ε δ : ℝ) (hc : 0 < c) (hw : 0 < w) :
    cellDistortion (weights c w) (posteriors ε δ) {0,1} = nearCost c w ε δ := by
  rw [cell_pair c w ε δ hc hw 0 1 (by decide)]
  simp [weights, locations, nearCost]

lemma pair_near_right (c w ε δ : ℝ) (hc : 0 < c) (hw : 0 < w) :
    cellDistortion (weights c w) (posteriors ε δ) {2,3} = nearCost c w ε δ := by
  rw [cell_pair c w ε δ hc hw 2 3 (by decide)]
  change merge w c (1-δ) (1-ε) = nearCost c w ε δ
  rw [merge_comm, merge_complement c w ε δ (by positivity)]
  rfl

lemma pair_far_left (c w ε δ : ℝ) (hc : 0 < c) (hw : 0 < w) :
    cellDistortion (weights c w) (posteriors ε δ) {0,2} = farCost c w ε δ := by
  rw [cell_pair c w ε δ hc hw 0 2 (by decide)]
  simp [weights, locations, farCost]

lemma pair_far_right (c w ε δ : ℝ) (hc : 0 < c) (hw : 0 < w) :
    cellDistortion (weights c w) (posteriors ε δ) {1,3} = farCost c w ε δ := by
  rw [cell_pair c w ε δ hc hw 1 3 (by decide)]
  simp only [weights, locations, Matrix.cons_val_one, Matrix.cons_val_three]
  rw [merge_comm]
  have he := merge_complement c w ε (1-δ) (by positivity : c+w ≠ 0)
  simpa [farCost] using he

lemma pair_rare (c w ε δ : ℝ) (hc : 0 < c) (hw : 0 < w) :
    cellDistortion (weights c w) (posteriors ε δ) {1,2} = rareCost w δ := by
  rw [cell_pair c w ε δ hc hw 1 2 (by decide)]
  simp only [weights, locations, Matrix.cons_val_one, Matrix.cons_val_two]
  exact symmetric_merge w δ hw.ne'

lemma pair_anchors (c w ε δ : ℝ) (hc : 0 < c) (hw : 0 < w) :
    cellDistortion (weights c w) (posteriors ε δ) {0,3} = anchorCost c ε := by
  rw [cell_pair c w ε δ hc hw 0 3 (by decide)]
  simp only [weights, locations, Matrix.cons_val_zero, Matrix.cons_val_three]
  exact symmetric_merge c ε hc.ne'


lemma family_valid_for_large_parameter (L : ℝ) (hL : 16 ≤ L) :
    (∀ i, rareWeight L ≤ sourceWeights L i) ∧
    (0 < rareWeight L) ∧
    (∀ i y, 0 < sourceWeights L i * sourcePosteriors L i y) ∧
    (∀ i, IsDistribution (sourcePosteriors L i)) ∧
    (∑ i, sourceWeights L i * sourcePosteriors L i 0) = 1/2 := by
  have hLpos : 0 < L := by linarith
  have hwpos : 0 < rareWeight L := Real.exp_pos _
  have hwsmall : rareWeight L < 1/4 := by
    have he : 4 < Real.exp L := by linarith [Real.add_one_le_exp L]
    rw [rareWeight, Real.exp_neg, ← one_div]
    apply (div_lt_div_iff₀ (Real.exp_pos L) (by norm_num : (0:ℝ)<4)).mpr
    linarith
  have hlogpos : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hlogsmall : Real.log 2 < 1 := by
    have h := Real.log_lt_sub_one_of_pos (by norm_num : (0:ℝ)<2) (by norm_num : (2:ℝ)≠1)
    linarith
  have hδpos : 0 < interior L := Real.sqrt_pos.mpr (div_pos hlogpos hLpos)
  have hδsq : (interior L)^2 = Real.log 2/L := Real.sq_sqrt (div_pos hlogpos hLpos).le
  have hδsmall : interior L < 1 := by
    have hquot : Real.log 2/L < 1 := (div_lt_one hLpos).mpr (by linarith)
    nlinarith
  have hεpos : 0 < noise L := sq_pos_of_pos hwpos
  have hεsmall : noise L < 1 := by unfold noise; nlinarith
  have hcw : rareWeight L ≤ anchorWeight L := by unfold anchorWeight; linarith
  have hcpos : 0 < anchorWeight L := hwpos.trans_le hcw
  have hmasses : ∀ i, rareWeight L ≤ sourceWeights L i := by
    intro i
    fin_cases i <;> simp [sourceWeights,weights] <;> linarith
  have hpost := posterior_full_support (noise L) (interior L) hεpos hεsmall hδpos hδsmall
  refine ⟨hmasses,hwpos,?_,?_,?_⟩
  · intro i y
    exact mul_pos (hwpos.trans_le (hmasses i)) (hpost i y)
  · exact posteriors_isDistribution _ _ hεpos.le hεsmall.le hδpos.le hδsmall.le
  · apply source_label_marginal
    unfold anchorWeight
    ring

lemma rare_mass_is_actual_minimum (L : ℝ) (hL : 16 ≤ L) :
    (∀ i, rareWeight L ≤ sourceWeights L i) ∧ sourceWeights L 1 = rareWeight L := by
  exact ⟨(family_valid_for_large_parameter L hL).1,rfl⟩


/-- A global small-probability entropy remainder bound; it is stronger than
needed for the source asymptotics and includes both endpoint probabilities. -/
lemma binary_entropy_remainder (x : ℝ) (hx : 0 ≤ x) (hx1 : x ≤ 1) :
    0 ≤ Real.binEntropy x + x*Real.log x ∧
    Real.binEntropy x + x*Real.log x ≤ x := by
  rw [Real.binEntropy_eq_negMulLog_add_negMulLog_one_sub]
  have he : Real.negMulLog x + Real.negMulLog (1-x) + x*Real.log x =
      Real.negMulLog (1-x) := by unfold Real.negMulLog; ring
  rw [he]
  exact ⟨Real.negMulLog_nonneg (by linarith) (by linarith),
    by simpa using Real.negMulLog_le_one_sub_self (show 0 ≤ 1-x by linarith)⟩

lemma mass_entropy_remainder (M z : ℝ) (hM : 0 < M) (hz : 0 ≤ z) (hzM : z ≤ M) :
    0 ≤ M*Real.binEntropy (z/M) + z*Real.log (z/M) ∧
    M*Real.binEntropy (z/M) + z*Real.log (z/M) ≤ z := by
  have h := binary_entropy_remainder (z/M) (div_nonneg hz hM.le) ((div_le_one hM).mpr hzM)
  have he : M*(Real.binEntropy (z/M)+(z/M)*Real.log (z/M)) =
      M*Real.binEntropy (z/M)+z*Real.log (z/M) := by field_simp
  constructor
  · rw [← he]
    exact mul_nonneg hM.le h.1
  · have hh := mul_le_mul_of_nonneg_left h.2 hM.le
    rw [he] at hh
    simpa only [mul_div_cancel₀ _ hM.ne'] using hh


lemma three_cell_cost_classification (c w ε δ : ℝ) (hc : 0 < c) (hw : 0 < w)
    (Q : Partition) (hQ : Q.parts.card = 3) :
    Project.SourceMassHierarchy.distortion (weights c w) (posteriors ε δ) Q = nearCost c w ε δ ∨
    Project.SourceMassHierarchy.distortion (weights c w) (posteriors ε δ) Q = farCost c w ε δ ∨
    Project.SourceMassHierarchy.distortion (weights c w) (posteriors ε δ) Q = rareCost w δ ∨
    Project.SourceMassHierarchy.distortion (weights c w) (posteriors ε δ) Q = anchorCost c ε := by
  obtain ⟨i,j,hij,he⟩ := Project.FourStatePartitions.three_cells_are_pair Q hQ
  rw [he, Project.SourceMassHierarchy.distortion_pair_parts _ _ (weights_positive c w hc hw)
    _ i j hij (Project.FourStatePartitions.pairPartition_parts i j hij)]
  have h01 := pair_near_left c w ε δ hc hw
  have h23 := pair_near_right c w ε δ hc hw
  have h02 := pair_far_left c w ε δ hc hw
  have h13 := pair_far_right c w ε δ hc hw
  have h12 := pair_rare c w ε δ hc hw
  have h03 := pair_anchors c w ε δ hc hw
  have h10 := h01
  rw [Finset.pair_comm] at h10
  have h32 := h23
  rw [Finset.pair_comm] at h32
  have h20 := h02
  rw [Finset.pair_comm] at h20
  have h31 := h13
  rw [Finset.pair_comm] at h31
  have h21 := h12
  rw [Finset.pair_comm] at h21
  have h30 := h03
  rw [Finset.pair_comm] at h30
  fin_cases i <;> fin_cases j
  all_goals first
    | exact False.elim (hij rfl)
    | exact (Or.inl) h01
    | exact (Or.inl) h10
    | exact (Or.inl) h23
    | exact (Or.inl) h32
    | exact (fun h => Or.inr (Or.inl h)) h02
    | exact (fun h => Or.inr (Or.inl h)) h20
    | exact (fun h => Or.inr (Or.inl h)) h13
    | exact (fun h => Or.inr (Or.inl h)) h31
    | exact (fun h => Or.inr (Or.inr (Or.inl h))) h12
    | exact (fun h => Or.inr (Or.inr (Or.inl h))) h21
    | exact (fun h => Or.inr (Or.inr (Or.inr h))) h03
    | exact (fun h => Or.inr (Or.inr (Or.inr h))) h30

/-- The three-state flat optimum is derived from every actual partition and an
explicit attaining pair partition. The ordering assumptions are supplied by
the eventual asymptotic estimates, not assumed in the final family theorem. -/
lemma flat_three_eq_rare (c w ε δ : ℝ) (hc : 0 < c) (hw : 0 < w)
    (hra : rareCost w δ ≤ nearCost c w ε δ)
    (hrb : rareCost w δ ≤ farCost c w ε δ)
    (hrq : rareCost w δ ≤ anchorCost c ε) :
    Project.SourceMassHierarchy.flatOptimum (weights c w) (posteriors ε δ) 2 = rareCost w δ := by
  apply le_antisymm
  · let Q := Project.FourStatePartitions.pairPartition 1 2 (by decide)
    have hQ := Project.SourceMassHierarchy.flatOptimum_le (weights c w) (posteriors ε δ) 2
      ⟨Q,Project.FourStatePartitions.pairPartition_card 1 2 (by decide)⟩
    rw [Project.SourceMassHierarchy.distortion_pair_parts _ _ (weights_positive c w hc hw)
      Q 1 2 (by decide) (Project.FourStatePartitions.pairPartition_parts 1 2 (by decide)),
      pair_rare c w ε δ hc hw] at hQ
    exact hQ
  · obtain ⟨Q,hQ⟩ := Project.SourceMassHierarchy.flatOptimum_attained (weights c w) (posteriors ε δ) 2
    rw [← hQ]
    rcases three_cell_cost_classification c w ε δ hc hw Q.val Q.property with h | h | h | h
    · rw [h]; exact hra
    · rw [h]; exact hrb
    · rw [h]
    · rw [h]; exact hrq


lemma rareWeight_tendsto : Tendsto rareWeight atTop (𝓝 0) :=
  Real.tendsto_exp_neg_atTop_nhds_zero

lemma noise_tendsto : Tendsto noise atTop (𝓝 0) := by
  unfold noise
  simpa using rareWeight_tendsto.pow 2

lemma interior_tendsto : Tendsto interior atTop (𝓝 0) := by
  have h : Tendsto (fun L : ℝ => Real.log 2/L) atTop (𝓝 0) := by
    simpa [div_eq_mul_inv] using
      (tendsto_const_nhds.mul tendsto_inv_atTop_zero :
        Tendsto (fun L : ℝ => Real.log 2*L⁻¹) atTop (𝓝 (Real.log 2*0)))
  unfold interior
  simpa only [Function.comp_def, Real.sqrt_zero] using Real.continuous_sqrt.continuousAt.tendsto.comp h

lemma anchorWeight_tendsto : Tendsto anchorWeight atTop (𝓝 (1/2)) := by
  have h := ((tendsto_const_nhds : Tendsto (fun _ : ℝ => (1:ℝ)) atTop (𝓝 1)).sub
    (rareWeight_tendsto.const_mul 2)).div_const 2
  unfold anchorWeight
  simpa using h

lemma rareCost_over_mass_tendsto :
    Tendsto (fun L => rareCost (rareWeight L) (interior L)/rareWeight L)
      atTop (𝓝 (2*Real.log 2)) := by
  have hh := Real.binEntropy_continuous.continuousAt.tendsto.comp interior_tendsto
  have ht := ((tendsto_const_nhds : Tendsto (fun _ : ℝ => Real.log 2) atTop (𝓝 (Real.log 2))).sub hh).const_mul 2
  have ht' : Tendsto (fun L => 2*(Real.log 2-Real.binEntropy (interior L)))
      atTop (𝓝 (2*Real.log 2)) := by simpa using ht
  apply ht'.congr
  intro L
  unfold rareCost
  field_simp [rareWeight]

lemma anchorCost_tendsto :
    Tendsto (fun L => anchorCost (anchorWeight L) (noise L)) atTop (𝓝 (Real.log 2)) := by
  have hh := Real.binEntropy_continuous.continuousAt.tendsto.comp noise_tendsto
  have ht := (anchorWeight_tendsto.const_mul 2).mul
    ((tendsto_const_nhds : Tendsto (fun _ : ℝ => Real.log 2) atTop (𝓝 (Real.log 2))).sub hh)
  simpa [anchorCost] using ht


lemma noise_entropy_over_mass_tendsto :
    Tendsto (fun L => Real.binEntropy (noise L)/rareWeight L) atTop (𝓝 0) := by
  have hlim : Tendsto (fun L => rareWeight L*(2*L+1)) atTop (𝓝 0) := by
    have hh := ((Real.tendsto_pow_mul_exp_neg_atTop_nhds_zero 1).const_mul 2).add rareWeight_tendsto
    have hh' : Tendsto (fun L => 2*(L*rareWeight L)+rareWeight L) atTop (𝓝 0) := by
      simpa [rareWeight] using hh
    exact hh'.congr (fun L => by ring)
  have hbounds : ∀ᶠ L : ℝ in atTop,
      0 ≤ Real.binEntropy (noise L)/rareWeight L ∧
      Real.binEntropy (noise L)/rareWeight L ≤ rareWeight L*(2*L+1) := by
    filter_upwards [eventually_ge_atTop (0:ℝ)] with L hL
    have hwpos : 0 < rareWeight L := Real.exp_pos _
    have hwle : rareWeight L ≤ 1 := by
      rw [rareWeight, Real.exp_le_one_iff]
      linarith
    have hnoise0 : 0 ≤ noise L := sq_nonneg _
    have hnoise1 : noise L ≤ 1 := by unfold noise; nlinarith
    have hrem := (binary_entropy_remainder (noise L) hnoise0 hnoise1).2
    have hlog : Real.log (noise L) = -2*L := by
      rw [noise,Real.log_pow,rareWeight,Real.log_exp]
      norm_num
    refine ⟨div_nonneg (Real.binEntropy_nonneg hnoise0 hnoise1) hwpos.le,?_⟩
    apply (div_le_iff₀ hwpos).mpr
    rw [hlog] at hrem
    unfold noise at hrem ⊢
    nlinarith
  exact squeeze_zero' (hbounds.mono (fun _ h => h.1)) (hbounds.mono (fun _ h => h.2)) hlim

/-- The actual irreducible total-risk baseline is o(w) under epsilon=w^2.
This clause prevents confusing a distortion-only obstruction with total risk. -/
lemma baseline_over_mass_tendsto :
    Tendsto (fun L => Project.SourceMassHierarchy.baseline (sourceWeights L)
      (sourcePosteriors L)/rareWeight L) atTop (𝓝 0) := by
  have hδ := Real.binEntropy_continuous.continuousAt.tendsto.comp interior_tendsto
  have hlim := ((anchorWeight_tendsto.const_mul 2).mul noise_entropy_over_mass_tendsto).add
    (hδ.const_mul 2)
  have hlim' : Tendsto (fun L => 2*anchorWeight L*(Real.binEntropy (noise L)/rareWeight L)+
      2*Real.binEntropy (interior L)) atTop (𝓝 0) := by simpa using hlim
  apply hlim'.congr
  intro L
  rw [sourceWeights,sourcePosteriors,source_baseline]
  field_simp [rareWeight]


def twoCellRepresentatives : Finset (Finset (Fin 4)) :=
  {{0},{0,1},{0,2},{0,3},{0,1,2},{0,1,3},{0,2,3}}

lemma twoCellRepresentatives_card : twoCellRepresentatives.card = 7 := by decide +kernel

lemma representative_complete (S : Finset (Fin 4)) (h0 : 0 ∈ S) (hproper : S ≠ Finset.univ) :
    S ∈ twoCellRepresentatives := by
  have h : ∀ S : Finset (Fin 4), 0 ∈ S → S ≠ Finset.univ → S ∈ twoCellRepresentatives := by
    decide +kernel
  exact h S h0 hproper

/-- The seven cuts exhaust all actual two-cell partitions; the cell containing
state zero fixes the complement symmetry rather than imposing posterior order. -/
lemma two_cells_are_canonical_cuts (Q : Partition) (hQ : Q.parts.card = 2) :
    ∃ S ∈ twoCellRepresentatives, Q.parts = {S,Finset.univ \ S} := by
  have hex : ∃ j : Fin 4, Q.part 0 ≠ Q.part j := by
    by_contra! h
    have hs : ∀ S ∈ Q.parts, S = Q.part 0 := by
      intro S hS
      obtain ⟨i,hi⟩ := Q.nonempty_of_mem_parts hS
      exact (Q.part_eq_of_mem hS hi).symm.trans (h i).symm
    have hh : Q.parts.card ≤ 1 := Finset.card_le_one.mpr (fun S hS T hT => (hs S hS).trans (hs T hT).symm)
    omega
  obtain ⟨j,hcross⟩ := hex
  have hparts := Project.FourStatePartitions.two_parts_eq Q hQ 0 j hcross
  have hcover : Q.part 0 ∪ Q.part j = Finset.univ := by
    have hh := Q.biUnion_parts
    rw [hparts] at hh
    simpa using hh
  have hdis : Disjoint (Q.part 0) (Q.part j) := Q.disjoint
    (Q.part_mem.mpr (Finset.mem_univ _)) (Q.part_mem.mpr (Finset.mem_univ _)) hcross
  have hcomp : Finset.univ \ Q.part 0 = Q.part j := by
    ext x
    have hx : x ∈ Q.part 0 ∨ x ∈ Q.part j := by
      have hh : x ∈ Q.part 0 ∪ Q.part j := by rw [hcover]; simp
      exact Finset.mem_union.mp hh
    have hn : ¬(x ∈ Q.part 0 ∧ x ∈ Q.part j) := fun h => Finset.disjoint_left.mp hdis h.1 h.2
    simp only [Finset.mem_sdiff, Finset.mem_univ, true_and]
    aesop
  have hproper : Q.part 0 ≠ Finset.univ := by
    intro he
    have hj : j ∈ Q.part j := Q.mem_part (Finset.mem_univ _)
    rw [← hcomp,he] at hj
    simp at hj
  exact ⟨Q.part 0,representative_complete _ (Q.mem_part (Finset.mem_univ _)) hproper,
    by rw [hcomp]; exact hparts⟩


def tripleMerge (α β γ s t u : ℝ) : ℝ :=
  (α+β+γ)*Real.binEntropy ((α*s+β*t+γ*u)/(α+β+γ)) -
    α*Real.binEntropy s - β*Real.binEntropy t - γ*Real.binEntropy u

lemma cell_triple (c w ε δ : ℝ) (hc : 0 < c) (hw : 0 < w) (i j k : Fin 4)
    (hij : i ≠ j) (hik : i ≠ k) (hjk : j ≠ k) :
    cellDistortion (weights c w) (posteriors ε δ) {i,j,k} =
      tripleMerge (weights c w i) (weights c w j) (weights c w k)
        (locations ε δ i) (locations ε δ j) (locations ε δ k) := by
  have hm : mass (weights c w) {i,j,k} ≠ 0 :=
    (mass_pos _ _ (weights_positive c w hc hw) (by simp)).ne'
  rw [show posteriors ε δ = (fun i => bernoulli (locations ε δ i)) from rfl,
    binary_cell_distortion _ _ _ hm]
  simp [mass, hij, hik, hjk, tripleMerge, add_assoc]
  ring

lemma tripleMerge_complement (α β γ s t u : ℝ) (h : α+β+γ ≠ 0) :
    tripleMerge α β γ (1-s) (1-t) (1-u) = tripleMerge α β γ s t u := by
  have he : (α*(1-s)+β*(1-t)+γ*(1-u))/(α+β+γ) =
      1-(α*s+β*t+γ*u)/(α+β+γ) := by field_simp; ring
  simp [tripleMerge, he]

lemma tripleMerge_rotate (α β γ s t u : ℝ) :
    tripleMerge α β γ s t u = tripleMerge γ α β u s t := by
  have hM : γ+α+β = α+β+γ := by ring
  have hz : γ*u+α*s+β*t = α*s+β*t+γ*u := by ring
  rw [tripleMerge,tripleMerge,hM,hz]
  ring

lemma tripleMerge_swap (α β γ s t u : ℝ) :
    tripleMerge α β γ s t u = tripleMerge β α γ t s u := by
  have hM : β+α+γ = α+β+γ := by ring
  have hz : β*t+α*s+γ*u = α*s+β*t+γ*u := by ring
  rw [tripleMerge,tripleMerge,hM,hz]
  ring

lemma triple_one_anchor_algebra (c w ε δ : ℝ) :
    tripleMerge c w w ε δ (1-δ) = oneAnchorCost c w ε δ := by
  have hM : c+w+w = c+2*w := by ring
  have hz : c*ε+w*δ+w*(1-δ) = c*ε+2*w*(1/2) := by ring
  rw [tripleMerge,hM,hz,oneAnchorCost,rareCost,merge]
  have hh : Real.binEntropy (1/2) = Real.log 2 := by simpa only [one_div] using Real.binEntropy_two_inv
  rw [hh,Real.binEntropy_one_sub]
  ring

lemma triple_two_anchors_algebra (c w ε δ : ℝ) :
    tripleMerge c w c ε δ (1-ε) = twoAnchorCost c w ε δ := by
  have hM : c+w+c = 2*c+w := by ring
  have hz : c*ε+w*δ+c*(1-ε) = (2*c)*(1/2)+w*δ := by ring
  rw [tripleMerge,hM,hz,twoAnchorCost,anchorCost,merge]
  have hh : Real.binEntropy (1/2) = Real.log 2 := by simpa only [one_div] using Real.binEntropy_two_inv
  rw [hh,Real.binEntropy_one_sub]
  ring

lemma triple_one_anchor_left (c w ε δ : ℝ) (hc : 0 < c) (hw : 0 < w) :
    cellDistortion (weights c w) (posteriors ε δ) {0,1,2} = oneAnchorCost c w ε δ := by
  rw [cell_triple c w ε δ hc hw 0 1 2 (by decide) (by decide) (by decide)]
  exact triple_one_anchor_algebra c w ε δ

lemma triple_one_anchor_right (c w ε δ : ℝ) (hc : 0 < c) (hw : 0 < w) :
    cellDistortion (weights c w) (posteriors ε δ) {1,2,3} = oneAnchorCost c w ε δ := by
  rw [cell_triple c w ε δ hc hw 1 2 3 (by decide) (by decide) (by decide)]
  change tripleMerge w w c δ (1-δ) (1-ε) = oneAnchorCost c w ε δ
  rw [tripleMerge_swap, tripleMerge_rotate]
  have he := tripleMerge_complement c w w ε δ (1-δ) (by positivity : c+w+w ≠ 0)
  have he' : tripleMerge c w w (1-ε) (1-δ) δ = tripleMerge c w w ε δ (1-δ) := by simpa using he
  rw [he',triple_one_anchor_algebra]

lemma triple_two_anchors_left (c w ε δ : ℝ) (hc : 0 < c) (hw : 0 < w) :
    cellDistortion (weights c w) (posteriors ε δ) {0,1,3} = twoAnchorCost c w ε δ := by
  rw [cell_triple c w ε δ hc hw 0 1 3 (by decide) (by decide) (by decide)]
  exact triple_two_anchors_algebra c w ε δ

lemma triple_two_anchors_right (c w ε δ : ℝ) (hc : 0 < c) (hw : 0 < w) :
    cellDistortion (weights c w) (posteriors ε δ) {0,2,3} = twoAnchorCost c w ε δ := by
  rw [cell_triple c w ε δ hc hw 0 2 3 (by decide) (by decide) (by decide)]
  change tripleMerge c w c ε (1-δ) (1-ε) = twoAnchorCost c w ε δ
  rw [tripleMerge_swap,tripleMerge_rotate]
  have he := tripleMerge_complement c w c ε δ (1-ε) (by positivity : c+w+c ≠ 0)
  have he' : tripleMerge c w c (1-ε) (1-δ) ε = tripleMerge c w c ε δ (1-ε) := by simpa using he
  rw [he',triple_two_anchors_algebra]

end Project.RareSourceFamily
