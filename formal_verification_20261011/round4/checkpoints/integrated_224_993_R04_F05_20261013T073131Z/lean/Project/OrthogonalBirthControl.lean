import Project.BirthStep
import Project.DuplicationConjugacy
import Mathlib.Analysis.Calculus.Deriv.Slope

set_option autoImplicit false
set_option maxHeartbeats 500000

namespace Project.OrthogonalBirthControl
open scoped BigOperators
open Project.NeuralGradients Project.BirthStep Project.DuplicationConjugacy

/-- The two finite orthogonality identities, in coordinates. -/
def Orthogonal {K : Type*} [Fintype K] [DecidableEq K] (Q : K → K → ℝ) : Prop :=
  (∀ i l, (∑ j, Q i j * Q l j) = if i=l then 1 else 0) ∧
  (∀ i l, (∑ j, Q j i * Q j l) = if i=l then 1 else 0)

noncomputable def rotate {K C : Type*} [Fintype K]
    (v : K → C → ℝ) (Q : K → K → ℝ) : K → C → ℝ :=
  fun j c => ∑ l, v l c * Q l j

theorem orthogonal_pairing {K : Type*} [Fintype K] [DecidableEq K]
    (Q : K → K → ℝ) (hQ : Orthogonal Q) (x y : K → ℝ) :
    (∑ j, (∑ i, x i*Q i j)*(∑ l, y l*Q l j)) = ∑ i, x i*y i := by
  calc
    _ = ∑ i, ∑ l, x i*y l*(∑ j, Q i j*Q l j) := by
      simp only [Finset.sum_mul_sum]
      simp only [Finset.mul_sum]
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl
      intro i _
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl
      intro l _
      apply Finset.sum_congr rfl
      intro j _
      ring
    _ = _ := by simp [hQ.1]

theorem rotate_squaredNorm {K A : Type*} [Fintype K] [Fintype A] [DecidableEq K]
    (g : K → A → ℝ) (Q : K → K → ℝ) (hQ : Orthogonal Q) :
    (∑ j, ∑ a, (rotate g Q j a)^2) = ∑ j, ∑ a, (g j a)^2 := by
  rw [Finset.sum_comm, Finset.sum_comm (f := fun j a => (g j a)^2)]
  apply Finset.sum_congr rfl
  intro a _
  simpa only [rotate, pow_two] using orthogonal_pairing Q hQ (fun j => g j a) (fun j => g j a)

theorem incoming_rotate {A K C : Type*} [Fintype K] [Fintype C]
    (M : A → C → ℝ) (v : K → C → ℝ) (Q : K → K → ℝ) :
    incoming M (rotate v Q) = rotate (incoming M v) Q := by
  funext j a
  simp only [incoming, rotate, Finset.mul_sum, Finset.sum_mul]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro l _
  apply Finset.sum_congr rfl
  intro c _
  ring

/-- Projection onto the outgoing span is unchanged, without normalizing v. -/
theorem rotate_projector {K C : Type*} [Fintype K] [DecidableEq K]
    (v : K → C → ℝ) (Q : K → K → ℝ) (hQ : Orthogonal Q) (c d : C) :
    (∑ j, rotate v Q j c * rotate v Q j d) = ∑ j, v j c*v j d :=
  orthogonal_pairing Q hQ (fun j => v j c) (fun j => v j d)

/-- Newborn coordinates carry zero moments and a genuine local age zero. -/
def fresh (p : ℝ) : Coordinate := ⟨p,0,0,0⟩

def birth {A J K C : Type*} (S : State A J C) (v : K → C → ℝ) : State A (J ⊕ K) C where
  incoming := Sum.elim S.incoming (fun _ _ => fresh 0)
  outgoing := Sum.elim S.outgoing (fun j c => fresh (v j c))
  bias := S.bias
  clock := S.clock

def oldPart {A J K C : Type*} (S : State A (J ⊕ K) C) : State A J C where
  incoming j a := S.incoming (.inl j) a
  outgoing j c := S.outgoing (.inl j) c
  bias := S.bias
  clock := S.clock

theorem birth_incomingParameters {A J K C : Type*} (S : State A J C) (v : K → C → ℝ) :
    incomingParameters (birth S v) = appendU (incomingParameters S) (fun _ _ => 0) := by
  funext j a
  cases j <;> rfl

theorem birth_outgoingParameters {A J K C : Type*} (S : State A J C) (v : K → C → ℝ) :
    outgoingParameters (birth S v) = appendV (outgoingParameters S) v := by
  funext j c
  cases j <;> rfl

theorem birth_logits {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    (S : State A J C) (v : K → C → ℝ) (x : A → ℝ) :
    stateLogits (birth S v) x = stateLogits S x := by
  unfold stateLogits
  rw [birth_incomingParameters, birth_outgoingParameters]
  exact zero_birth_logits _ _ _ _ _

noncomputable def newGradient {A J K C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (B : Batch A C) (S : State A J C)
    (v : K → C → ℝ) : K → A → ℝ :=
  incoming (residualMoment B.inputs B.labels (incomingParameters S)
    (outgoingParameters S) (biasParameters S)) v

def birthGradient {A J K C : Type*} (g : Gradient A J C) (h : K → A → ℝ) :
    Gradient A (J ⊕ K) C where
  incoming := appendU g.incoming h
  outgoing := appendV g.outgoing (fun _ _ => 0)
  bias := g.bias

theorem birth_rawGradient {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    [Fintype C] [DecidableEq C] (B : Batch A C) (S : State A J C) (v : K → C → ℝ) :
    rawGradient B (birth S v) = birthGradient (rawGradient B S) (newGradient B S v) := by
  unfold rawGradient
  rw [birth_incomingParameters, birth_outgoingParameters]
  apply Gradient.ext
  · funext j a
    cases j with
    | inl j => exact zero_birth_batch_input_old _ _ _ _ _ _ j a
    | inr j => exact zero_birth_batch_input _ _ _ _ _ _ j a
  · funext j c
    cases j with
    | inl j => exact zero_birth_batch_output_old _ _ _ _ _ _ j c
    | inr j => exact zero_birth_batch_output _ _ _ _ _ _ j c
  · exact zero_birth_batch_bias _ _ _ _ _ _

theorem newGradient_rotate {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    [Fintype C] [DecidableEq C] (B : Batch A C) (S : State A J C)
    (v : K → C → ℝ) (Q : K → K → ℝ) :
    newGradient B S (rotate v Q) = rotate (newGradient B S v) Q :=
  incoming_rotate _ v Q

theorem birth_norm {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    [Fintype C] [DecidableEq C] (B : Batch A C) (S : State A J C) (v : K → C → ℝ) :
    Project.DuplicationConjugacy.norm (rawGradient B (birth S v)) =
      Real.sqrt (Project.DuplicationGradients.squaredNorm (rawGradient B S).incoming
        (rawGradient B S).outgoing (rawGradient B S).bias +
        ∑ j, ∑ a, (newGradient B S v j a)^2) := by
  unfold Project.DuplicationConjugacy.norm Project.DuplicationGradients.gradientNorm
  simp only [birth_rawGradient]
  congr 1
  simp only [birthGradient, Project.DuplicationGradients.squaredNorm,
    Fintype.sum_sum_type, appendU, appendV, Sum.elim_inl, Sum.elim_inr]
  norm_num only
  simp only [Finset.sum_const_zero, add_zero]
  ring

theorem birth_norm_rotate {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    [Fintype C] [DecidableEq C] [DecidableEq K]
    (B : Batch A C) (S : State A J C) (v : K → C → ℝ)
    (Q : K → K → ℝ) (hQ : Orthogonal Q) :
    Project.DuplicationConjugacy.norm (rawGradient B (birth S (rotate v Q))) =
      Project.DuplicationConjugacy.norm (rawGradient B (birth S v)) := by
  rw [birth_norm, birth_norm, newGradient_rotate, rotate_squaredNorm _ Q hQ]

noncomputable def alpha {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    [Fintype C] [DecidableEq C] (κ δ : ℝ) (B : Batch A C) (S : State A J C)
    (v : K → C → ℝ) : ℝ :=
  floorClipFactor κ δ (Project.DuplicationConjugacy.norm (rawGradient B (birth S v)))

theorem alpha_positive {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    [Fintype C] [DecidableEq C] {κ δ : ℝ} (hκ : 0 < κ) (hδ : 0 < δ)
    (B : Batch A C) (S : State A J C) (v : K → C → ℝ) : 0 < alpha κ δ B S v :=
  clipping_pos hκ hδ

theorem alpha_rotate {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    [Fintype C] [DecidableEq C] [DecidableEq K]
    (κ δ : ℝ) (B : Batch A C) (S : State A J C) (v : K → C → ℝ)
    (Q : K → K → ℝ) (hQ : Orthogonal Q) :
    alpha κ δ B S (rotate v Q) = alpha κ δ B S v := by
  unfold alpha
  rw [birth_norm_rotate _ _ _ _ hQ]

theorem old_first_step {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    [Fintype C] [DecidableEq C] (β₁ β₂ ε η κ δ : ℝ)
    (B : Batch A C) (S : State A J C) (v : K → C → ℝ) :
    oldPart (update β₁ β₂ ε η (floorClipFactor κ δ) B (birth S v)) =
      applyGradient β₁ β₂ ε η S (scaleGradient (alpha κ δ B S v) (rawGradient B S)) := by
  unfold update clippedGradient
  change oldPart (applyGradient β₁ β₂ ε η (birth S v)
    (scaleGradient (alpha κ δ B S v) (rawGradient B (birth S v)))) = _
  rw [birth_rawGradient]
  rfl

theorem old_first_step_rotate {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    [Fintype C] [DecidableEq C] [DecidableEq K]
    (β₁ β₂ ε η κ δ : ℝ) (B : Batch A C) (S : State A J C)
    (v : K → C → ℝ) (Q : K → K → ℝ) (hQ : Orthogonal Q) :
    oldPart (update β₁ β₂ ε η (floorClipFactor κ δ) B (birth S (rotate v Q))) =
      oldPart (update β₁ β₂ ε η (floorClipFactor κ δ) B (birth S v)) := by
  rw [old_first_step, old_first_step, alpha_rotate _ _ _ _ _ _ hQ]

noncomputable def normalized (β₁ β₂ ε q : ℝ) (s : Coordinate) : ℝ :=
  (nextFirst β₁ q s / (1-β₁^(s.age+1))) / denominator β₂ ε q s

noncomputable def normalizedGradient {A J C : Type*} (β₁ β₂ ε : ℝ)
    (S : State A J C) (q : Gradient A J C) : Gradient A J C where
  incoming j a := normalized β₁ β₂ ε (q.incoming j a) (S.incoming j a)
  outgoing j c := normalized β₁ β₂ ε (q.outgoing j c) (S.outgoing j c)
  bias c := normalized β₁ β₂ ε (q.bias c) (S.bias c)

noncomputable def pairing {A J C : Type*} [Fintype A] [Fintype J] [Fintype C]
    (g d : Gradient A J C) : ℝ :=
  (∑ j, ∑ a, g.incoming j a*d.incoming j a) +
  (∑ j, ∑ c, g.outgoing j c*d.outgoing j c) + ∑ c, g.bias c*d.bias c

theorem coordinateStep_parameter (β₁ β₂ ε η q : ℝ) (s : Coordinate) :
    (coordinateStep β₁ β₂ ε η q s).parameter = s.parameter - η*normalized β₁ β₂ ε q s := by
  unfold coordinateStep normalized
  ring

theorem normalized_fresh {β₁ β₂ : ℝ} (hb₁ : β₁ < 1) (hb₂ : β₂ < 1)
    (ε q p : ℝ) : normalized β₁ β₂ ε q (fresh p) = q/(|q|+ε) := by
  exact freshRatio_eq hb₁ hb₂

theorem normalized_fresh_clipped {β₁ β₂ α : ℝ} (hb₁ : β₁ < 1) (hb₂ : β₂ < 1)
    (hα : 0 < α) (ε q p : ℝ) :
    normalized β₁ β₂ ε (α*q) (fresh p) = phi (ε/α) q := by
  exact freshRatio_clipped hb₁ hb₂ hα

/-- Differentiates the actual full Adam first-step state, with every old
parameter allowed to move and with the update direction computed from its moments. -/
theorem applyGradient_loss_derivative {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (β₁ β₂ ε : ℝ) (B : Batch A C)
    (S : State A J C) (q : Gradient A J C) :
    HasDerivAt (fun η => evaluationCE (applyGradient β₁ β₂ ε η S q) B)
      (-pairing (rawGradient B S) (normalizedGradient β₁ β₂ ε S q)) 0 := by
  have : Nonempty (Fin B.size) := Fin.pos_iff_nonempty.mp B.positive
  have hcoord (q : ℝ) (s : Coordinate) :
      HasDerivAt (fun η => (coordinateStep β₁ β₂ ε η q s).parameter)
        (-normalized β₁ β₂ ε q s) 0 := by
    simp only [coordinateStep_parameter]
    simpa only [one_mul, id_eq] using HasDerivAt.const_sub s.parameter
      ((hasDerivAt_id (0 : ℝ)).mul_const (normalized β₁ β₂ ε q s))
  have hh := batchLoss_hasDerivAt B.inputs B.labels
    (fun j a η => (coordinateStep β₁ β₂ ε η (q.incoming j a) (S.incoming j a)).parameter)
    (fun j c η => (coordinateStep β₁ β₂ ε η (q.outgoing j c) (S.outgoing j c)).parameter)
    (fun c η => (coordinateStep β₁ β₂ ε η (q.bias c) (S.bias c)).parameter)
    (fun j a => -normalized β₁ β₂ ε (q.incoming j a) (S.incoming j a))
    (fun j c => -normalized β₁ β₂ ε (q.outgoing j c) (S.outgoing j c))
    (fun c => -normalized β₁ β₂ ε (q.bias c) (S.bias c)) 0
    (fun j a => hcoord _ _) (fun j c => hcoord _ _) (fun c => hcoord _ _)
  dsimp only at hh
  apply hh.congr_deriv
  simp only [coordinateStep_parameter, zero_mul, sub_zero, mul_neg,
    Finset.sum_neg_distrib, ← neg_add]
  rfl

noncomputable def blockScore {K A : Type*} [Fintype K] [Fintype A]
    (τ : ℝ) (g : K → A → ℝ) : ℝ := ∑ j, score τ (g j)

theorem birth_pairing {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    [Fintype C] {β₁ β₂ α : ℝ} (hb₁ : β₁ < 1) (hb₂ : β₂ < 1) (hα : 0 < α)
    (ε : ℝ) (S : State A J C) (v : K → C → ℝ) (g : Gradient A J C) (h : K → A → ℝ) :
    pairing (birthGradient g h)
      (normalizedGradient β₁ β₂ ε (birth S v) (scaleGradient α (birthGradient g h))) =
      pairing g (normalizedGradient β₁ β₂ ε S (scaleGradient α g)) + blockScore (ε/α) h := by
  unfold pairing
  simp only [birthGradient, normalizedGradient, scaleGradient, birth,
    Fintype.sum_sum_type, appendU, appendV, Sum.elim_inl, Sum.elim_inr]
  simp only [normalized_fresh_clipped hb₁ hb₂ hα, zero_mul, Finset.sum_const_zero, add_zero,
    mul_phi, blockScore, score]
  ring

noncomputable def stepLoss {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    [Fintype C] [DecidableEq C] (β₁ β₂ ε κ δ : ℝ)
    (B : Batch A C) (S : State A J C) (v : K → C → ℝ) (η : ℝ) : ℝ :=
  evaluationCE (update β₁ β₂ ε η (floorClipFactor κ δ) B (birth S v)) B

noncomputable def oldCoefficient {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    [Fintype C] [DecidableEq C] (β₁ β₂ ε κ δ : ℝ)
    (B : Batch A C) (S : State A J C) (v : K → C → ℝ) : ℝ :=
  pairing (rawGradient B S) (normalizedGradient β₁ β₂ ε S
    (scaleGradient (alpha κ δ B S v) (rawGradient B S)))

theorem full_step_loss_derivative {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    [Fintype C] [DecidableEq C] {β₁ β₂ κ δ : ℝ}
    (hb₁ : β₁ < 1) (hb₂ : β₂ < 1) (hκ : 0 < κ) (hδ : 0 < δ)
    (ε : ℝ) (B : Batch A C) (S : State A J C) (v : K → C → ℝ) :
    HasDerivAt (stepLoss β₁ β₂ ε κ δ B S v)
      (-oldCoefficient β₁ β₂ ε κ δ B S v -
        blockScore (ε/alpha κ δ B S v) (newGradient B S v)) 0 := by
  have hh := applyGradient_loss_derivative β₁ β₂ ε B (birth S v)
    (scaleGradient (alpha κ δ B S v) (rawGradient B (birth S v)))
  simp only [birth_rawGradient] at hh
  rw [birth_pairing hb₁ hb₂ (alpha_positive hκ hδ B S v)] at hh
  change HasDerivAt (fun η => evaluationCE (applyGradient β₁ β₂ ε η (birth S v)
    (scaleGradient (alpha κ δ B S v) (rawGradient B (birth S v)))) B) _ 0
  simpa only [birth_rawGradient, neg_add, sub_eq_add_neg, oldCoefficient] using hh

theorem full_step_difference_derivative {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    [Fintype C] [DecidableEq C] [DecidableEq K] {β₁ β₂ κ δ : ℝ}
    (hb₁ : β₁ < 1) (hb₂ : β₂ < 1) (hκ : 0 < κ) (hδ : 0 < δ)
    (ε : ℝ) (B : Batch A C) (S : State A J C)
    (v : K → C → ℝ) (Q : K → K → ℝ) (hQ : Orthogonal Q) :
    HasDerivAt (fun η => stepLoss β₁ β₂ ε κ δ B S v η -
      stepLoss β₁ β₂ ε κ δ B S (rotate v Q) η)
      (blockScore (ε/alpha κ δ B S v) (rotate (newGradient B S v) Q) -
       blockScore (ε/alpha κ δ B S v) (newGradient B S v)) 0 := by
  have hh := (full_step_loss_derivative hb₁ hb₂ hκ hδ ε B S v).sub
    (full_step_loss_derivative hb₁ hb₂ hκ hδ ε B S (rotate v Q))
  unfold oldCoefficient at hh
  rw [alpha_rotate _ _ _ _ _ _ hQ, newGradient_rotate] at hh
  convert hh using 1
  ring

/-- The actual fresh-coordinate parameter update, including zero gradients. -/
theorem newborn_first_step {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    [Fintype C] [DecidableEq C] {β₁ β₂ κ δ : ℝ}
    (hb₁ : β₁ < 1) (hb₂ : β₂ < 1) (hκ : 0 < κ) (hδ : 0 < δ)
    (ε η : ℝ) (B : Batch A C) (S : State A J C) (v : K → C → ℝ) :
    (∀ j a, ((update β₁ β₂ ε η (floorClipFactor κ δ) B (birth S v)).incoming
      (.inr j) a).parameter = -η*phi (ε/alpha κ δ B S v) (newGradient B S v j a)) ∧
    (∀ j c, ((update β₁ β₂ ε η (floorClipFactor κ δ) B (birth S v)).outgoing
      (.inr j) c).parameter = v j c) := by
  have he : update β₁ β₂ ε η (floorClipFactor κ δ) B (birth S v) =
      applyGradient β₁ β₂ ε η (birth S v)
        (scaleGradient (alpha κ δ B S v) (birthGradient (rawGradient B S) (newGradient B S v))) := by
    unfold update clippedGradient
    change applyGradient β₁ β₂ ε η (birth S v)
      (scaleGradient (alpha κ δ B S v) (rawGradient B (birth S v))) = _
    rw [birth_rawGradient]
  rw [he]
  constructor
  · intro j a
    change (coordinateStep β₁ β₂ ε η (alpha κ δ B S v*newGradient B S v j a)
      (fresh 0)).parameter = _
    rw [coordinateStep_parameter, normalized_fresh_clipped hb₁ hb₂ (alpha_positive hκ hδ B S v)]
    simp only [fresh]
    ring
  · intro j c
    change (coordinateStep β₁ β₂ ε η (alpha κ δ B S v*0) (fresh (v j c))).parameter = _
    rw [coordinateStep_parameter, normalized_fresh_clipped hb₁ hb₂ (alpha_positive hκ hδ B S v)]
    simp [fresh, phi]

theorem birth_variance {A J K C : Type*} (S : State A J C) (v : K → C → ℝ)
    (hv : NonnegativeVariance S) : NonnegativeVariance (birth S v) := by
  refine ⟨?_, ?_, hv.2.2⟩
  · intro j a
    cases j with
    | inl j => exact hv.1 j a
    | inr j => exact le_rfl
  · intro j c
    cases j with
    | inl j => exact hv.2.1 j c
    | inr j => exact le_rfl

theorem local_correction_positive {β : ℝ} (hβ : 0 ≤ β) (hβ' : β < 1) (age : ℕ) :
    0 < 1-β^(age+1) := sub_pos.mpr (pow_lt_one₀ hβ hβ' (by omega))

theorem initial_step_loss {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    [Fintype C] [DecidableEq C] (β₁ β₂ ε κ δ : ℝ)
    (B : Batch A C) (S : State A J C) (v : K → C → ℝ) :
    stepLoss β₁ β₂ ε κ δ B S v 0 = evaluationCE S B := by
  have hi (T : State A (J ⊕ K) C) (q : Gradient A (J ⊕ K) C) :
      incomingParameters (applyGradient β₁ β₂ ε 0 T q) = incomingParameters T := by
    funext j a
    change (coordinateStep β₁ β₂ ε 0 (q.incoming j a) (T.incoming j a)).parameter = _
    simp only [coordinateStep, zero_mul, zero_div, sub_zero]
    rfl
  have ho (T : State A (J ⊕ K) C) (q : Gradient A (J ⊕ K) C) :
      outgoingParameters (applyGradient β₁ β₂ ε 0 T q) = outgoingParameters T := by
    funext j c
    change (coordinateStep β₁ β₂ ε 0 (q.outgoing j c) (T.outgoing j c)).parameter = _
    simp only [coordinateStep, zero_mul, zero_div, sub_zero]
    rfl
  have hc (T : State A (J ⊕ K) C) (q : Gradient A (J ⊕ K) C) :
      biasParameters (applyGradient β₁ β₂ ε 0 T q) = biasParameters T := by
    funext c
    change (coordinateStep β₁ β₂ ε 0 (q.bias c) (T.bias c)).parameter = _
    simp only [coordinateStep, zero_mul, zero_div, sub_zero]
    rfl
  unfold stepLoss update evaluationCE
  rw [hi,ho,hc]
  unfold batchLoss
  congr 1
  apply Finset.sum_congr rfl
  intro b _
  rw [show logits (B.inputs b) (incomingParameters (birth S v))
      (outgoingParameters (birth S v)) (biasParameters (birth S v)) =
      logits (B.inputs b) (incomingParameters S) (outgoingParameters S) (biasParameters S)
      from birth_logits S v (B.inputs b)]

/-- Full O1 core for arbitrary outgoing directions: the orthonormal scaled
source block is a special case. Equality is for the entire inherited state,
including moments, local ages and the copied/incremented global clock. -/
theorem orthogonal_birth_full {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    [Fintype C] [DecidableEq C] [DecidableEq K]
    {β₁ β₂ ε κ δ : ℝ} (hb₁ : 0 ≤ β₁) (hb₁' : β₁ < 1)
    (hb₂ : 0 ≤ β₂) (hb₂' : β₂ < 1) (hε : 0 < ε) (hκ : 0 < κ) (hδ : 0 < δ)
    (B : Batch A C) (S : State A J C) (hv : NonnegativeVariance S)
    (v : K → C → ℝ) (Q : K → K → ℝ) (hQ : Orthogonal Q) :
    let g := newGradient B S v
    let α := alpha κ δ B S v
    (∀ x, stateLogits (birth S (rotate v Q)) x = stateLogits (birth S v) x) ∧
    rawGradient B (birth S (rotate v Q)) = birthGradient (rawGradient B S) (rotate g Q) ∧
    Project.DuplicationConjugacy.norm (rawGradient B (birth S (rotate v Q))) =
      Project.DuplicationConjugacy.norm (rawGradient B (birth S v)) ∧
    alpha κ δ B S (rotate v Q) = α ∧ 0 < α ∧ 0 < ε/α ∧
    (∀ age, 0 < 1-β₁^(age+1) ∧ 0 < 1-β₂^(age+1)) ∧
    (∀ η, oldPart (update β₁ β₂ ε η (floorClipFactor κ δ) B (birth S (rotate v Q))) =
      oldPart (update β₁ β₂ ε η (floorClipFactor κ δ) B (birth S v))) ∧
    (∀ η, NonnegativeVariance (update β₁ β₂ ε η (floorClipFactor κ δ) B (birth S v)) ∧
      NonnegativeVariance (update β₁ β₂ ε η (floorClipFactor κ δ) B (birth S (rotate v Q)))) ∧
    PositiveDenominators β₂ ε (birth S v)
      (clippedGradient (floorClipFactor κ δ) (rawGradient B (birth S v))) ∧
    PositiveDenominators β₂ ε (birth S (rotate v Q))
      (clippedGradient (floorClipFactor κ δ) (rawGradient B (birth S (rotate v Q)))) ∧
    HasDerivAt (stepLoss β₁ β₂ ε κ δ B S (rotate v Q))
      (-oldCoefficient β₁ β₂ ε κ δ B S v - blockScore (ε/α) (rotate g Q)) 0 ∧
    HasDerivAt (fun η => stepLoss β₁ β₂ ε κ δ B S v η -
      stepLoss β₁ β₂ ε κ δ B S (rotate v Q) η)
      (blockScore (ε/α) (rotate g Q)-blockScore (ε/α) g) 0 := by
  dsimp only
  have hα := alpha_positive hκ hδ B S v
  refine ⟨?_, ?_, birth_norm_rotate B S v Q hQ, alpha_rotate κ δ B S v Q hQ,
    hα, div_pos hε hα, ?_, ?_, ?_, positive_epsilon_denominators hε _ _,
    positive_epsilon_denominators hε _ _, ?_,
    full_step_difference_derivative hb₁' hb₂' hκ hδ ε B S v Q hQ⟩
  · intro x
    rw [birth_logits, birth_logits]
  · rw [birth_rawGradient, newGradient_rotate]
  · intro age
    exact ⟨local_correction_positive hb₁ hb₁' age, local_correction_positive hb₂ hb₂' age⟩
  · intro η
    exact old_first_step_rotate β₁ β₂ ε η κ δ B S v Q hQ
  · intro η
    exact ⟨applyGradient_variance hb₂ hb₂'.le β₁ ε η _ _ (birth_variance S v hv),
      applyGradient_variance hb₂ hb₂'.le β₁ ε η _ _ (birth_variance S (rotate v Q) hv)⟩
  · have hh := full_step_loss_derivative hb₁' hb₂' hκ hδ ε B S (rotate v Q)
    unfold oldCoefficient at hh ⊢
    rw [alpha_rotate _ _ _ _ _ _ hQ, newGradient_rotate] at hh
    exact hh

/-- Section 3's continuous epsilon limit, including zero entries. -/
theorem blockScore_epsilon_limit {K A : Type*} [Fintype K] [Fintype A]
    (g : K → A → ℝ) (α : ℝ) :
    Filter.Tendsto (fun ε : ℝ => blockScore (ε/α) g) (nhds 0)
      (nhds (∑ j, ∑ a, |g j a|)) :=
  tendsto_finsetSum Finset.univ (fun j _ => score_epsilon_limit (g j) α)

/-- Section 3's signed column permutations preserve the coefficient exactly. -/
theorem blockScore_signed_permutation {K A : Type*} [Fintype K] [Fintype A]
    (g : K → A → ℝ) (e : K ≃ K) (σ : K → ℝ) (hσ : ∀ j, σ j=1 ∨ σ j= -1)
    (τ : ℝ) : blockScore τ (fun j a => σ j*g (e j) a) = blockScore τ g := by
  unfold blockScore
  have hs (j : K) : score τ (fun a => σ j*g (e j) a) = score τ (g (e j)) := by
    rcases hσ j with h | h <;> simp [h, score]
  simp only [hs]
  exact Equiv.sum_comp e (fun j => score τ (g j))

theorem zero_block_orientation {K A : Type*} [Fintype K] [Fintype A]
    (τ : ℝ) (Q : K → K → ℝ) :
    blockScore τ (rotate (fun (_ : K) (_ : A) => 0) Q) = 0 := by
  simp [blockScore, rotate, score]

/-- Actual row Gram preservation for a common-scale orthonormal outgoing block. -/
theorem rotated_scaled_frame_gram {K C : Type*} [Fintype K] [Fintype C] [DecidableEq K]
    (v : K → C → ℝ) (s : ℝ)
    (hv : ∀ i l, (∑ c, v i c*v l c) = if i=l then s^2 else 0)
    (Q : K → K → ℝ) (hQ : Orthogonal Q) (i j : K) :
    (∑ c, rotate v Q i c*rotate v Q j c) = if i=j then s^2 else 0 := by
  calc
    _ = ∑ l, ∑ m, Q l i*Q m j*(∑ c, v l c*v m c) := by
      simp only [rotate, Finset.sum_mul_sum]
      simp only [Finset.mul_sum]
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl
      intro l _
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl
      intro m _
      apply Finset.sum_congr rfl
      intro c _
      ring
    _ = (∑ l, Q l i*Q l j)*s^2 := by simp [hv, Finset.sum_mul]
    _ = _ := by rw [hQ.2]; split_ifs <;> simp

theorem scaled_frame_gram {K C : Type*} [Fintype K] [Fintype C] [DecidableEq K]
    (D : C → K → ℝ) (hD : ∀ i j, (∑ c, D c i*D c j) = if i=j then 1 else 0)
    (s : ℝ) (i j : K) :
    (∑ c, (s*D c i)*(s*D c j)) = if i=j then s^2 else 0 := by
  calc
    _ = s^2*(∑ c, D c i*D c j) := by
      rw [Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro c _
      ring
    _ = _ := by rw [hD]; split_ifs <;> simp

theorem newGradient_scaled {A J K C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (B : Batch A C) (S : State A J C)
    (D : C → K → ℝ) (s : ℝ) (j : K) (a : A) :
    newGradient B S (fun j c => s*D c j) j a =
      s*(∑ c, residualMoment B.inputs B.labels (incomingParameters S)
        (outgoingParameters S) (biasParameters S) a c * D c j) := by
  unfold newGradient incoming
  rw [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro c _
  ring

theorem rotate_scaled_frame {K C : Type*} [Fintype K]
    (D : C → K → ℝ) (s : ℝ) (Q : K → K → ℝ) (j : K) (c : C) :
    rotate (fun j c => s*D c j) Q j c = s*(∑ l, D c l*Q l j) := by
  unfold rotate
  rw [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro l _
  ring

theorem scaled_frame_row_norm {K C : Type*} [Fintype K] [Fintype C] [DecidableEq K]
    (D : C → K → ℝ) (hD : ∀ i j, (∑ c, D c i*D c j) = if i=j then 1 else 0)
    {s : ℝ} (hs : 0 < s) (Q : K → K → ℝ) (hQ : Orthogonal Q) (j : K) :
    Real.sqrt (∑ c, (s*D c j)^2) = s ∧
    Real.sqrt (∑ c, (rotate (fun j c => s*D c j) Q j c)^2) = s := by
  have hv := scaled_frame_gram D hD s
  have hrot := rotated_scaled_frame_gram (fun j c => s*D c j) s hv Q hQ j j
  have hj := hv j j
  simp only [ite_true, ← pow_two] at hj hrot
  rw [hj, hrot, Real.sqrt_sq_eq_abs, abs_of_pos hs]
  exact ⟨rfl,rfl⟩

/-- Both directions of outgoing-span membership, expressed as actual finite
linear combinations so no choice of matrix basis is hidden. -/
theorem rotate_linear_combinations {K C : Type*} [Fintype K] [DecidableEq K]
    (v : K → C → ℝ) (Q : K → K → ℝ) (hQ : Orthogonal Q) (w : C → ℝ) :
    (∃ a : K → ℝ, ∀ c, w c = ∑ j, a j*rotate v Q j c) ↔
    (∃ b : K → ℝ, ∀ c, w c = ∑ j, b j*v j c) := by
  constructor
  · rintro ⟨a,ha⟩
    refine ⟨fun l => ∑ j, a j*Q l j, ?_⟩
    intro c
    rw [ha]
    simp only [rotate, Finset.mul_sum, Finset.sum_mul]
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro l _
    apply Finset.sum_congr rfl
    intro j _
    ring
  · rintro ⟨b,hb⟩
    refine ⟨fun j => ∑ l, b l*Q l j, ?_⟩
    intro c
    rw [hb]
    exact (orthogonal_pairing Q hQ b (fun j => v j c)).symm

/-- Section 3's existential small-rate comparison concerns the complete
moving-old state and supplies no numerical rate certificate. -/
theorem positive_gap_small_rate {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    [Fintype C] [DecidableEq C] [DecidableEq K] {β₁ β₂ κ δ : ℝ}
    (hb₁ : β₁ < 1) (hb₂ : β₂ < 1) (hκ : 0 < κ) (hδ : 0 < δ)
    (ε : ℝ) (B : Batch A C) (S : State A J C)
    (v : K → C → ℝ) (Q : K → K → ℝ) (hQ : Orthogonal Q)
    (hgap : blockScore (ε/alpha κ δ B S v) (newGradient B S v) <
      blockScore (ε/alpha κ δ B S v) (rotate (newGradient B S v) Q)) :
    ∃ η₀ > 0, ∀ η, 0 < η → η < η₀ →
      stepLoss β₁ β₂ ε κ δ B S (rotate v Q) η < stepLoss β₁ β₂ ε κ δ B S v η := by
  have hh := full_step_difference_derivative hb₁ hb₂ hκ hδ ε B S v Q hQ
  have ht := hh.tendsto_slope_zero_right
  have he := ht.eventually (eventually_gt_nhds (sub_pos.mpr hgap))
  obtain ⟨η₀,hη₀,hball⟩ := (nhdsGT_basis (0 : ℝ)).eventually_iff.mp he
  refine ⟨η₀,hη₀,?_⟩
  intro η hη hη'
  have hp := hball ⟨hη,hη'⟩
  simp only [zero_add, initial_step_loss, sub_self, sub_zero, smul_eq_mul] at hp
  have hd : 0 < stepLoss β₁ β₂ ε κ δ B S v η -
      stepLoss β₁ β₂ ε κ δ B S (rotate v Q) η :=
    (mul_pos_iff_of_pos_left (inv_pos.mpr hη)).mp hp
  exact sub_pos.mp hd

end Project.OrthogonalBirthControl
