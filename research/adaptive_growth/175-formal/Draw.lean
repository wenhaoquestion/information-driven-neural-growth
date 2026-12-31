import Posting

namespace Stagger
open BatchGap

-- Independent selector bits. True has weight one, false has weight b.
-- The resulting finite sum has total mass (b+1)^xs.length.
def draw (b : Nat) : List Nat → (Mask → Nat) → Nat
  | [], g => g (fun _ => false)
  | i :: xs, g => draw b xs (fun a => g (setBit a i true)) +
      b * draw b xs (fun a => g (setBit a i false))

variable (b : Nat)

theorem drawConst (xs : List Nat) (c : Nat) :
    draw b xs (fun _ => c) = (b+1)^xs.length * c := by
  induction xs with
  | nil => simp [draw]
  | cons i is ih =>
    rw [draw, ih, List.length_cons, Nat.pow_succ, Nat.mul_comm _ (b+1),
      Nat.mul_assoc, Nat.add_mul, Nat.one_mul, Nat.add_comm]

theorem drawLe (xs : List Nat) (g h : Mask → Nat) (le : ∀ a, g a ≤ h a) :
    draw b xs g ≤ draw b xs h := by
  induction xs generalizing g h with
  | nil => exact le _
  | cons i is ih =>
    rw [draw, draw]
    exact Nat.add_le_add (ih _ _ (fun _ => le _))
      (Nat.mul_le_mul_left _ (ih _ _ (fun _ => le _)))

theorem drawAdd (xs : List Nat) (g h : Mask → Nat) :
    draw b xs (fun a => g a + h a) = draw b xs g + draw b xs h := by
  induction xs generalizing g h with
  | nil => rfl
  | cons i is ih =>
    rw [draw, draw, draw, ih _ _, ih _ _, Nat.mul_add]
    omega

theorem drawTotal (xs ys : List Nat) (g : Mask → Nat → Nat) :
    draw b xs (fun a => total (g a) ys) = total (fun i => draw b xs (fun a => g a i)) ys := by
  induction ys with
  | nil => simp [total, drawConst]
  | cons i is ih =>
    simp only [total]
    rw [drawAdd, ih]

theorem commute (a : Mask) (i j : Nat) (x y : Bool) (ne : j ≠ i) :
    setBit (setBit a j y) i x = setBit (setBit a i x) j y := by
  funext k
  by_cases e : k = i
  · subst k
    simp [setBit, Ne.symm ne]
  · simp [setBit, e]

-- Forcing coordinate i to true is the same as conditioning on its
-- selection. The identity allows any dependence on the other bits.
theorem force (xs : List Nat) (i : Nat) (mem : i ∈ xs) (g : Mask → Nat) :
    (b+1) * draw b xs (fun a => if a i then g a else 0) =
      draw b xs (fun a => g (setBit a i true)) := by
  induction xs generalizing g with
  | nil => simp at mem
  | cons j js ih =>
    by_cases h : j = i
    · subst j
      have overwrite (a : Mask) (x : Bool) :
          setBit (setBit a i x) i true = setBit a i true := by
        funext k
        by_cases hk : k = i <;> simp [setBit, hk]
      have own (a : Mask) (x : Bool) : setBit a i x i = x := by simp [setBit]
      rw [draw, draw]
      simp only [own, overwrite, Bool.false_eq_true, ↓reduceIte, drawConst,
        Nat.mul_zero, Nat.add_zero, Nat.add_mul, Nat.one_mul]
      omega
    · have tail := (List.mem_cons.mp mem).resolve_left (Ne.symm h)
      have part (x : Bool) :
          (b+1) * draw b js (fun a => if setBit a j x i then g (setBit a j x) else 0) =
            draw b js (fun a => g (setBit (setBit a j x) i true)) := by
        have other (a : Mask) : setBit a j x i = a i := by simp [setBit, Ne.symm h]
        simp only [other, fun a => commute a i j true x h]
        exact ih tail (fun a => g (setBit a j x))
      rw [draw, draw, Nat.mul_add, Nat.mul_left_comm (b+1) b, part, part]

#print axioms drawConst
#print axioms drawLe
#print axioms drawAdd
#print axioms drawTotal
#print axioms force

end Stagger
