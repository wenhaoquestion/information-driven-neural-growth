import Project.RareSourceParametricEncoder

set_option autoImplicit false

noncomputable section
namespace Project.RareSourceParametricRatios
open scoped Topology Asymptotics
open Filter Project.FiniteChannels Project.RareSourceFamily Project.RareSourceAsymptotics
open Project.RareSourcePareto Project.RareSourcePriceLimits
open Project.RareSourceParametricEncoder Project.RareSourceStochasticEncoder

theorem parameterEncoder_half : parameterEncoder (1/2) = halfEncoder := by
  funext i z
  fin_cases i <;> fin_cases z <;> norm_num [parameterEncoder,halfEncoder]

lemma fine_risk_over_mass_sqrt_tendsto (theta : ℝ) (ht0 : 0 < theta) (ht1 : theta < 1) :
    Tendsto (fun L => channelRisk (sourceWeights L) (sourcePosteriors L) (parameterEncoder theta) /
      (rareWeight L*Real.sqrt L)) atTop (𝓝 ((1-theta)*Real.sqrt (Real.log 2))) := by
  have hh := (Project.RareSourceParametricEncoder.fine_risk_leading_limit theta ht0 ht1).mul_const
    (Real.sqrt (Real.log 2))
  apply hh.congr'
  filter_upwards [eventually_gt_atTop (0:ℝ)] with L hL
  have hw : rareWeight L ≠ 0 := (Real.exp_pos (-L)).ne'
  have hs : Real.sqrt L ≠ 0 := (Real.sqrt_pos.mpr hL).ne'
  have hc : Real.sqrt (Real.log 2) ≠ 0 :=
    (Real.sqrt_pos.mpr (Real.log_pos (by norm_num : (1:ℝ)<2))).ne'
  rw [mul_assoc,interior_times_parameter L hL]
  field_simp

theorem fine_ratio_normalized_tendsto (theta : ℝ) (ht0 : 0 < theta) (ht1 : theta < 1) :
    Tendsto (fun L => (channelRisk (sourceWeights L) (sourcePosteriors L) (parameterEncoder theta) /
      Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 2) /
      Real.sqrt L) atTop (𝓝 ((1-theta)*deterministicCoefficient)) := by
  have hlog : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hden := baseline_over_mass_tendsto.add rareCost_over_mass_tendsto
  have hh := (fine_risk_over_mass_sqrt_tendsto theta ht0 ht1).div hden
    (show (0:ℝ)+2*Real.log 2 ≠ 0 by positivity)
  have hc : ((1-theta)*Real.sqrt (Real.log 2))/(2*Real.log 2) =
      (1-theta)*deterministicCoefficient := by
    have hs := Real.sq_sqrt hlog.le
    have hp : Real.sqrt (Real.log 2) ≠ 0 := (Real.sqrt_pos.mpr hlog).ne'
    have hb : Real.sqrt (Real.log 2)/(2*Real.log 2) = deterministicCoefficient := by
      unfold deterministicCoefficient
      field_simp
      nlinarith
    rw [mul_div_assoc,hb]
  have hh' : Tendsto (fun L =>
      (channelRisk (sourceWeights L) (sourcePosteriors L) (parameterEncoder theta) /
        (rareWeight L*Real.sqrt L)) / ((baseline L+r L)/rareWeight L))
      atTop (𝓝 ((1-theta)*deterministicCoefficient)) := by
    simpa only [Pi.div_apply,← add_div,baseline,r,zero_add,hc] using! hh
  apply hh'.congr'
  filter_upwards [eventually_ge_atTop (16:ℝ),eventual_cost_order] with L hL ho
  rw [flat_three_total_eq L hL ho]
  have hw : rareWeight L ≠ 0 := (Real.exp_pos (-L)).ne'
  have hs : Real.sqrt L ≠ 0 := (Real.sqrt_pos.mpr (by linarith)).ne'
  have hd : baseline L+r L ≠ 0 := (add_pos (baseline_positive L hL) ho.rare_pos).ne'
  field_simp

theorem coarse_ratio_normalized_tendsto (theta : ℝ) (ht0 : 0 < theta) (ht1 : theta < 1) :
    Tendsto (fun L => (channelRisk (sourceWeights L) (sourcePosteriors L)
      (compose (parameterEncoder theta) coarsener.val) /
      Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 1) /
      Real.sqrt L) atTop (𝓝 (theta*deterministicCoefficient)) := by
  have hlog : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hden := baseline_over_mass_sqrt_tendsto.add (near_over_mass_sqrt_tendsto.const_mul 2)
  have hh := (Project.RareSourceParametricEncoder.coarse_risk_leading_limit theta ht0 ht1).div hden
    (show (0:ℝ)+2*Real.sqrt (Real.log 2) ≠ 0 by positivity)
  have hc : theta/(2*Real.sqrt (Real.log 2)) = theta*deterministicCoefficient := by
    unfold deterministicCoefficient
    ring
  have hh' : Tendsto (fun L =>
      (channelRisk (sourceWeights L) (sourcePosteriors L) (compose (parameterEncoder theta) coarsener.val) /
        (rareWeight L*L)) / ((baseline L+2*a L)/(rareWeight L*Real.sqrt L)))
      atTop (𝓝 (theta*deterministicCoefficient)) := by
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

theorem fine_ratio_equivalent (theta : ℝ) (ht0 : 0 < theta) (ht1 : theta < 1) :
    (fun L => channelRisk (sourceWeights L) (sourcePosteriors L) (parameterEncoder theta) /
      Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 2) ~[atTop]
      (fun L => (1-theta)*Real.sqrt L/(2*Real.sqrt (Real.log 2))) := by
  have hc : (1-theta)*deterministicCoefficient ≠ 0 :=
    mul_ne_zero (by linarith) coefficient_positive.ne'
  have hh := (fine_ratio_normalized_tendsto theta ht0 ht1).div_const
    ((1-theta)*deterministicCoefficient)
  have hh' := hh
  simp only [div_self hc] at hh'
  apply Asymptotics.isEquivalent_of_tendsto_one
  convert hh' using 1
  ext L
  simp only [Pi.div_apply,deterministicCoefficient,div_eq_mul_inv,mul_inv_rev,inv_inv]
  ring

theorem coarse_ratio_equivalent (theta : ℝ) (ht0 : 0 < theta) (ht1 : theta < 1) :
    (fun L => channelRisk (sourceWeights L) (sourcePosteriors L)
      (compose (parameterEncoder theta) coarsener.val) /
      Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 1) ~[atTop]
      (fun L => theta*Real.sqrt L/(2*Real.sqrt (Real.log 2))) := by
  have hc : theta*deterministicCoefficient ≠ 0 := mul_ne_zero ht0.ne' coefficient_positive.ne'
  have hh := (coarse_ratio_normalized_tendsto theta ht0 ht1).div_const (theta*deterministicCoefficient)
  have hh' := hh
  simp only [div_self hc] at hh'
  apply Asymptotics.isEquivalent_of_tendsto_one
  convert hh' using 1
  ext L
  simp only [Pi.div_apply,deterministicCoefficient,div_eq_mul_inv,mul_inv_rev,inv_inv]
  ring

end Project.RareSourceParametricRatios
