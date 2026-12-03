import Project.RareSourceStochasticUpper

set_option autoImplicit false
set_option maxRecDepth 4000

noncomputable section
namespace Project.RareSourceParametricEncoder
open scoped BigOperators Topology Asymptotics
open Filter Project.FiniteChannels Project.FiniteKLDistortion
open Project.RareSourceFamily Project.RareSourceAsymptotics
open Project.RareSourceStochasticEncoder

/-- The historical fixed-parameter channel, with no publicly revealed mixing label. -/
def parameterEncoder (theta : ℝ) : Fin 4 → Fin 3 → ℝ :=
  ![![1,0,0],![0,1,0],![0,theta,1-theta],![0,0,1]]

theorem parameterEncoder_isDistribution (theta : ℝ) (ht0 : 0 ≤ theta) (ht1 : theta ≤ 1) :
    ∀ i,IsDistribution (parameterEncoder theta i) := by
  intro i
  constructor
  · intro z
    fin_cases i <;> fin_cases z <;> simp [parameterEncoder] <;> linarith
  · fin_cases i <;> simp [parameterEncoder,Fin.sum_univ_succ]

def encoder (theta : ℝ) (ht0 : 0 ≤ theta) (ht1 : theta ≤ 1) : Channel (Fin 4) (Fin 3) :=
  ⟨parameterEncoder theta,parameterEncoder_isDistribution theta ht0 ht1⟩

theorem composed_encoder (theta : ℝ) :
    compose (parameterEncoder theta) coarsener.val =
      ![![1,0],![1,0],![theta,1-theta],![0,1]] := by
  funext i z
  fin_cases i <;> fin_cases z <;>
    simp [compose,parameterEncoder,coarsener,coarseMap,deterministic,Fin.sum_univ_succ]

def rightMass (theta L : ℝ) := anchorWeight L+(1-theta)*rareWeight L
def rightFailure (theta L : ℝ) := anchorWeight L*noise L+(1-theta)*rareWeight L*interior L
def leftMass (theta L : ℝ) := anchorWeight L+(1+theta)*rareWeight L
def leftPositive (theta L : ℝ) :=
  anchorWeight L*noise L+rareWeight L*(interior L+theta*(1-interior L))
def middlePosterior (theta L : ℝ) := (interior L+theta*(1-interior L))/(1+theta)
def middleRisk (theta L : ℝ) := rareWeight L*(1+theta)*Real.binEntropy (middlePosterior theta L)
def rightRisk (theta L : ℝ) := rightMass theta L*Real.binEntropy (rightFailure theta L/rightMass theta L)
def leftRisk (theta L : ℝ) := leftMass theta L*Real.binEntropy (leftPositive theta L/leftMass theta L)

theorem fine_joint_zero (theta L : ℝ) :
    outputJoint (sourceWeights L) (sourcePosteriors L) (parameterEncoder theta) 0 =
      fun y => anchorWeight L*bernoulli (noise L) y := by
  funext y
  fin_cases y <;>
    simp [outputJoint,sourceWeights,sourcePosteriors,weights,posteriors,locations,
      parameterEncoder,bernoulli,Fin.sum_univ_succ]

theorem fine_joint_middle (theta L : ℝ) (ht : 1+theta ≠ 0) :
    outputJoint (sourceWeights L) (sourcePosteriors L) (parameterEncoder theta) 1 =
      fun y => (rareWeight L*(1+theta))*bernoulli (middlePosterior theta L) y := by
  funext y
  fin_cases y <;>
    simp [outputJoint,sourceWeights,sourcePosteriors,weights,posteriors,locations,
      parameterEncoder,bernoulli,Fin.sum_univ_succ,middlePosterior] <;> field_simp [ht]
  all_goals ring

theorem fine_joint_right (theta L : ℝ) :
    outputJoint (sourceWeights L) (sourcePosteriors L) (parameterEncoder theta) 2 =
      ![rightMass theta L-rightFailure theta L,rightFailure theta L] := by
  funext y
  fin_cases y <;>
    simp [outputJoint,sourceWeights,sourcePosteriors,weights,posteriors,locations,
      parameterEncoder,bernoulli,Fin.sum_univ_succ,rightMass,rightFailure] <;> ring

theorem coarse_joint_left (theta L : ℝ) :
    outputJoint (sourceWeights L) (sourcePosteriors L)
      (compose (parameterEncoder theta) coarsener.val) 0 =
      ![leftPositive theta L,leftMass theta L-leftPositive theta L] := by
  rw [composed_encoder]
  funext y
  fin_cases y <;>
    simp [outputJoint,sourceWeights,sourcePosteriors,weights,posteriors,locations,
      bernoulli,Fin.sum_univ_succ,leftMass,leftPositive] <;> ring

theorem coarse_joint_right (theta L : ℝ) :
    outputJoint (sourceWeights L) (sourcePosteriors L)
      (compose (parameterEncoder theta) coarsener.val) 1 =
      ![rightMass theta L-rightFailure theta L,rightFailure theta L] := by
  rw [composed_encoder]
  funext y
  fin_cases y <;>
    simp [outputJoint,sourceWeights,sourcePosteriors,weights,posteriors,locations,
      bernoulli,Fin.sum_univ_succ,rightMass,rightFailure] <;> ring

theorem fine_risk_formula (theta L : ℝ) (ht : 1+theta ≠ 0) (hR : rightMass theta L ≠ 0) :
    channelRisk (sourceWeights L) (sourcePosteriors L) (parameterEncoder theta) =
      singletonRisk L+middleRisk theta L+rightRisk theta L := by
  unfold channelRisk
  rw [Fin.sum_univ_three,fine_joint_zero,fine_joint_middle theta L ht,fine_joint_right,
    entropyMass_scale,entropyMass_bernoulli,entropyMass_scale,entropyMass_bernoulli,
    entropyMass_binary_complement _ _ hR]
  rfl

theorem coarse_risk_formula (theta L : ℝ) (hR : rightMass theta L ≠ 0)
    (hL : leftMass theta L ≠ 0) :
    channelRisk (sourceWeights L) (sourcePosteriors L)
      (compose (parameterEncoder theta) coarsener.val) = leftRisk theta L+rightRisk theta L := by
  unfold channelRisk
  rw [Fin.sum_univ_two,coarse_joint_left,coarse_joint_right,
    entropyMass_binary _ _ hL,entropyMass_binary_complement _ _ hR]
  rfl

lemma rightMass_tendsto (theta : ℝ) : Tendsto (rightMass theta) atTop (𝓝 (1/2)) := by
  unfold rightMass
  simpa using anchorWeight_tendsto.add (rareWeight_tendsto.const_mul (1-theta))

lemma leftMass_tendsto (theta : ℝ) : Tendsto (leftMass theta) atTop (𝓝 (1/2)) := by
  unfold leftMass
  simpa using anchorWeight_tendsto.add (rareWeight_tendsto.const_mul (1+theta))

lemma rightFailure_scale_tendsto (theta : ℝ) :
    Tendsto (fun L => rightFailure theta L/(rareWeight L*interior L)) atTop (𝓝 (1-theta)) := by
  have hh := (anchorWeight_tendsto.mul rareWeight_over_interior_tendsto).add_const (1-theta)
  have hh' : Tendsto (fun L => anchorWeight L*(rareWeight L/interior L)+(1-theta))
      atTop (𝓝 (1-theta)) := by simpa using hh
  apply hh'.congr'
  filter_upwards [eventual_interior_pos] with L hδ
  unfold rightFailure noise
  field_simp [hδ.ne',rareWeight]

lemma leftPositive_scale_tendsto (theta : ℝ) :
    Tendsto (fun L => leftPositive theta L/rareWeight L) atTop (𝓝 theta) := by
  have hh := (anchorWeight_tendsto.mul rareWeight_tendsto).add
    (interior_tendsto.add ((interior_tendsto.const_sub 1).const_mul theta))
  have hh' : Tendsto (fun L => anchorWeight L*rareWeight L+
      interior L+theta*(1-interior L)) atTop (𝓝 theta) := by simpa only [zero_mul,mul_zero,
        zero_add,sub_zero,mul_one,add_assoc] using hh
  apply hh'.congr
  intro L
  unfold leftPositive noise
  field_simp [rareWeight]
  ring

lemma rightFailure_valid (theta : ℝ) (_ht0 : 0 ≤ theta) (ht1 : theta ≤ 1) : ∀ᶠ L in atTop,
    0 < rightMass theta L ∧ 0 ≤ rightFailure theta L ∧
      rightFailure theta L ≤ rightMass theta L ∧ 0 < rareWeight L*interior L := by
  filter_upwards [eventual_parameter_bounds,eventual_interior_pos] with L h hδ
  rcases h with ⟨hc,hw,hε,hε1,_,hδ1⟩
  have ht : 0 ≤ 1-theta := sub_nonneg.mpr ht1
  dsimp [rightMass,rightFailure]
  refine ⟨by positivity,by positivity,?_,mul_pos hw hδ⟩
  nlinarith [mul_nonneg hc.le (sub_nonneg.mpr hε1),
    mul_nonneg (mul_nonneg ht hw.le) (sub_nonneg.mpr hδ1)]

lemma leftPositive_valid (theta : ℝ) (ht0 : 0 ≤ theta) : ∀ᶠ L in atTop,
    0 < leftMass theta L ∧ 0 ≤ leftPositive theta L ∧
      leftPositive theta L ≤ leftMass theta L ∧ 0 < rareWeight L := by
  filter_upwards [eventual_parameter_bounds] with L h
  rcases h with ⟨hc,hw,hε,hε1,hδ,hδ1⟩
  dsimp [leftMass,leftPositive]
  refine ⟨by positivity,by positivity,?_,hw⟩
  have hr : interior L+theta*(1-interior L) ≤ 1+theta := by nlinarith
  nlinarith [mul_nonneg hc.le (sub_nonneg.mpr hε1),
    mul_nonneg hw.le (sub_nonneg.mpr hr)]

lemma rightRisk_leading_limit (theta : ℝ) (ht0 : 0 < theta) (ht1 : theta < 1) :
    Tendsto (fun L => rightRisk theta L/((rareWeight L*interior L)*L)) atTop (𝓝 (1-theta)) := by
  apply mass_entropy_leading_limit (rightMass theta) (rightFailure theta)
    (fun L => rareWeight L*interior L) (1-theta)
    (rightFailure_valid theta ht0.le ht1.le) (rightFailure_scale_tendsto theta)
  exact scaled_mean_log_limit (rightMass theta) (rightFailure theta) interior
    (by norm_num) (by linarith) (rightMass_tendsto theta) eventual_interior_pos
    (rightFailure_scale_tendsto theta) log_interior_over_parameter_tendsto

lemma leftRisk_leading_limit (theta : ℝ) (ht0 : 0 < theta) :
    Tendsto (fun L => leftRisk theta L/(rareWeight L*L)) atTop (𝓝 theta) := by
  apply mass_entropy_leading_limit (leftMass theta) (leftPositive theta) rareWeight theta
    (leftPositive_valid theta ht0.le) (leftPositive_scale_tendsto theta)
  exact scaled_mean_log_limit (leftMass theta) (leftPositive theta) (fun _ => 1)
    (m := 1/2) (a := theta) (by norm_num) ht0 (leftMass_tendsto theta)
    (Eventually.of_forall (fun _ => by norm_num))
    (by simpa using leftPositive_scale_tendsto theta) (by simp)

lemma middlePosterior_tendsto (theta : ℝ) :
    Tendsto (middlePosterior theta) atTop (𝓝 (theta/(1+theta))) := by
  unfold middlePosterior
  simpa using (interior_tendsto.add ((interior_tendsto.const_sub 1).const_mul theta)).div_const (1+theta)

lemma middleRisk_over_mass_tendsto (theta : ℝ) :
    Tendsto (fun L => middleRisk theta L/rareWeight L) atTop
      (𝓝 ((1+theta)*Real.binEntropy (theta/(1+theta)))) := by
  have hh := (Real.binEntropy_continuous.continuousAt.tendsto.comp
    (middlePosterior_tendsto theta)).const_mul (1+theta)
  apply hh.congr
  intro L
  dsimp only [Function.comp_def]
  unfold middleRisk
  field_simp [rareWeight]

theorem middleRisk_isBigO (theta : ℝ) : middleRisk theta =O[atTop] rareWeight := by
  exact Asymptotics.isBigO_of_div_tendsto_nhds
    (Eventually.of_forall (fun L h => False.elim ((Real.exp_pos (-L)).ne' h)))
    _ (middleRisk_over_mass_tendsto theta)

/-- The common singleton output obeys the stronger historical O(w² L) bound. -/
theorem singletonRisk_isBigO : singletonRisk =O[atTop] (fun L => rareWeight L^2*L) := by
  apply Asymptotics.IsBigO.of_bound 3
  filter_upwards [eventual_parameter_bounds,eventually_ge_atTop (1:ℝ)] with L hv hL
  rcases hv with ⟨hc,hw,hε,hε1,_,_⟩
  have hh0 := Real.binEntropy_nonneg hε hε1
  have hlog : Real.log (noise L) = -2*L := by
    rw [noise,Real.log_pow,rareWeight,Real.log_exp]
    norm_num
  have hr := (binary_entropy_remainder (noise L) hε hε1).2
  rw [hlog] at hr
  have hc1 : anchorWeight L ≤ 1 := by dsimp [anchorWeight]; linarith
  have hbound : singletonRisk L ≤ 3*(rareWeight L^2*L) := by
    calc
      singletonRisk L ≤ Real.binEntropy (noise L) := mul_le_of_le_one_left hh0 hc1
      _ ≤ noise L*(2*L+1) := by nlinarith
      _ ≤ 3*(rareWeight L^2*L) := by unfold noise; nlinarith [sq_nonneg (rareWeight L)]
  have hs0 : 0 ≤ singletonRisk L := mul_nonneg hc.le hh0
  simpa only [Real.norm_eq_abs,abs_of_nonneg hs0,
    abs_of_nonneg (mul_nonneg (sq_nonneg (rareWeight L)) (by linarith : 0 ≤ L))]
    using hbound

lemma middleRisk_negligible (theta : ℝ) :
    Tendsto (fun L => middleRisk theta L/((rareWeight L*interior L)*L)) atTop (𝓝 0) := by
  have hh := (middleRisk_over_mass_tendsto theta).mul
    (tendsto_inv_atTop_zero.comp interior_times_parameter_tendsto)
  simpa only [Function.comp_def,div_eq_mul_inv,mul_inv_rev,mul_assoc,mul_left_comm,mul_comm,
    mul_zero,zero_mul] using hh

theorem fine_risk_leading_limit (theta : ℝ) (ht0 : 0 < theta) (ht1 : theta < 1) :
    Tendsto (fun L => channelRisk (sourceWeights L) (sourcePosteriors L) (parameterEncoder theta) /
      ((rareWeight L*interior L)*L)) atTop (𝓝 (1-theta)) := by
  have hh := (singletonRisk_negligible.add (middleRisk_negligible theta)).add
    (rightRisk_leading_limit theta ht0 ht1)
  have hh' : Tendsto (fun L => (singletonRisk L+middleRisk theta L+rightRisk theta L)/
      ((rareWeight L*interior L)*L)) atTop (𝓝 (1-theta)) := by
    simpa only [← add_div,zero_add] using hh
  apply hh'.congr'
  filter_upwards [rightFailure_valid theta ht0.le ht1.le] with L h
  rw [fine_risk_formula theta L (by linarith) h.1.ne']

lemma rightRisk_coarse_negligible (theta : ℝ) (ht0 : 0 < theta) (ht1 : theta < 1) :
    Tendsto (fun L => rightRisk theta L/(rareWeight L*L)) atTop (𝓝 0) := by
  have hh := (rightRisk_leading_limit theta ht0 ht1).mul interior_tendsto
  have hh' : Tendsto (fun L => rightRisk theta L/((rareWeight L*interior L)*L)*interior L)
      atTop (𝓝 0) := by simpa using hh
  apply hh'.congr'
  filter_upwards [eventual_interior_pos] with L hδ
  field_simp [hδ.ne']

theorem coarse_risk_leading_limit (theta : ℝ) (ht0 : 0 < theta) (ht1 : theta < 1) :
    Tendsto (fun L => channelRisk (sourceWeights L) (sourcePosteriors L)
      (compose (parameterEncoder theta) coarsener.val)/(rareWeight L*L)) atTop (𝓝 theta) := by
  have hh := (leftRisk_leading_limit theta ht0).add (rightRisk_coarse_negligible theta ht0 ht1)
  have hh' : Tendsto (fun L => (leftRisk theta L+rightRisk theta L)/(rareWeight L*L))
      atTop (𝓝 theta) := by simpa only [← add_div,add_zero] using hh
  apply hh'.congr'
  filter_upwards [rightFailure_valid theta ht0.le ht1.le,leftPositive_valid theta ht0.le] with L hR hL
  rw [coarse_risk_formula theta L hR.1.ne' hL.1.ne']

theorem rightRisk_isBigO (theta : ℝ) (ht0 : 0 < theta) (ht1 : theta < 1) :
    rightRisk theta =O[atTop] (fun L => (rareWeight L*interior L)*L) := by
  apply Asymptotics.isBigO_of_div_tendsto_nhds _ (1-theta)
    (rightRisk_leading_limit theta ht0 ht1)
  filter_upwards [eventual_interior_pos,eventually_gt_atTop (0:ℝ)] with L hδ hL hz
  exact False.elim ((mul_pos (mul_pos (Real.exp_pos (-L)) hδ) hL).ne' hz)

theorem fine_risk_equivalent (theta : ℝ) (ht0 : 0 < theta) (ht1 : theta < 1) :
    (fun L => channelRisk (sourceWeights L) (sourcePosteriors L) (parameterEncoder theta)) ~[atTop]
      (fun L => (1-theta)*((rareWeight L*interior L)*L)) := by
  have ht : 1-theta ≠ 0 := by linarith
  have hh := (fine_risk_leading_limit theta ht0 ht1).div_const (1-theta)
  apply Asymptotics.isEquivalent_of_tendsto_one
  simpa only [div_self ht,Pi.div_apply,div_div,mul_comm (1-theta)] using! hh

theorem coarse_risk_equivalent (theta : ℝ) (ht0 : 0 < theta) (ht1 : theta < 1) :
    (fun L => channelRisk (sourceWeights L) (sourcePosteriors L)
      (compose (parameterEncoder theta) coarsener.val)) ~[atTop]
      (fun L => theta*(rareWeight L*L)) := by
  have hh := (coarse_risk_leading_limit theta ht0 ht1).div_const theta
  apply Asymptotics.isEquivalent_of_tendsto_one
  simpa only [div_self ht0.ne',Pi.div_apply,div_div,mul_comm theta] using! hh

end Project.RareSourceParametricEncoder
