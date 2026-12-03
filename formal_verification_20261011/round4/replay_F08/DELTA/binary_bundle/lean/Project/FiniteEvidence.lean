import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic
set_option autoImplicit false

namespace Project.FiniteEvidence
open Finset
variable {I : Type*} [Fintype I]

def mean (w f : I → ℝ) : ℝ := ∑ i, w i * f i

def variance (w f : I → ℝ) : ℝ := mean w (fun i => (f i)^2) - (mean w f)^2

def brierDifference (p q y : ℝ) : ℝ := (y-p)^2 - (y-q)^2

theorem brier_difference_factor (p q y : ℝ) :
    brierDifference p q y = (q-p)*(2*y-p-q) := by unfold brierDifference; ring

theorem bernoulli_gain (p q η : ℝ) :
    η * brierDifference p q 1 + (1-η)*brierDifference p q 0 =
    2*(q-p)*(η-p)-(q-p)^2 := by unfold brierDifference; ring

theorem bernoulli_variance (p q η : ℝ) :
    η * (brierDifference p q 1)^2 + (1-η)*(brierDifference p q 0)^2 -
      (η*brierDifference p q 1+(1-η)*brierDifference p q 0)^2 =
      4*(q-p)^2*η*(1-η) := by unfold brierDifference; ring

theorem variance_eq_centered (w f : I → ℝ) (hw : ∑ i, w i = 1) :
    variance w f = mean w (fun i => (f i-mean w f)^2) := by
  unfold variance mean
  simp_rw [sub_sq, mul_add, mul_sub, Finset.sum_add_distrib, Finset.sum_sub_distrib]
  simp_rw [← Finset.sum_mul, hw, one_mul]
  have h : ∑ i, w i * (2*f i*(∑ j, w j*f j)) = 2*(∑ j, w j*f j)^2 := by
    simp_rw [← mul_assoc, ← Finset.sum_mul]
    have h : ∑ i, w i*2*f i = 2*∑ i, w i*f i := by
      rw [Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro i _; ring
    rw [h]; ring
  rw [h]; ring

theorem variance_nonnegative (w f : I → ℝ) (hw : ∑ i, w i = 1)
    (hpos : ∀ i, 0 ≤ w i) : 0 ≤ variance w f := by
  rw [variance_eq_centered w f hw]
  exact Finset.sum_nonneg (fun i _ => mul_nonneg (hpos i) (sq_nonneg _))

/-- Law of total variance specialized to a finite-input Bernoulli response;
all means and second moments are explicit finite expectations. -/
theorem movement_variance_decomposition (w p q η : I → ℝ) :
    mean w (fun i => η i*(brierDifference (p i) (q i) 1)^2 +
      (1-η i)*(brierDifference (p i) (q i) 0)^2) -
      (mean w (fun i => (q i-p i)*(2*η i-p i-q i)))^2 =
    4 * mean w (fun i => (q i-p i)^2*η i*(1-η i)) +
      variance w (fun i => (q i-p i)*(2*η i-p i-q i)) := by
  simp only [variance, mean]
  rw [Finset.mul_sum, ← add_sub_assoc, ← Finset.sum_add_distrib]
  congr 1
  apply Finset.sum_congr rfl
  intro i _
  unfold brierDifference
  ring

theorem noise_product_lower (a η : ℝ) (_ha : 0 ≤ a) (hη : a ≤ η) (hη' : η ≤ 1-a) :
    a*(1-a) ≤ η*(1-η) := by nlinarith [mul_nonneg (sub_nonneg.mpr hη) (sub_nonneg.mpr hη')]

/-- The noise floor in the movement-variance proposition, for its finite model. -/
theorem movement_variance_lower (w p q η : I → ℝ) (a : ℝ)
    (hw : ∑ i, w i = 1) (hpos : ∀ i, 0 ≤ w i)
    (ha : 0 ≤ a) (hη : ∀ i, a ≤ η i) (hη' : ∀ i, η i ≤ 1-a) :
    4*a*(1-a)*mean w (fun i => (q i-p i)^2) ≤
    mean w (fun i => η i*(brierDifference (p i) (q i) 1)^2 +
      (1-η i)*(brierDifference (p i) (q i) 0)^2) -
      (mean w (fun i => (q i-p i)*(2*η i-p i-q i)))^2 := by
  rw [movement_variance_decomposition]
  have hv := variance_nonnegative w (fun i => (q i-p i)*(2*η i-p i-q i)) hw hpos
  have hm : a*(1-a)*mean w (fun i => (q i-p i)^2) ≤
      mean w (fun i => (q i-p i)^2*η i*(1-η i)) := by
    unfold mean
    rw [Finset.mul_sum]
    apply Finset.sum_le_sum
    intro i _
    have h := mul_le_mul_of_nonneg_left (noise_product_lower a (η i) ha (hη i) (hη' i))
      (mul_nonneg (hpos i) (sq_nonneg (q i-p i)))
    nlinarith
  nlinarith

/-- The KL-to-chi-square comparison used in the sequential lower witnesses.
Strict positivity prevents totalized division/log from changing its meaning. -/
theorem kl_le_chi_square (p q : I → ℝ)
    (hp : ∀ i, 0 < p i) (hq : ∀ i, 0 < q i)
    (hp1 : ∑ i, p i = 1) (hq1 : ∑ i, q i = 1) :
    (∑ i, p i * Real.log (p i/q i)) ≤ ∑ i, (p i-q i)^2/q i := by
  have hlog : (∑ i, p i * Real.log (p i/q i)) ≤ ∑ i, p i*(p i/q i-1) := by
    apply Finset.sum_le_sum
    intro i _
    exact mul_le_mul_of_nonneg_left (Real.log_le_sub_one_of_pos (div_pos (hp i) (hq i))) (le_of_lt (hp i))
  have hid : (∑ i, p i*(p i/q i-1)) = ∑ i, (p i-q i)^2/q i := by
    have h : ∀ i, p i*(p i/q i-1) = (p i-q i)^2/q i + (p i-q i) := by
      intro i; field_simp [ne_of_gt (hq i)]; ring
    simp_rw [h, Finset.sum_add_distrib, Finset.sum_sub_distrib, hp1, hq1, sub_self, add_zero]
  exact hlog.trans_eq hid

/-- Bernoulli specialization with its explicit variance denominator. -/
theorem bernoulli_kl_upper (r s : ℝ) (hr : 0 < r) (hr1 : r < 1)
    (hs : 0 < s) (hs1 : s < 1) :
    r*Real.log (r/s)+(1-r)*Real.log ((1-r)/(1-s)) ≤ (r-s)^2/(s*(1-s)) := by
  have h := kl_le_chi_square (I := Fin 2) ![r,1-r] ![s,1-s]
    (by intro i; fin_cases i <;> simp <;> linarith)
    (by intro i; fin_cases i <;> simp <;> linarith)
    (by simp) (by simp)
  simp only [Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one] at h
  have hid : (r-s)^2/s+((1-r)-(1-s))^2/(1-s) = (r-s)^2/(s*(1-s)) := by
    field_simp [ne_of_gt hs, ne_of_gt (sub_pos.mpr hs1)]; ring
  exact h.trans_eq hid

end Project.FiniteEvidence
