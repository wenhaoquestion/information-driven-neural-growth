import Batches

namespace Stored
open BatchGap

variable {I Q : Type}

def grid (ids : List I) (f : I → I → Nat) :=
  total (fun i => total (f i) ids) ids

theorem sumAdd (xs : List I) (f g : I → Nat) :
    total (fun i => f i + g i) xs = total f xs + total g xs := by
  induction xs with
  | nil => rfl
  | cons i xs ih => simp only [total, ih]; omega

theorem gridAdd (ids : List I) (f g : I → I → Nat) :
    grid ids (fun i j => f i j + g i j) = grid ids f + grid ids g := by
  simp only [grid, sumAdd]

theorem sumConst (xs : List I) (c : Nat) :
    total (fun _ => c) xs = xs.length * c := by
  induction xs with
  | nil => simp [total]
  | cons i xs ih => rw [total, ih, List.length_cons, Nat.succ_mul xs.length]; omega

theorem atMostTotal (f : I → Nat) {x : I} {xs : List I} (h : x ∈ xs) :
    f x ≤ total f xs := by
  induction xs with
  | nil => contradiction
  | cons y ys ih =>
    rw [total]
    rcases List.mem_cons.mp h with e | hy
    · subst y; omega
    · have := ih hy
      omega

-- A set of size z can save at most z times the positive part of 2u-z
-- across all pairs, even if every column separates a different pair.
theorem square (u z : Nat) : z * (2*u - z) ≤ u*u := by
  by_cases h : z ≤ 2*u
  · rw [Nat.mul_sub, ← Nat.mul_assoc, Nat.mul_comm z 2, Nat.mul_assoc]
    by_cases e : z ≤ u
    · have le := Nat.mul_le_mul_left (u-z) e
      rw [Nat.sub_mul, Nat.sub_mul, Nat.mul_comm u z] at le
      have lo := Nat.mul_le_mul_right z e
      have hi := Nat.mul_le_mul_right u e
      rw [Nat.mul_comm u z] at lo
      omega
    · have le := Nat.mul_le_mul_left (z-u) (Nat.le_of_not_ge e)
      rw [Nat.sub_mul, Nat.sub_mul, Nat.mul_comm u z] at le
      have lo := Nat.mul_le_mul_right u (Nat.le_of_not_ge e)
      have hi := Nat.mul_le_mul_right z (Nat.le_of_not_ge e)
      rw [Nat.mul_comm u z] at hi
      omega
  · rw [Nat.sub_eq_zero_of_le (Nat.le_of_not_ge h), Nat.mul_zero]
    exact Nat.zero_le _

variable [DecidableEq I]

private theorem once (xs : List I) (nd : xs.Nodup) (a : I) (c : Nat) :
    total (fun i => if i = a then c else 0) xs = if a ∈ xs then c else 0 := by
  induction xs with
  | nil => simp [total]
  | cons i xs ih =>
    obtain ⟨absent, rest⟩ := List.nodup_cons.mp nd
    rw [total, ih rest]
    by_cases e : i = a
    · subst i; simp [absent]
    · simp [e, Ne.symm e]

-- Credit is in units of summed cost for the two rows of a pair.
def point (out inn : Q → I) (w : Nat) (q : Q) (i j : I) :=
  if i = out q then (if j = inn q then w else 0) else 0

def entry (out inn : Q → I) (u : Nat) (set : List Q) (i j : I) :=
  total (fun q => point out inn (2 * (2*u - set.length)) q i j) set

def credit (out inn : Q → I) (u : Nat) (menu : List (List Q)) (i j : I) :=
  total (fun set => entry out inn u set i j) menu

variable (out inn : Q → I) (ids : List I)

private theorem points (nd : ids.Nodup) (all : ∀ i, i ∈ ids)
    (w : Nat) (qs : List Q) :
    grid ids (fun i j => total (fun q => point out inn w q i j) qs) = qs.length * w := by
  induction qs with
  | nil => simp [grid, total, sumConst]
  | cons q qs ih =>
    have unit : grid ids (point out inn w q) = w := by
      have row (i : I) : total (point out inn w q i) ids = if i = out q then w else 0 := by
        unfold point
        by_cases e : i = out q
        · simp [e, once ids nd, all]
        · simp [e, sumConst]
      simp only [grid, row, once ids nd, all, ↓reduceIte]
    simp only [total, gridAdd, ih, unit, List.length_cons, Nat.succ_mul qs.length]
    omega

theorem menuCredit (nd : ids.Nodup) (all : ∀ i, i ∈ ids)
    (u : Nat) (menu : List (List Q)) :
    grid ids (credit out inn u menu) ≤ menu.length * (2 * (u*u)) := by
  induction menu with
  | nil => unfold credit; simp [grid, total, sumConst]
  | cons set menu ih =>
    have single : grid ids (entry out inn u set) ≤ 2 * (u*u) := by
      unfold entry
      rw [points out inn ids nd all, Nat.mul_left_comm set.length]
      exact Nat.mul_le_mul_left 2 (square u set.length)
    change grid ids (fun i j => entry out inn u set i j + credit out inn u menu i j) ≤ _
    rw [gridAdd, List.length_cons, Nat.succ_mul menu.length]
    omega

#print axioms square
#print axioms menuCredit

end Stored
