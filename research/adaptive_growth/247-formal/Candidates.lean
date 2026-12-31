import Geometry

namespace Membership

open BatchGap BatchGap.Nested Noisy
variable {d : Nat}

-- Each ticket gives the true and estimated outer word of one edit.
abbrev Ticket (d : Nat) := Idx d × Idx d

def mistakes (xs : List (Ticket d)) := total (fun x => if x.1 = x.2 then 0 else 1) xs
def freq (x : Idx d) (xs : List (Ticket d)) := total (fun y => if y.2 = x then 1 else 0) xs
def size (x : Idx d) (xs : List (Ticket d)) := total (fun y => if y.1 = x then 1 else 0) xs

theorem deviation (x : Idx d) (xs : List (Ticket d)) :
    size x xs ≤ freq x xs + mistakes xs ∧ freq x xs ≤ size x xs + mistakes xs := by
  unfold size freq mistakes
  induction xs with
  | nil => simp [total]
  | cons y ys ih =>
    simp only [total]
    by_cases h : y.1 = y.2
    · simp only [h, ↓reduceIte]
      omega
    · rw [ite_eq_right h]
      split <;> split <;> omega

theorem noThird (xs : List (Ticket d)) (z other : Idx d)
    (promise : ∀ t ∈ xs, t.1 = z ∨ t.1 = other) :
    ∀ x y, x ≠ z → y ≠ z → x ≠ y → size x xs = 0 ∨ size y xs = 0 := by
  have absent (x : Idx d) (hz : x ≠ z) (ho : x ≠ other) : size x xs = 0 := by
    unfold size
    induction xs with
    | nil => rfl
    | cons t ts ih =>
      have neq : t.1 ≠ x := by
        rcases promise t (by simp) with h | h
        · exact h.symm ▸ Ne.symm hz
        · exact h.symm ▸ Ne.symm ho
      rw [total, ite_eq_right neq, Nat.zero_add]
      exact ih (fun y hy => promise y (by simp [hy]))
  intro x y hx hy hxy
  by_cases h : x = other
  · subst x
    exact Or.inr (absent y hy (Ne.symm hxy))
  · exact Or.inl (absent x hx h)

-- This predicate permits arbitrary tie breaking, even among absent words.
def leading (xs : List (Ticket d)) (a b : Idx d) :=
  a ≠ b ∧ ∀ z, z ≠ a → z ≠ b → freq z xs ≤ freq a xs ∧ freq z xs ≤ freq b xs

theorem cover (xs : List (Ticket d)) (a b z : Idx d)
    (top : leading xs a b) (large : 2*mistakes xs < size z xs)
    (two : ∀ x y, x ≠ z → y ≠ z → x ≠ y → size x xs = 0 ∨ size y xs = 0) :
    z = a ∨ z = b := by
  by_cases ha : z = a
  · exact Or.inl ha
  by_cases hb : z = b
  · exact Or.inr hb
  have order := top.2 z ha hb
  have ea := deviation a xs
  have eb := deviation b xs
  have ez := deviation z xs
  have zeroCount := two a b (Ne.symm ha) (Ne.symm hb) top.1
  omega

def choose (a b : Idx d) (p : Fin d) (answer : Bool) :=
  if answer = bit p a then a else b

-- Even a single distinguishing coordinate suffices. The policy can
-- commit both gates before it receives the membership votes.
theorem assign (xs : List (Ticket d)) (a b z j : Idx d) (p k : Fin d)
    (top : leading xs a b) (large : 2*mistakes xs < size z xs)
    (two : ∀ x y, x ≠ z → y ≠ z → x ≠ y → size x xs = 0 ∨ size y xs = 0)
    (diff : bit p a ≠ bit p b) :
    choose a b p (bit p z) = z ∧
    field (some (choose a b p (bit p z))) k z j = bit k j := by
  have h : choose a b p (bit p z) = z := by
    rcases cover xs a b z top large two with rfl | rfl
    · simp [choose]
    · simp [choose, Ne.symm diff]
  exact ⟨h, by simp [h, field]⟩

#print axioms deviation
#print axioms noThird
#print axioms cover
#print axioms assign

end Membership
