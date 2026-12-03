import Project.RareSourceStochasticConverse

set_option autoImplicit false
set_option maxRecDepth 4000

noncomputable section
namespace Project.RareSourceStochasticEncoder
open scoped BigOperators Topology
open Filter Project.FiniteKLDistortion Project.FiniteChannels
open Project.RareSourceFamily Project.RareSourceAsymptotics

/-- The actual three-output encoder: only source state D is randomized. -/
def halfEncoder : Fin 4 → Fin 3 → ℝ :=
  ![![1,0,0],![0,1,0],![0,1/2,1/2],![0,0,1]]

lemma halfEncoder_isDistribution : ∀ i,IsDistribution (halfEncoder i) := by
  intro i
  constructor
  · intro z
    fin_cases i <;> fin_cases z <;> norm_num [halfEncoder]
  · fin_cases i <;> norm_num [halfEncoder,Fin.sum_univ_succ]

def encoder : Channel (Fin 4) (Fin 3) := ⟨halfEncoder,halfEncoder_isDistribution⟩

/-- Outputs 0 and m are merged; output 1 is retained. -/
def coarseMap : Fin 3 → Fin 2 := ![0,0,1]

def coarsener : Channel (Fin 3) (Fin 2) :=
  ⟨deterministic coarseMap,deterministic_isDistribution coarseMap⟩

lemma composed_encoder : compose encoder.val coarsener.val =
    ![![1,0],![1,0],![1/2,1/2],![0,1]] := by
  funext i z
  fin_cases i <;> fin_cases z <;>
    norm_num [compose,encoder,coarsener,halfEncoder,coarseMap,deterministic,Fin.sum_univ_succ]

lemma entropyMass_bernoulli (x : ℝ) : entropyMass (bernoulli x) = Real.binEntropy x := by
  have hm : vectorMass (bernoulli x) = 1 := by simp [vectorMass,bernoulli,Fin.sum_univ_two]
  simp only [entropyMass,hm,div_one,one_mul]
  exact bernoulli_entropy x

lemma entropyMass_binary (M z : ℝ) (hM : M ≠ 0) :
    entropyMass ![z,M-z] = M*Real.binEntropy (z/M) := by
  have he : ![z,M-z] = fun y => M*bernoulli (z/M) y := by
    funext y
    fin_cases y <;> simp [bernoulli] <;> field_simp
  rw [he,entropyMass_scale,entropyMass_bernoulli]

lemma entropyMass_binary_complement (M z : ℝ) (hM : M ≠ 0) :
    entropyMass ![M-z,z] = M*Real.binEntropy (z/M) := by
  have he : ![M-z,z] = ![M-z,M-(M-z)] :=
    congrArg (fun t : ℝ => ![M-z,t]) (by ring : z = M-(M-z))
  rw [he,entropyMass_binary M (M-z) hM]
  have hr : (M-z)/M = 1-z/M := by field_simp
  rw [hr,Real.binEntropy_one_sub]

def rightMass (L : ℝ) : ℝ := anchorWeight L+rareWeight L/2
def rightFailure (L : ℝ) : ℝ := anchorWeight L*noise L+rareWeight L*interior L/2
def leftMass (L : ℝ) : ℝ := anchorWeight L+3*rareWeight L/2
def leftPositive (L : ℝ) : ℝ := anchorWeight L*noise L+rareWeight L*(1+interior L)/2
def rightRisk (L : ℝ) : ℝ := rightMass L*Real.binEntropy (rightFailure L/rightMass L)
def leftRisk (L : ℝ) : ℝ := leftMass L*Real.binEntropy (leftPositive L/leftMass L)
def singletonRisk (L : ℝ) : ℝ := anchorWeight L*Real.binEntropy (noise L)
def middleRisk (L : ℝ) : ℝ := (3*rareWeight L/2)*Real.binEntropy ((1+interior L)/3)

lemma fine_joint_zero (L : ℝ) :
    outputJoint (sourceWeights L) (sourcePosteriors L) encoder.val 0 =
      fun y => anchorWeight L*bernoulli (noise L) y := by
  funext y
  fin_cases y <;>
    simp [outputJoint,sourceWeights,sourcePosteriors,weights,posteriors,locations,
      encoder,halfEncoder,bernoulli,Fin.sum_univ_succ]

lemma fine_joint_middle (L : ℝ) :
    outputJoint (sourceWeights L) (sourcePosteriors L) encoder.val 1 =
      fun y => (3*rareWeight L/2)*bernoulli ((1+interior L)/3) y := by
  funext y
  fin_cases y <;>
    simp [outputJoint,sourceWeights,sourcePosteriors,weights,posteriors,locations,
      encoder,halfEncoder,bernoulli,Fin.sum_univ_succ] <;> ring

lemma fine_joint_right (L : ℝ) :
    outputJoint (sourceWeights L) (sourcePosteriors L) encoder.val 2 =
      ![rightMass L-rightFailure L,rightFailure L] := by
  funext y
  fin_cases y <;>
    simp [outputJoint,sourceWeights,sourcePosteriors,weights,posteriors,locations,
      encoder,halfEncoder,bernoulli,Fin.sum_univ_succ,rightMass,rightFailure] <;> ring

lemma coarse_joint_left (L : ℝ) :
    outputJoint (sourceWeights L) (sourcePosteriors L) (compose encoder.val coarsener.val) 0 =
      ![leftPositive L,leftMass L-leftPositive L] := by
  rw [composed_encoder]
  funext y
  fin_cases y <;>
    simp [outputJoint,sourceWeights,sourcePosteriors,weights,posteriors,locations,
      bernoulli,Fin.sum_univ_succ,leftMass,leftPositive] <;> ring

lemma coarse_joint_right (L : ℝ) :
    outputJoint (sourceWeights L) (sourcePosteriors L) (compose encoder.val coarsener.val) 1 =
      ![rightMass L-rightFailure L,rightFailure L] := by
  rw [composed_encoder]
  funext y
  fin_cases y <;>
    simp [outputJoint,sourceWeights,sourcePosteriors,weights,posteriors,locations,
      bernoulli,Fin.sum_univ_succ,rightMass,rightFailure] <;> ring

/-- This is computed from the actual encoder's joint output probabilities. -/
theorem fine_risk_formula (L : ℝ) (hR : rightMass L ≠ 0) :
    channelRisk (sourceWeights L) (sourcePosteriors L) encoder.val =
      singletonRisk L+middleRisk L+rightRisk L := by
  unfold channelRisk
  rw [Fin.sum_univ_three]
  rw [fine_joint_zero,fine_joint_middle,fine_joint_right,
    entropyMass_scale,entropyMass_bernoulli,entropyMass_scale,entropyMass_bernoulli,
    entropyMass_binary_complement _ _ hR]
  dsimp [singletonRisk,middleRisk,rightRisk]

theorem coarse_risk_formula (L : ℝ) (hR : rightMass L ≠ 0) (hL : leftMass L ≠ 0) :
    channelRisk (sourceWeights L) (sourcePosteriors L) (compose encoder.val coarsener.val) =
      leftRisk L+rightRisk L := by
  unfold channelRisk
  rw [Fin.sum_univ_two,coarse_joint_left,coarse_joint_right,
    entropyMass_binary _ _ hL,entropyMass_binary_complement _ _ hR]
  rfl

lemma rightMass_tendsto : Tendsto rightMass atTop (𝓝 (1/2)) := by
  unfold rightMass
  simpa using anchorWeight_tendsto.add (rareWeight_tendsto.div_const 2)

lemma leftMass_tendsto : Tendsto leftMass atTop (𝓝 (1/2)) := by
  unfold leftMass
  simpa using anchorWeight_tendsto.add ((rareWeight_tendsto.const_mul 3).div_const 2)

lemma rightFailure_scale_tendsto :
    Tendsto (fun L => rightFailure L/(rareWeight L*interior L)) atTop (𝓝 (1/2)) := by
  have hh := (anchorWeight_tendsto.mul rareWeight_over_interior_tendsto).add_const (1/2)
  have hh' : Tendsto (fun L => anchorWeight L*(rareWeight L/interior L)+1/2)
      atTop (𝓝 (1/2)) := by simpa using hh
  apply hh'.congr'
  filter_upwards [eventual_interior_pos] with L hδ
  unfold rightFailure noise
  field_simp [hδ.ne',rareWeight]

lemma leftPositive_scale_tendsto :
    Tendsto (fun L => leftPositive L/rareWeight L) atTop (𝓝 (1/2)) := by
  have hh := (anchorWeight_tendsto.mul rareWeight_tendsto).add
    ((interior_tendsto.const_add 1).div_const 2)
  have hh' : Tendsto (fun L => anchorWeight L*rareWeight L+(1+interior L)/2)
      atTop (𝓝 (1/2)) := by simpa using hh
  apply hh'.congr
  intro L
  unfold leftPositive noise
  field_simp [rareWeight]

lemma rightFailure_valid : ∀ᶠ L in atTop,
    0 < rightMass L ∧ 0 ≤ rightFailure L ∧ rightFailure L ≤ rightMass L ∧
      0 < rareWeight L*interior L := by
  filter_upwards [eventual_parameter_bounds,eventual_interior_pos] with L h hδ
  rcases h with ⟨hc,hw,hε,hε1,_,hδ1⟩
  dsimp [rightMass,rightFailure]
  refine ⟨by positivity,by positivity,?_,mul_pos hw hδ⟩
  nlinarith [mul_nonneg hc.le (sub_nonneg.mpr hε1),mul_nonneg hw.le (sub_nonneg.mpr hδ1)]

lemma leftPositive_valid : ∀ᶠ L in atTop,
    0 < leftMass L ∧ 0 ≤ leftPositive L ∧ leftPositive L ≤ leftMass L ∧ 0 < rareWeight L := by
  filter_upwards [eventual_parameter_bounds] with L h
  rcases h with ⟨hc,hw,hε,hε1,hδ,hδ1⟩
  dsimp [leftMass,leftPositive]
  refine ⟨by positivity,by positivity,?_,hw⟩
  nlinarith [mul_nonneg hc.le (sub_nonneg.mpr hε1),mul_nonneg hw.le (sub_nonneg.mpr hδ1)]

lemma rightRisk_leading_limit :
    Tendsto (fun L => rightRisk L/((rareWeight L*interior L)*L)) atTop (𝓝 (1/2)) := by
  apply mass_entropy_leading_limit rightMass rightFailure (fun L => rareWeight L*interior L) (1/2)
    rightFailure_valid rightFailure_scale_tendsto
  exact scaled_mean_log_limit rightMass rightFailure interior (by norm_num) (by norm_num)
    rightMass_tendsto eventual_interior_pos rightFailure_scale_tendsto log_interior_over_parameter_tendsto

lemma leftRisk_leading_limit :
    Tendsto (fun L => leftRisk L/(rareWeight L*L)) atTop (𝓝 (1/2)) := by
  apply mass_entropy_leading_limit leftMass leftPositive rareWeight (1/2)
    leftPositive_valid leftPositive_scale_tendsto
  exact scaled_mean_log_limit leftMass leftPositive (fun _ => 1) (m := 1/2) (a := 1/2)
    (by norm_num) (by norm_num) leftMass_tendsto
    (Eventually.of_forall (fun _ => by norm_num))
    (by simpa using leftPositive_scale_tendsto) (by simp)

lemma singletonRisk_negligible :
    Tendsto (fun L => singletonRisk L/((rareWeight L*interior L)*L)) atTop (𝓝 0) := by
  have hh := (anchorWeight_tendsto.mul noise_entropy_over_mass_tendsto).mul
    (tendsto_inv_atTop_zero.comp interior_times_parameter_tendsto)
  simpa only [singletonRisk,Function.comp_def,div_eq_mul_inv,mul_inv_rev,mul_assoc,
    mul_left_comm,mul_comm,mul_zero,zero_mul] using hh

lemma middleRisk_negligible :
    Tendsto (fun L => middleRisk L/((rareWeight L*interior L)*L)) atTop (𝓝 0) := by
  have he := Real.binEntropy_continuous.continuousAt.tendsto.comp
    ((interior_tendsto.const_add 1).div_const 3)
  have hh := (he.const_mul (3/2)).mul
    (tendsto_inv_atTop_zero.comp interior_times_parameter_tendsto)
  have hh' : Tendsto (fun L => (3/2)*Real.binEntropy ((1+interior L)/3)*(interior L*L)⁻¹)
      atTop (𝓝 0) := by simpa using hh
  apply hh'.congr
  intro L
  unfold middleRisk
  field_simp [rareWeight]

/-- The three-state encoder has the required leading entropy, with no public mixing label. -/
theorem fine_risk_leading_limit :
    Tendsto (fun L => channelRisk (sourceWeights L) (sourcePosteriors L) encoder.val /
      ((rareWeight L*interior L)*L)) atTop (𝓝 (1/2)) := by
  have hh := (singletonRisk_negligible.add middleRisk_negligible).add rightRisk_leading_limit
  have hh' : Tendsto (fun L => (singletonRisk L+middleRisk L+rightRisk L)/
      ((rareWeight L*interior L)*L)) atTop (𝓝 (1/2)) := by
    simpa only [← add_div,zero_add] using hh
  apply hh'.congr'
  filter_upwards [rightFailure_valid] with L h
  rw [fine_risk_formula L h.1.ne']

lemma rightRisk_coarse_negligible :
    Tendsto (fun L => rightRisk L/(rareWeight L*L)) atTop (𝓝 0) := by
  have hh := rightRisk_leading_limit.mul interior_tendsto
  have hh' : Tendsto (fun L => rightRisk L/((rareWeight L*interior L)*L)*interior L)
      atTop (𝓝 0) := by simpa using hh
  apply hh'.congr'
  filter_upwards [eventual_interior_pos] with L hδ
  field_simp [hδ.ne']

theorem coarse_risk_leading_limit :
    Tendsto (fun L => channelRisk (sourceWeights L) (sourcePosteriors L)
      (compose encoder.val coarsener.val)/(rareWeight L*L)) atTop (𝓝 (1/2)) := by
  have hh := leftRisk_leading_limit.add rightRisk_coarse_negligible
  have hh' : Tendsto (fun L => (leftRisk L+rightRisk L)/(rareWeight L*L))
      atTop (𝓝 (1/2)) := by simpa only [← add_div,add_zero] using hh
  apply hh'.congr'
  filter_upwards [rightFailure_valid,leftPositive_valid] with L hR hL
  rw [coarse_risk_formula L hR.1.ne' hL.1.ne']

end Project.RareSourceStochasticEncoder
