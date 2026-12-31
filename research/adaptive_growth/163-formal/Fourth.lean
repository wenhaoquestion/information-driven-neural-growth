import Transfer

namespace Synchronized

open BatchGap BatchGap.Nested Noisy Feedback
variable {d m : Nat}

-- The fifth projection can be different for different choices of focus
-- and fourth replies. For fixed other randomness it must be the same
-- across the still hidden alternatives for the focus.
theorem coverage (alts : List (Idx d)) (nd : alts.Nodup) (qs : List (Column d)) :
    alts.length ≤ qs.length +
      total (fun u => if u ∈ qs.map owner then 0 else 1) alts := by
  simpa using charge alts nd owner qs
    (fun u => if u ∈ qs.map owner then 0 else 1) 1 (by
      intro u miss
      simp [miss])

private theorem once (xs : List (Fin m)) (nd : xs.Nodup) (j : Fin m)
    (f : Fin m → Nat) (C : Nat) (cap : ∀ i ∈ xs, f i ≤ C) :
    total (fun i => if j = i then f i else 0) xs ≤ C := by
  induction xs with
  | nil => simp [total]
  | cons i is ih =>
    obtain ⟨fresh,rest⟩ := List.nodup_cons.mp nd
    by_cases h : j = i
    · subst j
      have absent (ys : List (Fin m)) (miss : i ∉ ys) :
          total (fun k => if i = k then f k else 0) ys = 0 := by
        induction ys with
        | nil => rfl
        | cons k ks hy =>
          simp only [List.mem_cons, not_or] at miss
          simp [total, miss.1, hy miss.2]
      simpa [total, absent is fresh] using cap i (by simp)
    · simpa [total, h] using ih rest (fun k hk => cap k (by simp [hk]))

-- Sum over all possible distinguished edits AND all their block
-- alternatives. Each occurrence of a global fourth read counts for
-- just one edit. It is charged for each changed block of that edit.
def moves (xs : List (Fin m)) (base : Fin m → Idx d)
    (alts : Fin m → List (Idx d)) (q : Fin m × Column d) :=
  total (fun i => if q.1 = i then
    total (fun u => changeAt (base i) u q.2) (alts i) else 0) xs

theorem fourth (xs : List (Fin m)) (nd : xs.Nodup) (base : Fin m → Idx d)
    (alts : Fin m → List (Idx d)) (N : Nat)
    (balanced : ∀ i ∈ xs, ∀ p : Fin d,
      d * total (fun u => if bit p (base i) = bit p u then 0 else 1) (alts i) ≤ 3*N)
    (qs : List (Fin m × Column d)) (K : Nat) (cap : qs.length ≤ K) :
    d * total (moves xs base alts) qs ≤ K * (3*N) := by
  have per (q : Fin m × Column d) : d * moves xs base alts q ≤ 3*N := by
    let f := fun i => total (fun u => changeAt (base i) u q.2) (alts i)
    have pull (ys : List (Fin m)) :
        d * total (fun i => if q.1 = i then f i else 0) ys =
        total (fun i => if q.1 = i then d * f i else 0) ys := by
      induction ys with
      | nil => simp [total]
      | cons i is ih =>
        rw [total, Nat.mul_add, ih, total]
        split <;> simp
    unfold moves
    rw [pull xs]
    apply once xs nd q.1 (fun i => d * f i)
    intro i hi
    have zeros (us : List (Idx d)) : total (fun _ => 0) us = 0 := by
      induction us with
      | nil => rfl
      | cons u us ih => simp [total, ih]
    unfold f
    cases q.2 with
    | probe => simp [changeAt, zeros]
    | address g p a =>
      cases g with
      | none => exact balanced i hi p
      | some => simp [changeAt, zeros]
  have all (ys : List (Fin m × Column d)) :
      d * total (moves xs base alts) ys ≤ ys.length * (3*N) := by
    induction ys with
    | nil => simp [total]
    | cons q ys ih =>
      rw [total, Nat.mul_add, List.length_cons, Nat.succ_mul, Nat.add_comm]
      exact Nat.add_le_add ih (per q)
  exact Nat.le_trans (all qs) (Nat.mul_le_mul_right _ cap)

#print axioms coverage
#print axioms fourth

end Synchronized
