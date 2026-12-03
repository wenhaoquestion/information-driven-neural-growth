import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Tactic
set_option autoImplicit false

namespace Project.LogMoment

/-- The positive-half auxiliary function in the source proof is increasing. -/
theorem auxiliary_nonnegative (t : ℝ) (ht : 0 ≤ t) :
    0 ≤ t-2+(t+2)*Real.exp (-t) := by
  have hd : ∀ x : ℝ, HasDerivAt (fun t : ℝ => t-2+(t+2)*Real.exp (-t))
      (1-(x+1)*Real.exp (-x)) x := by
    intro x
    convert! ((hasDerivAt_id x).sub_const 2).add
      (((hasDerivAt_id x).add_const 2).mul ((hasDerivAt_id x).neg.exp)) using 1
    simp only [Pi.neg_apply, id_eq]
    ring
  have hn : ∀ x : ℝ, 0 ≤ 1-(x+1)*Real.exp (-x) := by
    intro x
    have h := mul_le_mul_of_nonneg_right (Real.add_one_le_exp x) (Real.exp_nonneg (-x))
    rw [← Real.exp_add, add_neg_cancel, Real.exp_zero] at h
    linarith
  have hm := monotone_of_hasDerivAt_nonneg hd hn
  have h := hm ht
  norm_num at h
  exact h

theorem entropy_gap_nonnegative (z : ℝ) (hz : 0 < z) :
    0 ≤ z*Real.log z-z+1 := by
  have h := mul_le_mul_of_nonneg_left (Real.one_sub_inv_le_log_of_pos hz) (le_of_lt hz)
  have hc : z*z⁻¹ = 1 := mul_inv_cancel₀ (ne_of_gt hz)
  nlinarith

/-- Lemma log-moment, with its complete original domain and the continuous zero convention. -/
theorem scalar_logarithmic_moment (M z : ℝ) (hM : 1 ≤ M) (hz : 0 ≤ z) (hzM : z ≤ M) :
    z*(Real.log z)^2 ≤ (2+Real.log M)*(z*Real.log z-z+1) := by
  have hlogM : 0 ≤ Real.log M := Real.log_nonneg hM
  by_cases hz0 : z = 0
  · subst z; simp; linarith
  have hzp : 0 < z := lt_of_le_of_ne hz (Ne.symm hz0)
  have hg := entropy_gap_nonnegative z hzp
  by_cases hz1 : z ≤ 1
  · have ht : 0 ≤ -Real.log z := neg_nonneg.mpr (Real.log_nonpos hz hz1)
    have he := Real.quadratic_le_exp_of_nonneg ht
    rw [Real.exp_neg, Real.exp_log hzp] at he
    have hh := mul_le_mul_of_nonneg_left he hz
    have hc : z*z⁻¹ = 1 := mul_inv_cancel₀ hz0
    have hbase : z*(Real.log z)^2 ≤ 2*(z*Real.log z-z+1) := by nlinarith
    have hmore := mul_nonneg hlogM hg
    nlinarith
  · have hz1' : 1 ≤ z := le_of_lt (lt_of_not_ge hz1)
    have ht : 0 ≤ Real.log z := Real.log_nonneg hz1'
    have he := auxiliary_nonnegative (Real.log z) ht
    rw [Real.exp_neg, Real.exp_log hzp] at he
    have hh := mul_nonneg hz he
    have hid : z*(Real.log z-2+(Real.log z+2)*z⁻¹) =
        z*Real.log z-2*z+Real.log z+2 := by field_simp; ring
    rw [hid] at hh
    have hbase : z*(Real.log z)^2 ≤ (2+Real.log z)*(z*Real.log z-z+1) := by nlinarith
    have hlog := Real.log_le_log hzp hzM
    exact hbase.trans (mul_le_mul_of_nonneg_right (by linarith) hg)

end Project.LogMoment
