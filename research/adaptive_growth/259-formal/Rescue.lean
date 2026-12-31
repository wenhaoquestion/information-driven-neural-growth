import Certificate

namespace ExceptionGate

open BatchGap.Nested Noisy
variable {d m : Nat}

def test (u v : Idx d) (f : Bool) : Column d :=
  .probe u v ⟨0, Nat.mul_pos (by decide) (Nat.two_pow_pos _)⟩ f

-- For every geometry and both action bits. Wrong gate and wrong
-- target in the active gate both give opposite orientations.
theorem validation (u v i j : Idx d) (b f : Bool) :
    BatchGap.Nested.read (test u v f) i j b = if i = u ∧ j = v then b else f := by
  by_cases hi : i = u <;> by_cases hj : j = v <;>
    simp [test, BatchGap.Nested.read, hi, hj]

-- Fresh inner votes in the common block, followed by validation
-- there. A fallback overflow forces at least s distinct ordinary
-- failures even with arbitrary behavior on the exceptional row.
theorem overflow (common : Idx d) (odd : Cell m d) (truth inner guess : Fin m → Idx d)
    (action : Fin m → Bool) (reply : Fin m → Bool → Bool)
    (legal : ∀ i p, bit p (truth i) = paint (fun k => bit k common) odd (i,p))
    (rejected : List (Fin m)) (nd : rejected.Nodup)
    (diff : ∀ i ∈ rejected, reply i false ≠ reply i true)
    (s : Nat) (excess : s < rejected.length) :
    ∃ xs : List (Fin m), xs.Nodup ∧ s ≤ xs.length ∧
      ∀ i ∈ xs, i ∈ rejected ∧ i ≠ odd.1 ∧ truth i = common ∧
        ((∃ p, bit p (guess i) ≠ field (some common) p (truth i) (inner i)) ∨
          ∃ f, reply i f ≠ BatchGap.Nested.read (test common (guess i) f) (truth i) (inner i) (action i)) := by
  let xs := rejected.filter fun i => i != odd.1
  have sub : rejected ⊆ odd.1 :: xs := by
    intro i hi
    by_cases h : i = odd.1 <;> simp [h, xs, hi]
  have bound := nd.length_le_of_subset sub
  rw [List.length_cons] at bound
  refine ⟨xs, nd.sublist List.filter_sublist, by omega, ?_⟩
  intro i hi
  have mem := (List.mem_filter.mp hi).1
  have ne : i ≠ odd.1 := by simpa using (List.mem_filter.mp hi).2
  have eq : truth i = common := by
    apply bits
    intro p
    have h : (i,p) ≠ odd := fun e => ne (congrArg Prod.fst e)
    rw [legal]
    simp [paint, h]
  refine ⟨mem, ne, eq, ?_⟩
  apply Classical.byContradiction
  intro clean
  have hit : guess i = inner i := by
    apply bits
    intro p
    apply Classical.byContradiction
    intro miss
    exact clean (Or.inl ⟨p, by simpa [field, eq] using miss⟩)
  have vote (f : Bool) : reply i f = action i := by
    apply Classical.byContradiction
    intro wrong
    exact clean (Or.inr ⟨f, by simpa [validation, eq, hit] using wrong⟩)
  exact diff i mem ((vote false).trans (vote true).symm)

-- Seven entries are the numbers of reads bought in chronological
-- order. In the fallback the second list may already have been paid.
def fees (d m h t p s r z : Nat) (offered passed : Bool) :=
  [m*d*h, if offered then t + m*d*h else 0] ++
  if passed then
    [m*(2*t), r*(d*p), r*(2*t), min z s * (d*t), min z s * t]
  else
    [m*(d*p), m*(2*t), min z s * (d*t), min z s * (d*t), min z s * t]

def reserve (d m h t p s : Nat) :=
  m*d*h + (t + m*d*h) + m*(2*t) + m*(d*p) + m*(2*t) +
    (s*(d*t) + s*(d*t) + s*t)

theorem cap (d m h t p s r z : Nat) (offered passed : Bool) (first : r ≤ m) :
    (fees d m h t p s r z offered passed).length = 7 ∧
    (fees d m h t p s r z offered passed).sum ≤ reserve d m h t p s := by
  have a := Nat.mul_le_mul_right (d*p) first
  have b := Nat.mul_le_mul_right (2*t) first
  have c := Nat.mul_le_mul_right (d*t) (Nat.min_le_right z s)
  have e := Nat.mul_le_mul_right t (Nat.min_le_right z s)
  cases offered <;> cases passed <;> simp [fees, reserve] <;> omega

#print axioms validation
#print axioms overflow
#print axioms cap

end ExceptionGate
