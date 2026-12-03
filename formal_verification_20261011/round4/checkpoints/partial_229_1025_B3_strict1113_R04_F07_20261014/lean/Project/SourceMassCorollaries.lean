import Project.SourceMassHierarchy

set_option autoImplicit false

namespace Project.SourceMassCorollaries
open scoped BigOperators
open Project.FiniteKLDistortion Project.SourceMassHierarchy

lemma logarithmic_factor_dominates {γ : ℝ} (hγ : 0 < γ) (hγ1 : γ ≤ 1) :
    massFactor γ ≤ 10*(2+Real.log (1/γ)) := by
  have hL : 0 ≤ Real.log (1/γ) :=
    Real.log_nonneg ((le_div_iff₀ hγ).mpr (by simpa using hγ1))
  have hs : Real.sqrt (3+Real.log (1/γ)) ≤ 2+Real.log (1/γ) := by
    nlinarith [Real.sq_sqrt (show 0 ≤ 3+Real.log (1/γ) by linarith),
      Real.sqrt_nonneg (3+Real.log (1/γ)),sq_nonneg (Real.log (1/γ))]
  unfold massFactor
  linarith

/-- Historical logarithmic source-mass theorem follows in its full zero-optimum
scope from the stronger square-root factor; work in progress until audited. -/
theorem historical_source_mass_bound {Y : Type*} [Fintype Y]
    (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ)
    (hsum : ∑ i, p i = 1) (hP : ∀ i, IsDistribution (P i))
    {γ : ℝ} (hγ : 0 < γ) (hpg : ∀ i, γ ≤ p i) :
    ∃ H : Project.SourceMassHierarchy.Hierarchy, ∀ j : Fin 4, j = 1 ∨ j = 2 →
      distortion p P (H.val j) ≤ (10*(2+Real.log (1/γ))) * flatOptimum p P j ∧
      totalRisk p P (H.val j) ≤ (10*(2+Real.log (1/γ))) * flatTotalOptimum p P j := by
  have hp : ∀ i, 0 < p i := fun i => hγ.trans_le (hpg i)
  have hγ1 := source_gamma_le_one p hp hsum hpg
  have hfactor := logarithmic_factor_dominates hγ hγ1
  obtain ⟨H,hH⟩ := source_mass_bound p P hsum hP hγ hpg
  refine ⟨H,fun j hj => ⟨(hH j hj).1.trans ?_, (hH j hj).2.trans ?_⟩⟩
  · exact mul_le_mul_of_nonneg_right hfactor (flatOptimum_nonnegative p P hp hP j)
  · rw [flatTotalOptimum_eq]
    exact mul_le_mul_of_nonneg_right hfactor
      (add_nonneg (baseline_nonnegative p P hp hP) (flatOptimum_nonnegative p P hp hP j))

end Project.SourceMassCorollaries
