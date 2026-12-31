import Decision

namespace Feedback

open BatchGap BatchGap.Nested Noisy

variable {d : Nat}

-- Unowned bits can be assigned to block zero. This overcounts hits.
abbrev owner (q : Column d) := outer q

def idle (i : Idx d) : Column d → Bool
  | .address none a f => bit a i ^^ f
  | .address (some _) _ f | .probe _ _ _ f => f

theorem idleReplies (qs : List (Column d)) (u j : Idx d) (b : Bool)
    (miss : u ∉ qs.map owner) :
    replies Nested.read qs u j b = qs.map (idle u) := by
  apply List.map_congr_left
  intro q hq
  have hu : u ≠ outer q := fun eq => miss (List.mem_map.mpr ⟨q,hq,eq.symm⟩)
  cases q with
  | address g a f =>
    cases g with
    | none => rfl
    | some v =>
      change u ≠ v at hu
      simp [Nested.read, field, idle, hu]
  | probe v w t f =>
    change u ≠ v at hu
    simp [Nested.read, idle, hu]

def changeAt (i u : Idx d) : Column d → Nat
  | .address none a _ => if bit a i = bit a u then 0 else 1
  | _ => 0

theorem idleDistance (qs : List (Column d)) (i u : Idx d) :
    distance (qs.map (idle i)) (qs.map (idle u)) = total (changeAt i u) qs := by
  induction qs with
  | nil => rfl
  | cons q qs ih =>
    rw [List.map_cons, List.map_cons, distance, ih, total]
    congr 1
    cases q with
    | probe => simp [idle, changeAt]
    | address g a f =>
      cases g with
      | some => simp [idle, changeAt]
      | none =>
        simp [idle, changeAt]

-- Given a complete prefix, concatenate the already chosen lists.
-- ref can mix active and inactive replies. Its price is the actual
-- distance to the idle output in the original block.
theorem transfer (qs : List (Column d)) (i u j : Idx d) (b : Bool)
    (ref y : List Bool) (len : ref.length = qs.length)
    (miss : u ∉ qs.map owner) (a t : Nat)
    (damage : distance ref (qs.map (idle i)) ≤ a)
    (moves : total (changeAt i u) qs ≤ t) :
    weight ref y ≤ 7^(a+t) * weight (replies Nested.read qs u j b) y := by
  rw [idleReplies qs u j b miss]
  have first := likelihood ref (qs.map (idle i)) y (by simp [len])
  have second := likelihood (qs.map (idle i)) (qs.map (idle u)) y (by simp)
  rw [idleDistance] at second
  have one := Nat.le_trans first (Nat.mul_le_mul_left _ second)
  rw [← Nat.mul_assoc, ← Nat.pow_add] at one
  exact Nat.le_trans one (Nat.mul_le_mul_right _ (Nat.pow_le_pow_right
    (by decide) (Nat.add_le_add damage moves)))

-- One final committed list, with both bits fair and all inner words
-- still possible. Count each fee on every target, hit or missed.
theorem lastList (qs : List (Column d)) (act : List Bool → Bool)
    (u : Idx d) (ids : List (Idx d)) (nd : ids.Nodup) (size : ids.length = 2^d) :
    ids.length * (scale qs * 2^d) ≤ total (Noisy.bill qs act u) ids := by
  let err := fun j => error qs act u j false + error qs act u j true
  have blindCost (j : Idx d) (unused : j ∉ qs.map inner) :
      scale qs * 2^d ≤ err j := by
    have safe : avoids qs u j := by
      intro q hq
      have ne : j ≠ inner q := fun e => unused (List.mem_map.mpr ⟨q,hq,e.symm⟩)
      cases q with
      | address => trivial
      | probe => exact Or.inr ne
    have gap (y : List Bool) :
        loss d (2 * 2^d) (act y) u j false + loss d (2 * 2^d) (act y) u j true = 2 * 2^d := by
      have lo := balance (2 * 2^d) u j false
      have hi := balance (2 * 2^d) u j true
      cases act y <;> simp only [loss, Bool.false_eq_true, ↓reduceIte] at lo hi ⊢ <;> omega
    unfold err error scale
    rw [blind qs u j safe, paired _ _ _ _ gap]
    simp only [replies, List.length_map, Nat.mul_assoc, Nat.le_refl]
  have separate (xs : List (Idx d)) :
      total (Noisy.bill qs act u) xs = xs.length * (scale qs * qs.length) + total err xs := by
    induction xs with
    | nil => simp [total]
    | cons j xs ih =>
      rw [total, ih, total, List.length_cons, Nat.succ_mul]
      unfold Noisy.bill err
      omega
  rw [separate, size, Nat.mul_left_comm (2^d) (scale qs) qs.length, Nat.mul_comm (2^d) qs.length,
    ← Nat.mul_left_comm qs.length (scale qs)]
  have bound := charge ids nd inner qs err (scale qs * 2^d) blindCost
  rwa [size] at bound

#print axioms idleReplies
#print axioms idleDistance
#print axioms transfer
#print axioms lastList

end Feedback
