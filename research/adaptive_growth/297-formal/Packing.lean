import Init

namespace Advice
variable {α : Type}

def mass (w : α → Nat) (rows : List α) := (rows.map w).sum

theorem additive (w : α → Nat) (us vs : List α) :
    mass w (us ++ vs) = mass w us + mass w vs := by
  simp [mass]

-- Stop just after crossing N. Only the last row can cause surplus.
theorem firstGroup (w : α → Nat) (N d : Nat) (pos : 0 < N)
    (rows : List α) (cap : ∀ x ∈ rows, w x ≤ d) (enough : N ≤ mass w rows) :
    ∃ us vs, rows = us ++ vs ∧ N ≤ mass w us ∧ mass w us < N + d := by
  induction rows generalizing N with
  | nil => simp [mass] at enough; omega
  | cons x xs ih =>
    have top := cap x (by simp)
    by_cases hit : N ≤ w x
    · refine ⟨[x], xs, rfl, ?_, ?_⟩ <;> simp [mass] <;> omega
    have rest : ∀ y ∈ xs, w y ≤ d := fun y h => cap y (by simp [h])
    have eq : mass w (x :: xs) = w x + mass w xs := by simp [mass]
    obtain ⟨us, vs, split, lo, hi⟩ := ih (N - w x) (by omega) rest (by omega)
    refine ⟨x :: us, vs, by simp [split], ?_, ?_⟩ <;>
      simp [mass] at lo hi ⊢ <;> omega

-- k+1 disjoint groups of whole rows. The final group needs no surplus.
theorem pack (w : α → Nat) (N d k : Nat) (pos : 0 < N)
    (rows : List α) (cap : ∀ x ∈ rows, w x ≤ d)
    (enough : (k+1)*N + k*(d-1) ≤ mass w rows) :
    ∃ groups : List (List α), ∃ rest, rows = groups.flatten ++ rest ∧
      groups.length = k+1 ∧ ∀ g ∈ groups, N ≤ mass w g := by
  induction k generalizing rows with
  | zero =>
    refine ⟨[rows], [], by simp, rfl, ?_⟩
    simpa using enough
  | succ k ih =>
    rw [Nat.succ_mul, Nat.succ_mul k (d-1)] at enough
    obtain ⟨us, vs, split, lo, hi⟩ := firstGroup w N d pos rows cap (by omega)
    rw [split, additive] at enough
    have cap' : ∀ y ∈ vs, w y ≤ d := fun y h => cap y (by simp [split, h])
    obtain ⟨gs, rest, decomp, len, good⟩ := ih vs cap' (by omega)
    refine ⟨us :: gs, rest, by simp [split, decomp], by simp [len], ?_⟩
    simpa using And.intro lo good

#print axioms additive
#print axioms firstGroup
#print axioms pack

end Advice
