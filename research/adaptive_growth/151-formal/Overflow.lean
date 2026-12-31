import Init

namespace Sharing

-- Count weighted binary sequences with at least k rejections in t
-- attempts. The first weight is acceptance (right or wrong). Each
-- trial has total weight g+b, even after the threshold is reached.
def tail (g b : Nat) : Nat → Nat → Nat
  | t, 0 => (g+b)^t
  | 0, _+1 => 0
  | t+1, k+1 => g * tail g b t (k+1) + b * tail g b t k

theorem penalty (g b R : Nat) (rare : R*b ≤ g+b) (t k : Nat) :
    R^k * tail g b t k ≤ 2^t * (g+b)^t := by
  induction t generalizing k with
  | zero => cases k <;> simp [tail]
  | succ t ih =>
    cases k with
    | zero =>
      rw [tail, Nat.pow_zero, Nat.one_mul]
      exact Nat.le_mul_of_pos_left _ (Nat.two_pow_pos _)
    | succ k =>
      rw [tail, Nat.mul_add, Nat.mul_left_comm _ g]
      have left := Nat.mul_le_mul (Nat.le_add_right g b) (ih (k+1))
      have right := Nat.mul_le_mul rare (ih k)
      rw [Nat.mul_mul_mul_comm, Nat.mul_comm R (R^k), ← Nat.pow_succ] at right
      have step := Nat.add_le_add left right
      rw [← Nat.two_mul] at step
      rw [Nat.pow_succ 2, Nat.pow_succ (g+b)]
      simpa only [Nat.mul_assoc, Nat.mul_left_comm, Nat.mul_comm] using step

-- For 2t attempts and m ≤ t outstanding edits at the start, failure
-- to serve all m implies at least t rejections. Each rejection has
-- probability at most 1/(4u), so the resulting upper bound is u^(-t).
theorem overflow (g b u t : Nat) (rare : 4*u*b ≤ g+b) :
    u^t * tail g b (2*t) t ≤ (g+b)^(2*t) := by
  have bound := penalty g b (4*u) rare (2*t) t
  rw [Nat.mul_pow, Nat.pow_mul, Nat.mul_assoc] at bound
  exact Nat.le_of_mul_le_mul_left bound (Nat.pow_pos (by decide : 0 < 4))

#print axioms penalty
#print axioms overflow

end Sharing
