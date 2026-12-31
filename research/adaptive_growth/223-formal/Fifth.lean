import Fourth

namespace Seven

open BatchGap BatchGap.Nested Noisy Feedback Synchronized
variable {d m : Nat}

-- The whole joint purchase up to and including list five is common.
def project (i : Fin m) : List (Fin m × Column d) → List (Column d)
  | [] => []
  | q :: qs => if q.1 = i then q.2 :: project i qs else project i qs

-- List six may already know the marked edit i. Filter separately for
-- each i. There is no common sixth purchase across marks in this bound.
def untouchedAt (qs : List (Column d)) (w : Idx d) := decide (w ∉ qs.map owner)

def leftOver (alts : Fin m → List (Idx d)) (qs : List (Fin m × Column d))
    (six : Fin m → List (Column d)) (i : Fin m) :=
  (alts i).filter (untouchedAt (project i qs ++ six i))

theorem survivors (xs : List (Fin m)) (alts : Fin m → List (Idx d))
    (N K : Nat) (qs : List (Fin m × Column d)) (six : Fin m → List (Column d))
    (layers : ∀ i ∈ xs, (alts i).Nodup ∧ (alts i).length = N)
    (cap : ∀ i ∈ xs, (project i qs).length + (six i).length ≤ K) :
    xs.length * N ≤ xs.length * K + total (fun i => (leftOver alts qs six i).length) xs := by
  have count (us : List (Idx d)) (rs : List (Column d)) :
      total (fun u => if u ∈ rs.map owner then 0 else 1) us =
        (us.filter (untouchedAt rs)).length := by
    induction us with
    | nil => rfl
    | cons u us ih =>
      rw [total, ih]
      by_cases h : u ∈ rs.map owner <;> simp [untouchedAt, h, Nat.add_comm]
  induction xs with
  | nil => simp [total]
  | cons i is ih =>
    obtain ⟨nd, len⟩ := layers i (by simp)
    have one := coverage (alts i) nd (project i qs ++ six i)
    rw [len, count, List.length_append] at one
    have each : N ≤ K + (leftOver alts qs six i).length :=
      Nat.le_trans one (Nat.add_le_add_right (cap i (by simp)) _)
    have rest := ih (fun j h => layers j (by simp [h])) (fun j h => cap j (by simp [h]))
    rw [List.length_cons, Nat.succ_mul, Nat.succ_mul, total]
    omega

private theorem swap {α β : Type} (xs : List α) (ys : List β) (f : α → β → Nat) :
    total (fun x => total (f x) ys) xs = total (fun y => total (fun x => f x y) xs) ys := by
  induction xs with
  | nil =>
    induction ys with
    | nil => rfl
    | cons y ys ih => simpa [total] using ih
  | cons x xs ih =>
    rw [total, ih]
    clear ih
    induction ys with
    | nil => rfl
    | cons y ys ih =>
      simp only [total] at ih ⊢
      omega

def movesAt (base : Fin m → Idx d) (qs : List (Fin m × Column d))
    (i : Fin m) (w : Idx d) := total (changeAt (base i) w) (project i qs)

-- Convert from purchases grouped by edit and alternative to the
-- occurrence count in the synchronized single-layer theorem.
theorem counted (xs : List (Fin m)) (base : Fin m → Idx d)
    (alts : Fin m → List (Idx d)) (qs : List (Fin m × Column d)) :
    total (fun i => total (movesAt base qs i) (alts i)) xs =
      total (moves xs base alts) qs := by
  let f := fun (i : Fin m) (q : Fin m × Column d) =>
    if q.1 = i then total (fun w => changeAt (base i) w q.2) (alts i) else 0
  change _ = total (fun q => total (fun i => f i q) xs) qs
  rw [← swap xs qs f]
  suffices e : ∀ i, total (movesAt base qs i) (alts i) = total (f i) qs by
    exact congrArg (fun g => total g xs) (funext e)
  intro i
  unfold movesAt
  rw [swap (alts i) (project i qs) (changeAt (base i))]
  induction qs with
  | nil => rfl
  | cons q qs ih =>
    rw [project, total]
    by_cases h : q.1 = i
    · rw [ite_eq_left h, total, ih]
      simp [f, h]
    · rw [ite_eq_right h, ih]
      simp [f, h]

private theorem sub {α : Type} (f : α → Nat) (p : α → Bool) (xs : List α) (a : Nat) :
    total (fun x => a + f x) (xs.filter p) ≤ xs.length * a + total f xs := by
  induction xs with
  | nil => simp [total]
  | cons x xs ih =>
    cases h : p x <;> simp only [List.filter, h,
      total, List.length_cons, Nat.succ_mul] <;> omega

-- On the surviving mark/block pairs, charge the earlier group cost A
-- once per pair and the second change only to the marked edit.
theorem fifth (xs : List (Fin m)) (nd : xs.Nodup) (base : Fin m → Idx d)
    (alts : Fin m → List (Idx d)) (N K A : Nat)
    (lengths : ∀ i ∈ xs, (alts i).length = N)
    (balanced : ∀ i ∈ xs, ∀ p : Fin d,
      d * total (fun w => if bit p (base i) = bit p w then 0 else 1) (alts i) ≤ 3*N)
    (qs : List (Fin m × Column d)) (cap : qs.length ≤ K)
    (six : Fin m → List (Column d)) :
    d * total (fun i => total (fun w => A + movesAt base qs i w)
      (leftOver alts qs six i)) xs ≤ d * (xs.length * N * A) + K * (3*N) := by
  have cost (ys : List (Fin m)) (len : ∀ i ∈ ys, (alts i).length = N) :
      total (fun i => total (fun w => A + movesAt base qs i w)
        (leftOver alts qs six i)) ys ≤
      ys.length * N * A + total (fun i => total (movesAt base qs i) (alts i)) ys := by
    induction ys with
    | nil => simp [total]
    | cons i is ih =>
      have each := sub (movesAt base qs i) (untouchedAt (project i qs ++ six i)) (alts i) A
      rw [len i (by simp)] at each
      have rest := ih (fun j h => len j (by simp [h]))
      simp only [total, List.length_cons, Nat.succ_mul, Nat.add_mul]
      unfold leftOver at *
      omega
  have h := Nat.mul_le_mul_left d (cost xs lengths)
  rw [Nat.mul_add, counted] at h
  exact Nat.le_trans h (Nat.add_le_add_left (fourth xs nd base alts N balanced qs K cap) _)

#print axioms survivors
#print axioms counted
#print axioms fifth

end Seven
