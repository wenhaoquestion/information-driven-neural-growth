import Shared

namespace Grouped

open BatchGap BatchGap.Nested Noisy Feedback
variable {d : Nat}

-- Keep the gated address replies but suppress all probe hits.
def blank (u x : Idx d) : Column d → Bool
  | .address g p f => field g p u x ^^ f
  | .probe _ _ _ f => f

theorem missedTarget (qs : List (Column d)) (u z : Idx d) (b : Bool)
    (high : d + 2 ≤ z.val) (miss : z ∉ qs.map inner) :
    replies Nested.read qs u z b = qs.map (blank u z) := by
  apply List.map_congr_left
  intro q hq
  have neq : z ≠ inner q := fun h => miss (List.mem_map.mpr ⟨q,hq,h.symm⟩)
  cases q with
  | address => rfl
  | probe i j t f => exact tailProbe i j u z t f b high (Or.inr neq)

theorem difference (qs : List (Column d)) (u x z : Idx d) :
    distance (qs.map (blank u x)) (qs.map (blank u z)) = total (delta u x z) qs := by
  induction qs with
  | nil => rfl
  | cons q qs ih =>
    rw [List.map_cons, List.map_cons, distance, ih, total]
    congr 1
    cases q with
    | probe => simp [blank, delta]
    | address g p f =>
      cases g with
      | none => simp [blank, field, delta]
      | some i =>
        by_cases h : u = i <;> by_cases e : bit p x = bit p z <;>
          simp [blank, field, delta, h, e]

-- The observed answers are fixed during every change. A later
-- interval can use fewer changes by starting at a later waypoint.
def toll (qs : List (Column d)) (u : Idx d) (x : Idx d) : List (Idx d) → Idx d → Nat
  | [], z => total (delta u x z) qs
  | y :: ys, z => total (delta u x y) qs + toll qs u y ys z

theorem via (qs : List (Column d)) (obs : List Bool) (u x z : Idx d)
    (steps : List (Idx d)) :
    weight (qs.map (blank u x)) obs ≤
      7^toll qs u x steps z * weight (qs.map (blank u z)) obs := by
  have step (a b : Idx d) :
      weight (qs.map (blank u a)) obs ≤
        7^total (delta u a b) qs * weight (qs.map (blank u b)) obs := by
    have h := likelihood (qs.map (blank u a)) (qs.map (blank u b)) obs (by simp)
    rwa [difference] at h
  induction steps generalizing x with
  | nil => exact step x z
  | cons y ys ih =>
    rw [toll, Nat.pow_add, Nat.mul_assoc]
    exact Nat.le_trans (step x y) (Nat.mul_le_mul_left _ (ih y))

structure Interval (d : Nat) (u z : Idx d) where
  qs : List (Column d)
  obs : List Bool
  start : Idx d
  steps : List (Idx d)
  length : obs.length = qs.length
  miss : z ∉ qs.map inner

variable {u z : Idx d}

def refMass : List (Interval d u z) → Nat
  | [] => 1
  | h :: hs => weight (h.qs.map (blank u h.start)) h.obs * refMass hs

def realMass (b : Bool) : List (Interval d u z) → Nat
  | [] => 1
  | h :: hs => weight (replies Nested.read h.qs u z b) h.obs * realMass b hs

def paidChanges (h : Interval d u z) := toll h.qs u h.start h.steps z

theorem compareMass (hs : List (Interval d u z)) (high : d + 2 ≤ z.val) (b : Bool) :
    refMass hs ≤ 7^(total paidChanges hs) * realMass b hs := by
  induction hs with
  | nil => simp [refMass, realMass, total]
  | cons h hs ih =>
    rw [refMass, realMass, missedTarget _ _ _ _ high h.miss,
      total, Nat.pow_add, Nat.mul_mul_mul_comm]
    exact Nat.mul_le_mul (via h.qs h.obs u h.start z h.steps) ih

-- The two hypotheses charge opposite decisions on the same full
-- transcript. The factor 2 clears the fair action-bit denominator.
theorem chargeAction (hs : List (Interval d u z)) (high : d + 2 ≤ z.val)
    (act : Bool) :
    refMass hs * (2 * 2^d) ≤ 7^(total paidChanges hs) *
      (realMass false hs * loss d (2 * 2^d) act u z false +
       realMass true hs * loss d (2 * 2^d) act u z true) := by
  have a := balance (2 * 2^d) u z false
  have b := balance (2 * 2^d) u z true
  have sum : loss d (2 * 2^d) act u z false + loss d (2 * 2^d) act u z true = 2 * 2^d := by
    cases act <;> simp only [loss, Bool.false_eq_true, ↓reduceIte] at a b ⊢ <;> omega
  calc
    _ = refMass hs * (loss d (2 * 2^d) act u z false + loss d (2 * 2^d) act u z true) :=
      congrArg (refMass hs * ·) sum.symm
    _ ≤ _ := by
      rw [Nat.mul_add, Nat.mul_add (7^_), ← Nat.mul_assoc, ← Nat.mul_assoc (7^_)]
      exact Nat.add_le_add (Nat.mul_le_mul_right _ (compareMass hs high false))
        (Nat.mul_le_mul_right _ (compareMass hs high true))

#print axioms missedTarget
#print axioms difference
#print axioms via
#print axioms compareMass
#print axioms chargeAction

end Grouped
