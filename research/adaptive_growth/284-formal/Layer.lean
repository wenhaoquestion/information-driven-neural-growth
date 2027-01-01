import Neighbors
import Contacts

namespace Intermediate

open BatchGap BatchGap.Nested Noisy Seven Membership
variable {d m : Nat}

abbrev Site (m d : Nat) := Fin m × Idx d
abbrev Purchase (m d : Nat) := Fin m × Column d

-- An occurrence can activate only one (row, block) site.
def changes (q : Purchase m d) (a : Site m d) (w : Idx d) :=
  if q.1 = a.1 then activation a.2 w q.2 else 0

theorem projected (qs : List (Purchase m d)) (a : Site m d) (w : Idx d) :
    total (fun q => changes q a w) qs =
      distance ((project a.1 qs).map (Feedback.idle a.2))
        ((project a.1 qs).map (Grouped.blank a.2 w)) := by
  rw [exactDistance]
  induction qs with
  | nil => rfl
  | cons q qs ih =>
    by_cases h : q.1 = a.1 <;> simp [project, total, changes, h] at ih ⊢ <;> omega

private theorem nonePaid {α : Type} (xs : List α) :
    total (fun _ => 0) xs = 0 := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [total, ih]

private theorem unique (sites : List (Site m d)) (nd : sites.Nodup)
    (a : Site m d) (n : Nat) :
    total (fun b => if a = b then n else 0) sites ≤ n := by
  induction sites with
  | nil => simp [total]
  | cons b bs ih =>
    obtain ⟨fresh, rest⟩ := List.nodup_cons.mp nd
    by_cases h : a = b
    · subst a
      have absent (ys : List (Site m d)) (miss : b ∉ ys) :
          total (fun y => if b = y then n else 0) ys = 0 := by
        induction ys with
        | nil => rfl
        | cons y ys recStep =>
          simp only [List.mem_cons, not_or] at miss
          simp [total, miss.1, recStep miss.2]
      simp [total, absent bs fresh]
    · simpa [total, h] using ih rest

def count (sites : List (Site m d)) (xs : List (Idx d)) (q : Purchase m d) :=
  total (fun a => total (fun w => changes q a w) xs) sites

-- L positions, k ones per word, with a regular incidence upper
-- bound. This allows a growing layer and any subset of sites.
theorem incidence (sites : List (Site m d)) (nd : sites.Nodup)
    (xs : List (Idx d)) (L k : Nat)
    (freq : ∀ p : Fin d, L * total (fun x => if bit p x then 1 else 0) xs ≤ k*xs.length)
    (q : Purchase m d) : L * count sites xs q ≤ k*xs.length := by
  obtain ⟨i, col⟩ := q
  unfold count
  cases col with
  | probe => simp [changes, activation, nonePaid]
  | address g p f =>
    cases g with
    | none => simp [changes, activation, nonePaid]
    | some u =>
      let n := total (fun x => if bit p x then 1 else 0) xs
      have eq : (fun a : Site m d =>
          total (fun w => changes (i, .address (some u) p f) a w) xs) =
          (fun a => if (i,u) = a then n else 0) := by
        funext a
        obtain ⟨j,v⟩ := a
        by_cases h : i = j
        · subst i
          by_cases t : v = u
          · simp [changes, activation, t, n]
          · simp [changes, activation, t, Ne.symm t, nonePaid]
        · simp [changes, h, nonePaid]
      rw [eq]
      exact Nat.le_trans (Nat.mul_le_mul_left L (unique sites nd (i,u) n)) (freq p)

theorem speculative (sites : List (Site m d)) (nd : sites.Nodup)
    (xs : List (Idx d)) (L k : Nat)
    (freq : ∀ p : Fin d, L * total (fun x => if bit p x then 1 else 0) xs ≤ k*xs.length)
    (qs : List (Purchase m d)) :
    L * total (count sites xs) qs ≤ qs.length * (k*xs.length) := by
  induction qs with
  | nil => simp [total]
  | cons q qs ih =>
    rw [total, Nat.mul_add, List.length_cons, Nat.succ_mul, Nat.add_comm]
    exact Nat.add_le_add ih (incidence sites nd xs L k freq q)

#print axioms projected
#print axioms incidence
#print axioms speculative

end Intermediate
