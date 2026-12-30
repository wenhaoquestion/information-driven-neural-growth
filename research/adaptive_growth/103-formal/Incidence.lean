import Masks

namespace Width
open BatchGap
open BatchGap.Nested
open Noisy

variable {d : Nat}

-- Weights are for the true number of observations in X. One reply per mask.
def mass (xs : List (Read d)) (y : List Bool) (i j : Idx d) :=
  weight (replies readBit xs i j false) y

theorem equalMass (xs : List (Read d)) (y : List Bool) (i j : Idx d)
    (h : avoids (original xs) i j) (b : Bool) :
    weight (replies readBit xs i j b) y = mass xs y i j := by
  cases b
  · rfl
  · unfold mass
    rw [same xs i j h]

-- The combinatorial witness uses the expanded second list and just the
-- original columns of the last list. Its likelihood uses neither expansion.
theorem remaining (xs qs : List (Read d)) (y : List Bool) (i : Idx d)
    (hit miss : List (Idx d)) (m : Nat)
    (budget : (expand xs).length < m*m) (short : qs.length < m*m)
    (clean : ∀ j ∈ hit ++ miss, d + 2 ≤ j.val ∧ avoids (original xs) i j)
    (size : hit.length ≤ qs.length)
    (grid : ∀ j ∈ hit, Grid (expand xs) (original qs) i j miss m) :
    let w := mass xs y i
    total w hit + total w miss ≤ (1 + m*m * 7^(m+m)) * total w miss := by
  apply uncovered (fun j => replies readBit xs i j false) y hit miss (m*m) (m+m)
    (Nat.le_trans size (Nat.le_of_lt short))
  intro j hj
  have last := Nat.lt_of_le_of_lt (originalLength qs) short
  obtain ⟨k, hk, cost⟩ := witness _ _ i j miss m budget last (grid j hj)
  obtain ⟨highj, sj⟩ := clean j (List.mem_append.mpr (.inl hj))
  obtain ⟨highk, sk⟩ := clean k (List.mem_append.mpr (.inr hk))
  refine ⟨k, hk, by simp [replies], ?_⟩
  have bound := contraction xs i j k false false
  rw [gatedDistance _ i j k highj highk (safe xs i j sj) (safe xs i k sk)] at bound
  exact Nat.le_trans bound cost

-- Conditional on the previous transcript, charge the entire last list
-- and average the score-based regret over its independent reply flips.
def factor (qs : List (Read d)) := 8^qs.length * 2

def regret (qs : List (Read d)) (act : List Bool → Bool) (i j : Idx d) (b : Bool) :=
  average (replies readBit qs i j b) (fun z => loss d (2 * 2^d) (act z) i j b)

def price (qs : List (Read d)) (act : List Bool → Bool) (i j : Idx d) :=
  factor qs * qs.length + regret qs act i j false + regret qs act i j true

theorem noProbe (qs : List (Read d)) (act : List Bool → Bool) (i j : Idx d)
    (h : avoids (original qs) i j) :
    price qs act i j = factor qs * (qs.length + 2^d) := by
  have gap (z : List Bool) :
      loss d (2 * 2^d) (act z) i j false + loss d (2 * 2^d) (act z) i j true = 2 * 2^d := by
    have lo := balance (2 * 2^d) i j false
    have hi := balance (2 * 2^d) i j true
    cases act z <;> simp only [loss, Bool.false_eq_true, ↓reduceIte] at lo hi ⊢ <;> omega
  unfold price regret factor
  rw [same qs i j h, Nat.add_assoc, paired _ _ _ _ gap, Nat.mul_add, Nat.mul_assoc _ 2 (2^d)]
  simp [replies]

private theorem floorSum {I : Type} (ids : List I) (cost w : I → Nat) (c : Nat)
    (bound : ∀ j ∈ ids, c ≤ cost j) :
    c * total w ids ≤ total (fun j => cost j * w j) ids := by
  induction ids with
  | nil => simp [total]
  | cons j ids ih =>
    rw [total, total, Nat.mul_add]
    exact Nat.add_le_add (Nat.mul_le_mul_right _ (bound j (by simp)))
      (ih (fun k hk => bound k (by simp [hk])))

-- A small total number of second-batch input positions forces an expensive
-- final decision. There is no cap at all on final mask widths here.
theorem incidence (xs qs : List (Read d)) (y : List Bool) (act : List Bool → Bool)
    (i : Idx d) (hit miss : List (Idx d)) (m : Nat)
    (depth : 10*m + 1 ≤ d) (budget : (expand xs).length < m*m)
    (clean : ∀ j ∈ hit ++ miss, d + 2 ≤ j.val ∧ avoids (original xs) i j)
    (silent : ∀ k ∈ miss, avoids (original qs) i k)
    (size : hit.length ≤ qs.length)
    (grid : ∀ j ∈ hit, Grid (expand xs) (original qs) i j miss m) :
    let w := mass xs y i
    let cost := fun j => price qs act i j * w j
    factor qs * (m*m) * (total w hit + total w miss) ≤ total cost hit + total cost miss := by
  let w := mass xs y i
  let cost := fun j => price qs act i j * w j
  change factor qs * (m*m) * (total w hit + total w miss) ≤ total cost hit + total cost miss
  by_cases short : qs.length < m*m
  · have h := remaining xs qs y i hit miss m budget short clean size grid
    have paid : factor qs * 2^d * total w miss ≤ total cost miss := by
      apply floorSum miss (price qs act i) w
      intro j hj
      rw [noProbe qs act i j (silent j hj)]
      exact Nat.mul_le_mul_left _ (Nat.le_add_left _ _)
    have upper := Nat.mul_le_mul_left (factor qs * (m*m)) h
    rw [← Nat.mul_assoc (factor qs * (m*m)) (1 + m*m * 7^(m+m)),
      Nat.mul_assoc (factor qs) (m*m) (1 + m*m * 7^(m+m))] at upper
    have large := Nat.mul_le_mul_left (factor qs) (margin m d depth)
    exact Nat.le_trans upper (Nat.le_trans (Nat.mul_le_mul_right _ large)
      (Nat.le_trans paid (Nat.le_add_left _ _)))
  · have paid (j : Idx d) : factor qs * (m*m) ≤ price qs act i j := by
      have := Nat.mul_le_mul_left (factor qs) (Nat.le_of_not_lt short)
      unfold price
      omega
    rw [Nat.mul_add]
    exact Nat.add_le_add
      (floorSum hit (price qs act i) w _ (fun j _ => paid j))
      (floorSum miss (price qs act i) w _ (fun j _ => paid j))

#print axioms equalMass
#print axioms remaining
#print axioms noProbe
#print axioms incidence

end Width
