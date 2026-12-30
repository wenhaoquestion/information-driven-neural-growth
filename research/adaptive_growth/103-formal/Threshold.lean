import Incidence

namespace Width
open BatchGap
open BatchGap.Nested
open Noisy

-- For m > 0, exactly the ceiling of m² / s.
def needed (m s : Nat) := (m*m-1) / s + 1

theorem ceiling (m s : Nat) (hm : 0 < m) (hs : 0 < s) :
    m*m ≤ s * needed m s ∧ needed m s ≤ m*m := by
  have pos := Nat.mul_pos hm hm
  have lower := Nat.lt_mul_div_succ (m*m-1) hs
  have upper := Nat.div_le_self (m*m-1) s
  unfold needed
  omega

theorem uniform (d s : Nat) (large : 11 ≤ d) (hs : 0 < s) :
    d*d ≤ 400 * (s * needed ((d-1)/10) s) := by
  let m := (d-1)/10
  have hm : 0 < m := by unfold m; omega
  have le : d ≤ 20*m := by unfold m; omega
  have h := Nat.mul_le_mul le le
  rw [Nat.mul_mul_mul_comm 20 m 20 m] at h
  exact Nat.le_trans h (Nat.mul_le_mul_left 400 (ceiling m s hm hs).1)

-- Paid occurrences cover the addresses or blocks that were removed.
theorem cover (count fee removed target : Nat)
    (touch : removed ≤ fee) (size : target ≤ count) :
    count * target ≤ count * fee + (count-removed) * target := by
  by_cases h : count ≤ removed
  · have enough := Nat.le_trans size (Nat.le_trans h touch)
    exact Nat.le_trans (Nat.mul_le_mul_left _ enough) (Nat.le_add_right _ _)
  · rw [Nat.sub_mul]
    have paid := Nat.mul_le_mul touch size
    rw [Nat.mul_comm fee] at paid
    omega

-- For every second reply, either the second fee already suffices or
-- incidence forces a large conditional bill on the surviving targets.
theorem threshold {d : Nat}
    (xs qs : List (Read d)) (y : List Bool) (act : List Bool → Bool)
    (i : Idx d) (hit miss : List (Idx d)) (m s : Nat)
    (depth : 10*m + 1 ≤ d) (hm : 0 < m) (hs : 0 < s)
    (limit : ∀ q ∈ xs, (inputs q).length ≤ s)
    (clean : ∀ j ∈ hit ++ miss, d + 2 ≤ j.val ∧ avoids (original xs) i j)
    (silent : ∀ k ∈ miss, avoids (original qs) i k)
    (size : hit.length ≤ qs.length)
    (grid : ∀ j ∈ hit, Grid (expand xs) (original qs) i j miss m) :
    let w := mass xs y i
    let sum := total w hit + total w miss
    let cost := fun j => price qs act i j * w j
    factor qs * needed m s * sum ≤
      factor qs * xs.length * sum + (total cost hit + total cost miss) := by
  let w := mass xs y i
  let sum := total w hit + total w miss
  by_cases cheap : xs.length < needed m s
  · have le : xs.length ≤ (m*m-1)/s := Nat.le_of_lt_succ cheap
    have budget := Nat.le_trans (aggregate xs s limit) ((Nat.le_div_iff_mul_le hs).mp le)
    have pos := Nat.mul_pos hm hm
    have small : (expand xs).length < m*m := by omega
    have h := incidence xs qs y act i hit miss m depth small clean silent size grid
    have cut := Nat.mul_le_mul_right sum (Nat.mul_le_mul_left (factor qs) (ceiling m s hm hs).2)
    exact Nat.le_trans (Nat.le_trans cut h) (Nat.le_add_left _ _)
  · have paid := Nat.mul_le_mul_right sum (Nat.mul_le_mul_left (factor qs) (Nat.le_of_not_lt cheap))
    exact Nat.le_trans paid (Nat.le_add_right _ _)

#print axioms ceiling
#print axioms uniform
#print axioms cover
#print axioms threshold

end Width
