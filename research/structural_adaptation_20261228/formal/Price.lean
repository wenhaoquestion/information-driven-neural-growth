import Std

/-!
Exact interpolation on the integer grid. Site i is the sample at i + 1.
All costs are per unit, including repeated units. The affine skip is free.
-/
namespace ReLUPrice

abbrev Signal := Nat → Int

def jump (y : Signal) (i : Nat) : Int := y (i+2) - 2 * y (i+1) + y i

abbrev Agrees (a b : Int) : Prop := (0 < a ∧ 0 < b) ∨ (a < 0 ∧ b < 0)

structure Hinge where
  site : Nat
  a : Int
  b : Int
  active : a ≠ 0
  valid : b = 0 ∨ Agrees a b

/-- A signed ReLU with its root on the grid or in the next open gap. -/
def Hinge.eval (h : Hinge) (x : Nat) : Int :=
  let z := (h.a + h.b) * ((x : Int) - (h.site + 1 : Nat)) - h.b
  if 0 < h.a then max 0 z else -(max 0 (-z))

private theorem sampled (h : Hinge) (x : Nat) :
    h.eval x = if x ≤ h.site + 1 then 0
      else (h.a + h.b) * ((x : Int) - (h.site + 1 : Nat)) - h.b := by
  have hv := h.valid
  have ha := h.active
  unfold Agrees at hv
  let t : Int := (x : Int) - (h.site + 1 : Nat)
  by_cases hx : x ≤ h.site + 1
  · have ht : t ≤ 0 := by omega
    by_cases hp : 0 < h.a
    · have := Int.mul_nonpos_of_nonneg_of_nonpos
        (show 0 ≤ h.a + h.b by omega) ht
      dsimp only [t] at this
      simp only [Hinge.eval, ite_eq_left hx, ite_eq_left hp]
      omega
    · have := Int.mul_nonneg (show 0 ≤ -(h.a + h.b) by omega) (show 0 ≤ -t by omega)
      rw [Int.neg_mul_neg] at this
      dsimp only [t] at this
      simp only [Hinge.eval, ite_eq_left hx, ite_eq_right hp]
      omega
  · have ht : 0 ≤ t - 1 := by omega
    by_cases hp : 0 < h.a
    · have := Int.mul_nonneg (show 0 ≤ h.a + h.b by omega) ht
      rw [Int.mul_sub, Int.mul_one] at this
      dsimp only [t] at this
      simp only [Hinge.eval, ite_eq_right hx, ite_eq_left hp]
      omega
    · have := Int.mul_nonneg (show 0 ≤ -(h.a + h.b) by omega) ht
      rw [Int.neg_mul, Int.mul_sub, Int.mul_one] at this
      dsimp only [t] at this
      simp only [Hinge.eval, ite_eq_right hx, ite_eq_right hp]
      omega

/-- Even an off-grid hinge affects at most two adjacent second differences. -/
theorem jump_eval (h : Hinge) (i : Nat) :
    jump h.eval i = if i = h.site then h.a else if i = h.site + 1 then h.b else 0 := by
  simp only [jump, sampled]
  by_cases he : i = h.site
  · subst i
    grind
  by_cases hn : i = h.site + 1
  · subst i
    grind
  grind

def hidden : List Hinge → Signal
  | [], _ => 0
  | h :: hs, x => h.eval x + hidden hs x

def network (r m : Int) (hs : List Hinge) (x : Nat) : Int :=
  r + m * x + hidden hs x

theorem jump_network (r m : Int) (hs : List Hinge) (i : Nat) :
    jump (network r m hs) i = jump (hidden hs) i := by
  simp only [jump, network]
  grind

private theorem jump_cons (h : Hinge) (hs : List Hinge) (i : Nat) :
    jump (hidden (h :: hs)) i = jump h.eval i + jump (hidden hs) i := by
  simp only [jump, hidden]
  omega

structure Tariff where
  grid : Nat → Nat
  gap : Nat → Nat

def Admissible (p : Tariff) : Prop :=
  ∀ i, p.grid i ≤ p.gap i ∧ p.grid (i+1) ≤ p.gap i

def fee (p : Tariff) (h : Hinge) : Nat :=
  if h.b = 0 then p.grid h.site else p.gap h.site

def cost (p : Tariff) : List Hinge → Nat
  | [] => 0
  | h :: hs => fee p h + cost p hs

variable (p : Tariff) (d : Signal)

def single (i : Nat) : Nat := if d i = 0 then 0 else p.grid i

/-- Prefix optimum. Only the last step can cover the last two sites together. -/
def price : Nat → Nat
  | 0 => 0
  | 1 => single p d 0
  | i+2 =>
    let one := price (i+1) + single p d (i+1)
    if Agrees (d i) (d (i+1)) then min one (price i + p.gap i) else one

private theorem step_le (i : Nat) :
    price p d (i+1) ≤ price p d i + single p d i := by
  cases i with
  | zero => simp [price]
  | succ j =>
    rw [price]
    split <;> omega

private theorem increasing (hp : Admissible p) (i : Nat) :
    price p d i ≤ price p d (i+1) := by
  cases i with
  | zero => simp [price]
  | succ j =>
    have hs := step_le p d j
    have hg := (hp j).1
    unfold single at hs
    rw [price.eq_3 p d j]
    split <;> split at hs <;> omega

/-- Increments will serve as prices assigned to sites in the lower bound. -/
def weight (i : Nat) : Nat := price p d (i+1) - price p d i

private theorem weight_grid (i : Nat) : weight p d i ≤ p.grid i := by
  have hs := step_le p d i
  unfold single at hs
  unfold weight
  split at hs <;> omega

private theorem weight_gap (hp : Admissible p) (i : Nat) (ha : Agrees (d i) (d (i+1))) :
    weight p d i + weight p d (i+1) ≤ p.gap i := by
  have h₁ := increasing p d hp i
  have h₂ := increasing p d hp (i+1)
  have h₃ : price p d (i+1+1) ≤ price p d i + p.gap i := by
    rw [price]
    simp only [ite_eq_left ha]
    omega
  unfold weight
  omega

/-- A contribution may claim a site's weight only if it points the right way. -/
private def claim (i : Nat) (z : Int) : Nat :=
  if Agrees (d i) z then weight p d i else 0

private def credit (z : Signal) : Nat → Nat
  | 0 => 0
  | i+1 => credit z i + claim p d i (z i)

private theorem claim_zero (i : Nat) : claim p d i 0 = 0 := by
  simp [claim, Agrees]

private theorem credit_hinge (h : Hinge) (n : Nat) :
    credit p d (jump h.eval) n =
      (if h.site < n then claim p d h.site h.a else 0) +
      (if h.site + 1 < n then claim p d (h.site+1) h.b else 0) := by
  induction n with
  | zero => simp [credit]
  | succ i ih =>
    rw [credit, ih, jump_eval]
    by_cases hs : i = h.site
    · subst i
      simp <;> omega
    by_cases ht : i = h.site + 1
    · subst i
      simp <;> omega
    rw [ite_eq_right hs, ite_eq_right ht, claim_zero]
    have h₁ : h.site < i + 1 ↔ h.site < i := by omega
    have h₂ : h.site + 1 < i + 1 ↔ h.site + 1 < i := by omega
    simp [h₁, h₂]

private theorem hinge_bound (hp : Admissible p) (h : Hinge) (n : Nat) :
    credit p d (jump h.eval) n ≤ fee p h := by
  rw [credit_hinge]
  have hl := weight_grid p d h.site
  have hr := weight_grid p d (h.site+1)
  have hg := hp h.site
  unfold fee
  by_cases hb : h.b = 0
  · rw [ite_eq_left hb, hb, claim_zero]
    simp only [ite_self, Nat.add_zero]
    unfold claim
    split <;> (try split) <;> omega
  · rw [ite_eq_right hb]
    have hv := h.valid.resolve_left hb
    have hsum : claim p d h.site h.a + claim p d (h.site+1) h.b ≤ p.gap h.site := by
      unfold claim
      split <;> split
      · apply weight_gap p d hp
        unfold Agrees at *
        omega
      all_goals omega
    split <;> split <;> omega

private theorem claim_add (i : Nat) (x y : Int) :
    claim p d i (x+y) ≤ claim p d i x + claim p d i y := by
  unfold claim Agrees
  split <;> split <;> split <;> omega

private theorem credit_cons (h : Hinge) (hs : List Hinge) (n : Nat) :
    credit p d (jump (hidden (h :: hs))) n ≤
      credit p d (jump h.eval) n + credit p d (jump (hidden hs)) n := by
  induction n with
  | zero => simp [credit]
  | succ i ih =>
    simp only [credit, jump_cons]
    have := claim_add p d i (jump h.eval i) (jump (hidden hs) i)
    omega

private theorem credit_bound (hp : Admissible p) (hs : List Hinge) (n : Nat) :
    credit p d (jump (hidden hs)) n ≤ cost p hs := by
  induction hs with
  | nil =>
    induction n with
    | zero => simp [credit]
    | succ i ih =>
      rw [credit, show jump (hidden []) i = 0 by simp [jump, hidden], claim_zero]
      omega
  | cons h hs ih =>
    have := credit_cons p d h hs n
    have := hinge_bound p d hp h n
    rw [cost]
    omega

private theorem credit_full (hp : Admissible p) (z : Signal) (n : Nat)
    (hz : ∀ i, i < n → z i = d i) : credit p d z n = price p d n := by
  induction n with
  | zero => simp [credit, price]
  | succ i ih =>
    rw [credit, ih (fun j hj => hz j (by omega)), hz i (by omega)]
    have h₁ := increasing p d hp i
    have h₂ := step_le p d i
    unfold single at h₂
    unfold claim weight Agrees
    split at h₂ <;> split <;> omega

def Interpolates (y : Signal) (n : Nat) (r m : Int) (hs : List Hinge) : Prop :=
  ∀ x, x ≤ n+1 → network r m hs x = y x

/-- Arbitrary overlaps, repeated units and cancellations are allowed. -/
theorem lower (hp : Admissible p) (y : Signal) (n : Nat) (r m : Int)
    (hs : List Hinge) (fit : Interpolates y n r m hs) :
    price p (jump y) n ≤ cost p hs := by
  have hj : ∀ i, i < n → jump (hidden hs) i = jump y i := by
    intro i hi
    rw [← jump_network r m]
    unfold jump
    rw [fit _ (by omega), fit _ (by omega), fit _ (by omega)]
  rw [← credit_full p (jump y) hp _ n hj]
  exact credit_bound p _ hp hs n

/- The reverse inequality constructs an interpolant. Outside the prefix its
second differences vanish, so that the next unit can be added directly. -/
private def Built (n v : Nat) : Prop :=
  ∃ hs, cost p hs = v ∧ ∀ i, jump (hidden hs) i = if i < n then d i else 0

private theorem empty : Built p d 0 0 := by
  exact ⟨[], rfl, by simp [jump, hidden]⟩

private theorem add_one (n v : Nat) (prev : Built p d n v) :
    Built p d (n+1) (v + single p d n) := by
  obtain ⟨hs, hc, hj⟩ := prev
  by_cases hz : d n = 0
  · refine ⟨hs, by simp [hc, single, hz], ?_⟩
    intro i
    rw [hj]
    grind
  · let h : Hinge := ⟨n, d n, 0, hz, Or.inl rfl⟩
    refine ⟨h :: hs, by simp [cost, hc, fee, h, single, hz, Nat.add_comm], ?_⟩
    intro i
    rw [jump_cons, jump_eval, hj]
    dsimp [h]
    grind

private theorem add_pair (n v : Nat) (prev : Built p d n v)
    (ha : Agrees (d n) (d (n+1))) :
    Built p d (n+2) (v + p.gap n) := by
  obtain ⟨hs, hc, hj⟩ := prev
  have hl : d n ≠ 0 := by unfold Agrees at ha; omega
  have hr : d (n+1) ≠ 0 := by unfold Agrees at ha; omega
  let h : Hinge := ⟨n, d n, d (n+1), hl, Or.inr ha⟩
  refine ⟨h :: hs, by simp [cost, hc, fee, h, hr, Nat.add_comm], ?_⟩
  intro i
  rw [jump_cons, jump_eval, hj]
  dsimp [h]
  grind

private theorem build (n : Nat) : Built p d n (price p d n) := by
  suffices ∀ j, Built p d j (price p d j) ∧ Built p d (j+1) (price p d (j+1)) from
    (this n).1
  intro j
  induction j with
  | zero =>
    constructor
    · exact empty p d
    · simpa [price] using add_one p d 0 0 (empty p d)
  | succ i ih =>
    refine ⟨ih.2, ?_⟩
    have hs := add_one p d (i+1) _ ih.2
    rw [price.eq_3 p d i]
    split
    · next ha =>
      rw [Nat.min_def]
      split
      · exact hs
      · exact add_pair p d i _ ih.1 ha
    · exact hs

private theorem hidden_start (hs : List Hinge) (x : Nat) (hx : x ≤ 1) :
    hidden hs x = 0 := by
  induction hs with
  | nil => rfl
  | cons h hs ih =>
    rw [hidden, sampled, ite_eq_left (show x ≤ h.site + 1 by omega), ih]
    rfl

private theorem from_jumps (y : Signal) (n : Nat) (hs : List Hinge)
    (hj : ∀ i, i < n → jump (hidden hs) i = jump y i) :
    Interpolates y n (y 0) (y 1 - y 0) hs := by
  let z := network (y 0) (y 1 - y 0) hs
  have h0 : z 0 = y 0 := by simp [z, network, hidden_start hs 0 (by decide)]
  have h1 : z 1 = y 1 := by
    simp [z, network, hidden_start hs 1 (by decide)]
    omega
  have steps : ∀ i, i ≤ n → z i = y i ∧ z (i+1) = y (i+1) := by
    intro i
    induction i with
    | zero => exact fun _ => ⟨h0, h1⟩
    | succ i ih =>
      intro hi
      obtain ⟨e₀, e₁⟩ := ih (by omega)
      refine ⟨e₁, ?_⟩
      have hz : jump z i = jump y i :=
        (jump_network _ _ _ i).trans (hj i hi)
      unfold jump at hz
      rw [e₀, e₁] at hz
      change z (i+2) = y (i+2)
      omega
  intro x hx
  cases x with
  | zero => exact h0
  | succ i => exact (steps i (by omega)).2

/-- The prefix recurrence always has a realizing network, even for bad tariffs. -/
theorem attain (y : Signal) (n : Nat) :
    ∃ hs, Interpolates y n (y 0) (y 1 - y 0) hs ∧ cost p hs = price p (jump y) n := by
  obtain ⟨hs, hc, hj⟩ := build p (jump y) n
  exact ⟨hs, from_jumps y n hs (fun i hi => by rw [hj, ite_eq_left hi]), hc⟩

/-- Exact decision for every nonnegative integer budget and all n+2 labels, including n = 0. -/
theorem affordable (hp : Admissible p) (y : Signal) (n budget : Nat) :
    (∃ r m hs, Interpolates y n r m hs ∧ cost p hs ≤ budget) ↔
      price p (jump y) n ≤ budget := by
  constructor
  · rintro ⟨r, m, hs, fit, paid⟩
    exact Nat.le_trans (lower p hp y n r m hs fit) paid
  · intro ok
    obtain ⟨hs, fit, hc⟩ := attain p y n
    exact ⟨_, _, hs, fit, hc ▸ ok⟩

end ReLUPrice

#print axioms ReLUPrice.jump_eval
#print axioms ReLUPrice.lower
#print axioms ReLUPrice.attain
#print axioms ReLUPrice.affordable
