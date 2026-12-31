import Late

namespace Late
open BatchGap BatchGap.Nested Noisy Feedback Width Synchronized

variable {m d : Nat}

def project (i : Fin m) (qs : List (Fin m × Read d)) :=
  qs.filterMap fun q => if q.1 = i then some q.2 else none

-- This expansion is for counting, never for sampling.
def positions (qs : List (Fin m × Read d)) :=
  qs.flatMap fun q => (outerInputs q.2).map fun c => (q.1, c)

theorem lengthBound (qs : List (Fin m × Read d)) (s : Nat)
    (limit : ∀ q ∈ qs, (outerInputs q.2).length ≤ s) :
    (positions qs).length ≤ qs.length * s := by
  induction qs with
  | nil => simp [positions]
  | cons q qs ih =>
    have rest := ih (fun x hx => limit x (by simp [hx]))
    unfold positions at *
    rw [List.flatMap_cons, List.length_append, List.length_map, List.length_cons,
      Nat.succ_mul, Nat.add_comm]
    exact Nat.add_le_add rest (limit q (by simp))

private theorem projected (qs : List (Fin m × Read d)) (i : Fin m) (v u : Idx d) :
    total (fun p => if p.1 = i then changeAt v u p.2 else 0) (positions qs) =
    exposure v u (project i qs) := by
  have add {I : Type} (g : I → Nat) (xs ys : List I) :
      total g (xs ++ ys) = total g xs + total g ys := by
    induction xs with
    | nil => simp [total]
    | cons x xs ih => simp [total, ih, Nat.add_assoc]
  let f := fun p : Fin m × Column d => if p.1 = i then changeAt v u p.2 else 0
  have one (j : Fin m) (cs : List (Column d)) :
      total f (cs.map fun c => (j,c)) = if j = i then total (changeAt v u) cs else 0 := by
    induction cs with
    | nil => simp [total]
    | cons c cs ih =>
      rw [List.map_cons, total, ih]
      by_cases eq : j = i <;> simp [f, eq, total]
  change total f (positions qs) = _
  unfold positions exposure project
  induction qs with
  | nil => rfl
  | cons q qs ih =>
    rw [List.flatMap_cons, add, one, ih, List.filterMap_cons]
    by_cases eq : q.1 = i
    · simp [eq, add]
    · simp [eq]

private theorem swap {I J : Type} (xs : List I) (ys : List J) (f : I → J → Nat) :
    total (fun i => total (f i) ys) xs = total (fun j => total (fun i => f i j) xs) ys := by
  induction xs with
  | nil =>
    induction ys with
    | nil => rfl
    | cons y ys ih => simpa [total] using ih
  | cons x xs ih =>
    rw [total, ih]
    clear ih
    induction ys with
    | nil => simp [total]
    | cons y ys hy =>
      rw [total, total, total, total]
      omega

theorem counted (xs : List (Fin m)) (base : Fin m → Idx d)
    (alts : Fin m → List (Idx d)) (qs : List (Fin m × Read d)) :
    total (fun i => total (fun u => exposure (base i) u (project i qs)) (alts i)) xs =
      total (moves xs base alts) (positions qs) := by
  simp only [← projected]
  have per (i : Fin m) (p : Fin m × Column d) :
      total (fun u => if p.1 = i then changeAt (base i) u p.2 else 0) (alts i) =
        if p.1 = i then total (fun u => changeAt (base i) u p.2) (alts i) else 0 := by
    by_cases eq : p.1 = i
    · simp [eq]
    · simp only [eq, ↓reduceIte]
      induction alts i with
      | nil => rfl
      | cons u us ih => simp [total, ih]
  have inner (i : Fin m) :
      total (fun u => total (fun p => if p.1 = i then changeAt (base i) u p.2 else 0)
        (positions qs)) (alts i) =
      total (fun p => if p.1 = i then
        total (fun u => changeAt (base i) u p.2) (alts i) else 0) (positions qs) := by
    rw [swap (alts i) (positions qs)
      (fun u p => if p.1 = i then changeAt (base i) u p.2 else 0)]
    simp only [per]
  simp only [inner]
  exact swap xs (positions qs) (fun i p => if p.1 = i then
    total (fun u => changeAt (base i) u p.2) (alts i) else 0)

-- Sum over the possible marks AND their distance-three alternatives.
-- No restriction on the width of the inner functions is needed.
theorem fourthWide (xs : List (Fin m)) (nd : xs.Nodup) (base : Fin m → Idx d)
    (alts : Fin m → List (Idx d)) (N : Nat)
    (balanced : ∀ i ∈ xs, ∀ p : Fin d,
      d * total (fun u => if bit p (base i) = bit p u then 0 else 1) (alts i) ≤ 3*N)
    (qs : List (Fin m × Read d)) (s K : Nat)
    (limit : ∀ q ∈ qs, (outerInputs q.2).length ≤ s) (cap : qs.length ≤ K) :
    d * total (fun i => total (fun u => exposure (base i) u (project i qs)) (alts i)) xs ≤
      K * s * (3*N) := by
  rw [counted]
  exact fourth xs nd base alts N balanced _ _
    (Nat.le_trans (lengthBound qs s limit) (Nat.mul_le_mul_right _ cap))

#print axioms lengthBound
#print axioms counted
#print axioms fourthWide

end Late
