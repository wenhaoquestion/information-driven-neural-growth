import Init

/-!
A deterministic game on a product of finite integer intervals.
A block's position in the remaining list identifies the coordinate.
Thresholds may be negative after a disclosure. Fees and regret are natural.
-/
namespace Paid

structure Block where
  width : Nat
  fee : Nat

def width : List Block → Nat
  | [] => 0
  | b :: bs => b.width + width bs

def capped : List Block → Nat
  | [] => 0
  | b :: bs => min b.width (2 * b.fee) + capped bs

/-- All sums of complete assignments to the unobserved blocks. -/
inductive Possible : List Block → Nat → Prop where
  | nil : Possible [] 0
  | cons {b : Block} {bs : List Block} {x s : Nat} :
      x ≤ b.width → Possible bs s → Possible (b :: bs) (x+s)

def regret (edit : Bool) (t : Int) (s : Nat) : Nat :=
  if edit then (t - s).toNat else ((s : Int) - t).toNat

def stop (bs : List Block) (t : Int) : Nat :=
  min t.toNat ((width bs : Int) - t).toNat

def editNow (bs : List Block) (t : Int) : Bool :=
  decide (t.toNat < ((width bs : Int) - t).toNat)

def value (bs : List Block) (t : Int) : Nat :=
  min (stop bs t) (capped bs / 2)

/-- Every position in this list can be skipped by the fixed acquisition rule. -/
def Skip (bs : List Block) : Prop := ∀ b ∈ bs, b.width ≤ 2 * b.fee

/--
A proof of Can is a finite strategy certificate. At a leaf, one action has
to satisfy the bill for every possible completion. An internal node selects
one position before the reply and gives a continuation for every admissible
reply, with that coordinate removed and its fee charged on every branch.

With fixed = false all such trees are allowed. With fixed = true the next
query must be the first remaining position wider than twice its fee, and
one must then stop with the prescribed endpoint decision.
-/
inductive Can (fixed : Bool) : List Block → Int → Nat → Prop where
  | done {bs t budget} (edit : Bool) (ready : fixed = true → Skip bs ∧ edit = editNow bs t)
      (ok : ∀ s, Possible bs s → regret edit t s ≤ budget) :
      Can fixed bs t budget
  | ask (l : List Block) (b : Block) (r : List Block) {t : Int} {budget : Nat}
      (order : fixed = true → Skip l ∧ 2 * b.fee < b.width)
      (paid : b.fee ≤ budget)
      (next : ∀ x : Nat, x ≤ b.width →
        Can fixed (l ++ r) (t - x) (budget - b.fee)) :
      Can fixed (l ++ b :: r) t budget

private theorem zero_sum (bs : List Block) : Possible bs 0 := by
  induction bs with
  | nil => exact .nil
  | cons b bs ih => exact .cons (x := 0) (Nat.zero_le _) ih

private theorem full_sum (bs : List Block) : Possible bs (width bs) := by
  induction bs with
  | nil => exact .nil
  | cons b bs ih => exact .cons (Nat.le_refl _) ih

private theorem sum_le {bs s} (hs : Possible bs s) : s ≤ width bs := by
  induction hs with
  | nil => exact Nat.le_refl _
  | cons hx _ ih => exact Nat.add_le_add hx ih

theorem terminal (bs : List Block) (t : Int) (s : Nat) (hs : Possible bs s) :
    regret (editNow bs t) t s ≤ stop bs t := by
  have := sum_le hs
  simp only [editNow, regret, decide_eq_true_eq, stop]
  split <;> omega

private theorem terminal_lower (bs : List Block) (t : Int) (budget : Nat)
    (edit : Bool) (ok : ∀ s, Possible bs s → regret edit t s ≤ budget) :
    stop bs t ≤ budget := by
  have h₀ := ok 0 (zero_sum bs)
  have h₁ := ok _ (full_sum bs)
  cases edit <;> simp [regret, stop] at * <;> omega

private theorem capped_le (bs : List Block) : capped bs ≤ width bs := by
  induction bs with
  | nil => exact Nat.le_refl _
  | cons b bs ih =>
    rw [capped, width]
    omega

private theorem width_append (l r : List Block) :
    width (l ++ r) = width l + width r := by
  induction l with
  | nil => simp [width]
  | cons b l ih => simp [width, ih, Nat.add_assoc]

private theorem cap_append (l r : List Block) :
    capped (l ++ r) = capped l + capped r := by
  induction l with
  | nil => simp [capped]
  | cons b l ih => simp [capped, ih, Nat.add_assoc]

/-- Worst remaining bill after a prescribed first disclosure, excluding its fee. -/
def tailBill (l : List Block) (b : Block) (r : List Block) (t : Int) : Nat :=
  min (stop (l ++ b :: r) t) (capped (l ++ r) / 2)

private theorem reply_bound (l : List Block) (b : Block) (r : List Block)
    (t : Int) (x : Nat) (hx : x ≤ b.width) :
    value (l ++ r) (t - x) ≤ tailBill l b r t := by
  unfold value tailBill stop
  rw [width_append, width_append, width]
  omega

/-- An admissible reply attaining this bound, including off-center thresholds. -/
theorem adversary (l : List Block) (b : Block) (r : List Block) (t : Int) :
    ∃ x : Nat, x ≤ b.width ∧
      tailBill l b r t ≤ value (l ++ r) (t - x) := by
  let k := tailBill l b r t
  by_cases hz : k = 0
  · refine ⟨0, Nat.zero_le _, ?_⟩
    change k ≤ _
    omega
  have left : (k : Int) ≤ t := by
    have h : k ≤ t.toNat := by unfold k tailBill stop; omega
    omega
  have right : t + k ≤ (width (l ++ r) : Int) + b.width := by
    have h : k ≤ ((width (l ++ b :: r) : Int) - t).toNat := by
      unfold k tailBill stop
      omega
    rw [width_append, width] at h
    rw [width_append]
    omega
  have rem : 2 * k ≤ capped (l ++ r) := by unfold k tailBill; omega
  have hw := capped_le (l ++ r)
  let x := min b.width (t - k).toNat
  refine ⟨x, Nat.min_le_left _ _, ?_⟩
  have lo : (k : Int) ≤ t - x := by unfold x; omega
  have hi : t - x + k ≤ (width (l ++ r) : Int) := by unfold x; omega
  change k ≤ _
  unfold value stop
  omega

private theorem pay_bound (l : List Block) (b : Block) (r : List Block) (t : Int) :
    value (l ++ b :: r) t ≤ b.fee + tailBill l b r t := by
  unfold value tailBill
  rw [cap_append, capped, cap_append]
  omega

theorem lower {fixed bs t budget} (h : Can fixed bs t budget) :
    value bs t ≤ budget := by
  induction h with
  | done edit _ ok =>
    exact Nat.le_trans (Nat.min_le_left _ _) (terminal_lower _ _ _ edit ok)
  | @ask l b r t budget _ paid _ ih =>
    obtain ⟨x, hx, keep⟩ := adversary l b r t
    have hc := ih x hx
    have hp := pay_bound l b r t
    omega

private theorem skip_width (bs : List Block) (hs : Skip bs) :
    capped bs = width bs := by
  induction bs with
  | nil => rfl
  | cons b bs ih =>
    have h := hs b (by simp)
    have rest : Skip bs := fun a ha => hs a (by simp [ha])
    rw [capped, width, ih rest]
    omega

private theorem half (bs : List Block) (t : Int) : stop bs t ≤ width bs / 2 := by
  unfold stop
  omega

/-- The fixed-order plan even works with an arbitrary prefix of skipped blocks. -/
private theorem scan (bs l : List Block) (hl : Skip l) (t : Int) (budget : Nat)
    (enough : capped (l ++ bs) / 2 ≤ budget) :
    Can true (l ++ bs) t budget := by
  induction bs generalizing l t budget with
  | nil =>
    rw [List.append_nil] at enough ⊢
    rw [skip_width l hl] at enough
    refine .done (editNow l t) (fun _ => ⟨hl, rfl⟩) ?_
    intro s hs
    exact Nat.le_trans (terminal _ _ _ hs) (Nat.le_trans (half _ _) enough)
  | cons b bs ih =>
    by_cases h : b.width ≤ 2 * b.fee
    · have h' : Skip (l ++ [b]) := by
        intro a ha
        simp only [List.mem_append, List.mem_singleton] at ha
        rcases ha with ha | rfl
        · exact hl a ha
        · exact h
      have e : (l ++ [b]) ++ bs = l ++ b :: bs := by simp
      rw [← e] at enough ⊢
      exact ih _ h' _ _ enough
    · rw [cap_append, capped] at enough
      refine .ask l b bs (fun _ => ⟨hl, by omega⟩) (by omega) ?_
      intro x _
      apply ih l hl
      rw [cap_append]
      omega

theorem relax {bs t budget} (h : Can true bs t budget) :
    Can false bs t budget := by
  induction h with
  | done edit _ ok => exact .done edit (by simp) ok
  | ask l b r _ paid _ ih => exact .ask l b r (by simp) paid ih

/-- Commit to no acquisition on a tie, otherwise take the fixed scan. -/
def Fixed (bs : List Block) (t : Int) (budget : Nat) : Prop :=
  if stop bs t ≤ capped bs / 2 then
    ∀ s, Possible bs s → regret (editNow bs t) t s ≤ budget
  else Can true bs t budget

theorem achieve (bs : List Block) (t : Int) (budget : Nat)
    (h : value bs t ≤ budget) : Fixed bs t budget := by
  unfold value at h
  unfold Fixed
  split
  · intro s hs
    exact Nat.le_trans (terminal bs t s hs) (by omega)
  · have enough : capped bs / 2 ≤ budget := by omega
    exact scan bs [] (by simp [Skip]) t budget enough

theorem feasible {bs t budget} (h : Fixed bs t budget) : Can false bs t budget := by
  unfold Fixed at h
  split at h
  · exact .done _ (by simp) h
  · exact relax h

/-- A bill limit can be met by some deterministic strategy iff this fixed rule meets it. -/
theorem no_adaptive_gain (bs : List Block) (t : Int) (budget : Nat) :
    Can false bs t budget ↔ Fixed bs t budget :=
  ⟨fun h => achieve bs t budget (lower h), feasible⟩

theorem exact_budget (bs : List Block) (t : Int) (budget : Nat) :
    Can false bs t budget ↔ value bs t ≤ budget :=
  ⟨lower, fun h => feasible (achieve bs t budget h)⟩

/-- Cost of insisting on a particular first query followed by optimal continuation. -/
theorem first_query (l : List Block) (b : Block) (r : List Block)
    (t : Int) (budget : Nat) :
    (b.fee ≤ budget ∧ ∀ x : Nat, x ≤ b.width →
      Can false (l ++ r) (t - x) (budget - b.fee)) ↔
      b.fee + tailBill l b r t ≤ budget := by
  constructor
  · rintro ⟨paid, next⟩
    obtain ⟨x, hx, keep⟩ := adversary l b r t
    have h := lower (next x hx)
    omega
  · intro ok
    refine ⟨by omega, ?_⟩
    intro x hx
    apply (exact_budget _ _ _).mpr
    have h := reply_bound l b r t x hx
    omega

end Paid

#print axioms Paid.terminal
#print axioms Paid.adversary
#print axioms Paid.lower
#print axioms Paid.relax
#print axioms Paid.achieve
#print axioms Paid.feasible
#print axioms Paid.no_adaptive_gain
#print axioms Paid.exact_budget
#print axioms Paid.first_query
