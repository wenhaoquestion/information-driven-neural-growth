namespace Component

-- Numerators out of 8^w for an even and an odd number of input errors.
def counts : Nat → Nat × Nat
  | 0 => (1, 0)
  | w + 1 =>
    let p := counts w
    (7*p.1 + p.2, p.1 + 7*p.2)

theorem channel (w : Nat) :
    (counts w).1 + (counts w).2 = 8^w ∧
    (counts w).1 = (counts w).2 + 6^w := by
  induction w with
  | zero => decide
  | succ w ih =>
    simp only [counts, Nat.pow_succ]
    omega

-- The log likelihood ratio of width two is log(25/7). Compare
-- twice its divergence against width one by clearing the logarithms.
theorem two :
    (counts 1).1 = 7 ∧ (counts 1).2 = 1 ∧
    (counts 2).1 = 50 ∧ (counts 2).2 = 14 ∧
    25^3 < 7^5 := by decide

-- After the second position the squared bias is multiplied by 9/16
-- at every step. Its incidence-weighted envelope shrinks.
theorem decay (t : Nat) : (t + 2) * 9^t ≤ 2 * 16^t := by
  induction t with
  | zero => decide
  | succ t ih =>
    simp only [Nat.pow_succ, ← Nat.mul_assoc]
    have h : (t + 1 + 2) * 9 ≤ (t + 2) * 16 := by omega
    rw [Nat.mul_right_comm _ (9^t) 9]
    refine Nat.le_trans (Nat.mul_le_mul_right _ h) ?_
    rw [Nat.mul_right_comm _ 16 (9^t)]
    exact Nat.mul_le_mul_right 16 ih

def scale (d : Nat) := 2 * 16^d

-- Integer envelope for divergence relative to a singleton, in units
-- of 1 / scale d. A reading with no outer inputs costs zero here.
def toll (d : Nat) : Nat → Nat
  | 0 => 0
  | 1 => scale d
  | t + 2 => 9^t * 16^(d-t)

theorem perRead (d w : Nat) (width : w ≤ d) : w * toll d w ≤ scale d := by
  match w with
  | 0 => simp
  | 1 => simp [toll]
  | t + 2 =>
    rw [toll, ← Nat.mul_assoc]
    apply Nat.le_trans (Nat.mul_le_mul_right _ (decay t))
    rw [Nat.mul_assoc, ← Nat.pow_add, Nat.add_sub_of_le (show t ≤ d by omega)]
    exact Nat.le_refl _

#print axioms channel
#print axioms two
#print axioms decay
#print axioms perRead

end Component
