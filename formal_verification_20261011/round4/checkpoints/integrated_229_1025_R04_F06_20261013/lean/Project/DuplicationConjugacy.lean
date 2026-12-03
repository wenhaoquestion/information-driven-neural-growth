import Project.DuplicationGradients

set_option autoImplicit false

namespace Project.DuplicationConjugacy
open scoped BigOperators
open Project.NeuralGradients Project.DuplicationGradients

@[ext] structure Coordinate where
  parameter : ℝ
  first : ℝ
  second : ℝ
  age : ℕ

/-- The global clock is copied and incremented but does not enter Adam's
coordinate-local bias correction. -/
@[ext] structure State (A J C : Type*) where
  incoming : J → A → Coordinate
  outgoing : J → C → Coordinate
  bias : C → Coordinate
  clock : ℕ

def incomingParameters {A J C : Type*} (S : State A J C) : J → A → ℝ :=
  fun j a => (S.incoming j a).parameter
def outgoingParameters {A J C : Type*} (S : State A J C) : J → C → ℝ :=
  fun j k => (S.outgoing j k).parameter
def biasParameters {A J C : Type*} (S : State A J C) : C → ℝ :=
  fun k => (S.bias k).parameter

def NonnegativeVariance {A J C : Type*} (S : State A J C) : Prop :=
  (∀ j a, 0 ≤ (S.incoming j a).second) ∧
  (∀ j k, 0 ≤ (S.outgoing j k).second) ∧ (∀ k, 0 ≤ (S.bias k).second)

/-- A nonempty minibatch with arbitrary finite size; sizes may vary by step. -/
structure Batch (A C : Type*) where
  size : ℕ
  positive : 0 < size
  inputs : Fin size → A → ℝ
  labels : Fin size → C

@[ext] structure Gradient (A J C : Type*) where
  incoming : J → A → ℝ
  outgoing : J → C → ℝ
  bias : C → ℝ

noncomputable def rawGradient {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (B : Batch A C) (S : State A J C) : Gradient A J C where
  incoming := batchInputGradient B.inputs B.labels (incomingParameters S) (outgoingParameters S) (biasParameters S)
  outgoing := batchOutputGradient B.inputs B.labels (incomingParameters S) (outgoingParameters S) (biasParameters S)
  bias := batchBiasGradient B.inputs B.labels (incomingParameters S) (outgoingParameters S) (biasParameters S)

noncomputable def inputCopy (r : ℝ) (s : Coordinate) : Coordinate :=
  ⟨s.parameter, s.first/r, s.second/r^2, s.age⟩
noncomputable def outputCopy (r : ℝ) (s : Coordinate) : Coordinate :=
  ⟨s.parameter/r, s.first, s.second, s.age⟩

noncomputable def embed {A J C : Type*} (r : J → ℕ) (S : State A J C) : State A (Copies r) C where
  incoming j a := inputCopy (r j.1) (S.incoming j.1 a)
  outgoing j k := outputCopy (r j.1) (S.outgoing j.1 k)
  bias := S.bias
  clock := S.clock

noncomputable def embedGradient {A J C : Type*} (r : J → ℕ) (g : Gradient A J C) : Gradient A (Copies r) C where
  incoming j a := g.incoming j.1 a / r j.1
  outgoing j k := g.outgoing j.1 k
  bias := g.bias

theorem rawGradient_embed {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (r : J → ℕ) (hr : ∀ j, 0 < r j)
    (B : Batch A C) (S : State A J C) :
    rawGradient B (embed r S) = embedGradient r (rawGradient B S) := by
  apply Gradient.ext
  · funext j a
    exact duplicate_batchInputGradient r hr B.inputs B.labels
      (incomingParameters S) (outgoingParameters S) (biasParameters S) j a
  · funext j k
    exact duplicate_batchOutputGradient r hr B.inputs B.labels
      (incomingParameters S) (outgoingParameters S) (biasParameters S) j k
  · exact duplicate_batchBiasGradient r hr B.inputs B.labels
      (incomingParameters S) (outgoingParameters S) (biasParameters S)

noncomputable def norm {A J C : Type*} [Fintype A] [Fintype J] [Fintype C]
    (g : Gradient A J C) : ℝ := gradientNorm g.incoming g.outgoing g.bias
noncomputable def duplicateNorm {A J C : Type*} [Fintype A] [Fintype J] [Fintype C]
    (r : J → ℕ) (g : Gradient A (Copies r) C) : ℝ := weightedNorm r g.incoming g.outgoing g.bias

theorem norm_embedGradient {A J C : Type*} [Fintype A] [Fintype J] [Fintype C]
    (r : J → ℕ) (hr : ∀ j, 0 < r j) (g : Gradient A J C) :
    duplicateNorm r (embedGradient r g) = norm g := by
  unfold duplicateNorm norm weightedNorm gradientNorm
  exact congrArg Real.sqrt (repeated_weighted_squaredNorm r hr g.incoming g.outgoing g.bias)

/-- The source's radial clipping factor, including its zero-gradient convention. -/
noncomputable def clipFactor (G N : ℝ) : ℝ := if N = 0 then 1 else min 1 (G/N)

/-- The actual code's shared positive norm-floor convention is included by the
same norm-based update interface. -/
noncomputable def floorClipFactor (G δ N : ℝ) : ℝ := min 1 (G / max N δ)

noncomputable def scaleGradient {A J C : Type*} (α : ℝ) (g : Gradient A J C) : Gradient A J C :=
  ⟨fun j a => α*g.incoming j a, fun j k => α*g.outgoing j k, fun k => α*g.bias k⟩
noncomputable def clippedGradient {A J C : Type*} [Fintype A] [Fintype J] [Fintype C]
    (factor : ℝ → ℝ) (g : Gradient A J C) : Gradient A J C := scaleGradient (factor (norm g)) g
noncomputable def duplicateClippedGradient {A J C : Type*} [Fintype A] [Fintype J] [Fintype C]
    (factor : ℝ → ℝ) (r : J → ℕ) (g : Gradient A (Copies r) C) : Gradient A (Copies r) C :=
  scaleGradient (factor (duplicateNorm r g)) g

theorem clipping_embed {A J C : Type*} [Fintype A] [Fintype J] [Fintype C]
    (factor : ℝ → ℝ) (r : J → ℕ) (hr : ∀ j, 0 < r j) (g : Gradient A J C) :
    duplicateClippedGradient factor r (embedGradient r g) = embedGradient r (clippedGradient factor g) := by
  unfold duplicateClippedGradient clippedGradient
  rw [norm_embedGradient r hr]
  apply Gradient.ext
  · funext j a
    simp only [scaleGradient, embedGradient]
    ring
  · rfl
  · rfl

noncomputable def nextFirst (β q : ℝ) (s : Coordinate) : ℝ := β*s.first+(1-β)*q
noncomputable def nextSecond (β q : ℝ) (s : Coordinate) : ℝ := β*s.second+(1-β)*q^2
noncomputable def denominator (β ε q : ℝ) (s : Coordinate) : ℝ :=
  Real.sqrt (nextSecond β q s / (1-β^(s.age+1))) + ε

noncomputable def coordinateStep (β₁ β₂ ε η q : ℝ) (s : Coordinate) : Coordinate where
  parameter := s.parameter - η*(nextFirst β₁ q s / (1-β₁^(s.age+1))) / denominator β₂ ε q s
  first := nextFirst β₁ q s
  second := nextSecond β₂ q s
  age := s.age+1

theorem nextSecond_nonnegative {β : ℝ} (hb : 0 ≤ β) (hb' : β ≤ 1)
    (q : ℝ) (s : Coordinate) (hv : 0 ≤ s.second) : 0 ≤ nextSecond β q s := by
  unfold nextSecond
  positivity

theorem denominator_positive {β ε : ℝ} (hε : 0 < ε) (q : ℝ) (s : Coordinate) :
    0 < denominator β ε q s := add_pos_of_nonneg_of_pos (Real.sqrt_nonneg _) hε

theorem inputCopy_first (β q r : ℝ) (s : Coordinate) :
    nextFirst β (q/r) (inputCopy r s) = nextFirst β q s / r := by
  unfold nextFirst inputCopy
  ring

theorem inputCopy_second (β q r : ℝ) (s : Coordinate) :
    nextSecond β (q/r) (inputCopy r s) = nextSecond β q s / r^2 := by
  unfold nextSecond inputCopy
  ring

theorem inputCopy_denominator {β r : ℝ} (hb : 0 < β) (hb' : β < 1) (hr : 0 < r)
    (ε q : ℝ) (s : Coordinate) (hv : 0 ≤ s.second) :
    denominator β (ε/r) (q/r) (inputCopy r s) = denominator β ε q s / r := by
  have hcor : 0 < 1-β^(s.age+1) := sub_pos.mpr (pow_lt_one₀ hb.le hb' (by omega))
  have hvplus := nextSecond_nonnegative hb.le hb'.le q s hv
  have hid : (nextSecond β q s / r^2) / (1-β^(s.age+1)) =
      (nextSecond β q s / (1-β^(s.age+1))) / r^2 := by ring
  unfold denominator
  rw [inputCopy_second]
  change Real.sqrt ((nextSecond β q s / r^2) / (1-β^(s.age+1))) + ε/r = _
  rw [hid, Real.sqrt_div (div_nonneg hvplus hcor.le), Real.sqrt_sq_eq_abs, abs_of_pos hr]
  ring

/-- Incoming update equality assumes the true denominator is positive, so this
The same lemma supplies the legitimate epsilon-zero extension without totalized 0/0. -/
theorem coordinateStep_inputCopy {β₁ β₂ r : ℝ}
    (hb₁ : 0 < β₁) (hb₁' : β₁ < 1) (hb₂ : 0 < β₂) (hb₂' : β₂ < 1) (hr : 0 < r)
    (ε η q : ℝ) (s : Coordinate) (hv : 0 ≤ s.second) (hd : 0 < denominator β₂ ε q s) :
    coordinateStep β₁ β₂ (ε/r) η (q/r) (inputCopy r s) =
      inputCopy r (coordinateStep β₁ β₂ ε η q s) := by
  have hc : 0 < 1-β₁^(s.age+1) := sub_pos.mpr (pow_lt_one₀ hb₁.le hb₁' (by omega))
  apply Coordinate.ext
  · change s.parameter - η*(nextFirst β₁ (q/r) (inputCopy r s) / (1-β₁^(s.age+1))) /
      denominator β₂ (ε/r) (q/r) (inputCopy r s) =
      s.parameter - η*(nextFirst β₁ q s / (1-β₁^(s.age+1))) / denominator β₂ ε q s
    rw [inputCopy_first, inputCopy_denominator hb₂ hb₂' hr ε q s hv]
    field_simp [hr.ne', hc.ne', hd.ne']
  · exact inputCopy_first β₁ q r s
  · exact inputCopy_second β₂ q r s
  · rfl

theorem coordinateStep_outputCopy (β₁ β₂ ε η q r : ℝ) (s : Coordinate) :
    coordinateStep β₁ β₂ ε (η/r) q (outputCopy r s) =
      outputCopy r (coordinateStep β₁ β₂ ε η q s) := by
  apply Coordinate.ext
  · simp only [coordinateStep, denominator, nextFirst, nextSecond, outputCopy]
    ring
  · rfl
  · rfl
  · rfl

noncomputable def applyGradient {A J C : Type*} (β₁ β₂ ε η : ℝ)
    (S : State A J C) (q : Gradient A J C) : State A J C where
  incoming j a := coordinateStep β₁ β₂ ε η (q.incoming j a) (S.incoming j a)
  outgoing j k := coordinateStep β₁ β₂ ε η (q.outgoing j k) (S.outgoing j k)
  bias k := coordinateStep β₁ β₂ ε η (q.bias k) (S.bias k)
  clock := S.clock+1

noncomputable def duplicateApplyGradient {A J C : Type*} (r : J → ℕ) (β₁ β₂ ε η : ℝ)
    (S : State A (Copies r) C) (q : Gradient A (Copies r) C) : State A (Copies r) C where
  incoming j a := coordinateStep β₁ β₂ (ε/r j.1) η (q.incoming j a) (S.incoming j a)
  outgoing j k := coordinateStep β₁ β₂ ε (η/r j.1) (q.outgoing j k) (S.outgoing j k)
  bias k := coordinateStep β₁ β₂ ε η (q.bias k) (S.bias k)
  clock := S.clock+1

def PositiveDenominators {A J C : Type*} (β₂ ε : ℝ) (S : State A J C) (q : Gradient A J C) : Prop :=
  (∀ j a, 0 < denominator β₂ ε (q.incoming j a) (S.incoming j a)) ∧
  (∀ j k, 0 < denominator β₂ ε (q.outgoing j k) (S.outgoing j k)) ∧
  (∀ k, 0 < denominator β₂ ε (q.bias k) (S.bias k))

theorem positive_epsilon_denominators {A J C : Type*} {β₂ ε : ℝ} (hε : 0 < ε)
    (S : State A J C) (q : Gradient A J C) : PositiveDenominators β₂ ε S q :=
  ⟨fun _ _ => denominator_positive hε _ _, fun _ _ => denominator_positive hε _ _,
    fun _ => denominator_positive hε _ _⟩

theorem applyGradient_embed {A J C : Type*} {β₁ β₂ : ℝ}
    (hb₁ : 0 < β₁) (hb₁' : β₁ < 1) (hb₂ : 0 < β₂) (hb₂' : β₂ < 1)
    (r : J → ℕ) (hr : ∀ j, 0 < r j) (ε η : ℝ) (S : State A J C) (q : Gradient A J C)
    (hv : NonnegativeVariance S) (hd : PositiveDenominators β₂ ε S q) :
    duplicateApplyGradient r β₁ β₂ ε η (embed r S) (embedGradient r q) =
      embed r (applyGradient β₁ β₂ ε η S q) := by
  apply State.ext
  · funext j a
    exact coordinateStep_inputCopy hb₁ hb₁' hb₂ hb₂' (by exact_mod_cast hr j.1)
      ε η (q.incoming j.1 a) (S.incoming j.1 a) (hv.1 j.1 a) (hd.1 j.1 a)
  · funext j k
    exact coordinateStep_outputCopy β₁ β₂ ε η (q.outgoing j.1 k) (r j.1) (S.outgoing j.1 k)
  · rfl
  · rfl

noncomputable def update {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (β₁ β₂ ε η : ℝ) (factor : ℝ → ℝ)
    (B : Batch A C) (S : State A J C) : State A J C :=
  applyGradient β₁ β₂ ε η S (clippedGradient factor (rawGradient B S))

noncomputable def duplicateUpdate {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (r : J → ℕ) (β₁ β₂ ε η : ℝ) (factor : ℝ → ℝ)
    (B : Batch A C) (S : State A (Copies r) C) : State A (Copies r) C :=
  duplicateApplyGradient r β₁ β₂ ε η S (duplicateClippedGradient factor r (rawGradient B S))

theorem update_embed {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] {β₁ β₂ : ℝ}
    (hb₁ : 0 < β₁) (hb₁' : β₁ < 1) (hb₂ : 0 < β₂) (hb₂' : β₂ < 1)
    (r : J → ℕ) (hr : ∀ j, 0 < r j) (ε η : ℝ) (factor : ℝ → ℝ)
    (B : Batch A C) (S : State A J C) (hv : NonnegativeVariance S)
    (hd : PositiveDenominators β₂ ε S (clippedGradient factor (rawGradient B S))) :
    duplicateUpdate r β₁ β₂ ε η factor B (embed r S) = embed r (update β₁ β₂ ε η factor B S) := by
  unfold duplicateUpdate update
  rw [rawGradient_embed r hr, clipping_embed factor r hr]
  exact applyGradient_embed hb₁ hb₁' hb₂ hb₂' r hr ε η S _ hv hd

theorem applyGradient_variance {A J C : Type*} {β₂ : ℝ} (hb : 0 ≤ β₂) (hb' : β₂ ≤ 1)
    (β₁ ε η : ℝ) (S : State A J C) (q : Gradient A J C) (hv : NonnegativeVariance S) :
    NonnegativeVariance (applyGradient β₁ β₂ ε η S q) := by
  exact ⟨fun j a => nextSecond_nonnegative hb hb' _ _ (hv.1 j a),
    fun j k => nextSecond_nonnegative hb hb' _ _ (hv.2.1 j k),
    fun k => nextSecond_nonnegative hb hb' _ _ (hv.2.2 k)⟩

theorem embed_variance {A J C : Type*} (r : J → ℕ) (S : State A J C)
    (hv : NonnegativeVariance S) : NonnegativeVariance (embed r S) := by
  refine ⟨?_, fun j k => hv.2.1 j.1 k, hv.2.2⟩
  intro j a
  exact div_nonneg (hv.1 j.1 a) (sq_nonneg _)

noncomputable def train {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (β₁ β₂ ε : ℝ) (η : ℕ → ℝ) (factor : ℝ → ℝ)
    (B : ℕ → Batch A C) (S : State A J C) : ℕ → State A J C
  | 0 => S
  | t+1 => update β₁ β₂ ε (η t) factor (B t) (train β₁ β₂ ε η factor B S t)

noncomputable def trainDuplicate {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (r : J → ℕ) (β₁ β₂ ε : ℝ) (η : ℕ → ℝ)
    (factor : ℝ → ℝ) (B : ℕ → Batch A C) (S : State A (Copies r) C) : ℕ → State A (Copies r) C
  | 0 => S
  | t+1 => duplicateUpdate r β₁ β₂ ε (η t) factor (B t) (trainDuplicate r β₁ β₂ ε η factor B S t)

theorem train_variance {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] {β₂ : ℝ} (hb : 0 ≤ β₂) (hb' : β₂ ≤ 1)
    (β₁ ε : ℝ) (η : ℕ → ℝ) (factor : ℝ → ℝ) (B : ℕ → Batch A C)
    (S : State A J C) (hv : NonnegativeVariance S) (t : ℕ) :
    NonnegativeVariance (train β₁ β₂ ε η factor B S t) := by
  induction t with
  | zero => exact hv
  | succ t ih => exact applyGradient_variance hb hb' β₁ ε (η t) _ _ ih

def ModifiedPositiveDenominators {A J C : Type*} (r : J → ℕ) (β₂ ε : ℝ)
    (S : State A (Copies r) C) (q : Gradient A (Copies r) C) : Prop :=
  (∀ j a, 0 < denominator β₂ (ε/r j.1) (q.incoming j a) (S.incoming j a)) ∧
  (∀ j k, 0 < denominator β₂ ε (q.outgoing j k) (S.outgoing j k)) ∧
  (∀ k, 0 < denominator β₂ ε (q.bias k) (S.bias k))

theorem embedded_denominators_positive {A J C : Type*} {β₂ : ℝ}
    (hb₂ : 0 < β₂) (hb₂' : β₂ < 1) (r : J → ℕ) (hr : ∀ j, 0 < r j)
    (ε : ℝ) (S : State A J C) (q : Gradient A J C) (hv : NonnegativeVariance S)
    (hd : PositiveDenominators β₂ ε S q) :
    ModifiedPositiveDenominators r β₂ ε (embed r S) (embedGradient r q) := by
  refine ⟨?_, fun j k => hd.2.1 j.1 k, hd.2.2⟩
  intro j a
  change 0 < denominator β₂ (ε/(r j.1:ℝ)) (q.incoming j.1 a/(r j.1:ℝ))
    (inputCopy (r j.1) (S.incoming j.1 a))
  rw [inputCopy_denominator hb₂ hb₂' (by exact_mod_cast hr j.1) ε _ _ (hv.1 j.1 a)]
  exact div_pos (hd.1 j.1 a) (by exact_mod_cast hr j.1)

/-- Finite induction on the actual original and expanded update maps. A
denominator premise is needed only for the legitimate epsilon-zero extension. -/
theorem finite_conjugacy_of_positive_denominators {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] {β₁ β₂ : ℝ}
    (hb₁ : 0 < β₁) (hb₁' : β₁ < 1) (hb₂ : 0 < β₂) (hb₂' : β₂ < 1)
    (r : J → ℕ) (hr : ∀ j, 0 < r j) (ε : ℝ) (η : ℕ → ℝ) (factor : ℝ → ℝ)
    (B : ℕ → Batch A C) (S : State A J C) (hv : NonnegativeVariance S) (T : ℕ)
    (hd : ∀ t < T, PositiveDenominators β₂ ε (train β₁ β₂ ε η factor B S t)
      (clippedGradient factor (rawGradient (B t) (train β₁ β₂ ε η factor B S t)))) :
    ∀ t ≤ T, trainDuplicate r β₁ β₂ ε η factor B (embed r S) t =
      embed r (train β₁ β₂ ε η factor B S t) := by
  intro t ht
  induction t with
  | zero => rfl
  | succ t ih =>
    rw [trainDuplicate, ih (by omega), train]
    exact update_embed hb₁ hb₁' hb₂ hb₂' r hr ε (η t) factor (B t) _
      (train_variance hb₂.le hb₂'.le β₁ ε η factor B S hv t) (hd t (by omega))

theorem inputCopy_injective {r : ℝ} (hr : 0 < r) : Function.Injective (inputCopy r) := by
  intro s t h
  apply Coordinate.ext
  · simpa only [inputCopy] using congrArg Coordinate.parameter h
  · have hh := congrArg (fun x : Coordinate => x.first*r) h
    simpa only [inputCopy, div_mul_cancel₀ _ hr.ne'] using hh
  · have hh := congrArg (fun x : Coordinate => x.second*r^2) h
    simpa only [inputCopy, div_mul_cancel₀ _ (pow_ne_zero _ hr.ne')] using hh
  · simpa only [inputCopy, outputCopy] using congrArg Coordinate.age h

theorem outputCopy_injective {r : ℝ} (hr : 0 < r) : Function.Injective (outputCopy r) := by
  intro s t h
  apply Coordinate.ext
  · have hh := congrArg (fun x : Coordinate => x.parameter*r) h
    simpa only [outputCopy, div_mul_cancel₀ _ hr.ne'] using hh
  · simpa only [outputCopy] using congrArg Coordinate.first h
  · simpa only [outputCopy] using congrArg Coordinate.second h
  · simpa only [inputCopy, outputCopy] using congrArg Coordinate.age h

/-- The full state embedding is injective onto its constrained image, including
all inherited moments, coordinate ages and the global counter. -/
theorem embed_injective {A J C : Type*} (r : J → ℕ) (hr : ∀ j, 0 < r j) :
    Function.Injective (embed (A := A) (C := C) r) := by
  intro S T h
  apply State.ext
  · funext j a
    apply inputCopy_injective (r := (r j : ℝ)) (by exact_mod_cast hr j)
    exact congrArg (fun Q => Q.incoming ⟨j,⟨0,hr j⟩⟩ a) h
  · funext j k
    apply outputCopy_injective (r := (r j : ℝ)) (by exact_mod_cast hr j)
    exact congrArg (fun Q => Q.outgoing ⟨j,⟨0,hr j⟩⟩ k) h
  · simpa only [embed] using congrArg State.bias h
  · simpa only [embed] using congrArg State.clock h

noncomputable def stateLogits {A J C : Type*} [Fintype A] [Fintype J]
    (S : State A J C) (x : A → ℝ) : C → ℝ :=
  logits x (incomingParameters S) (outgoingParameters S) (biasParameters S)

noncomputable def evaluationCE {A J C : Type*} [Fintype A] [Fintype J] [Fintype C]
    (S : State A J C) (B : Batch A C) : ℝ :=
  batchLoss B.inputs B.labels (incomingParameters S) (outgoingParameters S) (biasParameters S)

noncomputable def accuracy {A J C : Type*} [Fintype A] [Fintype J] [DecidableEq C]
    (pick : (C → ℝ) → C) (S : State A J C) (B : Batch A C) : ℝ :=
  (∑ i, if pick (stateLogits S (B.inputs i)) = B.labels i then (1:ℝ) else 0) / B.size

theorem embed_logits {A J C : Type*} [Fintype A] [Fintype J]
    (r : J → ℕ) (hr : ∀ j, 0 < r j) (S : State A J C) (x : A → ℝ) :
    stateLogits (embed r S) x = stateLogits S x :=
  duplicate_logits r hr x (incomingParameters S) (outgoingParameters S) (biasParameters S)

theorem embed_observations {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (r : J → ℕ) (hr : ∀ j, 0 < r j) (S : State A J C) :
    (∀ x, stateLogits (embed r S) x = stateLogits S x) ∧
    (∀ x k, softmax (stateLogits (embed r S) x) k = softmax (stateLogits S x) k) ∧
    (∀ B : Batch A C, evaluationCE (embed r S) B = evaluationCE S B) ∧
    (∀ (pick : (C → ℝ) → C) x, pick (stateLogits (embed r S) x) = pick (stateLogits S x)) ∧
    (∀ (pick : (C → ℝ) → C) B, accuracy pick (embed r S) B = accuracy pick S B) := by
  refine ⟨embed_logits r hr S, ?_, ?_, ?_, ?_⟩
  · intro x k
    rw [embed_logits r hr]
  · intro B
    unfold evaluationCE batchLoss
    congr 1
    apply Finset.sum_congr rfl
    intro i _
    change Project.NeuralGradients.crossEntropy (stateLogits (embed r S) (B.inputs i)) (B.labels i) =
      Project.NeuralGradients.crossEntropy (stateLogits S (B.inputs i)) (B.labels i)
    rw [embed_logits r hr]
  · intro pick x
    rw [embed_logits r hr]
  · intro pick B
    unfold accuracy
    simp only [embed_logits r hr]

/-- Source positive-epsilon conjugacy; the clipping factor is exactly radial
global clipping with the zero convention, and the duplicate uses the weighted norm.
All updates are actual minibatch-mean CE gradients in both independently iterated
state spaces, not a definition of the duplicate trajectory as the embedded one. -/
theorem finite_conjugacy {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] {β₁ β₂ ε : ℝ}
    (hb₁ : 0 < β₁) (hb₁' : β₁ < 1) (hb₂ : 0 < β₂) (hb₂' : β₂ < 1) (hε : 0 < ε)
    (r : J → ℕ) (hr : ∀ j, 0 < r j) (G : ℝ) (_hG : 0 < G)
    (η : ℕ → ℝ) (B : ℕ → Batch A C) (S : State A J C) (hv : NonnegativeVariance S)
    (T : ℕ) (_hη : ∀ t < T, 0 ≤ η t) :
    Function.Injective (embed (A := A) (C := C) r) ∧
    ∀ t ≤ T, trainDuplicate r β₁ β₂ ε η (clipFactor G) B (embed r S) t =
      embed r (train β₁ β₂ ε η (clipFactor G) B S t) := by
  refine ⟨embed_injective r hr, ?_⟩
  exact finite_conjugacy_of_positive_denominators hb₁ hb₁' hb₂ hb₂' r hr ε η (clipFactor G)
    B S hv T (fun t _ => positive_epsilon_denominators hε _ _)

theorem finite_zero_epsilon_extension {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] {β₁ β₂ : ℝ}
    (hb₁ : 0 < β₁) (hb₁' : β₁ < 1) (hb₂ : 0 < β₂) (hb₂' : β₂ < 1)
    (r : J → ℕ) (hr : ∀ j, 0 < r j) (G : ℝ) (_hG : 0 < G)
    (η : ℕ → ℝ) (B : ℕ → Batch A C) (S : State A J C) (hv : NonnegativeVariance S)
    (T : ℕ) (_hη : ∀ t < T, 0 ≤ η t)
    (hd : ∀ t < T, PositiveDenominators β₂ 0 (train β₁ β₂ 0 η (clipFactor G) B S t)
      (clippedGradient (clipFactor G) (rawGradient (B t) (train β₁ β₂ 0 η (clipFactor G) B S t)))) :
    ∀ t ≤ T, trainDuplicate r β₁ β₂ 0 η (clipFactor G) B (embed r S) t =
      embed r (train β₁ β₂ 0 η (clipFactor G) B S t) :=
  finite_conjugacy_of_positive_denominators hb₁ hb₁' hb₂ hb₂' r hr 0 η (clipFactor G) B S hv T hd

/-- Equal logits imply equality for every shared prediction rule, and therefore
for an argmax using any fixed shared tie rule. -/
def SameObservations {A J K C : Type*} [Fintype A] [Fintype J] [Fintype K]
    [Fintype C] [DecidableEq C] (S : State A J C) (S' : State A K C) : Prop :=
  (∀ x, stateLogits S' x = stateLogits S x) ∧
  (∀ x k, softmax (stateLogits S' x) k = softmax (stateLogits S x) k) ∧
  (∀ B : Batch A C, evaluationCE S' B = evaluationCE S B) ∧
  (∀ (pick : (C → ℝ) → C) x, pick (stateLogits S' x) = pick (stateLogits S x)) ∧
  (∀ (pick : (C → ℝ) → C) B, accuracy pick S' B = accuracy pick S B)

/-- Full trajectory theorem for a shared function of the clipping norm. This
includes radial clipping and the implementation's positive norm floor. The only
extra condition for zero epsilon is positivity of the true updated denominators;
positivity for the independently updated expanded network is derived. -/
theorem finite_conjugacy_complete {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] {β₁ β₂ : ℝ}
    (hb₁ : 0 < β₁) (hb₁' : β₁ < 1) (hb₂ : 0 < β₂) (hb₂' : β₂ < 1)
    (r : J → ℕ) (hr : ∀ j, 0 < r j) (ε : ℝ) (η : ℕ → ℝ) (factor : ℝ → ℝ)
    (B : ℕ → Batch A C) (S : State A J C) (hv : NonnegativeVariance S) (T : ℕ)
    (hd : ∀ t < T, PositiveDenominators β₂ ε (train β₁ β₂ ε η factor B S t)
      (clippedGradient factor (rawGradient (B t) (train β₁ β₂ ε η factor B S t)))) :
    Function.Injective (embed (A := A) (C := C) r) ∧
    (∀ t ≤ T,
      trainDuplicate r β₁ β₂ ε η factor B (embed r S) t = embed r (train β₁ β₂ ε η factor B S t) ∧
      SameObservations (train β₁ β₂ ε η factor B S t)
        (trainDuplicate r β₁ β₂ ε η factor B (embed r S) t)) ∧
    (∀ t < T, ModifiedPositiveDenominators r β₂ ε
      (trainDuplicate r β₁ β₂ ε η factor B (embed r S) t)
      (duplicateClippedGradient factor r (rawGradient (B t)
        (trainDuplicate r β₁ β₂ ε η factor B (embed r S) t)))) := by
  have heq := finite_conjugacy_of_positive_denominators hb₁ hb₁' hb₂ hb₂'
    r hr ε η factor B S hv T hd
  refine ⟨embed_injective r hr, ?_, ?_⟩
  · intro t ht
    refine ⟨heq t ht, ?_⟩
    rw [heq t ht]
    exact embed_observations r hr _
  · intro t ht
    rw [heq t ht.le, rawGradient_embed r hr, clipping_embed factor r hr]
    exact embedded_denominators_positive hb₂ hb₂' r hr ε _ _
      (train_variance hb₂.le hb₂'.le β₁ ε η factor B S hv t) (hd t ht)

/-- Full original R04-C2 with positive epsilon: actual minibatch gradients,
weighted global clipping, all inherited state, local ages, arbitrary finite
shared batches/rates, invariant image, and all stated function observations. -/
theorem duplication_conjugacy_full {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] {β₁ β₂ ε : ℝ}
    (hb₁ : 0 < β₁) (hb₁' : β₁ < 1) (hb₂ : 0 < β₂) (hb₂' : β₂ < 1) (hε : 0 < ε)
    (r : J → ℕ) (hr : ∀ j, 0 < r j) (G : ℝ) (_hG : 0 < G)
    (η : ℕ → ℝ) (B : ℕ → Batch A C) (S : State A J C) (hv : NonnegativeVariance S)
    (T : ℕ) (_hη : ∀ t < T, 0 ≤ η t) :
    Function.Injective (embed (A := A) (C := C) r) ∧
    (∀ t ≤ T,
      trainDuplicate r β₁ β₂ ε η (clipFactor G) B (embed r S) t =
        embed r (train β₁ β₂ ε η (clipFactor G) B S t) ∧
      SameObservations (train β₁ β₂ ε η (clipFactor G) B S t)
        (trainDuplicate r β₁ β₂ ε η (clipFactor G) B (embed r S) t)) ∧
    (∀ t < T, ModifiedPositiveDenominators r β₂ ε
      (trainDuplicate r β₁ β₂ ε η (clipFactor G) B (embed r S) t)
      (duplicateClippedGradient (clipFactor G) r (rawGradient (B t)
        (trainDuplicate r β₁ β₂ ε η (clipFactor G) B (embed r S) t)))) :=
  finite_conjugacy_complete hb₁ hb₁' hb₂ hb₂' r hr ε η (clipFactor G) B S hv T
    (fun _ _ => positive_epsilon_denominators hε _ _)

/-- The same actual state and output conclusions hold with the implementation's
shared positive clipping-norm floor. -/
theorem norm_floor_conjugacy {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] {β₁ β₂ ε δ : ℝ}
    (hb₁ : 0 < β₁) (hb₁' : β₁ < 1) (hb₂ : 0 < β₂) (hb₂' : β₂ < 1) (hε : 0 < ε)
    (r : J → ℕ) (hr : ∀ j, 0 < r j) (G : ℝ) (_hG : 0 < G) (_hδ : 0 < δ)
    (η : ℕ → ℝ) (B : ℕ → Batch A C) (S : State A J C) (hv : NonnegativeVariance S)
    (T : ℕ) (_hη : ∀ t < T, 0 ≤ η t) :
    ∀ t ≤ T,
      trainDuplicate r β₁ β₂ ε η (floorClipFactor G δ) B (embed r S) t =
        embed r (train β₁ β₂ ε η (floorClipFactor G δ) B S t) ∧
      SameObservations (train β₁ β₂ ε η (floorClipFactor G δ) B S t)
        (trainDuplicate r β₁ β₂ ε η (floorClipFactor G δ) B (embed r S) t) :=
  (finite_conjugacy_complete hb₁ hb₁' hb₂ hb₂' r hr ε η (floorClipFactor G δ) B S hv T
    (fun _ _ => positive_epsilon_denominators hε _ _)).2.1

/-- Bias corrections are strictly positive at every possible inherited natural
age, without a reachability constraint on the moments. -/
theorem local_bias_correction_positive {β : ℝ} (hb : 0 < β) (hb' : β < 1) (s : Coordinate) :
    0 < 1-β^(s.age+1) := sub_pos.mpr (pow_lt_one₀ hb.le hb' (by omega))

end Project.DuplicationConjugacy
