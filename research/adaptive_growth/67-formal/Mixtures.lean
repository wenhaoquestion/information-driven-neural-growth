import Batches

namespace BatchGap

-- The two comparison laws and finite-ticket interpretation follow the
-- earlier proof in 55-formal/Mixture.lean. Here the sum ranges over three indices.
variable {I Q Seed : Type}

structure Comparison (lt : (Seed → Nat) → (Seed → Nat) → Prop) : Prop where
  add : ∀ {f g h k}, lt f g → lt h k → lt (fun s => f s + h s) (fun s => g s + k s)
  dominated : ∀ {f g}, (∀ s, g s ≤ f s) → ¬ lt f g

variable {lt : (Seed → Nat) → (Seed → Nat) → Prop}

private theorem sumStrict (cmp : Comparison lt) (ids : List I) (ne : ids ≠ [])
    (x : Seed → I → Nat) (k : Nat) (low : ∀ i ∈ ids, lt (fun s => x s i) (fun _ => k)) :
    lt (fun s => total (x s) ids) (fun _ => ids.length * k) := by
  induction ids with
  | nil => exact False.elim (ne rfl)
  | cons i is ih =>
    have head := low i (by simp)
    by_cases empty : is = []
    · subst is
      simpa [total] using head
    · rw [List.length_cons, Nat.succ_mul, Nat.add_comm]
      exact cmp.add head (ih empty (fun j hj => low j (by simp [hj])))

-- One row outside the private seed. The mixture can change the entire plan,
-- including the first batch, stopping decisions and terminal action.
theorem randomized (cmp : Comparison lt)
    {read : Table I Q} {outer inner : Q → I} {loss : Bool → Cost I}
    (loc : Local read outer inner) (ids : List I) (ne : ids ≠ []) (nd : ids.Nodup)
    (gap : ∀ i j a, 2 * ids.length ≤ loss a i j false + loss a i j true)
    (p : Seed → Plan Q) :
    ∃ i ∈ ids, ∃ j ∈ ids, ∃ b, ¬ lt (fun s => bill read loss (p s) i j b)
      (fun _ => ids.length) := by
  apply Classical.byContradiction
  intro no
  have cheap (i : I) (hi : i ∈ ids) (j : I) (hj : j ∈ ids) (b : Bool) :
      lt (fun s => bill read loss (p s) i j b) (fun _ => ids.length) :=
    Classical.byContradiction (fun fail => no ⟨i, hi, j, hj, b, fail⟩)
  have innerSum (i : I) (hi : i ∈ ids) :
      lt (fun s => block ids (bill read loss (p s)) i)
         (fun _ => ids.length * (2 * ids.length)) := by
    apply sumStrict cmp ids ne
      (fun s j => bill read loss (p s) i j false + bill read loss (p s) i j true)
    intro j hj
    simpa only [Nat.two_mul] using cmp.add (cheap i hi j hj false) (cheap i hi j hj true)
  have allRows := sumStrict cmp ids ne (fun s => block ids (bill read loss (p s)))
    (ids.length * (2 * ids.length)) innerSum
  exact cmp.dominated (fun s => deterministic loc ids nd gap (p s)) allRows

-- Repeated seeds represent rational weights. Denominators cancel.
theorem tickets (seeds : List Seed) :
    Comparison (fun f g => total f seeds < total g seeds) := by
  constructor
  · intro f g h k fg hk
    have add (u v : Seed → Nat) :
        total (fun s => u s + v s) seeds = total u seeds + total v seeds := by
      clear fg hk
      induction seeds with
      | nil => rfl
      | cons s ss ih => simp only [total, ih]; omega
    rw [add, add]
    omega
  · intro f g le
    have h : total g seeds ≤ total f seeds := by
      induction seeds with
      | nil => exact Nat.le_refl _
      | cons s ss ih => exact Nat.add_le_add (le s) ih
    exact Nat.not_lt_of_ge h

#print axioms randomized
#print axioms tickets

end BatchGap
