import Project.RareSourcePareto

set_option autoImplicit false

noncomputable section
namespace Project.RareSourcePriceLimits
open scoped Topology Asymptotics
open Filter Project.RareSourceFamily Project.RareSourceAsymptotics Project.RareSourcePareto

/-- The coefficient in the original deterministic total-risk theorem. -/
def deterministicCoefficient : ℝ := 1/(2*Real.sqrt (Real.log 2))

lemma coefficient_positive : 0 < deterministicCoefficient := by
  unfold deterministicCoefficient
  positivity [Real.log_pos (by norm_num : (1:ℝ)<2)]

lemma baseline_over_mass_sqrt_tendsto :
    Tendsto (fun L => baseline L/(rareWeight L*Real.sqrt L)) atTop (𝓝 0) := by
  have hh := baseline_over_mass_tendsto.mul
    (tendsto_inv_atTop_zero.comp Real.tendsto_sqrt_atTop)
  simpa only [baseline,Function.comp_def,div_eq_mul_inv,mul_inv_rev,mul_assoc,mul_comm,
    mul_left_comm,mul_zero] using hh

lemma baseline_over_mass_parameter_tendsto :
    Tendsto (fun L => baseline L/(rareWeight L*L)) atTop (𝓝 0) := by
  have hh := baseline_over_mass_tendsto.mul tendsto_inv_atTop_zero
  simpa only [baseline,div_eq_mul_inv,mul_inv_rev,mul_assoc,mul_comm,mul_left_comm,mul_zero] using hh

lemma near_over_mass_sqrt_tendsto :
    Tendsto (fun L => a L/(rareWeight L*Real.sqrt L)) atTop (𝓝 (Real.sqrt (Real.log 2))) := by
  have hh := nearCost_normalized_tendsto.mul_const (Real.sqrt (Real.log 2))
  have hh' : Tendsto (fun L => a L/(rareWeight L*interior L*L)*Real.sqrt (Real.log 2))
      atTop (𝓝 (Real.sqrt (Real.log 2))) := by simpa [a] using hh
  apply hh'.congr'
  filter_upwards [eventually_gt_atTop (0:ℝ)] with L hL
  have hw : rareWeight L ≠ 0 := (Real.exp_pos (-L)).ne'
  have hsq : Real.sqrt L ≠ 0 := (Real.sqrt_pos.mpr hL).ne'
  have hc : Real.sqrt (Real.log 2) ≠ 0 :=
    (Real.sqrt_pos.mpr (Real.log_pos (by norm_num : (1:ℝ)<2))).ne'
  rw [mul_assoc,interior_times_parameter L hL]
  field_simp

lemma alpha_normalized_tendsto :
    Tendsto (fun L => alpha L/Real.sqrt L) atTop (𝓝 deterministicCoefficient) := by
  have hlog : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hnum := baseline_over_mass_sqrt_tendsto.add near_over_mass_sqrt_tendsto
  have hden := baseline_over_mass_tendsto.add rareCost_over_mass_tendsto
  have hh := hnum.div hden (show (0:ℝ)+2*Real.log 2 ≠ 0 by positivity)
  have hc : Real.sqrt (Real.log 2)/(2*Real.log 2) = deterministicCoefficient := by
    have hs := Real.sq_sqrt hlog.le
    have hp : Real.sqrt (Real.log 2) ≠ 0 := (Real.sqrt_pos.mpr hlog).ne'
    unfold deterministicCoefficient
    field_simp
    nlinarith
  have hh' : Tendsto (fun L =>
      ((baseline L+a L)/(rareWeight L*Real.sqrt L))/((baseline L+r L)/rareWeight L))
      atTop (𝓝 deterministicCoefficient) := by
    simpa only [Pi.div_apply,← add_div,baseline,r,zero_add,hc] using! hh
  apply hh'.congr'
  filter_upwards [eventually_ge_atTop (16:ℝ),eventual_cost_order] with L hL ho
  have hw : rareWeight L ≠ 0 := (Real.exp_pos (-L)).ne'
  have hs : Real.sqrt L ≠ 0 := (Real.sqrt_pos.mpr (by linarith)).ne'
  have hd : baseline L+r L ≠ 0 := (add_pos (baseline_positive L hL) ho.rare_pos).ne'
  unfold alpha
  field_simp

lemma beta_normalized_tendsto :
    Tendsto (fun L => beta L/Real.sqrt L) atTop (𝓝 deterministicCoefficient) := by
  have hlog : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hnum := baseline_over_mass_parameter_tendsto.add oneAnchorCost_normalized_tendsto
  have hden := baseline_over_mass_sqrt_tendsto.add (near_over_mass_sqrt_tendsto.const_mul 2)
  have hh := hnum.div hden (show (0:ℝ)+2*Real.sqrt (Real.log 2) ≠ 0 by positivity)
  have hh' : Tendsto (fun L =>
      ((baseline L+t L)/(rareWeight L*L))/((baseline L+2*a L)/(rareWeight L*Real.sqrt L)))
      atTop (𝓝 deterministicCoefficient) := by
    simpa only [Pi.div_apply,← mul_div_assoc,← add_div,baseline,t,zero_add,deterministicCoefficient] using! hh
  apply hh'.congr'
  filter_upwards [eventually_ge_atTop (16:ℝ),eventual_cost_order] with L hL ho
  have hL0 : 0 < L := by linarith
  have hw : rareWeight L ≠ 0 := (Real.exp_pos (-L)).ne'
  have hs : Real.sqrt L ≠ 0 := (Real.sqrt_pos.mpr hL0).ne'
  have ha : 0 < a L := ho.rare_pos.trans ho.rare_lt_near
  have hd : baseline L+2*a L ≠ 0 := (add_pos (baseline_positive L hL) (by positivity)).ne'
  have hsquare := Real.sq_sqrt hL0.le
  unfold beta
  field_simp
  rw [hsquare]

/-- The leading limit is taken by the actual minimum over all complete hierarchies. -/
theorem deterministic_price_normalized_tendsto :
    Tendsto (fun L => deterministicPrice L/Real.sqrt L) atTop (𝓝 deterministicCoefficient) := by
  have hh := alpha_normalized_tendsto.min beta_normalized_tendsto
  have hh' : Tendsto (fun L => min (alpha L) (beta L)/Real.sqrt L)
      atTop (𝓝 deterministicCoefficient) := by
    simpa only [min_self,min_div_div_right (Real.sqrt_nonneg _)] using hh
  apply hh'.congr'
  filter_upwards [eventually_ge_atTop (16:ℝ),eventual_cost_order] with L hL ho
  rw [deterministic_price_eq L hL ho]

/-- The deterministic total-risk conclusion of the original rare-source theorem,
with its exact leading constant and the specified noisy finite source. -/
theorem deterministic_price_equivalent :
    deterministicPrice ~[atTop] (fun L => Real.sqrt L/(2*Real.sqrt (Real.log 2))) := by
  have hh := deterministic_price_normalized_tendsto.div_const deterministicCoefficient
  have hh' : Tendsto (fun L => deterministicPrice L/Real.sqrt L/deterministicCoefficient)
      atTop (𝓝 1) := by simpa only [div_self coefficient_positive.ne'] using hh
  apply Asymptotics.isEquivalent_of_tendsto_one
  convert hh' using 1
  ext L
  simp only [Pi.div_apply,deterministicCoefficient,div_eq_mul_inv,mul_inv_rev,inv_inv]
  ring

/-- In particular this source family has an unbounded deterministic price. -/
theorem deterministic_price_tendsto_atTop : Tendsto deterministicPrice atTop atTop := by
  have he : ∀ᶠ L in atTop, deterministicCoefficient/2 < deterministicPrice L/Real.sqrt L :=
    deterministic_price_normalized_tendsto.eventually_const_lt (by linarith [coefficient_positive])
  have hl : Tendsto (fun L => deterministicCoefficient/2*Real.sqrt L) atTop atTop :=
    Real.tendsto_sqrt_atTop.const_mul_atTop (by linarith [coefficient_positive])
  apply tendsto_atTop_mono' _ ?_ hl
  filter_upwards [he,eventually_gt_atTop (0:ℝ)] with L he hL
  exact ((lt_div_iff₀ (Real.sqrt_pos.mpr hL)).mp he).le

end Project.RareSourcePriceLimits
