import Component
import Incurred

namespace Component
open BatchGap BatchGap.Nested Noisy Feedback Width Synchronized Late

variable {m d : Nat}

-- Test actual noiseless changes for just the edit named by the read.
def changed (i u : Idx d) (q : Read d) :=
  if quiet i q = quiet u q then 0 else 1

theorem charged (i u : Idx d) (q : Read d) :
    changed i u q ≤ total (changeAt i u) (outerInputs q) := by
  unfold changed
  split
  · exact Nat.zero_le _
  · exact Nat.one_le_iff_ne_zero.mpr (fun h => by
      have same := invariant i u q h
      contradiction)

private theorem monoSum {α : Type} (f g : α → Nat) (xs : List α)
    (le : ∀ x, f x ≤ g x) : total f xs ≤ total g xs := by
  induction xs with
  | nil => exact Nat.le_refl _
  | cons x xs ih => exact Nat.add_le_add (le x) ih

def hits (xs : List (Fin m)) (base : Fin m → Idx d)
    (alts : Fin m → List (Idx d)) (q : Fin m × Read d) :=
  total (fun i => if q.1 = i then
    total (fun u => changed (base i) u q.2) (alts i) else 0) xs

-- Exactly one weighted contribution per paid observation. The sum in
-- hits covers all possible choices of the mark and its alternative.
def price (xs : List (Fin m)) (base : Fin m → Idx d)
    (alts : Fin m → List (Idx d)) (q : Fin m × Read d) :=
  hits xs base alts q * toll d (outerInputs q.2).length

theorem one (xs : List (Fin m)) (nd : xs.Nodup) (base : Fin m → Idx d)
    (alts : Fin m → List (Idx d)) (N : Nat)
    (balanced : ∀ i ∈ xs, ∀ p : Fin d,
      d * total (fun u => if bit p (base i) = bit p u then 0 else 1) (alts i) ≤ 3*N)
    (q : Fin m × Read d) (width : (outerInputs q.2).length ≤ d) :
    d * price xs base alts q ≤ scale d * (3*N) := by
  have bound := fourthWide xs nd base alts N balanced [q]
    (outerInputs q.2).length 1 (by simp) (by simp)
  have sub : hits xs base alts q ≤ total (fun i =>
      total (fun u => exposure (base i) u (project i [q])) (alts i)) xs := by
    unfold hits
    apply monoSum
    intro i
    by_cases e : q.1 = i
    · simp only [e, ↓reduceIte]
      apply monoSum
      intro u
      simpa [project, e, exposure] using charged (base i) u q.2
    · simp only [e, ↓reduceIte]
      exact Nat.zero_le _
  rw [Nat.one_mul] at bound
  unfold price
  rw [← Nat.mul_assoc]
  apply Nat.le_trans (Nat.mul_le_mul_right _ (Nat.le_trans (Nat.mul_le_mul_left d sub) bound))
  rw [Nat.mul_right_comm]
  exact Nat.mul_le_mul_right _ (perRead _ _ width)

theorem fourthBudget (xs : List (Fin m)) (nd : xs.Nodup) (base : Fin m → Idx d)
    (alts : Fin m → List (Idx d)) (N : Nat)
    (balanced : ∀ i ∈ xs, ∀ p : Fin d,
      d * total (fun u => if bit p (base i) = bit p u then 0 else 1) (alts i) ≤ 3*N)
    (qs : List (Fin m × Read d)) (K : Nat)
    (width : ∀ q ∈ qs, (outerInputs q.2).length ≤ d) (cap : qs.length ≤ K) :
    d * total (price xs base alts) qs ≤ K * (scale d * (3*N)) := by
  have all (ys : List (Fin m × Read d))
      (ok : ∀ q ∈ ys, (outerInputs q.2).length ≤ d) :
      d * total (price xs base alts) ys ≤ ys.length * (scale d * (3*N)) := by
    induction ys with
    | nil => simp [total]
    | cons y ys ih =>
      rw [total, Nat.mul_add, List.length_cons, Nat.succ_mul, Nat.add_comm]
      exact Nat.add_le_add (ih (fun q hq => ok q (by simp [hq])))
        (one xs nd base alts N balanced y (ok y (by simp)))
  exact Nat.le_trans (all qs width) (Nat.mul_le_mul_right _ cap)

#print axioms charged
#print axioms one
#print axioms fourthBudget

end Component
