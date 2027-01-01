import Batches

namespace Delayed
open BatchGap
variable {α : Type}

-- With common denominator D times the number of sites, a pair
-- (g,f) in one class c has integer weight D / c.length.
def paired (cs : List (List α)) (w : List α → Nat) (cost : α → α → Nat) :=
  total (fun c => w c * total (fun g => total (cost g) c) c) cs

private theorem fixed (xs : List α) (n : Nat) :
    total (fun _ => n) xs = xs.length * n := by
  induction xs with
  | nil => simp [total]
  | cons x xs ih => simp [total, ih, Nat.succ_mul, Nat.add_comm]

private theorem append (f : α → Nat) (xs ys : List α) :
    total f (xs ++ ys) = total f xs + total f ys := by
  induction xs with
  | nil => simp [total]
  | cons x xs ih => simp [total, ih, Nat.add_assoc]

-- Before seeing g, there is no class factor. In particular this is
-- an identity for any nonnegative integral cost of the second site.
theorem before (cs : List (List α)) (w : List α → Nat) (D : Nat)
    (norm : ∀ c ∈ cs, w c * c.length = D) (cost : α → Nat) :
    paired cs w (fun _ => cost) = D * total cost cs.flatten := by
  unfold paired
  induction cs with
  | nil => simp [total]
  | cons c cs ih =>
    simp only [List.forall_mem_cons] at norm
    rw [total, fixed, ← Nat.mul_assoc, norm.1, ih norm.2,
      List.flatten_cons, append, Nat.mul_add]

theorem mass (cs : List (List α)) (w : List α → Nat) (D : Nat)
    (norm : ∀ c ∈ cs, w c * c.length = D) :
    paired cs w (fun _ _ => 1) = D * cs.flatten.length := by
  rw [before cs w D norm (fun _ => 1), fixed, Nat.mul_one]

theorem bounded (xs : List α) (f : α → Nat) (L B : Nat)
    (cap : ∀ x ∈ xs, L * f x ≤ B) :
    L * total f xs ≤ xs.length * B := by
  induction xs with
  | nil => simp [total]
  | cons x xs ih =>
    simp only [List.forall_mem_cons] at cap
    rw [total, Nat.mul_add, List.length_cons, Nat.succ_mul, Nat.add_comm]
    exact Nat.add_le_add (ih cap.2) cap.1

-- The cost can now depend arbitrarily on g. A single bound on its
-- sum over f within the class costs one copy per nonempty class.
theorem informed (cs : List (List α)) (w : List α → Nat) (D L B : Nat)
    (norm : ∀ c ∈ cs, w c * c.length = D) (cost : α → α → Nat)
    (cap : ∀ c ∈ cs, ∀ g ∈ c, L * total (cost g) c ≤ B) :
    L * paired cs w cost ≤ cs.length * (D * B) := by
  apply bounded
  intro c hc
  have h := bounded c (fun g => total (cost g) c) L B (cap c hc)
  rw [Nat.mul_left_comm, ← norm c hc, Nat.mul_assoc]
  exact Nat.mul_le_mul_left _ h

#print axioms before
#print axioms mass
#print axioms bounded
#print axioms informed

end Delayed
