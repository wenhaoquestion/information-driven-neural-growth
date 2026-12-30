import Geometry

namespace Noisy
open BatchGap
open BatchGap.Nested

variable {d : Nat}

-- Fixed history through batch two. The last purchase can be empty.
-- Scale pair-averaged bills by 2 * 8^length to count both bits and all flips.
def scale (qs : List (Column d)) := 8^qs.length * 2

def error (qs : List (Column d)) (act : List Bool → Bool) (i j : Idx d) (b : Bool) :=
  average (replies Nested.read qs i j b) (fun y => loss d (2 * 2^d) (act y) i j b)

def bill (qs : List (Column d)) (act : List Bool → Bool) (i j : Idx d) :=
  scale qs * qs.length + error qs act i j false + error qs act i j true

theorem missed (qs : List (Column d)) (act : List Bool → Bool) (i j : Idx d)
    (h : avoids qs i j) : scale qs * 2^d ≤ bill qs act i j := by
  have gap (y : List Bool) :
      loss d (2 * 2^d) (act y) i j false + loss d (2 * 2^d) (act y) i j true = 2 * 2^d := by
    have lo := balance (2 * 2^d) i j false
    have hi := balance (2 * 2^d) i j true
    cases act y <;> simp only [loss, Bool.false_eq_true, ↓reduceIte] at lo hi ⊢ <;> omega
  unfold bill error scale
  rw [blind qs i j h, Nat.add_assoc, paired _ _ _ _ gap, Nat.mul_assoc]
  simp only [replies, List.length_map]
  exact Nat.le_add_left _ _

variable {I : Type}

private theorem sumFloor (xs : List I) (w f : I → Nat) (c : Nat)
    (lower : ∀ j ∈ xs, c ≤ f j) :
    c * total w xs ≤ total (fun j => f j * w j) xs := by
  induction xs with
  | nil => simp [total]
  | cons j js ih =>
    rw [total, total, Nat.mul_add]
    exact Nat.add_le_add (Nat.mul_le_mul_right _ (lower j (by simp)))
      (ih (fun a ha => lower a (by simp [ha])))

-- Each surviving target has the same second-batch likelihood for its two rows.
def priorWeight (xs : List (Column d)) (y : List Bool) (i j : Idx d) :=
  weight (replies Nested.read xs i j false) y

theorem sameWeight (xs : List (Column d)) (y : List Bool) (i j : Idx d)
    (h : avoids xs i j) (b : Bool) :
    weight (replies Nested.read xs i j b) y = priorWeight xs y i j := by
  cases b
  · rfl
  · unfold priorWeight
    rw [blind xs i j h]

-- At each second transcript compare the exact final bill with D per target.
-- The geometry premise only matters if the actual final purchase is small.
theorem conditional (xs qs : List (Column d)) (y : List Bool) (act : List Bool → Bool)
    (i : Idx d) (hit miss : List (Idx d)) (D e : Nat)
    (large : D * (1 + D * 7^e) ≤ 2^d)
    (clean : ∀ j ∈ hit ++ miss, d + 2 ≤ j.val ∧ avoids xs i j)
    (unchanged : ∀ k ∈ miss, avoids qs i k)
    (size : hit.length ≤ qs.length)
    (near : qs.length < D → ∀ j ∈ hit, ∃ k ∈ miss, total (delta i j k) xs ≤ e) :
    let w := priorWeight xs y i
    let cost := fun j => bill qs act i j * w j
    scale qs * D * (total w hit + total w miss) ≤ total cost hit + total cost miss := by
  let w := priorWeight xs y i
  let cost := fun j => bill qs act i j * w j
  change scale qs * D * (total w hit + total w miss) ≤ total cost hit + total cost miss
  by_cases enough : D ≤ qs.length
  · have paid (j : Idx d) : scale qs * D ≤ bill qs act i j := by
      have := Nat.mul_le_mul_left (scale qs) enough
      unfold bill
      omega
    rw [Nat.mul_add]
    exact Nat.add_le_add
      (sumFloor hit w (bill qs act i) _ (fun j _ => paid j))
      (sumFloor miss w (bill qs act i) _ (fun j _ => paid j))
  · have small := Nat.lt_of_not_ge enough
    have h : total w hit + total w miss ≤ (1 + D * 7^e) * total w miss := by
      apply uncovered (fun j => replies Nested.read xs i j false) y hit miss D e
        (Nat.le_trans size (Nat.le_of_lt small))
      intro j hj
      obtain ⟨k, hk, dist⟩ := near small j hj
      obtain ⟨highj, safej⟩ := clean j (List.mem_append.mpr (.inl hj))
      obtain ⟨highk, safek⟩ := clean k (List.mem_append.mpr (.inr hk))
      refine ⟨k, hk, by simp [replies], ?_⟩
      rw [gatedDistance xs i j k highj highk safej safek]
      exact dist
    have low : scale qs * 2^d * total w miss ≤ total cost miss :=
      sumFloor miss w (bill qs act i) _ (fun j hj => missed qs act i j (unchanged j hj))
    have cap := Nat.mul_le_mul_left (scale qs * D) h
    rw [← Nat.mul_assoc, Nat.mul_assoc (scale qs) D (1 + D * 7^e)] at cap
    have enoughCost := Nat.mul_le_mul_right (total w miss) (Nat.mul_le_mul_left (scale qs) large)
    exact Nat.le_trans cap (Nat.le_trans enoughCost
      (Nat.le_trans low (Nat.le_add_left _ _)))

#print axioms missed
#print axioms sameWeight
#print axioms conditional

end Noisy
