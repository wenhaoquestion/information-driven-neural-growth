import Init

namespace Selection

variable {W Q : Type}

-- true means edit. Truncation at zero is part of the regret.
def regret (total : W → Int) (threshold : Int) (edit : Bool) (w : W) : Nat :=
  if edit then (threshold - total w).toNat else (total w - threshold).toNat

def fiber (read : Q → W → Nat) (ws : List W) (q : Q) (x : Nat) :=
  ws.filter (fun w => decide (read q w = x))

-- Feasibility at a remaining budget. A certificate chooses a single action at
-- each leaf. Occurrences in the remaining list denote separate positions.
inductive Adaptive (read : Q → W → Nat) (fee : Q → Nat) (loss : Bool → W → Nat) :
    List W → List Q → Nat → Prop where
  | stop {ws qs k} (act : Bool) (ok : ∀ w ∈ ws, loss act w ≤ k) :
      Adaptive read fee loss ws qs k
  | ask {ws k} (l : List Q) (q : Q) (r : List Q) (paid : fee q ≤ k)
      (next : ∀ x, Adaptive read fee loss (fiber read ws q x) (l ++ r) (k - fee q)) :
      Adaptive read fee loss ws (l ++ q :: r) k

inductive Fixed (read : Q → W → Nat) (fee : Q → Nat) (loss : Bool → W → Nat) :
    List W → List Q → Nat → Prop where
  | stop {ws qs k} (act : Bool) (ok : ∀ w ∈ ws, loss act w ≤ k) :
      Fixed read fee loss ws qs k
  | ask {ws k} (q : Q) (r : List Q) (paid : fee q ≤ k)
      (next : ∀ x, Fixed read fee loss (fiber read ws q x) r (k - fee q)) :
      Fixed read fee loss ws (q :: r) k

variable {read : Q → W → Nat} {fee : Q → Nat} {loss : Bool → W → Nat}
  {ws : List W} {qs : List Q} {k : Nat}

theorem fixedToAdaptive (h : Fixed read fee loss ws qs k)
    {original : List Q} (perm : qs.Perm original) :
    Adaptive read fee loss ws original k := by
  induction h generalizing original with
  | stop a ok => exact .stop a ok
  | ask q r paid _ ih =>
    obtain ⟨l, t, rfl⟩ := List.append_of_mem (perm.mem_iff.mp (List.mem_cons_self ..))
    have rest : r.Perm (l ++ t) := (perm.trans List.perm_middle).cons_inv
    exact .ask l q t paid (fun x => ih x rest)

private theorem separate (read : Q → W → Nat) (ws : List W) (q : Q)
    {x y : Nat} (ne : x ≠ y) :
    (fiber read ws q x).length + (fiber read ws q y).length ≤ ws.length := by
  induction ws with
  | nil => simp [fiber]
  | cons w ws ih =>
    unfold fiber at *
    by_cases hx : read q w = x
    · simp [hx, ne]
      omega
    · by_cases hy : read q w = y
      · simp [hy, Ne.symm ne]
        omega
      · simp [hx, hy]
        omega

private theorem known (free : ∀ w, ∃ a, loss a w = 0) (small : ws.length ≤ 1) :
    Fixed read fee loss ws qs k := by
  cases ws with
  | nil => exact .stop false (by simp)
  | cons w tail =>
    cases tail with
    | nil =>
      obtain ⟨a, ha⟩ := free w
      exact .stop a (by simp [ha])
    | cons => simp at small

-- At most one reply can require more information. Commit to its tail order.
theorem smallSupport (free : ∀ w, ∃ a, loss a w = 0)
    (h : Adaptive read fee loss ws qs k) (small : ws.length ≤ 3) :
    ∃ order, order.Perm qs ∧ Fixed read fee loss ws order k := by
  induction h with
  | @stop ws qs k a ok => exact ⟨qs, .refl _, .stop a ok⟩
  | @ask ws k l q r paid _ ih =>
    have tail : ∃ t, t.Perm (l ++ r) ∧
        ∀ x, Fixed read fee loss (fiber read ws q x) t (k - fee q) := by
      by_cases many : ∃ x, 2 ≤ (fiber read ws q x).length
      · obtain ⟨x, hx⟩ := many
        have le : (fiber read ws q x).length ≤ ws.length := List.length_filter_le _ _
        obtain ⟨t, perm, win⟩ := ih x (Nat.le_trans le small)
        refine ⟨t, perm, fun y => ?_⟩
        by_cases eq : x = y
        · exact eq ▸ win
        · have := separate read ws q eq
          exact known free (by omega)
      · refine ⟨l ++ r, .refl _, fun x => known free ?_⟩
        have : ¬ 2 ≤ (fiber read ws q x).length := fun h => many ⟨x, h⟩
        omega
    obtain ⟨t, perm, win⟩ := tail
    exact ⟨q :: t, (List.Perm.cons q perm).trans List.perm_middle.symm, .ask q t paid win⟩

theorem thresholdFloor (total : W → Int) (threshold : Int)
    (small : ws.length ≤ 3) :
    Adaptive read fee (regret total threshold) ws qs k ↔
      ∃ order, order.Perm qs ∧ Fixed read fee (regret total threshold) ws order k := by
  constructor
  · intro h
    apply smallSupport _ h small
    intro w
    by_cases le : total w ≤ threshold
    · exact ⟨false, by simp [regret] <;> omega⟩
    · exact ⟨true, by simp [regret] <;> omega⟩
  · rintro ⟨_, perm, win⟩
    exact fixedToAdaptive win perm

#print axioms fixedToAdaptive
#print axioms smallSupport
#print axioms thresholdFloor

end Selection
