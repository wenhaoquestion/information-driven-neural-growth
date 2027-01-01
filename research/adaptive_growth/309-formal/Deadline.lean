import Resample
import Layer

namespace Delayed
open BatchGap BatchGap.Nested Noisy Seven Membership Intermediate

private theorem add {α : Type} (f g : α → Nat) (xs : List α) :
    total (fun x => f x + g x) xs = total f xs + total g xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [total, ih]; omega

theorem exchange {α β : Type} (xs : List α) (ys : List β) (f : α → β → Nat) :
    total (fun x => total (f x) ys) xs =
      total (fun y => total (fun x => f x y) xs) ys := by
  induction xs with
  | nil =>
    simp only [total]
    induction ys with
    | nil => rfl
    | cons y ys ih => simp [total, ← ih]
  | cons x xs ih =>
    simp only [total]
    rw [ih, add]

variable {m d : Nat}

-- Sum first over sparse words. Each paid occurrence survives with its
-- multiplicity, also when the purchased list depends on the first mark.
def changesAt (xs : List (Idx d)) (qs : List (Purchase m d)) (f : Site m d) :=
  total (fun q => total (fun x => changes q f x) xs) qs

theorem within (sites : List (Site m d)) (nd : sites.Nodup)
    (xs : List (Idx d)) (L k : Nat)
    (freq : ∀ p : Fin d, L * total (fun x => if bit p x then 1 else 0) xs ≤ k*xs.length)
    (qs : List (Purchase m d)) :
    L * total (changesAt xs qs) sites ≤ qs.length * (k * xs.length) := by
  have swap := exchange sites qs (fun f q => total (fun x => changes q f x) xs)
  unfold changesAt
  rw [swap]
  exact speculative sites nd xs L k freq qs

theorem afterReply (cs : List (List (Site m d))) (w : List (Site m d) → Nat)
    (D : Nat) (norm : ∀ c ∈ cs, w c * c.length = D)
    (nd : ∀ c ∈ cs, c.Nodup)
    (xs : List (Idx d)) (L k : Nat)
    (freq : ∀ p : Fin d, L * total (fun x => if bit p x then 1 else 0) xs ≤ k*xs.length)
    (buy : Site m d → List (Purchase m d)) (K : Nat)
    (fits : ∀ g, (buy g).length ≤ K) :
    L * paired cs w (fun g => changesAt xs (buy g)) ≤
      cs.length * (D * (K * (k * xs.length))) := by
  apply informed cs w D L _ norm
  intro c hc g _
  exact Nat.le_trans (within c (nd c hc) xs L k freq (buy g))
    (Nat.mul_le_mul_right _ (fits g))

#print axioms exchange
#print axioms within
#print axioms afterReply

end Delayed
