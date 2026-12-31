import Layer

namespace Feedback

open BatchGap BatchGap.Nested Noisy
variable {d : Nat}

private theorem addTotal {I : Type} (xs : List I) (f g : I → Nat) :
    total (fun u => f u + g u) xs = total f xs + total g xs := by
  induction xs with
  | nil => simp [total]
  | cons u xs ih =>
    rw [total, ih, total, total]
    omega

-- Each bit position appears in the same fraction k/d of the
-- differences to a complete layer of Hamming radius k.
def balanced (i : Idx d) (ids : List (Idx d)) (k : Nat) : Prop :=
  ∀ a : Fin d, d * total (fun u => if bit a i = bit a u then 0 else 1) ids ≤
    k * ids.length

theorem incidence (i : Idx d) (ids : List (Idx d)) (k X : Nat)
    (pos : 0 < d) (symm : balanced i ids k)
    (qs : List (Column d)) (fees : qs.length ≤ d*X) :
    total (fun u => total (changeAt i u) qs) ids ≤ ids.length * (k*X) := by
  have per (q : Column d) :
      d * total (fun u => changeAt i u q) ids ≤ k * ids.length := by
    have zeros : total (fun _ => 0) ids = 0 := by
      clear symm
      induction ids with
      | nil => rfl
      | cons u xs ih => simp [total, ih]
    cases q with
    | probe => simp [changeAt, zeros]
    | address g a f =>
      cases g with
      | none => exact symm a
      | some => simp [changeAt, zeros]
  have all (xs : List (Column d)) :
      d * total (fun u => total (changeAt i u) xs) ids ≤ xs.length * (k * ids.length) := by
    induction xs with
    | nil =>
      simp only [total, List.length_nil, Nat.zero_mul, Nat.le_zero]
      clear symm per
      induction ids with
      | nil => simp [total]
      | cons u xs ih => simpa [total] using ih
    | cons q xs ih =>
      simp only [total, List.length_cons, Nat.succ_mul]
      rw [addTotal, Nat.mul_add, Nat.add_comm _ (k * ids.length)]
      exact Nat.add_le_add (per q) ih
  apply Nat.le_of_mul_le_mul_left _ pos
  have bound := Nat.le_trans (all qs) (Nat.mul_le_mul_right (k * ids.length) fees)
  simpa only [Nat.mul_assoc, Nat.mul_left_comm, Nat.mul_comm] using bound

-- The disjunction is at a fixed history before batch four is answered.
-- Either the paid fourth list is large on the near layer, or there is
-- substantial likelihood on far blocks untouched through that list.
theorem fork (qs next : List (Column d)) (i : Idx d)
    (near far : List (Idx d)) (ref y : List Bool) (k X : Nat)
    (dp : 0 < d) (xp : 0 < X) (kp : 0 < k)
    (len : ref.length = qs.length)
    (damage : distance ref (qs.map (idle i)) ≤ 2*X)
    (fees : qs.length ≤ d*X)
    (nn : near.Nodup) (nf : far.Nodup)
    (roomN : 4*(d*X) ≤ near.length) (roomF : 8*(d*X) ≤ far.length)
    (bn : balanced i near 2) (bf : balanced i far k) :
    far.length * (weight ref y * near.length) ≤
      16 * (7^(2*X + 4*(2*X)) * (next.length * total (surviving qs [] y) near)) ∨
    weight ref y * far.length ≤
      2 * (7^(2*X + 4*(k*X)) * total (surviving qs next y) far) := by
  by_cases big : far.length ≤ 8 * next.length
  · left
    have cap := layerMass qs [] i near ref y (2*X) (2*X) len damage nn
      (by simp; omega) (by omega) (incidence i near 2 X dp bn qs fees)
    have prod := Nat.mul_le_mul big cap
    rw [Nat.mul_mul_mul_comm, Nat.mul_left_comm next.length] at prod
    exact prod
  · right
    apply layerMass qs next i far ref y (2*X) (k*X) len damage nf
    · rw [List.length_append]
      omega
    · exact Nat.mul_pos kp xp
    · exact incidence i far k X dp bf qs fees

#print axioms incidence
#print axioms fork

end Feedback
