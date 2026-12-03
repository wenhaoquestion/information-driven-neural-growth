import Project.RareSourcePartitions
import Mathlib.Analysis.SpecialFunctions.Pow.Asymptotics

set_option autoImplicit false

noncomputable section
namespace Project.RareSourceAsymptotics
open scoped BigOperators Topology Asymptotics
open Filter Project.RareSourceFamily Project.FiniteKLDistortion

/-- Dividing any convergent real function by L makes it vanish at infinity. -/
lemma convergent_div_parameter {f : ℝ → ℝ} {a : ℝ} (hf : Tendsto f atTop (𝓝 a)) :
    Tendsto (fun L => f L/L) atTop (𝓝 0) := by
  simpa only [div_eq_mul_inv,mul_zero] using hf.mul tendsto_inv_atTop_zero

lemma mass_entropy_leading_limit (M z g : ℝ → ℝ) (a : ℝ)
    (hvalid : ∀ᶠ L in atTop, 0 < M L ∧ 0 ≤ z L ∧ z L ≤ M L ∧ 0 < g L)
    (hzg : Tendsto (fun L => z L/g L) atTop (𝓝 a))
    (hlog : Tendsto (fun L => Real.log (z L/M L)/L) atTop (𝓝 (-1))) :
    Tendsto (fun L => M L*Real.binEntropy (z L/M L)/(g L*L)) atTop (𝓝 a) := by
  let E : ℝ → ℝ := fun L =>
    (M L*Real.binEntropy (z L/M L)+z L*Real.log (z L/M L))/(g L*L)
  have hupper : Tendsto (fun L => z L/(g L*L)) atTop (𝓝 0) := by
    simpa only [div_div] using convergent_div_parameter hzg
  have hE : Tendsto E atTop (𝓝 0) := by
    apply squeeze_zero' (g := fun L => z L/(g L*L)) _ _ hupper
    · filter_upwards [hvalid,eventually_gt_atTop (0:ℝ)] with L hv hL
      exact div_nonneg (mass_entropy_remainder (M L) (z L) hv.1 hv.2.1 hv.2.2.1).1
        (mul_pos hv.2.2.2 hL).le
    · filter_upwards [hvalid,eventually_gt_atTop (0:ℝ)] with L hv hL
      exact div_le_div_of_nonneg_right
        (mass_entropy_remainder (M L) (z L) hv.1 hv.2.1 hv.2.2.1).2
        (mul_pos hv.2.2.2 hL).le
  have hlim := hE.sub (hzg.mul hlog)
  have hlim' : Tendsto (fun L => E L-(z L/g L)*(Real.log (z L/M L)/L)) atTop (𝓝 a) := by
    simpa using hlim
  apply hlim'.congr'
  filter_upwards [hvalid,eventually_gt_atTop (0:ℝ)] with L hv hL
  dsimp [E]
  field_simp [hv.2.2.2.ne',hL.ne']
  ring

/-- The logarithmic rate is derived from the actual exponentially small scale;
no entropy asymptotic is inserted as a premise. -/
lemma scaled_mean_log_limit (M z s : ℝ → ℝ) {m a : ℝ} (hm : 0 < m) (ha : 0 < a)
    (hM : Tendsto M atTop (𝓝 m))
    (hs : ∀ᶠ L in atTop, 0 < s L)
    (hscale : Tendsto (fun L => z L/(rareWeight L*s L)) atTop (𝓝 a))
    (hlogs : Tendsto (fun L => Real.log (s L)/L) atTop (𝓝 0)) :
    Tendsto (fun L => Real.log (z L/M L)/L) atTop (𝓝 (-1)) := by
  have hlogM := convergent_div_parameter (hM.log hm.ne')
  have hlogratio := convergent_div_parameter (hscale.log ha.ne')
  have hlim := (((tendsto_const_nhds : Tendsto (fun _ : ℝ => (-1:ℝ)) atTop (𝓝 (-1))).add
    hlogs).add hlogratio).sub hlogM
  have hlim' : Tendsto (fun L => -1+Real.log (s L)/L+
      Real.log (z L/(rareWeight L*s L))/L-Real.log (M L)/L) atTop (𝓝 (-1)) := by
    simpa using hlim
  apply hlim'.congr'
  filter_upwards [hs,hM.eventually_const_lt hm,hscale.eventually_const_lt ha,
    eventually_gt_atTop (0:ℝ)] with L hsL hML hratio hL
  have hw : 0 < rareWeight L := Real.exp_pos _
  have hg : 0 < rareWeight L*s L := mul_pos hw hsL
  have hz : 0 < z L := by
    have hh := mul_pos hratio hg
    simpa only [div_mul_cancel₀ _ hg.ne'] using hh
  have he : z L = (rareWeight L*s L)*(z L/(rareWeight L*s L)) := by field_simp
  have hlogz : Real.log (z L) = -L+Real.log (s L)+Real.log (z L/(rareWeight L*s L)) := by
    calc
      Real.log (z L) = Real.log ((rareWeight L*s L)*(z L/(rareWeight L*s L))) := congrArg Real.log he
      _ = _ := by rw [Real.log_mul hg.ne' (div_pos hz hg).ne',Real.log_mul hw.ne' hsL.ne',rareWeight,Real.log_exp]
  rw [Real.log_div hz.ne' hML.ne',hlogz]
  field_simp [hL.ne']

lemma interior_times_parameter (L : ℝ) (hL : 0 < L) :
    interior L*L = Real.sqrt (Real.log 2)*Real.sqrt L := by
  unfold Project.RareSourceFamily.interior
  rw [Real.sqrt_div (Real.log_pos (by norm_num : (1:ℝ)<2)).le]
  have hs : Real.sqrt L ≠ 0 := (Real.sqrt_pos.mpr hL).ne'
  have he := Real.sq_sqrt hL.le
  field_simp
  nlinarith

lemma interior_times_parameter_tendsto :
    Tendsto (fun L => interior L*L) atTop atTop := by
  have h := Real.tendsto_sqrt_atTop.const_mul_atTop
    (Real.sqrt_pos.mpr (Real.log_pos (by norm_num : (1:ℝ)<2)))
  apply h.congr'
  filter_upwards [eventually_gt_atTop (0:ℝ)] with L hL
  exact (interior_times_parameter L hL).symm

lemma log_interior_over_parameter_tendsto :
    Tendsto (fun L => Real.log (interior L)/L) atTop (𝓝 0) := by
  have hlog : Tendsto (fun L : ℝ => Real.log L/L) atTop (𝓝 0) :=
    Real.isLittleO_log_id_atTop.tendsto_div_nhds_zero
  have hc := convergent_div_parameter (tendsto_const_nhds :
    Tendsto (fun _ : ℝ => Real.log (Real.log 2)) atTop (𝓝 (Real.log (Real.log 2))))
  have ht := (hc.sub hlog).div_const 2
  have ht' : Tendsto (fun L => (Real.log (Real.log 2)/L-Real.log L/L)/2) atTop (𝓝 0) := by
    simpa using ht
  apply ht'.congr'
  filter_upwards [eventually_gt_atTop (0:ℝ)] with L hL
  have hlog2 : 0 < Real.log 2 := Real.log_pos (by norm_num)
  unfold Project.RareSourceFamily.interior
  rw [Real.log_sqrt (div_pos hlog2 hL).le,Real.log_div hlog2.ne' hL.ne']
  ring


lemma eventual_parameter_bounds : ∀ᶠ L : ℝ in atTop,
    0 < anchorWeight L ∧ 0 < rareWeight L ∧
    0 ≤ noise L ∧ noise L ≤ 1 ∧ 0 ≤ interior L ∧ interior L ≤ 1 := by
  filter_upwards [eventually_ge_atTop (16:ℝ)] with L hL
  have h := family_valid_for_large_parameter L hL
  have hP := h.2.2.2.1
  refine ⟨h.2.1.trans_le (h.1 0),h.2.1,(hP 0).1 0,?_,(hP 1).1 0,?_⟩
  · exact Project.SourceMassHierarchy.distribution_le_one _ (hP 0) 0
  · exact Project.SourceMassHierarchy.distribution_le_one _ (hP 1) 0

lemma eventual_interior_pos : ∀ᶠ L : ℝ in atTop, 0 < interior L := by
  filter_upwards [eventually_gt_atTop (0:ℝ)] with L hL
  exact Real.sqrt_pos.mpr (div_pos (Real.log_pos (by norm_num : (1:ℝ)<2)) hL)

lemma rareWeight_over_interior_tendsto :
    Tendsto (fun L => rareWeight L/interior L) atTop (𝓝 0) := by
  have hlim : Tendsto (fun L => rareWeight L*L) atTop (𝓝 0) := by
    simpa [rareWeight,mul_comm] using Real.tendsto_pow_mul_exp_neg_atTop_nhds_zero 1
  have hb : ∀ᶠ L in atTop, 0 ≤ rareWeight L/interior L ∧
      rareWeight L/interior L ≤ rareWeight L*L := by
    filter_upwards [eventual_interior_pos,interior_times_parameter_tendsto.eventually_ge_atTop 1]
      with L hδ hlarge
    have hw : 0 < rareWeight L := Real.exp_pos _
    refine ⟨(div_pos hw hδ).le,?_⟩
    apply (div_le_iff₀ hδ).mpr
    nlinarith [mul_nonneg hw.le (sub_nonneg.mpr hlarge)]
  exact squeeze_zero' (hb.mono (fun _ h => h.1)) (hb.mono (fun _ h => h.2)) hlim

def nearMass (L : ℝ) : ℝ := anchorWeight L*noise L+rareWeight L*interior L
def farMass (L : ℝ) : ℝ := anchorWeight L*noise L+rareWeight L*(1-interior L)
def tripleMass (L : ℝ) : ℝ := anchorWeight L*noise L+rareWeight L

def pairTotalMass (L : ℝ) : ℝ := anchorWeight L+rareWeight L
def tripleTotalMass (L : ℝ) : ℝ := anchorWeight L+2*rareWeight L

lemma pairTotalMass_tendsto : Tendsto pairTotalMass atTop (𝓝 (1/2)) := by
  unfold pairTotalMass
  simpa using anchorWeight_tendsto.add rareWeight_tendsto

lemma tripleTotalMass_tendsto : Tendsto tripleTotalMass atTop (𝓝 (1/2)) := by
  unfold tripleTotalMass
  simpa using anchorWeight_tendsto.add (rareWeight_tendsto.const_mul 2)

lemma nearMass_scale_tendsto :
    Tendsto (fun L => nearMass L/(rareWeight L*interior L)) atTop (𝓝 1) := by
  have h := (anchorWeight_tendsto.mul rareWeight_over_interior_tendsto).add_const 1
  have h' : Tendsto (fun L => anchorWeight L*(rareWeight L/interior L)+1) atTop (𝓝 1) := by simpa using h
  apply h'.congr'
  filter_upwards [eventual_interior_pos] with L hδ
  unfold nearMass noise
  field_simp [hδ.ne',rareWeight]

lemma farMass_scale_tendsto :
    Tendsto (fun L => farMass L/rareWeight L) atTop (𝓝 1) := by
  have h := (anchorWeight_tendsto.mul rareWeight_tendsto).add
    ((tendsto_const_nhds : Tendsto (fun _ : ℝ => (1:ℝ)) atTop (𝓝 1)).sub interior_tendsto)
  have h' : Tendsto (fun L => anchorWeight L*rareWeight L+(1-interior L)) atTop (𝓝 1) := by simpa using h
  apply h'.congr
  intro L
  unfold farMass noise
  field_simp [rareWeight]

lemma tripleMass_scale_tendsto :
    Tendsto (fun L => tripleMass L/rareWeight L) atTop (𝓝 1) := by
  have h := (anchorWeight_tendsto.mul rareWeight_tendsto).add_const 1
  have h' : Tendsto (fun L => anchorWeight L*rareWeight L+1) atTop (𝓝 1) := by simpa using h
  apply h'.congr
  intro L
  unfold tripleMass noise
  field_simp [rareWeight]

lemma nearMass_valid : ∀ᶠ L in atTop,
    0 < pairTotalMass L ∧ 0 ≤ nearMass L ∧ nearMass L ≤ pairTotalMass L ∧
      0 < rareWeight L*interior L := by
  filter_upwards [eventual_parameter_bounds,eventual_interior_pos] with L h hδ
  rcases h with ⟨hc,hw,hε,hε1,_,hδ1⟩
  dsimp [pairTotalMass,nearMass]
  refine ⟨by positivity,by positivity,?_,mul_pos hw hδ⟩
  nlinarith [mul_nonneg hc.le (sub_nonneg.mpr hε1),mul_nonneg hw.le (sub_nonneg.mpr hδ1)]

lemma farMass_valid : ∀ᶠ L in atTop,
    0 < pairTotalMass L ∧ 0 ≤ farMass L ∧ farMass L ≤ pairTotalMass L ∧ 0 < rareWeight L := by
  filter_upwards [eventual_parameter_bounds] with L h
  rcases h with ⟨hc,hw,hε,hε1,hδ,hδ1⟩
  dsimp [pairTotalMass,farMass]
  refine ⟨by positivity,add_nonneg (mul_nonneg hc.le hε) (mul_nonneg hw.le (by linarith)),?_,hw⟩
  nlinarith [mul_nonneg hc.le (sub_nonneg.mpr hε1),mul_nonneg hw.le hδ]

lemma tripleMass_valid : ∀ᶠ L in atTop,
    0 < tripleTotalMass L ∧ 0 ≤ tripleMass L ∧ tripleMass L ≤ tripleTotalMass L ∧ 0 < rareWeight L := by
  filter_upwards [eventual_parameter_bounds] with L h
  rcases h with ⟨hc,hw,hε,hε1,_,_⟩
  dsimp [tripleTotalMass,tripleMass]
  refine ⟨by positivity,by positivity,?_,hw⟩
  nlinarith [mul_nonneg hc.le (sub_nonneg.mpr hε1)]

lemma near_entropy_leading_limit :
    Tendsto (fun L => pairTotalMass L*Real.binEntropy (nearMass L/pairTotalMass L)/
      ((rareWeight L*interior L)*L)) atTop (𝓝 1) := by
  apply mass_entropy_leading_limit pairTotalMass nearMass (fun L => rareWeight L*interior L) 1
    nearMass_valid nearMass_scale_tendsto
  exact scaled_mean_log_limit pairTotalMass nearMass interior (by norm_num) (by norm_num)
    pairTotalMass_tendsto eventual_interior_pos nearMass_scale_tendsto log_interior_over_parameter_tendsto

lemma far_entropy_leading_limit :
    Tendsto (fun L => pairTotalMass L*Real.binEntropy (farMass L/pairTotalMass L)/(rareWeight L*L))
      atTop (𝓝 1) := by
  apply mass_entropy_leading_limit pairTotalMass farMass rareWeight 1 farMass_valid farMass_scale_tendsto
  have h := scaled_mean_log_limit pairTotalMass farMass (fun _ => 1) (m := 1/2) (a := 1) (by norm_num) (by norm_num)
    pairTotalMass_tendsto (Eventually.of_forall (fun _ => by norm_num))
    (by simpa using farMass_scale_tendsto) (by simp)
  exact h

lemma triple_entropy_leading_limit :
    Tendsto (fun L => tripleTotalMass L*Real.binEntropy (tripleMass L/tripleTotalMass L)/(rareWeight L*L))
      atTop (𝓝 1) := by
  apply mass_entropy_leading_limit tripleTotalMass tripleMass rareWeight 1 tripleMass_valid tripleMass_scale_tendsto
  have h := scaled_mean_log_limit tripleTotalMass tripleMass (fun _ => 1) (m := 1/2) (a := 1) (by norm_num) (by norm_num)
    tripleTotalMass_tendsto (Eventually.of_forall (fun _ => by norm_num))
    (by simpa using tripleMass_scale_tendsto) (by simp)
  exact h


def removedEntropy (k L : ℝ) : ℝ :=
  anchorWeight L*Real.binEntropy (noise L)+k*rareWeight L*Real.binEntropy (interior L)

lemma removedEntropy_over_mass_tendsto (k : ℝ) :
    Tendsto (fun L => removedEntropy k L/rareWeight L) atTop (𝓝 0) := by
  have hδ := Real.binEntropy_continuous.continuousAt.tendsto.comp interior_tendsto
  have h := (anchorWeight_tendsto.mul noise_entropy_over_mass_tendsto).add (hδ.const_mul k)
  have h' : Tendsto (fun L => anchorWeight L*(Real.binEntropy (noise L)/rareWeight L)+
      k*Real.binEntropy (interior L)) atTop (𝓝 0) := by simpa using h
  apply h'.congr
  intro L
  unfold removedEntropy
  field_simp [rareWeight]

lemma removedEntropy_over_mass_parameter_tendsto (k : ℝ) :
    Tendsto (fun L => removedEntropy k L/(rareWeight L*L)) atTop (𝓝 0) := by
  simpa only [div_div] using convergent_div_parameter (removedEntropy_over_mass_tendsto k)

lemma removedEntropy_over_near_scale_tendsto :
    Tendsto (fun L => removedEntropy 1 L/((rareWeight L*interior L)*L)) atTop (𝓝 0) := by
  have h := (removedEntropy_over_mass_tendsto 1).mul
    (tendsto_inv_atTop_zero.comp interior_times_parameter_tendsto)
  simpa only [Function.comp_def,div_eq_mul_inv,mul_inv_rev,mul_assoc,mul_left_comm,mul_comm,mul_zero] using h

lemma nearCost_normalized_tendsto :
    Tendsto (fun L => nearCost (anchorWeight L) (rareWeight L) (noise L) (interior L)/
      ((rareWeight L*interior L)*L)) atTop (𝓝 1) := by
  have h := near_entropy_leading_limit.sub removedEntropy_over_near_scale_tendsto
  have h' : Tendsto (fun L => pairTotalMass L*Real.binEntropy (nearMass L/pairTotalMass L)/
      ((rareWeight L*interior L)*L)-removedEntropy 1 L/((rareWeight L*interior L)*L)) atTop (𝓝 1) := by
    simpa using h
  apply h'.congr
  intro L
  dsimp [nearCost,merge,pairTotalMass,nearMass,removedEntropy]
  ring

lemma farCost_normalized_tendsto :
    Tendsto (fun L => farCost (anchorWeight L) (rareWeight L) (noise L) (interior L)/
      (rareWeight L*L)) atTop (𝓝 1) := by
  have h := far_entropy_leading_limit.sub (removedEntropy_over_mass_parameter_tendsto 1)
  have h' : Tendsto (fun L => pairTotalMass L*Real.binEntropy (farMass L/pairTotalMass L)/
      (rareWeight L*L)-removedEntropy 1 L/(rareWeight L*L)) atTop (𝓝 1) := by simpa using h
  apply h'.congr
  intro L
  dsimp [farCost,merge,pairTotalMass,farMass,removedEntropy]
  rw [Real.binEntropy_one_sub]
  ring

lemma oneAnchorCost_normalized_tendsto :
    Tendsto (fun L => oneAnchorCost (anchorWeight L) (rareWeight L) (noise L) (interior L)/
      (rareWeight L*L)) atTop (𝓝 1) := by
  have h := triple_entropy_leading_limit.sub (removedEntropy_over_mass_parameter_tendsto 2)
  have h' : Tendsto (fun L => tripleTotalMass L*Real.binEntropy (tripleMass L/tripleTotalMass L)/
      (rareWeight L*L)-removedEntropy 2 L/(rareWeight L*L)) atTop (𝓝 1) := by simpa using h
  apply h'.congr
  intro L
  dsimp [oneAnchorCost,rareCost,merge,tripleTotalMass,tripleMass,removedEntropy]
  rw [show 2*rareWeight L*(1/2) = rareWeight L by ring]
  have hh : Real.binEntropy (1/2) = Real.log 2 := by simpa only [one_div] using Real.binEntropy_two_inv
  rw [hh]
  ring

lemma twoAnchorCost_difference_bounds : ∀ᶠ L in atTop,
    0 ≤ twoAnchorCost (anchorWeight L) (rareWeight L) (noise L) (interior L)-anchorCost (anchorWeight L) (noise L) ∧
    twoAnchorCost (anchorWeight L) (rareWeight L) (noise L) (interior L)-anchorCost (anchorWeight L) (noise L) ≤
      rareWeight L*Real.log 2 := by
  filter_upwards [eventual_parameter_bounds] with L h
  rcases h with ⟨hc,hw,hε,hε1,hδ,hδ1⟩
  have hp := weights_positive _ _ hc hw
  have hP := posteriors_isDistribution _ _ hε hε1 hδ hδ1
  have hm := cellDistortion_mono hp hP (show ({0,3} : Finset (Fin 4)) ⊆ {0,1,3} by decide)
  rw [pair_anchors _ _ _ _ hc hw,triple_two_anchors_left _ _ _ _ hc hw] at hm
  refine ⟨sub_nonneg.mpr hm,?_⟩
  have hh := mul_le_mul_of_nonneg_left (Real.binEntropy_le_log_two
    (p := ((2*anchorWeight L)*(1/2)+rareWeight L*interior L)/(2*anchorWeight L+rareWeight L)))
    (show 0 ≤ 2*anchorWeight L+rareWeight L by positivity)
  have hδe := mul_nonneg hw.le (Real.binEntropy_nonneg hδ hδ1)
  have hhalf : Real.binEntropy (1/2) = Real.log 2 := by simpa only [one_div] using Real.binEntropy_two_inv
  unfold twoAnchorCost merge
  rw [hhalf]
  nlinarith

lemma twoAnchorCost_tendsto :
    Tendsto (fun L => twoAnchorCost (anchorWeight L) (rareWeight L) (noise L) (interior L))
      atTop (𝓝 (Real.log 2)) := by
  have hdiff : Tendsto (fun L => twoAnchorCost (anchorWeight L) (rareWeight L) (noise L) (interior L)-
      anchorCost (anchorWeight L) (noise L)) atTop (𝓝 0) :=
    squeeze_zero' (twoAnchorCost_difference_bounds.mono (fun _ h => h.1))
      (twoAnchorCost_difference_bounds.mono (fun _ h => h.2))
      (by simpa using rareWeight_tendsto.mul_const (Real.log 2))
  have h := anchorCost_tendsto.add hdiff
  have h' : Tendsto (fun L => anchorCost (anchorWeight L) (noise L)+
      (twoAnchorCost (anchorWeight L) (rareWeight L) (noise L) (interior L)-
        anchorCost (anchorWeight L) (noise L))) atTop (𝓝 (Real.log 2)) := by simpa using h
  exact h'.congr (fun L => by ring)

lemma rareCost_normalized_tendsto :
    Tendsto (fun L => rareCost (rareWeight L) (interior L)/(2*rareWeight L*Real.log 2)) atTop (𝓝 1) := by
  have h := rareCost_over_mass_tendsto.div_const (2*Real.log 2)
  have hn : 2*Real.log 2 ≠ 0 := by positivity
  have h' : Tendsto (fun L => (rareCost (rareWeight L) (interior L)/rareWeight L)/(2*Real.log 2))
      atTop (𝓝 1) := by simpa only [div_self hn] using h
  apply h'.congr
  intro L
  rw [div_div]
  congr 1
  ring

/-- All six original cost asymptotics and the actual irreducible baseline,
under precisely the original exponential rare-mass and quadratic noise scales. -/
theorem six_costs_and_baseline :
    ((fun L => nearCost (anchorWeight L) (rareWeight L) (noise L) (interior L)) ~[atTop]
      (fun L => rareWeight L*interior L*L)) ∧
    ((fun L => farCost (anchorWeight L) (rareWeight L) (noise L) (interior L)) ~[atTop]
      (fun L => rareWeight L*L)) ∧
    ((fun L => rareCost (rareWeight L) (interior L)) ~[atTop]
      (fun L => 2*rareWeight L*Real.log 2)) ∧
    ((fun L => oneAnchorCost (anchorWeight L) (rareWeight L) (noise L) (interior L)) ~[atTop]
      (fun L => rareWeight L*L)) ∧
    Tendsto (fun L => anchorCost (anchorWeight L) (noise L)) atTop (𝓝 (Real.log 2)) ∧
    Tendsto (fun L => twoAnchorCost (anchorWeight L) (rareWeight L) (noise L) (interior L))
      atTop (𝓝 (Real.log 2)) ∧
    ((fun L => Project.SourceMassHierarchy.baseline (sourceWeights L) (sourcePosteriors L)) =o[atTop] rareWeight) := by
  refine ⟨Asymptotics.isEquivalent_of_tendsto_one nearCost_normalized_tendsto,
    Asymptotics.isEquivalent_of_tendsto_one farCost_normalized_tendsto,
    Asymptotics.isEquivalent_of_tendsto_one rareCost_normalized_tendsto,
    Asymptotics.isEquivalent_of_tendsto_one oneAnchorCost_normalized_tendsto,
    anchorCost_tendsto,twoAnchorCost_tendsto,?_⟩
  exact Asymptotics.isLittleO_of_tendsto (fun L h => False.elim ((Real.exp_pos (-L)).ne' h))
    baseline_over_mass_tendsto

end Project.RareSourceAsymptotics
