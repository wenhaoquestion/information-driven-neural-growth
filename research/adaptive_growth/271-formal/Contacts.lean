import Truncate
import Fifth
import Tree
import Shadow

namespace Ordinary

open BatchGap BatchGap.Nested Noisy Seven
variable {m d : Nat}

-- Projecting the capped purchases onto disjoint rows never double
-- counts, even for repeated fields or identical targets on many rows.
theorem addRow (ids : List (Fin m)) (q : Fin m × Column d)
    (qs : Batch d m) :
    total (fun i => (project i (q :: qs)).length) ids =
      total (fun i => (project i qs).length) ids + ids.count q.1 := by
  induction ids with
  | nil => simp [total]
  | cons i is ih =>
    rw [total, total, ih, List.count_cons]
    by_cases h : q.1 = i
    · subst i
      simp [project]
      omega
    · simp [project, h, Ne.symm h]
      omega

private theorem once (ids : List (Fin m)) (nd : ids.Nodup) (j : Fin m) :
    ids.count j ≤ 1 := by
  induction ids with
  | nil => simp
  | cons i is ih =>
    obtain ⟨fresh, rest⟩ := List.nodup_cons.mp nd
    by_cases h : i = j
    · subst i
      simp [List.count_eq_zero_of_not_mem fresh]
    · simpa [List.count_cons, h] using ih rest

theorem disjoint (ids : List (Fin m)) (nd : ids.Nodup) (qs : Batch d m) :
    total (fun i => (project i qs).length) ids ≤ qs.length := by
  induction qs with
  | nil =>
    clear nd
    induction ids with
    | nil => exact Nat.le_refl _
    | cons i is ih => simpa [total, project] using ih
  | cons q qs ih =>
    have once := once ids nd q.1
    rw [addRow, List.length_cons]
    omega

-- Count real contact with the full pair, ignoring field-only touches.
def target (u v : Idx d) : Column d → Bool
  | .address _ _ _ => false
  | .probe i j _ _ => decide (u = i ∧ v = j)

def missed (u v : Idx d) (xs : List (Column d)) :=
  if xs.any (target u v) then 0 else 1

def cheap (z : Nat) (u v : Idx d) (xs : List (Column d)) :=
  if xs.length ≤ z ∧ xs.any (target u v) then 1 else 0

theorem unseen (u v : Idx d) (xs : List (Column d)) (miss : missed u v xs = 1) :
    replies Nested.read xs u v false = replies Nested.read xs u v true := by
  apply blind
  intro q hq
  cases q with
  | address => trivial
  | probe i j t f =>
    by_cases h : u = i ∧ v = j
    · have hit := List.any_eq_true.mpr
        (show ∃ q ∈ xs, target u v q = true from ⟨_, hq, by simp [target, h]⟩)
      simp [missed, hit] at miss
    · change u ≠ i ∨ v ≠ j
      by_cases a : u = i
      · exact Or.inr (fun b => h ⟨a, b⟩)
      · exact Or.inl a

-- For every path after truncation, a row missing its pair, making a
-- cheap hit, or spending at least z+1 pays its share of the bound.
theorem contacts (ids : List (Fin m)) (nd : ids.Nodup)
    (qs : Batch d m) (u v : Fin m → Idx d) (k z : Nat) (limit : qs.length ≤ k) :
    ids.length * (z+1) ≤ k +
      (z+1) * (total (fun i => missed (u i) (v i) (project i qs)) ids +
               total (fun i => cheap z (u i) (v i) (project i qs)) ids) := by
  apply Nat.le_trans _ (Nat.add_le_add_right (Nat.le_trans (disjoint ids nd qs) limit) _)
  clear nd
  induction ids with
  | nil => simp [total]
  | cons i is ih =>
    have localBound : z+1 ≤ (project i qs).length +
        (z+1) * (missed (u i) (v i) (project i qs) +
                 cheap z (u i) (v i) (project i qs)) := by
      by_cases h : (project i qs).any (target (u i) (v i)) = true
      · by_cases small : (project i qs).length ≤ z <;> simp [missed, cheap, h, small] <;> omega
      · simp [missed, cheap, h]
    simp only [total, List.length_cons, Nat.succ_mul, Nat.mul_add] at ih localBound ⊢
    omega

#print axioms addRow
#print axioms disjoint
#print axioms unseen
#print axioms contacts

end Ordinary
