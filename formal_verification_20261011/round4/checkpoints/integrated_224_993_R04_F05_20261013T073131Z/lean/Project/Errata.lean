import Mathlib.Tactic
set_option autoImplicit false

namespace Project.Errata
/-- The externally cited intermediate square bound is false even for positive scalars.
This refutes that displayed inequality, not the external hierarchy theorem. -/
theorem external_square_bound_false : ¬ ∀ a b : ℝ, (2*a+b)^2 ≤ 4*a^2+2*b^2 := by
  intro h
  have := h 1 1
  norm_num at this

/-- A corrected uniform square bound, with its nonnegative remainder explicit. -/
theorem corrected_square_bound (a b : ℝ) : (2*a+b)^2 ≤ 6*a^2+3*b^2 := by
  nlinarith [sq_nonneg (a-b)]

/-- Uniform scaling of an upper-bounded loss can make its actual amplitude arbitrarily small.
The premise `amplitude ≤ 1` therefore does not normalize its scale. -/
theorem bounded_amplitude_not_normalized (a : ℝ) (ha : 0 < a) (ha1 : a ≤ 1) :
    0 < a/2 ∧ a/2 ≤ 1 ∧ a/2 < a := by exact ⟨by linarith, by linarith, by linarith⟩
end Project.Errata
