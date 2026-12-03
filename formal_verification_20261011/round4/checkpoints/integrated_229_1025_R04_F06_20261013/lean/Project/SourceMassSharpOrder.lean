import Project.SourceMassEnvelope

set_option autoImplicit false
set_option maxRecDepth 4000

noncomputable section
namespace Project.SourceMassSharpOrder
open scoped Topology
open Filter Project.SourceMassEnvelope Project.SourceMassHierarchy
open Project.RareSourceFamily Project.RareSourcePriceLimits Project.RareSourceStochasticUpper

lemma massFactor_sqrt_log_bound {γ : ℝ} (hL : 1 ≤ Real.log (1/γ)) :
    massFactor γ ≤ 6*Real.sqrt (Real.log (1/γ)) := by
  have hnonneg : 0 ≤ Real.log (1/γ) := by linarith
  have hs : 1 ≤ Real.sqrt (Real.log (1/γ)) := Real.one_le_sqrt.mpr hL
  have hb : Real.sqrt (3+Real.log (1/γ)) ≤ 2*Real.sqrt (Real.log (1/γ)) := by
    apply Real.sqrt_le_iff.mpr
    refine ⟨by positivity,?_⟩
    nlinarith [Real.sq_sqrt hnonneg]
  unfold massFactor
  linarith

lemma family_lower_bounds : ∃ A : ℝ,∀ L : ℝ,A ≤ L →
    (deterministicCoefficient/4)*Real.sqrt L ≤ Project.RareSourcePareto.deterministicPrice L ∧
    (deterministicCoefficient/4)*Real.sqrt L ≤ Project.RareSourceStochasticConverse.stochasticPrice L := by
  have hd := deterministic_price_normalized_tendsto.eventually_const_lt
    (show deterministicCoefficient/4 < deterministicCoefficient by linarith [coefficient_positive])
  have hs := stochastic_price_normalized_tendsto.eventually_const_lt
    (show deterministicCoefficient/4 < deterministicCoefficient/2 by linarith [coefficient_positive])
  have hh : ∀ᶠ L in atTop,
      (deterministicCoefficient/4)*Real.sqrt L ≤ Project.RareSourcePareto.deterministicPrice L ∧
      (deterministicCoefficient/4)*Real.sqrt L ≤ Project.RareSourceStochasticConverse.stochasticPrice L := by
    filter_upwards [hd,hs,eventually_gt_atTop (0:ℝ)] with L hd hs hL
    have hsq : 0 < Real.sqrt L := Real.sqrt_pos.mpr hL
    exact ⟨((lt_div_iff₀ hsq).mp hd).le,((lt_div_iff₀ hsq).mp hs).le⟩
  exact eventually_atTop.mp hh

lemma rare_mass_log_inverse {γ : ℝ} (hγ : 0 < γ) :
    rareWeight (Real.log (1/γ)) = γ := by
  unfold rareWeight
  rw [one_div,Real.log_inv,neg_neg,Real.exp_log hγ]

lemma log_inverse_ge_of_le_exp {γ A : ℝ} (hγ : 0 < γ) (hbound : γ ≤ Real.exp (-A)) :
    A ≤ Real.log (1/γ) := by
  have hh := Real.log_le_log hγ hbound
  rw [Real.log_exp] at hh
  rw [one_div,Real.log_inv]
  linarith

/-- Full sharp worst-case order: genuine suprema over every finite target size,
strictly positive source masses, and positive flat total-risk benchmarks.
The same constants bound both deterministic and stochastic envelopes near zero. -/
theorem sharp_source_mass_order :
    ∃ c : ℝ,0 < c ∧ ∃ C : ℝ,0 < C ∧ ∃ γ₀ : ℝ,0 < γ₀ ∧ γ₀ ≤ 1/4 ∧
      ∀ γ : ℝ,0 < γ → γ ≤ γ₀ →
        (c*Real.sqrt (Real.log (1/γ)) ≤ deterministicEnvelope γ ∧
          deterministicEnvelope γ ≤ C*Real.sqrt (Real.log (1/γ))) ∧
        (c*Real.sqrt (Real.log (1/γ)) ≤ stochasticEnvelope γ ∧
          stochasticEnvelope γ ≤ C*Real.sqrt (Real.log (1/γ))) := by
  obtain ⟨A,hA⟩ := family_lower_bounds
  let A₀ := max 16 A
  let γ₀ := min (1/4) (Real.exp (-A₀))
  have hγ₀ : 0 < γ₀ := lt_min (by norm_num) (Real.exp_pos _)
  refine ⟨deterministicCoefficient/4,by positivity [coefficient_positive],6,by norm_num,
    γ₀,hγ₀,min_le_left _ _,?_⟩
  intro γ hγ hsmall
  have hupperExp : γ ≤ Real.exp (-A₀) := hsmall.trans (min_le_right _ _)
  have hlarge := log_inverse_ge_of_le_exp hγ hupperExp
  have hL16 : 16 ≤ Real.log (1/γ) := (le_max_left 16 A).trans hlarge
  have hLA : A ≤ Real.log (1/γ) := (le_max_right 16 A).trans hlarge
  let S := rareSource (Real.log (1/γ)) hL16
  have hS : admissible γ S := by
    have hh := rareSource_admissible (Real.log (1/γ)) hL16
    rw [rare_mass_log_inverse hγ] at hh
    exact hh
  have hdet : Project.RareSourcePareto.deterministicPrice (Real.log (1/γ)) ≤
      deterministicEnvelope γ := by
    rw [← rareSource_deterministicPrice (Real.log (1/γ)) hL16]
    exact deterministicPrice_le_envelope γ hγ S hS
  have hstoch : Project.RareSourceStochasticConverse.stochasticPrice (Real.log (1/γ)) ≤
      stochasticEnvelope γ := by
    rw [← rareSource_stochasticPrice (Real.log (1/γ)) hL16]
    exact stochasticPrice_le_envelope γ hγ S hS
  have hfactor := massFactor_sqrt_log_bound (γ := γ) (by linarith : 1 ≤ Real.log (1/γ))
  exact ⟨⟨(hA _ hLA).1.trans hdet,
      (deterministicEnvelope_mass_bound γ hγ ⟨S,hS⟩).trans hfactor⟩,
    ⟨(hA _ hLA).2.trans hstoch,
      (stochasticEnvelope_mass_bound γ hγ ⟨S,hS⟩).trans hfactor⟩⟩

end Project.SourceMassSharpOrder
