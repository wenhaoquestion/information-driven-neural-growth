import Project.EndpointSelection

set_option autoImplicit false

noncomputable section
namespace Project.CenteredRowGauge
open scoped BigOperators
open Project.EndpointSelection

/-- The source arithmetic class mean is the sum of exactly six entries divided by six. -/
theorem average_add_const (v : Fin 6 → ℝ) (a : ℝ) :
    average (fun i => v i + a) = average v + a := by
  simp only [average, Finset.sum_add_distrib, Finset.sum_const,
    Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
  norm_num
  ring

/-- Centering removes every class-common translation of an arbitrary six-class row. -/
theorem centered_add_const (v : Fin 6 → ℝ) (a : ℝ) :
    centered (fun i => v i + a) = centered v := by
  ext i
  simp only [centered, PiLp.toLp_apply, average_add_const]
  ring

/-- The centered row is orthogonal to the six-coordinate constant direction. -/
theorem centered_sum_zero (v : Fin 6 → ℝ) :
    (∑ i : Fin 6, centered v i) = 0 := by
  simp only [centered, PiLp.toLp_apply, Finset.sum_sub_distrib,
    Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul, average]
  norm_num
  ring

/-- Reuse the checked centering-square identity; only the translation bridge is new. -/
theorem translated_norm_sq (v : Fin 6 → ℝ) (a : ℝ) :
    ‖(WithLp.toLp 2 (fun i => v i + a) : EuclideanSpace ℝ (Fin 6))‖ ^ 2 =
      ‖centered v‖ ^ 2 + 6 * (average v + a) ^ 2 := by
  have h := centered_norm_sq (fun i => v i + a) (by decide : 0 < (6 : ℕ))
  rw [centered_add_const, average_add_const] at h
  have hnorm := EuclideanSpace.real_norm_sq_eq
    (WithLp.toLp 2 (fun i => v i + a) : EuclideanSpace ℝ (Fin 6))
  simp only [PiLp.toLp_apply] at hnorm
  norm_num at h
  linarith

/-- Complete DG4 with the literal source mean, Euclidean norm and centered-vector invariance.
This is an algebraic component and makes no assertion about utility or controller adoption. -/
theorem dg4 (v : Fin 6 → ℝ) (a : ℝ) :
    let m := (∑ i : Fin 6, v i) / 6
    ‖(WithLp.toLp 2 (fun i => v i + a) : EuclideanSpace ℝ (Fin 6))‖ ^ 2 =
        ‖(WithLp.toLp 2 (fun i => v i - m) : EuclideanSpace ℝ (Fin 6))‖ ^ 2 +
          6 * (m + a) ^ 2 ∧
      centered (fun i => v i + a) = centered v ∧
      ‖centered (fun i => v i + a)‖ = ‖centered v‖ := by
  dsimp only
  refine ⟨?_, centered_add_const v a, congrArg norm (centered_add_const v a)⟩
  simpa only [centered, average] using translated_norm_sq v a

end Project.CenteredRowGauge
