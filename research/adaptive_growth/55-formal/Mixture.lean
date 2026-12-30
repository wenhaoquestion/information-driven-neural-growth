import Order

namespace OrderGap

variable {I Q Seed : Type}

-- Interpret cheaper f g as E[f] < E[g] on one common seed space. Only these
-- two order properties are needed. The compared functions are seedwise costs.
structure Comparison (cheaper : (Seed → Nat) → (Seed → Nat) → Prop) : Prop where
  add : ∀ {f g h k}, cheaper f g → cheaper h k →
    cheaper (fun s => f s + h s) (fun s => g s + k s)
  dominated : ∀ {f g}, (∀ s, g s ≤ f s) → ¬ cheaper f g

variable {cheaper : (Seed → Nat) → (Seed → Nat) → Prop}

private theorem addStrict (cmp : Comparison cheaper) (ids : List I) (ne : ids ≠ [])
    (x y : Seed → I → Nat) (lt : ∀ i ∈ ids, cheaper (fun s => x s i) (fun s => y s i)) :
    cheaper (fun s => total (x s) ids) (fun s => total (y s) ids) := by
  induction ids with
  | nil => exact False.elim (ne rfl)
  | cons i ids ih =>
    have head := lt i (by simp)
    by_cases empty : ids = []
    · subst ids
      simpa [total] using head
    · exact cmp.add head (ih empty (fun j hj => lt j (by simp [hj])))

-- The witness is one row, chosen outside the private randomness. Its doubled
-- bill cannot be strictly cheaper than the constant number of addresses plus one.
theorem randomized (cmp : Comparison cheaper)
    {read : Q → I → Bool → Bool} {loss : Bool → Bill I}
    (one : Single read) (ids : List I) (ne : ids ≠ []) (distinct : ids.Nodup)
    (gap : ∀ i a, 2 * ids.length ≤ loss a i false + loss a i true)
    (bill : Seed → Bill I) (legal : ∀ s, ∃ order, Fixed read loss order (bill s)) :
    ∃ i ∈ ids, ∃ b, ¬ cheaper (fun s => 2 * bill s i b) (fun _ => ids.length + 1) := by
  apply Classical.byContradiction
  intro no
  have cheap (i : I) (hi : i ∈ ids) (b : Bool) :
      cheaper (fun s => 2 * bill s i b) (fun _ => ids.length + 1) :=
    Classical.byContradiction (fun fail => no ⟨i, hi, b, fail⟩)
  have both := addStrict cmp ids ne
    (fun s i => 2 * (bill s i false + bill s i true))
    (fun _ _ => 2 * (ids.length + 1)) (by
      intro i hi
      simpa only [Nat.two_mul, Nat.add_comm, Nat.add_left_comm, Nat.add_assoc] using cmp.add (cheap i hi false) (cheap i hi true))
  apply cmp.dominated _ both
  intro s
  obtain ⟨order, h⟩ := legal s
  have bound := deterministic one ids distinct gap h
  have lhs (xs : List I) :
      total (fun _ : I => 2 * (ids.length + 1)) xs = 2 * (xs.length * (ids.length + 1)) := by
    induction xs with
    | nil => simp [total]
    | cons i xs ih => rw [total, ih, List.length_cons, Nat.succ_mul xs.length]; omega
  have rhs (xs : List I) : total (fun i => 2 * (bill s i false + bill s i true)) xs =
      2 * total (fun i => bill s i false + bill s i true) xs := by
    induction xs with
    | nil => simp [total]
    | cons i xs ih => rw [total, total, ih]; omega
  rw [lhs, rhs]
  omega

-- Repetition in the seed list represents arbitrary rational weights.
theorem tickets (seeds : List Seed) :
    Comparison (fun f g => total f seeds < total g seeds) := by
  have add (f g : Seed → Nat) :
      total (fun s => f s + g s) seeds = total f seeds + total g seeds := by
    induction seeds with
    | nil => rfl
    | cons s ss ih => simp only [total, ih]; omega
  constructor
  · intro f g h k fg hk
    rw [add, add]
    omega
  · intro f g le
    clear add
    have h : total g seeds ≤ total f seeds := by
      induction seeds with
      | nil => exact Nat.le_refl _
      | cons s ss ih => exact Nat.add_le_add (le s) ih
    exact Nat.not_lt_of_ge h

#print axioms randomized
#print axioms tickets

end OrderGap
