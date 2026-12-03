import Project.RareSourceStochasticEncoder

set_option autoImplicit false
set_option maxRecDepth 4000

noncomputable section
namespace Project.RareSourceStochasticUpper
open scoped Topology Asymptotics
open Filter Project.FiniteChannels Project.RareSourceFamily Project.RareSourceAsymptotics
open Project.RareSourcePareto Project.RareSourcePriceLimits Project.RareSourceMixtures
open Project.RareSourceStochasticConverse Project.RareSourceStochasticEncoder

lemma fine_risk_over_mass_sqrt_tendsto :
    Tendsto (fun L => channelRisk (sourceWeights L) (sourcePosteriors L) encoder.val /
      (rareWeight L*Real.sqrt L)) atTop (𝓝 (Real.sqrt (Real.log 2)/2)) := by
  have hh := fine_risk_leading_limit.mul_const (Real.sqrt (Real.log 2))
  have he : (1/2:ℝ)*Real.sqrt (Real.log 2) = Real.sqrt (Real.log 2)/2 := by ring
  have hh' : Tendsto (fun L => channelRisk (sourceWeights L) (sourcePosteriors L) encoder.val /
      ((rareWeight L*interior L)*L)*Real.sqrt (Real.log 2))
      atTop (𝓝 (Real.sqrt (Real.log 2)/2)) := by simpa only [he] using hh
  apply hh'.congr'
  filter_upwards [eventually_gt_atTop (0:ℝ)] with L hL
  have hw : rareWeight L ≠ 0 := (Real.exp_pos (-L)).ne'
  have hs : Real.sqrt L ≠ 0 := (Real.sqrt_pos.mpr hL).ne'
  have hc : Real.sqrt (Real.log 2) ≠ 0 :=
    (Real.sqrt_pos.mpr (Real.log_pos (by norm_num : (1:ℝ)<2))).ne'
  rw [mul_assoc,interior_times_parameter L hL]
  field_simp

lemma fine_ratio_normalized_tendsto :
    Tendsto (fun L => (channelRisk (sourceWeights L) (sourcePosteriors L) encoder.val /
      Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 2) /
      Real.sqrt L) atTop (𝓝 (deterministicCoefficient/2)) := by
  have hlog : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hden := baseline_over_mass_tendsto.add rareCost_over_mass_tendsto
  have hh := fine_risk_over_mass_sqrt_tendsto.div hden
    (show (0:ℝ)+2*Real.log 2 ≠ 0 by positivity)
  have hc : (Real.sqrt (Real.log 2)/2)/(2*Real.log 2) = deterministicCoefficient/2 := by
    have hs := Real.sq_sqrt hlog.le
    have hp : Real.sqrt (Real.log 2) ≠ 0 := (Real.sqrt_pos.mpr hlog).ne'
    unfold deterministicCoefficient
    field_simp
    nlinarith
  have hh' : Tendsto (fun L =>
      (channelRisk (sourceWeights L) (sourcePosteriors L) encoder.val /(rareWeight L*Real.sqrt L)) /
        ((baseline L+r L)/rareWeight L)) atTop (𝓝 (deterministicCoefficient/2)) := by
    simpa only [Pi.div_apply,← add_div,baseline,r,zero_add,hc] using! hh
  apply hh'.congr'
  filter_upwards [eventually_ge_atTop (16:ℝ),eventual_cost_order] with L hL ho
  rw [flat_three_total_eq L hL ho]
  have hw : rareWeight L ≠ 0 := (Real.exp_pos (-L)).ne'
  have hs : Real.sqrt L ≠ 0 := (Real.sqrt_pos.mpr (by linarith)).ne'
  have hd : baseline L+r L ≠ 0 := (add_pos (baseline_positive L hL) ho.rare_pos).ne'
  field_simp

lemma coarse_ratio_normalized_tendsto :
    Tendsto (fun L => (channelRisk (sourceWeights L) (sourcePosteriors L)
      (compose encoder.val coarsener.val) /
      Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 1) /
      Real.sqrt L) atTop (𝓝 (deterministicCoefficient/2)) := by
  have hlog : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hden := baseline_over_mass_sqrt_tendsto.add (near_over_mass_sqrt_tendsto.const_mul 2)
  have hh := coarse_risk_leading_limit.div hden
    (show (0:ℝ)+2*Real.sqrt (Real.log 2) ≠ 0 by positivity)
  have hc : (1/2:ℝ)/(2*Real.sqrt (Real.log 2)) = deterministicCoefficient/2 := by
    unfold deterministicCoefficient
    ring
  have hh' : Tendsto (fun L =>
      (channelRisk (sourceWeights L) (sourcePosteriors L) (compose encoder.val coarsener.val) /
        (rareWeight L*L)) / ((baseline L+2*a L)/(rareWeight L*Real.sqrt L)))
      atTop (𝓝 (deterministicCoefficient/2)) := by
    simpa only [Pi.div_apply,← mul_div_assoc,← add_div,zero_add,hc] using! hh
  apply hh'.congr'
  filter_upwards [eventually_ge_atTop (16:ℝ),eventual_cost_order] with L hL ho
  rw [flat_two_total_eq L hL ho]
  have hL0 : 0 < L := by linarith
  have hw : rareWeight L ≠ 0 := (Real.exp_pos (-L)).ne'
  have hs : Real.sqrt L ≠ 0 := (Real.sqrt_pos.mpr hL0).ne'
  have ha : 0 < a L := ho.rare_pos.trans ho.rare_lt_near
  have hd : baseline L+2*a L ≠ 0 := (add_pos (baseline_positive L hL) (by positivity)).ne'
  have hsquare := Real.sq_sqrt hL0.le
  field_simp
  rw [hsquare]

lemma encoder_objective_normalized_tendsto :
    Tendsto (fun L => stochasticObjective L encoder coarsener/Real.sqrt L)
      atTop (𝓝 (deterministicCoefficient/2)) := by
  have hh := coarse_ratio_normalized_tendsto.max fine_ratio_normalized_tendsto
  simpa only [stochasticObjective,max_self,max_div_div_right (Real.sqrt_nonneg _)] using hh

/-- The original matching construction proposition, for an explicit fixed
three-state encoder and deterministic two-state coarsening. -/
theorem matching_stochastic_construction :
    (fun L => stochasticObjective L encoder coarsener) ~[atTop]
      (fun L => Real.sqrt L/(4*Real.sqrt (Real.log 2))) := by
  have hc : deterministicCoefficient/2 ≠ 0 := by positivity [coefficient_positive]
  have hh := encoder_objective_normalized_tendsto.div_const (deterministicCoefficient/2)
  have hh' : Tendsto (fun L => stochasticObjective L encoder coarsener/Real.sqrt L /
      (deterministicCoefficient/2)) atTop (𝓝 1) := by simpa only [div_self hc] using hh
  apply Asymptotics.isEquivalent_of_tendsto_one
  convert hh' using 1
  ext L
  simp only [Pi.div_apply,deterministicCoefficient,div_eq_mul_inv,mul_inv_rev,inv_inv]
  ring

lemma stochasticPrice_upper_bound (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L) :
    stochasticPrice L ≤ stochasticObjective L encoder coarsener := by
  unfold stochasticPrice
  apply csInf_le
  · refine ⟨mixedPrice L,?_⟩
    rintro v ⟨K,G,rfl⟩
    exact stochastic_converse L hL ho K G
  · exact ⟨encoder,coarsener,rfl⟩

/-- The infimum is over all real row-stochastic channels, including zero entries. -/
theorem stochastic_price_normalized_tendsto :
    Tendsto (fun L => stochasticPrice L/Real.sqrt L)
      atTop (𝓝 (deterministicCoefficient/2)) := by
  have hmix : Tendsto (fun L => mixedPrice L/Real.sqrt L)
      atTop (𝓝 (deterministicCoefficient/2)) := by
    apply mixture_value_normalized_tendsto.congr'
    filter_upwards [randomized_hierarchy_value.1] with L hL
    rw [hL]
  apply tendsto_of_tendsto_of_tendsto_of_le_of_le' hmix encoder_objective_normalized_tendsto
  · filter_upwards [eventually_ge_atTop (16:ℝ),eventual_cost_order] with L hL ho
    exact div_le_div_of_nonneg_right (stochasticPrice_lower_bound L hL ho) (Real.sqrt_nonneg L)
  · filter_upwards [eventually_ge_atTop (16:ℝ),eventual_cost_order] with L hL ho
    exact div_le_div_of_nonneg_right (stochasticPrice_upper_bound L hL ho) (Real.sqrt_nonneg L)

/-- The stochastic total-risk conclusion of the original main theorem. -/
theorem stochastic_price_equivalent :
    stochasticPrice ~[atTop] (fun L => Real.sqrt L/(4*Real.sqrt (Real.log 2))) := by
  have hc : deterministicCoefficient/2 ≠ 0 := by positivity [coefficient_positive]
  have hh := stochastic_price_normalized_tendsto.div_const (deterministicCoefficient/2)
  have hh' : Tendsto (fun L => stochasticPrice L/Real.sqrt L/(deterministicCoefficient/2))
      atTop (𝓝 1) := by simpa only [div_self hc] using hh
  apply Asymptotics.isEquivalent_of_tendsto_one
  convert hh' using 1
  ext L
  simp only [Pi.div_apply,deterministicCoefficient,div_eq_mul_inv,mul_inv_rev,inv_inv]
  ring

end Project.RareSourceStochasticUpper
