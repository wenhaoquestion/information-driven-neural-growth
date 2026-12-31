import Transfer

namespace Feedback
open BatchGap BatchGap.Nested Noisy

variable {I : Type}

-- At most one fourth of the candidates may be named by the lists,
-- and at most one fourth can exceed four times the average budget.
def keep (seen : List I) [DecidableEq I] (move : I → Nat) (L : Nat) (u : I) :=
  if u ∉ seen ∧ move u ≤ 4*L then 1 else 0

private theorem expand (ids : List I) (f g : I → Nat) (r : Nat) :
    total (fun u => r * f u + g u) ids = r * total f ids + total g ids := by
  induction ids with
  | nil => simp [total]
  | cons u xs ih =>
    rw [total, ih, total, total, Nat.mul_add]
    omega

theorem half [DecidableEq I] (ids seen : List I) (nd : ids.Nodup)
    (few : 4 * seen.length ≤ ids.length)
    (move : I → Nat) (L : Nat) (pos : 0 < L)
    (inc : total move ids ≤ ids.length * L) :
    ids.length ≤ 2 * total (keep seen move L) ids := by
  let f := keep seen move L
  have localCost (u : I) (hu : u ∉ seen.map id) : 4*L ≤ 4*L * f u + move u := by
    have h : u ∉ seen := by simpa using hu
    unfold f keep
    split
    · simp
    · next hx =>
      have high : ¬ move u ≤ 4*L := fun le => hx ⟨h,le⟩
      omega
  have hit := charge ids nd id seen (fun u => 4*L * f u + move u) (4*L) localCost
  rw [expand, Nat.mul_left_comm ids.length, Nat.mul_left_comm seen.length,
    Nat.mul_comm (4*L), Nat.mul_left_comm (total f ids)] at hit
  have seenFee := Nat.mul_le_mul_right L few
  rw [Nat.mul_assoc] at seenFee
  change ids.length ≤ 2 * total f ids
  apply Nat.le_of_mul_le_mul_right _ pos
  rw [Nat.mul_assoc]
  omega

variable {d : Nat}

-- The prefix likelihood on blocks untouched by both the prefix and
-- any extra committed list. It is common to every inner word and bit.
def surviving (qs extra : List (Column d)) (y : List Bool) (u : Idx d) : Nat :=
  if u ∈ (qs ++ extra).map owner then 0 else weight (qs.map (idle u)) y

theorem realWeight (qs extra : List (Column d)) (y : List Bool)
    (u j : Idx d) (b : Bool) (miss : u ∉ (qs ++ extra).map owner) :
    surviving qs extra y u = weight (replies Nested.read qs u j b) y := by
  have left : u ∉ qs.map owner := by rw [List.map_append] at miss; exact fun p => miss (List.mem_append_left _ p)
  simp only [surviving, miss, ↓reduceIte, idleReplies qs u j b left]

-- Multiply before summing. This keeps the reference probability intact
-- even when it is exponentially small.
private theorem sumLe (xs : List I) (f g : I → Nat) (s t : Nat)
    (one : ∀ i, s * f i ≤ t * g i) :
    s * total f xs ≤ t * total g xs := by
  induction xs with
  | nil => simp [total]
  | cons u xs ih =>
    rw [total, total, Nat.mul_add, Nat.mul_add]
    exact Nat.add_le_add (one u) ih

theorem layerMass (qs extra : List (Column d)) (i : Idx d) (ids : List (Idx d))
    (ref y : List Bool) (a L : Nat) (len : ref.length = qs.length)
    (damage : distance ref (qs.map (idle i)) ≤ a)
    (nd : ids.Nodup) (few : 4 * (qs ++ extra).length ≤ ids.length) (pos : 0 < L)
    (inc : total (fun u => total (changeAt i u) qs) ids ≤ ids.length * L) :
    weight ref y * ids.length ≤
      2 * (7^(a+4*L) * total (surviving qs extra y) ids) := by
  let seen := (qs ++ extra).map owner
  let move := fun u => total (changeAt i u) qs
  have many := half ids seen nd (by simpa [seen] using few) move L pos inc
  have per (u : Idx d) :
      weight ref y * keep seen move L u ≤ 7^(a+4*L) * surviving qs extra y u := by
    unfold keep
    split
    · next h =>
      have left : u ∉ qs.map owner := by
        have clean := h.1
        unfold seen at clean
        rw [List.map_append] at clean
        exact fun p => clean (List.mem_append_left _ p)
      rw [Nat.mul_one, realWeight qs extra y u (zero d) false h.1]
      exact transfer qs i u (zero d) false ref y len left a (4*L) damage h.2
    · simp
  have cap := sumLe ids (keep seen move L) (surviving qs extra y) _ _ per
  have step := Nat.mul_le_mul_left (weight ref y) many
  rw [Nat.mul_left_comm] at step
  exact Nat.le_trans step (Nat.mul_le_mul_left _ cap)

#print axioms half
#print axioms realWeight
#print axioms layerMass

end Feedback
