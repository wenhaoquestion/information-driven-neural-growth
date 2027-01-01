import Packing
import Layer

namespace Advice

-- Integer row weights avoid rounding a candidate count down to zero.
theorem weights {α : Type} (d M : Nat) (v : α → Nat) (us : List α) :
    mass (fun i => d + M * v i) us = us.length * d + M * mass v us := by
  induction us with
  | nil => simp [mass]
  | cons x xs ih =>
    simp [mass, Nat.succ_mul, Nat.mul_add] at ih ⊢
    omega

open BatchGap BatchGap.Nested Noisy Seven Membership Intermediate

variable {d m : Nat}

theorem size {α : Type} (gs : List (List α)) (N : Nat)
    (regular : ∀ g ∈ gs, g.length = N) :
    gs.flatten.length = gs.length * N := by
  induction gs with
  | nil => simp
  | cons g gs ih =>
    simp only [List.forall_mem_cons] at regular
    simp [ih regular.2, regular.1, Nat.succ_mul, Nat.add_comm]

-- T cells in the message, h possible index prefixes, N cells per group.
-- Only the groups below the observed prefix are needed. A purchase
-- can approach just one site, even if the full list targets that site.
theorem exposure (gs : List (List (Site m d))) (N T h : Nat)
    (regular : ∀ g ∈ gs, g.length = N) (distinct : gs.flatten.Nodup)
    (cover : T ≤ 8 * h * (gs.length * N))
    (xs : List (Idx d)) (L k : Nat)
    (freq : ∀ p : Fin d, L * total (fun x => if bit p x then 1 else 0) xs ≤ k*xs.length)
    (qs : List (Purchase m d)) :
    T * (L * total (count gs.flatten xs) qs) ≤
      8 * h * gs.flatten.length * (qs.length * (k * xs.length)) := by
  rw [size gs N regular]
  exact Nat.mul_le_mul cover (speculative gs.flatten distinct xs L k freq qs)

#print axioms weights
#print axioms size
#print axioms exposure

end Advice
