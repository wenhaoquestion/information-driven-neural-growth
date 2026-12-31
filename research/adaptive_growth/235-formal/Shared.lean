import Fifth

namespace Grouped

open BatchGap BatchGap.Nested Noisy Feedback Synchronized Seven
variable {d m g : Nat}

-- Pool all reads on the same group. Repeated reads and reads bought
-- on different members of the group all remain separate occurrences.
def pooled (group : Fin m → Fin g) (qs : List (Fin m × Column d)) :=
  qs.map (fun q => (group q.1, q.2))

theorem outerCount (group : Fin m → Fin g) (xs : List (Fin g)) (nd : xs.Nodup)
    (base : Fin g → Idx d) (alts : Fin g → List (Idx d)) (N : Nat)
    (layers : ∀ i ∈ xs, ∀ p : Fin d,
      d * total (fun w => if bit p (base i) = bit p w then 0 else 1) (alts i) ≤ 3*N)
    (qs : List (Fin m × Column d)) :
    d * total (fun i => total (movesAt base (pooled group qs) i) (alts i)) xs ≤
      qs.length * (3*N) := by
  rw [counted]
  exact fourth xs nd base alts N layers _ _ (by simp [pooled])

-- An accounting map only. A gate in the actual block changes as
-- one coordinate of the inner word. Probes cover their inner target.
def liftGate (u : Idx d) : Column d → Column d
  | .address (some i) p f =>
    if u = i then .address none p f else .address (some (zero d)) p f
  | .address none p f => .address (some (zero d)) p f
  | .probe _ j t f => .probe j j t f

def lifted (u : Fin m → Idx d) (qs : List (Fin m × Column d)) :=
  qs.map (fun q => (q.1, liftGate (u q.1) q.2))

theorem onEdit (u : Fin m → Idx d) (i : Fin m) (qs : List (Fin m × Column d)) :
    project i (lifted u qs) = (project i qs).map (liftGate (u i)) := by
  induction qs with
  | nil => rfl
  | cons q qs ih =>
    change project i ((q.1, liftGate (u q.1) q.2) :: lifted u qs) = _
    by_cases h : q.1 = i <;> simp [project, ih, h]

theorem cost (u j w : Idx d) (qs : List (Column d)) :
    total (changeAt j w) (qs.map (liftGate u)) = total (delta u j w) qs := by
  induction qs with
  | nil => rfl
  | cons q qs ih =>
    rw [List.map_cons, total, ih, total]
    congr 1
    cases q with
    | probe => rfl
    | address gate p f =>
      cases gate with
      | none => rfl
      | some i =>
        by_cases h : u = i <;> by_cases b : bit p j = bit p w <;>
          simp [liftGate, changeAt, delta, h, b]

def remaining (alts : Fin m → List (Idx d)) (qs : List (Fin m × Column d))
    (last : Fin m → List (Column d)) (i : Fin m) :=
  (alts i).filter (fun w => decide (w ∉ (project i qs ++ last i).map inner))

theorem targets (u : Fin m → Idx d) (alts : Fin m → List (Idx d))
    (qs : List (Fin m × Column d)) (last : Fin m → List (Column d)) :
    leftOver alts (lifted u qs) (fun i => (last i).map (liftGate (u i))) =
      remaining alts qs last := by
  funext i
  have name : owner ∘ liftGate (u i) = inner := by
    funext q
    cases q with
    | probe => rfl
    | address gate p f =>
      cases gate with
      | none => rfl
      | some j => by_cases h : u i = j <;> simp [liftGate, owner, outer, inner, h]
  unfold leftOver remaining
  rw [onEdit, ← List.map_append]
  congr 1
  funext w
  unfold untouchedAt
  rw [List.map_map, name]

-- For fixed randomness the mark may change the last purchase.
-- All candidate marks still face a common paid prefix.
theorem innerCount (xs : List (Fin m)) (nd : xs.Nodup) (u base : Fin m → Idx d)
    (alts : Fin m → List (Idx d)) (N K A : Nat)
    (layers : ∀ i ∈ xs, (alts i).Nodup ∧ (alts i).length = N)
    (balanced : ∀ i ∈ xs, ∀ p : Fin d,
      d * total (fun w => if bit p (base i) = bit p w then 0 else 1) (alts i) ≤ 3*N)
    (qs : List (Fin m × Column d)) (cap : qs.length ≤ K)
    (last : Fin m → List (Column d))
    (limit : ∀ i ∈ xs, (project i qs).length + (last i).length ≤ K) :
    xs.length * N ≤ xs.length * K + total (fun i => (remaining alts qs last i).length) xs ∧
    d * total (fun i => total (fun w => A + total (delta (u i) (base i) w) (project i qs))
      (remaining alts qs last i)) xs ≤ d * (xs.length * N * A) + K * (3*N) := by
  let tail := fun i => (last i).map (liftGate (u i))
  have a := survivors xs alts N K (lifted u qs) tail layers (by
    intro i hi
    simpa only [onEdit, tail, List.length_map] using
      (show (project i qs).length + (last i).length ≤ K from limit i hi))
  have b := fifth xs nd base alts N K A (fun i hi => (layers i hi).2) balanced
    (lifted u qs) (by simpa [lifted]) tail
  simp only [tail, targets, movesAt, onEdit, cost] at a b
  exact ⟨a,b⟩

#print axioms outerCount
#print axioms onEdit
#print axioms cost
#print axioms targets
#print axioms innerCount

end Grouped
