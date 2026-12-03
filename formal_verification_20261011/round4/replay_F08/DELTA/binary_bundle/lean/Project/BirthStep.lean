import Project.DuplicationGradients

set_option autoImplicit false
set_option maxHeartbeats 400000

namespace Project.BirthStep
open scoped BigOperators
open Filter
open Project.NeuralGradients

def appendU {A J K : Type*} (u : J → A → ℝ) (new : K → A → ℝ) :
    J ⊕ K → A → ℝ := Sum.elim u new

def appendV {J K C : Type*} (V : J → C → ℝ) (new : K → C → ℝ) :
    J ⊕ K → C → ℝ := Sum.elim V new

theorem zero_birth_logits {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    (x : A → ℝ) (u : J → A → ℝ) (V : J → C → ℝ) (c : C → ℝ)
    (v : K → C → ℝ) :
    logits x (appendU u (fun _ _ => 0)) (appendV V v) c = logits x u V c := by
  funext k
  simp [logits, Fintype.sum_sum_type, appendU, appendV, activation, preAct]

theorem zero_birth_input_new {A J K C : Type*} [Fintype A] [Fintype J]
    [Fintype K] [Fintype C] [DecidableEq C]
    (x : A → ℝ) (u : J → A → ℝ) (V : J → C → ℝ) (c : C → ℝ)
    (v : K → C → ℝ) (y : C) (j : K) (a : A) :
    inputGradient x (appendU u (fun _ _ => 0)) (appendV V v) c y (.inr j) a =
      (∑ k, residual (logits x u V c) y k * v j k) * x a := by
  unfold inputGradient
  rw [zero_birth_logits]
  simp [appendU, appendV, activation, preAct]

theorem zero_birth_input_old {A J K C : Type*} [Fintype A] [Fintype J]
    [Fintype K] [Fintype C] [DecidableEq C]
    (x : A → ℝ) (u : J → A → ℝ) (V : J → C → ℝ) (c : C → ℝ)
    (v : K → C → ℝ) (y : C) (j : J) (a : A) :
    inputGradient x (appendU u (fun _ _ => 0)) (appendV V v) c y (.inl j) a =
      inputGradient x u V c y j a := by
  unfold inputGradient
  rw [zero_birth_logits]
  rfl

theorem zero_birth_output_new {A J K C : Type*} [Fintype A] [Fintype J]
    [Fintype K] [Fintype C] [DecidableEq C]
    (x : A → ℝ) (u : J → A → ℝ) (V : J → C → ℝ) (c : C → ℝ)
    (v : K → C → ℝ) (y : C) (j : K) (k : C) :
    outputGradient x (appendU u (fun _ _ => 0)) (appendV V v) c y (.inr j) k = 0 := by
  simp [outputGradient, appendU, activation, preAct]

theorem zero_birth_output_old {A J K C : Type*} [Fintype A] [Fintype J]
    [Fintype K] [Fintype C] [DecidableEq C]
    (x : A → ℝ) (u : J → A → ℝ) (V : J → C → ℝ) (c : C → ℝ)
    (v : K → C → ℝ) (y : C) (j : J) (k : C) :
    outputGradient x (appendU u (fun _ _ => 0)) (appendV V v) c y (.inl j) k =
      outputGradient x u V c y j k := by
  unfold outputGradient
  rw [zero_birth_logits]
  rfl

noncomputable def residualMoment {B A J C : Type*} [Fintype B] [Fintype A]
    [Fintype J] [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ) (V : J → C → ℝ)
    (c : C → ℝ) (a : A) (k : C) : ℝ :=
    (∑ b, X b a * residual (logits (X b) u V c) (Y b) k) / Fintype.card B

noncomputable def incoming {A K C : Type*} [Fintype C]
    (M : A → C → ℝ) (v : K → C → ℝ) (j : K) (a : A) : ℝ := ∑ k, M a k * v j k

theorem zero_birth_batch_input {B A J K C : Type*} [Fintype B] [Fintype A]
    [Fintype J] [Fintype K] [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ) (V : J → C → ℝ)
    (c : C → ℝ) (v : K → C → ℝ) (j : K) (a : A) :
    batchInputGradient X Y (appendU u (fun _ _ => 0)) (appendV V v) c (.inr j) a =
      incoming (residualMoment X Y u V c) v j a := by
  simp only [batchInputGradient, zero_birth_input_new, incoming, residualMoment,
    Finset.sum_mul, div_mul_eq_mul_div, Finset.sum_div]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro k _
  apply Finset.sum_congr rfl
  intro b _
  ring

theorem zero_birth_batch_output {B A J K C : Type*} [Fintype B] [Fintype A]
    [Fintype J] [Fintype K] [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ) (V : J → C → ℝ)
    (c : C → ℝ) (v : K → C → ℝ) (j : K) (k : C) :
    batchOutputGradient X Y (appendU u (fun _ _ => 0)) (appendV V v) c (.inr j) k = 0 := by
  simp [batchOutputGradient, zero_birth_output_new]

noncomputable def freshRatio (β₁ β₂ ε q : ℝ) : ℝ :=
    ((β₁ * 0 + (1-β₁)*q) / (1-β₁^(0+1))) /
      (Real.sqrt ((β₂*0+(1-β₂)*q^2)/(1-β₂^(0+1)))+ε)

theorem freshRatio_eq {β₁ β₂ ε q : ℝ} (hb₁ : β₁ < 1) (hb₂ : β₂ < 1) :
    freshRatio β₁ β₂ ε q = q / (|q|+ε) := by
  unfold freshRatio
  simp only [zero_add, pow_one, mul_zero, zero_add]
  rw [mul_div_cancel_left₀ q (sub_pos.mpr hb₁).ne',
    mul_div_cancel_left₀ (q^2) (sub_pos.mpr hb₂).ne', Real.sqrt_sq_eq_abs]

noncomputable def phi (τ g : ℝ) : ℝ := g/(|g|+τ)

noncomputable def score {I : Type*} [Fintype I] (τ : ℝ) (g : I → ℝ) : ℝ :=
    ∑ i, (g i)^2/(|g i|+τ)

theorem freshRatio_clipped {β₁ β₂ ε α g : ℝ}
    (hb₁ : β₁ < 1) (hb₂ : β₂ < 1) (hα : 0 < α) :
    freshRatio β₁ β₂ ε (α*g) = phi (ε/α) g := by
  rw [freshRatio_eq hb₁ hb₂, abs_mul, abs_of_pos hα]
  unfold phi
  field_simp

lemma coefficient_upper {τ g : ℝ} (hτ : 0 < τ) :
    g^2/(|g|+τ) ≤ |g| := by
  apply (div_le_iff₀ (add_pos_of_nonneg_of_pos (abs_nonneg g) hτ)).2
  nlinarith [sq_abs g, mul_nonneg (abs_nonneg g) hτ.le]

lemma coefficient_lower {τ g : ℝ} (hτ : 0 < τ) :
    |g|-τ ≤ g^2/(|g|+τ) := by
  apply (le_div_iff₀ (add_pos_of_nonneg_of_pos (abs_nonneg g) hτ)).2
  nlinarith [sq_abs g, sq_nonneg τ]

lemma coefficient_nonneg {τ g : ℝ} (hτ : 0 < τ) :
    0 ≤ g^2/(|g|+τ) := div_nonneg (sq_nonneg g) (by positivity)


theorem zero_birth_batch_input_old {B A J K C : Type*} [Fintype B] [Fintype A]
    [Fintype J] [Fintype K] [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ) (V : J → C → ℝ)
    (c : C → ℝ) (v : K → C → ℝ) (j : J) (a : A) :
    batchInputGradient X Y (appendU u (fun _ _ => 0)) (appendV V v) c (.inl j) a =
      batchInputGradient X Y u V c j a := by
  simp only [batchInputGradient, zero_birth_input_old]

theorem zero_birth_batch_output_old {B A J K C : Type*} [Fintype B] [Fintype A]
    [Fintype J] [Fintype K] [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ) (V : J → C → ℝ)
    (c : C → ℝ) (v : K → C → ℝ) (j : J) (k : C) :
    batchOutputGradient X Y (appendU u (fun _ _ => 0)) (appendV V v) c (.inl j) k =
      batchOutputGradient X Y u V c j k := by
  simp only [batchOutputGradient, zero_birth_output_old]

theorem zero_birth_batch_bias {B A J K C : Type*} [Fintype B] [Fintype A]
    [Fintype J] [Fintype K] [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ) (V : J → C → ℝ)
    (c : C → ℝ) (v : K → C → ℝ) :
    batchBiasGradient X Y (appendU u (fun _ _ => 0)) (appendV V v) c =
      batchBiasGradient X Y u V c := by
  funext k
  simp only [batchBiasGradient, zero_birth_logits]

theorem zero_birth_squaredNorm {B A J K C : Type*} [Fintype B] [Fintype A]
    [Fintype J] [Fintype K] [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ) (V : J → C → ℝ)
    (c : C → ℝ) (v : K → C → ℝ) :
    Project.DuplicationGradients.squaredNorm
      (batchInputGradient X Y (appendU u (fun _ _ => 0)) (appendV V v) c)
      (batchOutputGradient X Y (appendU u (fun _ _ => 0)) (appendV V v) c)
      (batchBiasGradient X Y (appendU u (fun _ _ => 0)) (appendV V v) c) =
    Project.DuplicationGradients.squaredNorm (batchInputGradient X Y u V c)
      (batchOutputGradient X Y u V c) (batchBiasGradient X Y u V c) +
      ∑ j, ∑ a, (incoming (residualMoment X Y u V c) v j a)^2 := by
  unfold Project.DuplicationGradients.squaredNorm
  simp only [Fintype.sum_sum_type, zero_birth_batch_input_old, zero_birth_batch_input,
    zero_birth_batch_output_old, zero_birth_batch_output, zero_birth_batch_bias]
  norm_num only
  simp only [Finset.sum_const_zero, add_zero]
  ring

noncomputable def clipping (κ δ n : ℝ) : ℝ := min 1 (κ / max n δ)

lemma clipping_pos {κ δ n : ℝ} (hκ : 0 < κ) (hδ : 0 < δ) :
    0 < clipping κ δ n := by
  exact lt_min zero_lt_one (div_pos hκ (hδ.trans_le (le_max_right n δ)))

lemma mul_phi (τ g : ℝ) : g * phi τ g = g^2/(|g|+τ) := by
  unfold phi
  ring


lemma sum_append_direction {A J K : Type*} [Fintype A] [Fintype J] [Fintype K]
    (g : J ⊕ K → A → ℝ) (ψ : K → A → ℝ) :
    (∑ j, ∑ a, g j a * Sum.elim (fun _ => 0) (fun j => -ψ j a) j) =
      -(∑ j, ∑ a, g (.inr j) a * ψ j a) := by
  rw [Fintype.sum_sum_type]
  simp only [Sum.elim_inl, Sum.elim_inr, mul_zero, Finset.sum_const_zero,
    zero_add, mul_neg, Finset.sum_neg_distrib]

/-- Actual CE derivative on the fixed-old path, for any finite newborn block. -/
theorem block_path_hasDerivAt {B A J K C : Type*} [Fintype B] [Nonempty B]
    [Fintype A] [Fintype J] [Fintype K] [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ) (V : J → C → ℝ)
    (c : C → ℝ) (v : K → C → ℝ) (ψ : K → A → ℝ) :
    HasDerivAt (fun η => batchLoss X Y
      (appendU u (fun j a => -η * ψ j a)) (appendV V v) c)
      (-(∑ j, ∑ a, incoming (residualMoment X Y u V c) v j a * ψ j a)) 0 := by
  have hu (j : J ⊕ K) (a : A) :
      HasDerivAt (fun η => appendU u (fun j a => -η * ψ j a) j a)
        (Sum.elim (fun _ => 0) (fun j => -ψ j a) j) 0 := by
    cases j with
    | inl j => exact hasDerivAt_const _ _
    | inr j => simpa [appendU] using ((hasDerivAt_id (0 : ℝ)).neg.mul_const (ψ j a))
  have hh := batchLoss_hasDerivAt X Y
    (fun j a η => appendU u (fun j a => -η * ψ j a) j a)
    (fun j k _ => appendV V v j k) (fun k _ => c k)
    (fun j a => Sum.elim (fun _ => 0) (fun j => -ψ j a) j)
    (fun _ _ => 0) (fun _ => 0) 0 hu
    (fun _ _ => hasDerivAt_const _ _) (fun _ => hasDerivAt_const _ _)
  have hzero : (fun j a => appendU u (fun j a => -(0 : ℝ) * ψ j a) j a) =
      appendU u (fun _ _ => 0) := by simp only [neg_zero, zero_mul]
  dsimp only at hh
  rw [hzero] at hh
  simp only [mul_zero, Finset.sum_const_zero, add_zero, sum_append_direction,
    zero_birth_batch_input] at hh
  exact hh

theorem birth_loss_coefficient {B A J K C : Type*} [Fintype B] [Nonempty B]
    [Fintype A] [Fintype J] [Fintype K] [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ) (V : J → C → ℝ)
    (c : C → ℝ) (v : K → C → ℝ) (τ : ℝ) :
    HasDerivAt (fun η => batchLoss X Y
      (appendU u (fun j a => -η * phi τ (incoming (residualMoment X Y u V c) v j a)))
      (appendV V v) c)
      (-(∑ j, score τ (incoming (residualMoment X Y u V c) v j))) 0 := by
  simpa only [mul_phi, score] using block_path_hasDerivAt X Y u V c v
    (fun j a => phi τ (incoming (residualMoment X Y u V c) v j a))


theorem freshRatio_adamCoordinate (η β₁ β₂ ε q : ℝ) :
    Project.Optimizer.adamCoordinate η β₁ β₂ ε 0 0 0 0 (fun _ => q) 1 =
      -η * freshRatio β₁ β₂ ε q := by
  simp only [Project.Optimizer.adamCoordinate, Project.Optimizer.firstMoment,
    Project.Optimizer.secondMoment, freshRatio]
  ring

noncomputable def supportCount {I : Type*} [Fintype I] (g : I → ℝ) : ℕ := by
  classical
  exact (Finset.univ.filter (fun i => g i ≠ 0)).card

theorem score_bounds {I : Type*} [Fintype I] (g : I → ℝ) {τ : ℝ} (hτ : 0 < τ) :
    (∑ i, |g i|) - (supportCount g : ℝ)*τ ≤ score τ g ∧
    score τ g ≤ ∑ i, |g i| := by
  classical
  unfold supportCount
  constructor
  · have hcount : (∑ i, if g i ≠ 0 then τ else 0) =
        ((Finset.univ.filter (fun i => g i ≠ 0)).card : ℝ)*τ := by
      rw [← Finset.sum_filter]
      simp
    rw [← hcount, ← Finset.sum_sub_distrib]
    apply Finset.sum_le_sum
    intro i _
    by_cases hg : g i = 0
    · simp [hg]
    · simpa [hg] using (coefficient_lower (g := g i) hτ)
  · exact Finset.sum_le_sum (fun _ _ => coefficient_upper hτ)

theorem coefficient_limit (g : ℝ) :
    Filter.Tendsto (fun τ : ℝ => g^2/(|g|+τ)) (nhds 0) (nhds |g|) := by
  by_cases hg : g = 0
  · simp [hg]
  · have h := (tendsto_const_nhds (x := g^2) (f := nhds (0 : ℝ))).div
        (tendsto_const_nhds.add tendsto_id)
        (show |g| + (0 : ℝ) ≠ 0 by simpa using (abs_ne_zero.mpr hg))
    have heq : g^2/(|g|+(0 : ℝ)) = |g| := by
      apply (div_eq_iff (by simpa using (abs_ne_zero.mpr hg))).2
      nlinarith [sq_abs g]
    have hfun : ((fun _ : ℝ => g^2) / (fun x : ℝ => |g| + id x)) =
        (fun τ : ℝ => g^2/(|g|+τ)) := by
      funext x
      rfl
    rw [hfun] at h
    simpa only [heq] using h

theorem score_limit {I : Type*} [Fintype I] (g : I → ℝ) :
    Filter.Tendsto (fun τ : ℝ => score τ g) (nhds 0) (nhds (∑ i, |g i|)) := by
  exact tendsto_finsetSum Finset.univ (fun i _ => coefficient_limit (g i))


theorem score_epsilon_limit {I : Type*} [Fintype I] (g : I → ℝ) (α : ℝ) :
    Filter.Tendsto (fun ε : ℝ => score (ε/α) g) (nhds 0) (nhds (∑ i, |g i|)) := by
  exact (score_limit g).comp (by simpa only [zero_div, id_eq] using ((tendsto_id : Tendsto (fun x : ℝ => x) (nhds 0) (nhds 0)).div_const α))

/-- Actual insertion, complete-gradient clipping, local-age fresh Adam update,
actual CE derivative, support-count bounds and positive-epsilon limit together.
The old network and newborn outgoing directions are fixed in the derivative path. -/
theorem newborn_full_batch_first_step {B A J K C : Type*} [Fintype B] [Nonempty B]
    [Fintype A] [Fintype J] [Fintype K] [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ) (V : J → C → ℝ)
    (c : C → ℝ) (v : K → C → ℝ) (β₁ β₂ ε κ δ : ℝ)
    (hb₁ : β₁ < 1) (hb₂ : β₂ < 1) (hε : 0 < ε) (hκ : 0 < κ) (hδ : 0 < δ) :
    let g := incoming (residualMoment X Y u V c) v
    let oldSquared := Project.DuplicationGradients.squaredNorm
      (batchInputGradient X Y u V c) (batchOutputGradient X Y u V c)
      (batchBiasGradient X Y u V c)
    let α := clipping κ δ (Real.sqrt (oldSquared + ∑ j, ∑ a, (g j a)^2))
    (∀ x, logits x (appendU u (fun _ _ => 0)) (appendV V v) c = logits x u V c) ∧
    (∀ j a, batchInputGradient X Y (appendU u (fun _ _ => 0)) (appendV V v) c
      (.inr j) a = g j a) ∧
    (∀ j k, batchOutputGradient X Y (appendU u (fun _ _ => 0)) (appendV V v) c
      (.inr j) k = 0) ∧
    0 < α ∧
    (∀ η j a, Project.Optimizer.adamCoordinate η β₁ β₂ ε 0 0 0 0
      (fun _ => α*g j a) 1 = -η*phi (ε/α) (g j a)) ∧
    HasDerivAt (fun η => batchLoss X Y
      (appendU u (fun j a => -η*phi (ε/α) (g j a))) (appendV V v) c)
      (-(∑ j, score (ε/α) (g j))) 0 ∧
    (∀ j, (∑ a, |g j a|) - (supportCount (g j) : ℝ)*(ε/α) ≤ score (ε/α) (g j) ∧
      score (ε/α) (g j) ≤ ∑ a, |g j a|) ∧
    (∀ j, Filter.Tendsto (fun e : ℝ => score (e/α) (g j)) (nhds 0)
      (nhds (∑ a, |g j a|))) := by
  dsimp only
  have hα : 0 < clipping κ δ
      (Real.sqrt (Project.DuplicationGradients.squaredNorm
        (batchInputGradient X Y u V c) (batchOutputGradient X Y u V c)
        (batchBiasGradient X Y u V c) +
        ∑ j, ∑ a, (incoming (residualMoment X Y u V c) v j a)^2)) := clipping_pos hκ hδ
  refine ⟨fun x => zero_birth_logits x u V c v,
    zero_birth_batch_input X Y u V c v, zero_birth_batch_output X Y u V c v,
    hα, ?_, birth_loss_coefficient X Y u V c v _, ?_, ?_⟩
  · intro η j a
    rw [freshRatio_adamCoordinate, freshRatio_clipped hb₁ hb₂ hα]
  · intro j
    exact score_bounds _ (div_pos hε hα)
  · intro j
    exact score_epsilon_limit _ _

/- Work in progress: all written declarations await strict compilation and
independent original-source review before any full-source credit. -/
end Project.BirthStep
