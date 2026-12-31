import Geometry

namespace ExceptionGate

open BatchGap.Nested
variable {d m : Nat}

abbrev Cell (m d : Nat) := Fin m × Fin d

def paint (base : Fin d → Bool) (odd : Cell m d) (c : Cell m d) :=
  if c = odd then !(base c.2) else base c.2

-- A wrong pooled bit (including a tie lost) needs many independent
-- cell errors. Only the exceptional row can dissent for free.
theorem pooled (rows : List (Fin m)) (nd : rows.Nodup) (many : 3 ≤ rows.length)
    (base : Fin d → Bool) (odd : Cell m d) (p : Fin d) (est : Cell m d → Bool)
    (lost : rows.length ≤
      2 * (rows.filter fun i => est (i,p) != base p).length) :
    rows.length ≤
      6 * (rows.filter fun i => est (i,p) != paint base odd (i,p)).length := by
  let votes := rows.filter fun i => est (i,p) != base p
  let errors := rows.filter fun i => est (i,p) != paint base odd (i,p)
  have sub : votes ⊆ odd.1 :: errors := by
    intro i hi
    obtain ⟨mem, diff⟩ := List.mem_filter.mp hi
    by_cases h : i = odd.1
    · simp [h]
    · have ne : (i,p) ≠ odd := fun e => h (congrArg Prod.fst e)
      exact List.mem_cons.mpr (Or.inr (List.mem_filter.mpr
        ⟨mem, by simpa [paint, ne] using diff⟩))
  have z := (show votes.Nodup from nd.sublist List.filter_sublist).length_le_of_subset sub
  rw [List.length_cons] at z
  change rows.length ≤ 2 * votes.length at lost
  change rows.length ≤ 6 * errors.length
  omega

-- The unique proposal rule compares only initial estimates with the
-- pooled word. Fresh votes at unqueried cells are potential replies.
def propose (est : Cell m d → Bool) (common : Fin d → Bool) (c : Cell m d) :=
  ∀ k, est k ≠ common k.2 ↔ k = c

def confirm (est fresh : Cell m d → Bool) (common : Fin d → Bool) (c : Cell m d) :=
  propose est common c ∧ fresh c ≠ common c.2

theorem fallback (base : Fin d → Bool) (odd : Cell m d) (est fresh : Cell m d → Bool)
    (none : ¬ ∃ c, confirm est fresh base c) :
    (∃ k, est k ≠ paint base odd k) ∨ fresh odd ≠ paint base odd odd := by
  by_cases h : ∃ k, est k ≠ paint base odd k
  · exact Or.inl h
  · right
    intro rightVote
    apply none
    refine ⟨odd, ?_, ?_⟩
    · intro k
      have eq : est k = paint base odd k := by
        exact Classical.byContradiction (fun ne => h ⟨k, ne⟩)
      rw [eq]
      by_cases same : k = odd <;> simp [paint, same]
    · simp [rightVote, paint]

-- No premise about the accuracy of the initial cell estimates.
theorem certified (base : Fin d → Bool) (odd c : Cell m d)
    (vote : Bool) (rightVote : vote = paint base odd c) (pass : vote ≠ base c.2) :
    c = odd ∧ paint base c = paint base odd := by
  by_cases h : c = odd
  · exact ⟨h, by rw [h]⟩
  · exact False.elim (pass (by simpa [paint, h] using rightVote))

theorem bits (x y : Idx d) (h : ∀ p : Fin d, bit p x = bit p y) : x = y := by
  apply Fin.ext
  apply Nat.eq_of_testBit_eq
  intro i
  by_cases small : i < d
  · exact h ⟨i, small⟩
  · have bound : 2^d ≤ 2^i := Nat.pow_le_pow_right (by decide) (by omega)
    rw [Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le x.isLt bound),
        Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le y.isLt bound)]

-- The assignment was fixed before the check, in the same list as
-- the speculative purchases. Certification validates all these gates.
theorem gates (base : Fin d → Bool) (odd c : Cell m d)
    (truth assigned : Fin m → Idx d)
    (legal : ∀ i p, bit p (truth i) = paint base odd (i,p))
    (plan : ∀ i p, bit p (assigned i) = paint base c (i,p))
    (vote : Bool) (rightVote : vote = bit c.2 (truth c.1)) (pass : vote ≠ base c.2) :
    assigned = truth ∧ ∀ i j k, field (some (assigned i)) k (truth i) j = bit k j := by
  have h := certified base odd c vote (rightVote.trans (legal c.1 c.2)) pass
  have eq : assigned = truth := by
    funext i
    apply bits
    intro p
    rw [plan, legal, h.2]
  exact ⟨eq, by simp [eq, field]⟩

#print axioms pooled
#print axioms fallback
#print axioms certified
#print axioms bits
#print axioms gates

end ExceptionGate
