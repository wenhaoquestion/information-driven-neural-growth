import Project.GaugeTranslationGradient

set_option autoImplicit false

namespace Project.GaugeTranslationAdam
open Project.DuplicationConjugacy Project.GaugeTranslationBasic Project.GaugeTranslationGradient

/-- The only translated coordinate field is its parameter. -/
theorem shifted_optimizer_fields (a : ℝ) (s : Coordinate) :
    (shiftCoordinate a s).first = s.first ∧
    (shiftCoordinate a s).second = s.second ∧
    (shiftCoordinate a s).age = s.age := ⟨rfl, rfl, rfl⟩

theorem nextFirst_shift (β q a : ℝ) (s : Coordinate) :
    nextFirst β q (shiftCoordinate a s) = nextFirst β q s := rfl

theorem nextSecond_shift (β q a : ℝ) (s : Coordinate) :
    nextSecond β q (shiftCoordinate a s) = nextSecond β q s := rfl

theorem denominator_shift (β ε q a : ℝ) (s : Coordinate) :
    denominator β ε q (shiftCoordinate a s) = denominator β ε q s := rfl

/-- This is the ordinary Adam step; no assumption about sums of updates occurs. -/
theorem coordinateStep_shift (β₁ β₂ ε η q a : ℝ) (s : Coordinate) :
    coordinateStep β₁ β₂ ε η q (shiftCoordinate a s) =
      shiftCoordinate a (coordinateStep β₁ β₂ ε η q s) := by
  apply Coordinate.ext
  · simp only [coordinateStep, shiftCoordinate, nextFirst, denominator, nextSecond]
    ring
  · rfl
  · rfl
  · rfl

theorem applyGradient_translate {A J C : Type*} (β₁ β₂ ε η : ℝ)
    (a : J → ℝ) (S : State A J C) (q : Gradient A J C) :
    applyGradient β₁ β₂ ε η (translate a S) q =
      translate a (applyGradient β₁ β₂ ε η S q) := by
  apply State.ext
  · rfl
  · funext j k
    exact coordinateStep_shift β₁ β₂ ε η (q.outgoing j k) (a j) (S.outgoing j k)
  · rfl
  · rfl

/-- Natural coordinate ages are bounded by the shared global update clock. -/
def ValidAges {A J C : Type*} (S : State A J C) : Prop :=
  (∀ j i, (S.incoming j i).age ≤ S.clock) ∧
  (∀ j k, (S.outgoing j k).age ≤ S.clock) ∧
  (∀ k, (S.bias k).age ≤ S.clock)

theorem translate_valid_ages {A J C : Type*} (a : J → ℝ) (S : State A J C) :
    ValidAges (translate a S) ↔ ValidAges S := Iff.rfl

theorem translate_variance {A J C : Type*} (a : J → ℝ) (S : State A J C) :
    NonnegativeVariance (translate a S) ↔ NonnegativeVariance S := Iff.rfl

theorem applyGradient_valid_ages {A J C : Type*} (β₁ β₂ ε η : ℝ)
    (S : State A J C) (q : Gradient A J C) (h : ValidAges S) :
    ValidAges (applyGradient β₁ β₂ ε η S q) := by
  exact ⟨fun j i => Nat.add_le_add_right (h.1 j i) 1,
    fun j k => Nat.add_le_add_right (h.2.1 j k) 1,
    fun k => Nat.add_le_add_right (h.2.2 k) 1⟩

theorem bias_correction_positive {β : ℝ} (hβ : 0 ≤ β) (hβ' : β < 1)
    (s : Coordinate) : 0 < 1 - β ^ (s.age + 1) :=
  sub_pos.mpr (pow_lt_one₀ hβ hβ' (by omega))

/-- Both bias corrections and the square-root argument are valid over the reals. -/
theorem coordinate_real_domain {β₁ β₂ ε : ℝ}
    (hβ₁ : 0 ≤ β₁) (hβ₁' : β₁ < 1) (hβ₂ : 0 ≤ β₂) (hβ₂' : β₂ < 1)
    (hε : 0 < ε) (q : ℝ) (s : Coordinate) (hv : 0 ≤ s.second) :
    0 < 1 - β₁ ^ (s.age + 1) ∧
    0 < 1 - β₂ ^ (s.age + 1) ∧
    0 ≤ nextSecond β₂ q s / (1 - β₂ ^ (s.age + 1)) ∧
    0 < denominator β₂ ε q s := by
  have hc₁ := bias_correction_positive hβ₁ hβ₁' s
  have hc₂ := bias_correction_positive hβ₂ hβ₂' s
  exact ⟨hc₁, hc₂,
    div_nonneg (nextSecond_nonnegative hβ₂ hβ₂'.le q s hv) hc₂.le,
    denominator_positive hε q s⟩

theorem train_clock {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (β₁ β₂ ε : ℝ) (η : ℕ → ℝ)
    (factor : ℝ → ℝ) (B : ℕ → Batch A C) (S : State A J C) (t : ℕ) :
    (train β₁ β₂ ε η factor B S t).clock = S.clock + t := by
  induction t with
  | zero => rfl
  | succ t ih =>
    change (train β₁ β₂ ε η factor B S t).clock + 1 = S.clock + (t + 1)
    rw [ih, Nat.add_assoc]

theorem train_valid_ages {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (β₁ β₂ ε : ℝ) (η : ℕ → ℝ)
    (factor : ℝ → ℝ) (B : ℕ → Batch A C) (S : State A J C)
    (h : ValidAges S) (t : ℕ) : ValidAges (train β₁ β₂ ε η factor B S t) := by
  induction t with
  | zero => exact h
  | succ t ih => exact applyGradient_valid_ages β₁ β₂ ε (η t) _ _ ih

/-- Every prefix of a source-admissible horizon stays inside the same counter bound. -/
theorem train_counter_bound {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (β₁ β₂ ε : ℝ) (η : ℕ → ℝ)
    (factor : ℝ → ℝ) (B : ℕ → Batch A C) (S : State A J C)
    (K t limit : ℕ) (hK : S.clock + K ≤ limit) (ht : t ≤ K) :
    (train β₁ β₂ ε η factor B S t).clock ≤ limit := by
  rw [train_clock]
  exact le_trans (Nat.add_le_add_left ht _) hK

/-- The source norm floor gives a strictly positive divisor, even at zero norm. -/
theorem floor_clipping_domain (G δ N : ℝ) (hG : 0 < G) (hδ : 0 < δ) :
    0 < max N δ ∧ 0 < floorClipFactor G δ N ∧ floorClipFactor G δ N ≤ 1 := by
  have hm : 0 < max N δ := lt_of_lt_of_le hδ (le_max_right N δ)
  exact ⟨hm, lt_min (by norm_num) (div_pos hG hm), min_le_left _ _⟩

/-- The full coordinate update is well defined at each finite time. -/
theorem train_step_domain {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] {β₂ ε : ℝ} (hβ₂ : 0 ≤ β₂) (hβ₂' : β₂ ≤ 1)
    (hε : 0 < ε) (β₁ : ℝ) (η : ℕ → ℝ) (factor : ℝ → ℝ)
    (B : ℕ → Batch A C) (S : State A J C) (hv : NonnegativeVariance S)
    (ha : ValidAges S) (t : ℕ) :
    NonnegativeVariance (train β₁ β₂ ε η factor B S t) ∧
    ValidAges (train β₁ β₂ ε η factor B S t) ∧
    PositiveDenominators β₂ ε (train β₁ β₂ ε η factor B S t)
      (clippedGradient factor (rawGradient (B t) (train β₁ β₂ ε η factor B S t))) := by
  exact ⟨train_variance hβ₂ hβ₂' β₁ ε η factor B S hv t,
    train_valid_ages β₁ β₂ ε η factor B S ha t,
    positive_epsilon_denominators hε _ _⟩

/-- Both sides execute the actual full-gradient, clipping and ordinary Adam update. -/
theorem update_translate {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (β₁ β₂ ε η : ℝ) (factor : ℝ → ℝ)
    (a : J → ℝ) (B : Batch A C) (S : State A J C) :
    update β₁ β₂ ε η factor B (translate a S) =
      translate a (update β₁ β₂ ε η factor B S) := by
  unfold update
  rw [clippedGradient_translate]
  exact applyGradient_translate β₁ β₂ ε η a S _

/-- Independently iterated ordinary updates commute over every prescribed finite prefix. -/
theorem train_translate {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (β₁ β₂ ε : ℝ) (η : ℕ → ℝ)
    (factor : ℝ → ℝ) (a : J → ℝ) (B : ℕ → Batch A C)
    (S : State A J C) (t : ℕ) :
    train β₁ β₂ ε η factor B (translate a S) t =
      translate a (train β₁ β₂ ε η factor B S t) := by
  induction t with
  | zero => rfl
  | succ t ih =>
    simp only [train]
    rw [ih, update_translate]

/-- Every subsequent minibatch also has identical full raw gradients. -/
theorem trained_rawGradient_equal {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (β₁ β₂ ε : ℝ) (η : ℕ → ℝ)
    (factor : ℝ → ℝ) (a : J → ℝ) (B : ℕ → Batch A C)
    (S : State A J C) (t : ℕ) (E : Batch A C) :
    rawGradient E (train β₁ β₂ ε η factor B (translate a S) t) =
      rawGradient E (train β₁ β₂ ε η factor B S t) := by
  rw [train_translate, rawGradient_translate]

end Project.GaugeTranslationAdam
