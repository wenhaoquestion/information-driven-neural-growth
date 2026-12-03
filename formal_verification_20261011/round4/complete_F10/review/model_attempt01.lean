import Project.BirthWitnessModel
import Project.OrthogonalBirthControl

set_option autoImplicit false
set_option maxHeartbeats 600000

namespace Project.OrientationWitnessModel
open scoped BigOperators
open Project.NeuralGradients Project.DuplicationConjugacy
open Project.BirthWitnessGeometry

/-- Append two genuine zero-incoming newborn units to the accepted B3 old state. -/
noncomputable def initial (v : Fin 2 → Fin 3 → ℝ) : State (Fin 3) (Unit ⊕ Fin 2) (Fin 3) :=
  Project.OrthogonalBirthControl.birth Project.BirthWitnessModel.oldState v

noncomputable def g (v : Fin 2 → Fin 3 → ℝ) (j : Fin 2) (a : Fin 3) : ℝ :=
  gradient (v j) a

def zeroOldGradient : Gradient (Fin 3) Unit (Fin 3) :=
  ⟨fun _ _ => 0,fun _ _ => 0,fun _ => 0⟩

noncomputable def expectedGradient (v : Fin 2 → Fin 3 → ℝ) :
    Gradient (Fin 3) (Unit ⊕ Fin 2) (Fin 3) :=
  Project.OrthogonalBirthControl.birthGradient zeroOldGradient (g v)

theorem newGradient_eq (v : Fin 2 → Fin 3 → ℝ) :
    Project.OrthogonalBirthControl.newGradient Project.BirthWitnessModel.batch
      Project.BirthWitnessModel.oldState v = g v := by
  have hm : Project.BirthStep.residualMoment inputs labels
      (incomingParameters Project.BirthWitnessModel.oldState)
      (outgoingParameters Project.BirthWitnessModel.oldState)
      (biasParameters Project.BirthWitnessModel.oldState) = moment := by
    rw [← actual_moment]
    funext a k
    change (∑ b : Fin 3, inputs b a * residual
      (logits (inputs b) (fun _ : Unit => fun _ => 0) (fun _ : Unit => q₀)
        (fun _ => 0)) (labels b) k) / Fintype.card (Fin 3) = _
    simp only [Project.FrozenBirthLoss.zero_logits]
    rfl
  change Project.BirthStep.incoming
    (Project.BirthStep.residualMoment inputs labels
      (incomingParameters Project.BirthWitnessModel.oldState)
      (outgoingParameters Project.BirthWitnessModel.oldState)
      (biasParameters Project.BirthWitnessModel.oldState)) v = _
  rw [hm]
  rfl

/-- This is the true batch CE gradient, including every inherited coordinate. -/
theorem initial_rawGradient (v : Fin 2 → Fin 3 → ℝ) :
    rawGradient Project.BirthWitnessModel.batch (initial v) = expectedGradient v := by
  unfold initial
  rw [Project.OrthogonalBirthControl.birth_rawGradient,
    Project.BirthWitnessModel.old_raw_gradient_zero,newGradient_eq]
  rfl

theorem actual_gradient_norm (v : Fin 2 → Fin 3 → ℝ) :
    norm (rawGradient Project.BirthWitnessModel.batch (initial v)) =
      Real.sqrt (∑ j, ∑ a, (g v j a)^2) := by
  unfold initial
  rw [Project.OrthogonalBirthControl.birth_norm,
    Project.BirthWitnessModel.old_raw_gradient_zero,newGradient_eq]
  simp [Project.DuplicationGradients.squaredNorm]

/-- The source's common positive norm floor is retained, including at zero norm. -/
theorem source_floor_factor_one (v : Fin 2 → Fin 3 → ℝ)
    (hv : norm (rawGradient Project.BirthWitnessModel.batch (initial v)) ≤ 5) :
    floorClipFactor 5 Project.BirthWitnessModel.sourceNormFloor
      (norm (rawGradient Project.BirthWitnessModel.batch (initial v))) = 1 := by
  unfold floorClipFactor
  apply min_eq_left
  apply (le_div_iff₀ (lt_of_lt_of_le
    Project.BirthWitnessModel.source_norm_floor_bounds.1 (le_max_right _ _))).2
  simpa only [one_mul] using max_le hv Project.BirthWitnessModel.source_norm_floor_bounds.2

theorem clipping_inactive (v : Fin 2 → Fin 3 → ℝ)
    (hv : norm (rawGradient Project.BirthWitnessModel.batch (initial v)) ≤ 5) :
    clippedGradient (floorClipFactor 5 Project.BirthWitnessModel.sourceNormFloor)
      (rawGradient Project.BirthWitnessModel.batch (initial v)) = expectedGradient v := by
  unfold clippedGradient
  rw [source_floor_factor_one v hv,initial_rawGradient]
  apply Gradient.ext <;> funext x <;> simp [scaleGradient]

/-- Ordinary local-age Adam on the actual full-state gradient and source clip factor. -/
noncomputable def after (β₁ β₂ ε η : ℝ) (v : Fin 2 → Fin 3 → ℝ) :
    State (Fin 3) (Unit ⊕ Fin 2) (Fin 3) :=
  update β₁ β₂ ε η (floorClipFactor 5 Project.BirthWitnessModel.sourceNormFloor)
    Project.BirthWitnessModel.batch (initial v)

theorem after_full_state (β₁ β₂ ε η : ℝ) (v : Fin 2 → Fin 3 → ℝ)
    (hv : norm (rawGradient Project.BirthWitnessModel.batch (initial v)) ≤ 5) :
    after β₁ β₂ ε η v = applyGradient β₁ β₂ ε η (initial v) (expectedGradient v) := by
  unfold after update
  rw [clipping_inactive v hv]

theorem after_incoming {β₁ β₂ : ℝ} (hb₁ : β₁ < 1) (hb₂ : β₂ < 1)
    (ε η : ℝ) (v : Fin 2 → Fin 3 → ℝ)
    (hv : norm (rawGradient Project.BirthWitnessModel.batch (initial v)) ≤ 5) :
    incomingParameters (after β₁ β₂ ε η v) =
      Project.BirthStep.appendU (fun (_ : Unit) (_ : Fin 3) => 0)
        (fun j a => -η * Project.BirthStep.phi ε (g v j a)) := by
  rw [after_full_state β₁ β₂ ε η v hv]
  funext j a
  cases j with
  | inl j =>
    change (coordinateStep β₁ β₂ ε η 0
      (Project.OrdinaryDuplicationWitness.fresh 0)).parameter = 0
    rw [Project.OrdinaryDuplicationWitness.fresh_parameter hb₁ hb₂]
    simp
  | inr j =>
    change (coordinateStep β₁ β₂ ε η (g v j a)
      (Project.OrdinaryDuplicationWitness.fresh 0)).parameter = _
    rw [Project.OrdinaryDuplicationWitness.fresh_parameter hb₁ hb₂]
    simp only [Project.BirthStep.appendU,Sum.elim_inr,Project.BirthStep.phi]
    ring

theorem after_outgoing {β₁ β₂ : ℝ} (hb₁ : β₁ < 1) (hb₂ : β₂ < 1)
    (ε η : ℝ) (v : Fin 2 → Fin 3 → ℝ)
    (hv : norm (rawGradient Project.BirthWitnessModel.batch (initial v)) ≤ 5) :
    outgoingParameters (after β₁ β₂ ε η v) =
      Project.BirthStep.appendV (fun (_ : Unit) => q₀) v := by
  rw [after_full_state β₁ β₂ ε η v hv]
  funext j k
  cases j with
  | inl j =>
    change (coordinateStep β₁ β₂ ε η 0
      (Project.OrdinaryDuplicationWitness.fresh (q₀ k))).parameter = q₀ k
    rw [Project.OrdinaryDuplicationWitness.fresh_parameter hb₁ hb₂]
    simp
  | inr j =>
    change (coordinateStep β₁ β₂ ε η 0
      (Project.OrdinaryDuplicationWitness.fresh (v j k))).parameter = v j k
    rw [Project.OrdinaryDuplicationWitness.fresh_parameter hb₁ hb₂]
    simp

theorem after_bias {β₁ β₂ : ℝ} (hb₁ : β₁ < 1) (hb₂ : β₂ < 1)
    (ε η : ℝ) (v : Fin 2 → Fin 3 → ℝ)
    (hv : norm (rawGradient Project.BirthWitnessModel.batch (initial v)) ≤ 5) :
    biasParameters (after β₁ β₂ ε η v) = fun _ => 0 := by
  rw [after_full_state β₁ β₂ ε η v hv]
  funext k
  change (coordinateStep β₁ β₂ ε η 0
    (Project.OrdinaryDuplicationWitness.fresh 0)).parameter = 0
  rw [Project.OrdinaryDuplicationWitness.fresh_parameter hb₁ hb₂]
  simp

theorem fresh_zero_step (β₁ β₂ ε η p : ℝ) :
    coordinateStep β₁ β₂ ε η 0 (Project.OrdinaryDuplicationWitness.fresh p) =
      ⟨p,0,0,1⟩ := by
  apply Coordinate.ext <;>
    simp [coordinateStep,nextFirst,nextSecond,Project.OrdinaryDuplicationWitness.fresh]

/-- Old parameter displacements and moments vanish; the local ages become one. -/
theorem after_old_coordinate_states (β₁ β₂ ε η : ℝ) (v : Fin 2 → Fin 3 → ℝ)
    (hv : norm (rawGradient Project.BirthWitnessModel.batch (initial v)) ≤ 5) :
    (∀ a, (after β₁ β₂ ε η v).incoming (.inl ()) a = ⟨0,0,0,1⟩) ∧
    (∀ k, (after β₁ β₂ ε η v).outgoing (.inl ()) k = ⟨q₀ k,0,0,1⟩) ∧
    (∀ k, (after β₁ β₂ ε η v).bias k = ⟨0,0,0,1⟩) := by
  rw [after_full_state β₁ β₂ ε η v hv]
  exact ⟨fun _ => fresh_zero_step β₁ β₂ ε η 0,
    fun k => fresh_zero_step β₁ β₂ ε η (q₀ k),fun _ => fresh_zero_step β₁ β₂ ε η 0⟩

theorem initial_coordinates (v : Fin 2 → Fin 3 → ℝ) :
    (∀ j a, (initial v).incoming j a = ⟨0,0,0,0⟩) ∧
    (∀ k, (initial v).outgoing (.inl ()) k = ⟨q₀ k,0,0,0⟩) ∧
    (∀ j k, (initial v).outgoing (.inr j) k = ⟨v j k,0,0,0⟩) ∧
    (∀ k, (initial v).bias k = ⟨0,0,0,0⟩) ∧ (initial v).clock = 0 := by
  refine ⟨?_,fun _ => rfl,fun _ _ => rfl,fun _ => rfl,rfl⟩
  intro j a
  cases j <;> rfl

theorem initial_extends_old (v : Fin 2 → Fin 3 → ℝ) :
    Project.OrthogonalBirthControl.oldPart (initial v) = Project.BirthWitnessModel.oldState := rfl

theorem initial_variance (v : Fin 2 → Fin 3 → ℝ) : NonnegativeVariance (initial v) := by
  apply Project.OrthogonalBirthControl.birth_variance
  exact ⟨fun _ _ => le_rfl,fun _ _ => le_rfl,fun _ => le_rfl⟩

theorem initial_logits (v : Fin 2 → Fin 3 → ℝ) (x : Fin 3 → ℝ) :
    stateLogits (initial v) x = fun _ => 0 := by
  rw [initial,Project.OrthogonalBirthControl.birth_logits,Project.BirthWitnessModel.old_state_logits]

theorem after_ages_and_clock (β₁ β₂ ε η : ℝ) (v : Fin 2 → Fin 3 → ℝ) :
    (∀ j a, ((after β₁ β₂ ε η v).incoming j a).age = 1) ∧
    (∀ j k, ((after β₁ β₂ ε η v).outgoing j k).age = 1) ∧
    (∀ k, ((after β₁ β₂ ε η v).bias k).age = 1) ∧
    (after β₁ β₂ ε η v).clock = 1 := by
  refine ⟨?_,?_,fun _ => rfl,rfl⟩
  · intro j a
    cases j <;> rfl
  · intro j k
    cases j <;> rfl

/-- Positive epsilon gives a genuine positive denominator for every actual coordinate. -/
theorem positive_denominators {ε : ℝ} (hε : 0 < ε) (β₂ : ℝ)
    (v : Fin 2 → Fin 3 → ℝ) :
    PositiveDenominators β₂ ε (initial v)
      (clippedGradient (floorClipFactor 5 Project.BirthWitnessModel.sourceNormFloor)
        (rawGradient Project.BirthWitnessModel.batch (initial v))) :=
  positive_epsilon_denominators hε _ _

/-- The full updated network equals the finite-block frozen-path CE expression,
because the actual old updates were proved to vanish above. -/
theorem complete_step_loss {β₁ β₂ : ℝ} (hb₁ : β₁ < 1) (hb₂ : β₂ < 1)
    (ε η : ℝ) (v : Fin 2 → Fin 3 → ℝ)
    (hv : norm (rawGradient Project.BirthWitnessModel.batch (initial v)) ≤ 5) :
    evaluationCE (after β₁ β₂ ε η v) Project.BirthWitnessModel.batch =
      Project.FrozenBirthLoss.loss inputs labels baseLogits
        (fun j a => -η * Project.BirthStep.phi ε (g v j a)) v := by
  unfold evaluationCE
  rw [after_incoming hb₁ hb₂ ε η v hv,after_outgoing hb₁ hb₂ ε η v hv,
    after_bias hb₁ hb₂ ε η v hv]
  unfold batchLoss Project.FrozenBirthLoss.loss
  congr 1
  apply Finset.sum_congr rfl
  intro b _
  congr 1
  funext k
  simp [Project.BirthWitnessModel.batch,logits,activation,preAct,
    Fintype.sum_sum_type,Project.BirthStep.appendU,Project.BirthStep.appendV,baseLogits]

end Project.OrientationWitnessModel
