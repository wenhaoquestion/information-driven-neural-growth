import Mathlib.Tactic
set_option autoImplicit false

/-! Finite weighted retained-moment algebra. The minimax/LP-duality equality and
sequential statistical lower bound are deliberately separate proof obligations. -/
namespace Project.RetainedMoments
open Finset
variable {I J : Type*} [Fintype I] [Fintype J]

def pairing (μ a b : I → ℝ) : ℝ := ∑ i, μ i * a i * b i

def synthesis (B : I → J → ℝ) (a : J → ℝ) (i : I) : ℝ := ∑ j, B i j * a j

def moments (μ : I → ℝ) (B : I → J → ℝ) (g : I → ℝ) (j : J) : ℝ :=
  ∑ i, μ i * B i j * g i

def weightedL1 (μ r : I → ℝ) : ℝ := ∑ i, μ i * |r i|

def linearEstimate (a z : J → ℝ) : ℝ := ∑ j, a j * z j

theorem synthesis_pairing (μ g : I → ℝ) (B : I → J → ℝ) (a : J → ℝ) :
    pairing μ (synthesis B a) g = linearEstimate a (moments μ B g) := by
  unfold pairing synthesis linearEstimate moments
  simp_rw [Finset.mul_sum, Finset.sum_mul]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro j _
  apply Finset.sum_congr rfl
  intro i _
  ring

theorem pairing_abs_le (μ r g : I → ℝ) (hμ : ∀ i, 0 ≤ μ i)
    (hg : ∀ i, |g i| ≤ 1) : |pairing μ r g| ≤ weightedL1 μ r := by
  unfold pairing weightedL1
  calc
    |∑ i, μ i * r i * g i| ≤ ∑ i, |μ i * r i * g i| := Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ i, μ i * |r i| := by
      apply Finset.sum_le_sum
      intro i _
      rw [abs_mul, abs_mul, abs_of_nonneg (hμ i)]
      exact (mul_le_mul_of_nonneg_left (hg i) (mul_nonneg (hμ i) (abs_nonneg _))).trans_eq (mul_one _)

/-- A single simultaneous moment rectangle controls every coefficient vector. -/
theorem historical_rectangle (a z m e : J → ℝ)
    (he : ∀ j, |z j - m j| ≤ e j) :
    |linearEstimate a z - linearEstimate a m| ≤ ∑ j, |a j| * e j := by
  unfold linearEstimate
  rw [← Finset.sum_sub_distrib]
  calc
    |∑ j, (a j * z j - a j * m j)| ≤ ∑ j, |a j * z j - a j * m j| :=
      Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ j, |a j| * e j := by
      apply Finset.sum_le_sum
      intro j _
      rw [← mul_sub, abs_mul]
      exact mul_le_mul_of_nonneg_left (he j) (abs_nonneg _)

/-- The constructive upper half of the exact ambiguity theorem, with all
finite dictionary and residual identities derived from the actual definitions. -/
theorem approximate_reconstruction_bound
    (μ h g : I → ℝ) (B : I → J → ℝ) (a z e : J → ℝ)
    (hμ : ∀ i, 0 ≤ μ i) (hg : ∀ i, |g i| ≤ 1)
    (he : ∀ j, |z j - moments μ B g j| ≤ e j) :
    |linearEstimate a z - pairing μ h g| ≤
      weightedL1 μ (fun i => h i - synthesis B a i) + ∑ j, |a j| * e j := by
  have hid : pairing μ h g = pairing μ (fun i => h i - synthesis B a i) g +
      linearEstimate a (moments μ B g) := by
    rw [← synthesis_pairing]
    unfold pairing
    rw [← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro i _
    ring
  rw [hid]
  have ha := historical_rectangle a z (moments μ B g) e he
  have hb := pairing_abs_le μ (fun i => h i - synthesis B a i) g hμ hg
  have hc := abs_sub (linearEstimate a z - linearEstimate a (moments μ B g))
      (pairing μ (fun i => h i - synthesis B a i) g)
  have hd : linearEstimate a z -
      (pairing μ (fun i => h i - synthesis B a i) g + linearEstimate a (moments μ B g)) =
      (linearEstimate a z - linearEstimate a (moments μ B g)) -
      pairing μ (fun i => h i - synthesis B a i) g := by ring
  rw [hd]
  linarith

/-- Any two symmetric feasible targets force at least their radius of error. -/
theorem symmetric_ambiguity (t v : ℝ) :
    |v| ≤ max |t - v| |t + v| := by
  have h1 := le_max_left |t-v| |t+v|
  have h2 := le_max_right |t-v| |t+v|
  have h3 := abs_add_le (v-t) (t+v)
  rw [show v-t+(t+v) = 2*v by ring, abs_mul, abs_of_pos (by norm_num : (0:ℝ)<2),
      abs_sub_comm v t] at h3
  linarith

omit [Fintype J] in
/-- Explicit indistinguishable observations, with no regularity imposed on the estimator. -/
theorem zero_moment_ambiguity (μ h u : I → ℝ) (B : I → J → ℝ)
    (T : (J → ℝ) → ℝ) (hz : ∀ j, moments μ B u j = 0) :
    |pairing μ h u| ≤ max
      |T (moments μ B u) - pairing μ h u|
      |T (moments μ B (fun i => -u i)) - pairing μ h (fun i => -u i)| := by
  have hm : moments μ B (fun i => -u i) = moments μ B u := by
    funext j
    simp only [moments, mul_neg, Finset.sum_neg_distrib]
    change -moments μ B u j = moments μ B u j
    rw [hz j]
    ring
  have hp : pairing μ h (fun i => -u i) = -pairing μ h u := by
    simp [pairing, Finset.sum_neg_distrib]
  rw [hm, hp, sub_neg_eq_add]
  exact symmetric_ambiguity _ _

theorem indistinguishable_decision_impossible (α β acceptance : ℝ)
    (hsum : α + β < 1) (hsize : acceptance ≤ α) : ¬(1 - β ≤ acceptance) := by
  intro hpower
  linarith

/-- Bernoulli population gain, including its known offset. -/
theorem bernoulli_gain (p q g : ℝ) :
    ((1+g)/2 * (1-p)^2 + (1-g)/2 * p^2) -
      ((1+g)/2 * (1-q)^2 + (1-g)/2 * q^2) =
      (q-p)*(1-p-q) + (q-p)*g := by ring

/-- Orthogonality identifies the gain of the residual testing witness. -/
theorem residual_witness_gain (μ h v : I → ℝ) (γ S : ℝ)
    (hS : S ≠ 0) (hsq : pairing μ (fun i => h i-v i) (fun i => h i-v i) = S)
    (hortho : pairing μ v (fun i => h i-v i) = 0) :
    pairing μ h (fun i => γ * (h i-v i) / S) = γ := by
  have hid : pairing μ h (fun i => h i-v i) = S := by
    have : pairing μ h (fun i => h i-v i) =
        pairing μ (fun i => h i-v i) (fun i => h i-v i) +
        pairing μ v (fun i => h i-v i) := by
      unfold pairing
      rw [← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl
      intro i _
      ring
    rw [this, hsq, hortho, add_zero]
  calc
    pairing μ h (fun i => γ * (h i-v i) / S) = γ / S * pairing μ h (fun i => h i-v i) := by
      unfold pairing
      rw [Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro i _
      ring
    _ = γ := by rw [hid]; field_simp

/-- Feasibility of the residual Bernoulli witness in the source's small-margin regime. -/
theorem residual_witness_feasible (r γ S M : ℝ)
    (hS : 0 < S) (hγ : 0 ≤ γ) (hr : |r| ≤ M) (hmargin : 2*γ*M ≤ S) :
    |γ*r/S| ≤ 1/2 := by
  rw [abs_div, abs_mul, abs_of_nonneg hγ, abs_of_pos hS]
  apply (div_le_iff₀ hS).mpr
  have h := mul_le_mul_of_nonneg_left hr hγ
  linarith

/-- A valid nonempty probability/dictionary instance with strictly positive ambiguity. -/
theorem two_state_ambiguity_instance (T : (Fin 1 → ℝ) → ℝ) :
    (1 : ℝ) ≤ max
      |T (fun _ => 0) - pairing (fun _ : Fin 2 => 1/2) ![1,-1] ![1,-1]|
      |T (fun _ => 0) - pairing (fun _ : Fin 2 => 1/2) ![1,-1] ![-1,1]| := by
  have h := symmetric_ambiguity (T (fun _ => 0)) 1
  norm_num [pairing, Fin.sum_univ_two] at *
  exact h

/-- The explicit two-state witness satisfies the actual probability, bounded-mean,
and constant-dictionary moment assumptions; it is not an empty-domain example. -/
theorem two_state_model_valid :
    (∑ _i : Fin 2, (1/2 : ℝ)) = 1 ∧
    (∀ i : Fin 2, (0 : ℝ) < (fun _ : Fin 2 => (1/2 : ℝ)) i) ∧
    (∀ i : Fin 2, |(![1,-1] : Fin 2 → ℝ) i| ≤ 1) ∧
    (∀ j : Fin 1, moments (fun _ : Fin 2 => 1/2) (fun _ _ => 1) ![1,-1] j = 0) ∧
    (∀ j : Fin 1, moments (fun _ : Fin 2 => 1/2) (fun _ _ => 1) ![-1,1] j = 0) := by
  refine ⟨by norm_num, ?_, ?_, ?_, ?_⟩
  · intro i; norm_num
  · intro i; fin_cases i <;> norm_num
  · intro j; norm_num [moments, Fin.sum_univ_two]
  · intro j; norm_num [moments, Fin.sum_univ_two]

end Project.RetainedMoments
