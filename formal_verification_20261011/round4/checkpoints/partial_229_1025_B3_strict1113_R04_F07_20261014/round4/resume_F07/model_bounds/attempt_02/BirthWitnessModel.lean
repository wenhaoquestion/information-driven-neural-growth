import Project.BirthWitnessGeometry

set_option autoImplicit false
set_option maxHeartbeats 600000

namespace Project.BirthWitnessModel
open scoped BigOperators
open Project.NeuralGradients Project.DuplicationConjugacy
open Project.OrdinaryDuplicationWitness Project.BirthWitnessGeometry

/-- The admissible one-neuron old state, before appending the newborn. -/
noncomputable def oldState : State (Fin 3) Unit (Fin 3) where
  incoming _ _ := fresh 0
  outgoing _ k := fresh (q₀ k)
  bias _ := fresh 0
  clock := 0

noncomputable def outgoing (v : Fin 3 → ℝ) : Fin 2 → Fin 3 → ℝ := ![q₀,v]
noncomputable def initial (v : Fin 3 → ℝ) : State (Fin 3) (Fin 2) (Fin 3) where
  incoming _ _ := fresh 0
  outgoing j k := fresh (outgoing v j k)
  bias _ := fresh 0
  clock := 0
noncomputable def batch : Batch (Fin 3) (Fin 3) := ⟨3,by norm_num,inputs,labels⟩
noncomputable def expectedGradient (v : Fin 3 → ℝ) : Gradient (Fin 3) (Fin 2) (Fin 3) :=
  ⟨![fun _ => 0,gradient v],fun _ _ => 0,fun _ => 0⟩

@[simp]
theorem incoming_initial (v : Fin 3 → ℝ) :
    incomingParameters (initial v)=fun _ _ => 0 := rfl
@[simp]
theorem outgoing_initial (v : Fin 3 → ℝ) :
    outgoingParameters (initial v)=outgoing v := rfl
@[simp]
theorem bias_initial (v : Fin 3 → ℝ) :
    biasParameters (initial v)=fun _ => 0 := rfl

theorem initial_logits (v : Fin 3 → ℝ) (x : Fin 3 → ℝ) :
    stateLogits (initial v) x=fun _ => 0 := by
  simp [stateLogits,Project.FrozenBirthLoss.zero_logits]

theorem q₀_gradient : gradient q₀=fun _ => 0 := by
  rw [gradient_eq,orthonormal.2.2.2.2.1,orthonormal.2.2.2.2.2]
  ext a
  fin_cases a <;> norm_num

theorem initial_rawGradient (v : Fin 3 → ℝ) :
    rawGradient batch (initial v)=expectedGradient v := by
  apply Gradient.ext
  · funext j a
    change (∑ b : Fin 3, inputGradient (inputs b) (fun _ _ => 0)
      (outgoing v) (fun _ => 0) (labels b) j a)/Fintype.card (Fin 3) = _
    have hm := Project.FrozenBirthLoss.mean_inputGradient inputs labels baseLogits
      (outgoing v) j a
    change (∑ b : Fin 3, inputGradient (inputs b) (fun _ _ => 0)
      (outgoing v) (fun _ => 0) (labels b) j a)/Fintype.card (Fin 3) = _ at hm
    rw [hm,actual_moment]
    fin_cases j
    · change gradient q₀ a=0
      rw [q₀_gradient]
    · rfl
  · funext j k
    simp [rawGradient,batch,batchOutputGradient,outputGradient,activation,preAct,
      incomingParameters,initial,fresh,expectedGradient]
  · funext k
    change (∑ b : Fin 3, NeuralGradients.residual
      (logits (inputs b) (fun _ _ => 0) (outgoing v) (fun _ => 0)) (labels b) k)/3=0
    simp only [Project.FrozenBirthLoss.zero_logits,labels]
    fin_cases k <;> norm_num [zero_residual,Fin.sum_univ_three]

theorem actual_gradient_norm (v : Fin 3 → ℝ) :
    norm (rawGradient batch (initial v))=Real.sqrt (normSq (gradient v)) := by
  rw [initial_rawGradient]
  unfold DuplicationConjugacy.norm Project.DuplicationGradients.gradientNorm
    Project.DuplicationGradients.squaredNorm expectedGradient normSq dot
  congr 1
  simp [Fin.sum_univ_two,pow_two]

theorem norms_below_five :
    norm (rawGradient batch (initial q₁)) < 5 ∧
      norm (rawGradient batch (initial vStar)) < 5 := by
  rw [actual_gradient_norm,actual_gradient_norm,gradient_norms.1,gradient_norms.2]
  constructor <;> rw [Real.sqrt_lt' (by norm_num : (0:ℝ)<5)] <;> norm_num

theorem clipping_inactive (v : Fin 3 → ℝ)
    (hv : norm (rawGradient batch (initial v)) ≤ 5) :
    clippedGradient (clipFactor 5) (rawGradient batch (initial v))=expectedGradient v := by
  rw [clippedGradient_inactive _ hv,initial_rawGradient]

noncomputable def after (β₁ β₂ ε η : ℝ) (v : Fin 3 → ℝ) : State (Fin 3) (Fin 2) (Fin 3) :=
  update β₁ β₂ ε η (clipFactor 5) batch (initial v)

theorem after_incoming {β₁ β₂ : ℝ} (hb₁ : β₁<1) (hb₂ : β₂<1)
    (ε η : ℝ) (v : Fin 3 → ℝ) (hv : norm (rawGradient batch (initial v)) ≤ 5) :
    incomingParameters (after β₁ β₂ ε η v)=
      ![fun _ => 0,fun a => -η*Project.BirthStep.phi ε (gradient v a)] := by
  unfold after update
  rw [clipping_inactive v hv]
  funext j a
  change (coordinateStep β₁ β₂ ε η ((expectedGradient v).incoming j a) (fresh 0)).parameter = _
  rw [fresh_parameter hb₁ hb₂]
  fin_cases j <;> simp [expectedGradient,Project.BirthStep.phi]
  ring

theorem after_outgoing {β₁ β₂ : ℝ} (hb₁ : β₁<1) (hb₂ : β₂<1)
    (ε η : ℝ) (v : Fin 3 → ℝ) (hv : norm (rawGradient batch (initial v)) ≤ 5) :
    outgoingParameters (after β₁ β₂ ε η v)=outgoing v := by
  unfold after update
  rw [clipping_inactive v hv]
  funext j k
  change (coordinateStep β₁ β₂ ε η 0 (fresh (outgoing v j k))).parameter = _
  rw [fresh_parameter hb₁ hb₂]
  simp

theorem after_bias {β₁ β₂ : ℝ} (hb₁ : β₁<1) (hb₂ : β₂<1)
    (ε η : ℝ) (v : Fin 3 → ℝ) (hv : norm (rawGradient batch (initial v)) ≤ 5) :
    biasParameters (after β₁ β₂ ε η v)=fun _ => 0 := by
  unfold after update
  rw [clipping_inactive v hv]
  funext k
  change (coordinateStep β₁ β₂ ε η 0 (fresh 0)).parameter = _
  rw [fresh_parameter hb₁ hb₂]
  simp

theorem complete_step_loss {β₁ β₂ : ℝ} (hb₁ : β₁<1) (hb₂ : β₂<1)
    (ε η : ℝ) (v : Fin 3 → ℝ) (hv : norm (rawGradient batch (initial v)) ≤ 5) :
    evaluationCE (after β₁ β₂ ε η v) batch=
      Project.FrozenBirthRemainder.loss inputs labels baseLogits v
        (fun a => -η*Project.BirthStep.phi ε (gradient v a)) := by
  unfold evaluationCE
  rw [after_incoming hb₁ hb₂ ε η v hv,after_outgoing hb₁ hb₂ ε η v hv,
    after_bias hb₁ hb₂ ε η v hv]
  unfold batchLoss Project.FrozenBirthRemainder.loss
  congr 1
  apply Finset.sum_congr rfl
  intro b _
  unfold Project.FrozenBirthRemainder.tanhLoss Project.SoftmaxCurvature.directionalLoss
  congr 1
  funext k
  simp [batch,outgoing,logits,activation,preAct,Fin.sum_univ_two,
    Project.SoftmaxCurvature.directionLogits,baseLogits]

theorem old_state_logits (x : Fin 3 → ℝ) : stateLogits oldState x=fun _ => 0 := by
  change logits x (fun _ : Unit => fun _ => 0) (fun _ : Unit => q₀) (fun _ => 0)=_
  exact Project.FrozenBirthLoss.zero_logits x (fun _ : Unit => q₀)

theorem initial_extends_old (v : Fin 3 → ℝ) :
    (∀ a, (initial v).incoming 0 a=oldState.incoming () a) ∧
    (∀ k, (initial v).outgoing 0 k=oldState.outgoing () k) ∧
    (initial v).bias=oldState.bias ∧ (initial v).clock=oldState.clock := by
  exact ⟨fun _ => rfl,fun _ => rfl,rfl,rfl⟩

theorem old_raw_gradient_zero : rawGradient batch oldState=⟨fun _ _ => 0,fun _ _ => 0,fun _ => 0⟩ := by
  apply Gradient.ext
  · funext j a
    have hm := Project.FrozenBirthLoss.mean_inputGradient inputs labels baseLogits
      (fun _ : Unit => q₀) j a
    change (∑ b : Fin 3, inputGradient (inputs b) (fun _ _ => 0)
      (fun _ : Unit => q₀) (fun _ => 0) (labels b) j a)/Fintype.card (Fin 3)=_ at hm
    change (∑ b : Fin 3, inputGradient (inputs b) (fun _ _ => 0)
      (fun _ : Unit => q₀) (fun _ => 0) (labels b) j a)/Fintype.card (Fin 3)=0
    rw [hm,actual_moment]
    exact congrFun q₀_gradient a
  · funext j k
    simp [rawGradient,batch,batchOutputGradient,outputGradient,activation,preAct,
      incomingParameters,oldState,fresh]
  · funext k
    change (∑ b : Fin 3, NeuralGradients.residual
      (logits (inputs b) (fun _ _ => 0) (fun _ : Unit => q₀) (fun _ => 0)) (labels b) k)/3=0
    simp only [Project.FrozenBirthLoss.zero_logits,labels]
    fin_cases k <;> norm_num [zero_residual,Fin.sum_univ_three]

/-- The exact fresh initialization includes the old neuron and the appended newborn. -/
theorem initial_coordinates (v : Fin 3 → ℝ) :
    (∀ j a, (initial v).incoming j a=fresh 0) ∧
    (∀ k, (initial v).outgoing 0 k=fresh (q₀ k)) ∧
    (∀ k, (initial v).outgoing 1 k=fresh (v k)) ∧
    (∀ k, (initial v).bias k=fresh 0) ∧ (initial v).clock=0 := by
  exact ⟨fun _ _ => rfl,fun _ => rfl,fun _ => rfl,fun _ => rfl,rfl⟩

theorem initial_variance (v : Fin 3 → ℝ) : NonnegativeVariance (initial v) := by
  exact ⟨fun _ _ => le_rfl,fun _ _ => le_rfl,fun _ => le_rfl⟩

theorem zero_old_and_outgoing_gradients (v : Fin 3 → ℝ) :
    (∀ a, (rawGradient batch (initial v)).incoming 0 a=0) ∧
    (∀ j k, (rawGradient batch (initial v)).outgoing j k=0) ∧
    (∀ k, (rawGradient batch (initial v)).bias k=0) := by
  rw [initial_rawGradient]
  exact ⟨fun _ => rfl,fun _ _ => rfl,fun _ => rfl⟩

/-- One old outgoing row: the source averages its Euclidean row norm, then clips to [.05,2]. -/
noncomputable def sourceProposalScale : ℝ := min 2 (max (1/20) (Real.sqrt (normSq q₀)))

theorem source_proposal_scale_one : sourceProposalScale=1 := by
  unfold sourceProposalScale normSq
  rw [orthonormal.2.2.1]
  norm_num

noncomputable def sourceNormFloor : ℝ := 1/(10^300)

theorem source_norm_floor_bounds : 0<sourceNormFloor ∧ sourceNormFloor≤5 := by
  have hp : (0:ℝ)<10^300 := pow_pos (by norm_num) _
  have h1 : (1:ℝ)≤10^300 := one_le_pow₀ (by norm_num)
  constructor
  · exact div_pos (by norm_num) hp
  · unfold sourceNormFloor
    apply (div_le_iff₀ hp).2
    linarith

/-- The actual source multiplier with its positive common norm floor. -/
theorem source_floor_factor_one (v : Fin 3 → ℝ)
    (hv : norm (rawGradient batch (initial v))≤5) :
    floorClipFactor 5 sourceNormFloor (norm (rawGradient batch (initial v)))=1 := by
  unfold floorClipFactor
  apply min_eq_left
  apply (le_div_iff₀ (lt_of_lt_of_le source_norm_floor_bounds.1 (le_max_right _ _))).2
  simpa only [one_mul] using max_le hv source_norm_floor_bounds.2

theorem source_clipping_inactive (v : Fin 3 → ℝ)
    (hv : norm (rawGradient batch (initial v))≤5) :
    clippedGradient (floorClipFactor 5 sourceNormFloor) (rawGradient batch (initial v))=
      expectedGradient v := by
  unfold clippedGradient
  rw [source_floor_factor_one v hv,initial_rawGradient]
  apply Gradient.ext <;> funext x <;> simp [scaleGradient]

noncomputable def floorAfter (β₁ β₂ ε η : ℝ) (v : Fin 3 → ℝ) :
    State (Fin 3) (Fin 2) (Fin 3) :=
  update β₁ β₂ ε η (floorClipFactor 5 sourceNormFloor) batch (initial v)

/-- Equality is of complete states, including moments and local ages. -/
theorem floor_after_eq_after (β₁ β₂ ε η : ℝ) (v : Fin 3 → ℝ)
    (hv : norm (rawGradient batch (initial v))≤5) :
    floorAfter β₁ β₂ ε η v=after β₁ β₂ ε η v := by
  unfold floorAfter after update
  rw [source_clipping_inactive v hv,clipping_inactive v hv]

/-- No oracle gradient is supplied: the update uses the derived batch CE gradient. -/
theorem after_full_state (β₁ β₂ ε η : ℝ) (v : Fin 3 → ℝ)
    (hv : norm (rawGradient batch (initial v))≤5) :
    after β₁ β₂ ε η v=applyGradient β₁ β₂ ε η (initial v) (expectedGradient v) := by
  unfold after update
  rw [clipping_inactive v hv]

/-- Old parameters stay fixed, whereas all local ages and the global clock advance. -/
theorem after_ages_and_clock (β₁ β₂ ε η : ℝ) (v : Fin 3 → ℝ) :
    (∀ j a, ((after β₁ β₂ ε η v).incoming j a).age=1) ∧
    (∀ j k, ((after β₁ β₂ ε η v).outgoing j k).age=1) ∧
    (∀ k, ((after β₁ β₂ ε η v).bias k).age=1) ∧
    (after β₁ β₂ ε η v).clock=1 := by
  exact ⟨fun _ _ => rfl,fun _ _ => rfl,fun _ => rfl,rfl⟩

theorem initial_evaluationCE (v : Fin 3 → ℝ) :
    evaluationCE (initial v) batch=Real.log 3 := by
  unfold evaluationCE
  rw [incoming_initial,outgoing_initial,bias_initial]
  norm_num [batchLoss,batch,Project.FrozenBirthLoss.zero_logits,crossEntropy,Fin.sum_univ_three]

end Project.BirthWitnessModel


