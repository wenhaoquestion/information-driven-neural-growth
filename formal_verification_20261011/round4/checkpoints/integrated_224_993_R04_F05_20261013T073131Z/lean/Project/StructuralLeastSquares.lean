import Project.StructuralRecourse
import Mathlib.Algebra.Order.BigOperators.Ring.Finset

set_option autoImplicit false

namespace Project.Structural
open scoped BigOperators

/-- Residualized least-squares energy with new features scaled by sqrt(m*n).
The Gram entries are diagonal m*n-(m-q) and off-diagonal -(m-q),
and the target correlations are q. The Hilbert construction must separately
identify this quadratic with its squared residual norm. -/
noncomputable def coefficientEnergy {p : ℕ} (m n q : ℝ) (c : Fin p → ℝ) : ℝ :=
  q-2*q*(∑ i, c i)+m*n*(∑ i, (c i)^2)-(m-q)*(∑ i, c i)^2

lemma coefficient_cauchy {p : ℕ} (c : Fin p → ℝ) :
    (∑ i, c i)^2 ≤ (p:ℝ)*(∑ i, (c i)^2) := by
  have hh := Finset.sum_mul_sq_le_sq_mul_sq Finset.univ c (fun _ => (1:ℝ))
  simpa [mul_comm] using hh

/-- An explicit nonnegative decomposition proves the infimum, rather than
assuming normal equations already characterize the minimum. -/
theorem coefficient_energy_lower_bound {p : ℕ} {m n q : ℝ}
    (hm : 0<m) (hq : 0≤q) (_hqm : q≤m) (hp : (p:ℝ)<n)
    (c : Fin p → ℝ) :
    deletionRisk m n q (p:ℝ) ≤ coefficientEnergy m n q c := by
  have hp0 : 0≤(p:ℝ) := Nat.cast_nonneg p
  have hd := risk_den_pos hm hp hp0 hq
  by_cases hpzero : p=0
  · subst p
    simp only [coefficientEnergy, Finset.univ_eq_empty, Finset.sum_empty,
      mul_zero, sub_zero, zero_pow (by decide : 2≠0), Nat.cast_zero]
    unfold deletionRisk
    have hn : 0<n := by simpa using hp
    apply le_of_eq
    field_simp [ne_of_gt hm, ne_of_gt hn]
    ring
  · have hppos : 0<(p:ℝ) := by exact_mod_cast Nat.pos_of_ne_zero hpzero
    have hc := coefficient_cauchy c
    have hid : coefficientEnergy m n q c-deletionRisk m n q (p:ℝ) =
        (m*n/(p:ℝ))*((p:ℝ)*(∑ i, (c i)^2)-(∑ i, c i)^2)+
        ((m*(n-(p:ℝ))+(p:ℝ)*q)/(p:ℝ))*
          ((∑ i, c i)-(p:ℝ)*q/(m*(n-(p:ℝ))+(p:ℝ)*q))^2 := by
      unfold coefficientEnergy deletionRisk
      field_simp (disch := first | positivity | nlinarith)
      ring
    have hn : 0<n := lt_of_le_of_lt hp0 hp
    have hfirst : 0≤(m*n/(p:ℝ))*((p:ℝ)*(∑ i, (c i)^2)-(∑ i, c i)^2) :=
      mul_nonneg (by positivity) (sub_nonneg.mpr hc)
    have hsecond : 0≤((m*(n-(p:ℝ))+(p:ℝ)*q)/(p:ℝ))*
        ((∑ i, c i)-(p:ℝ)*q/(m*(n-(p:ℝ))+(p:ℝ)*q))^2 := by positivity
    linarith

/-- The minimum is attained at equal coefficients, including the empty family. -/
theorem coefficient_energy_attained {p : ℕ} {m n q : ℝ}
    (hm : 0<m) (hq : 0≤q) (hp : (p:ℝ)<n) :
    coefficientEnergy m n q (fun _ : Fin p => q/(m*(n-(p:ℝ))+(p:ℝ)*q)) =
      deletionRisk m n q (p:ℝ) := by
  have hd := risk_den_pos hm hp (Nat.cast_nonneg p) hq
  unfold coefficientEnergy deletionRisk
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
  field_simp (disch := first | positivity | nlinarith)
  ring

/-- A genuine least-squares minimum, with the minimizing coefficients exhibited. -/
theorem residualized_gram_minimum {p : ℕ} {m n q : ℝ}
    (hm : 0<m) (hq : 0≤q) (hqm : q≤m) (hp : (p:ℝ)<n) :
    ∃ c : Fin p → ℝ,
      coefficientEnergy m n q c = deletionRisk m n q (p:ℝ) ∧
      ∀ d : Fin p → ℝ, coefficientEnergy m n q c≤coefficientEnergy m n q d := by
  refine ⟨fun _ => q/(m*(n-(p:ℝ))+(p:ℝ)*q), coefficient_energy_attained hm hq hp, ?_⟩
  intro d
  rw [coefficient_energy_attained hm hq hp]
  exact coefficient_energy_lower_bound hm hq hqm hp d

end Project.Structural
