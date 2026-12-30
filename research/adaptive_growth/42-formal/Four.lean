import Selection

namespace Selection.Four

inductive Signal where
  | A | B | C
  deriving DecidableEq
open Signal

abbrev Row := Nat × Nat × Nat

def worlds : List Row := [(0,0,1), (0,1,1), (1,0,0), (1,0,1)]
def slots := (List.replicate 6 [A, B, C]).flatten
def read (q : Signal) (w : Row) : Nat :=
  match q with
  | A => w.1
  | B => w.2.1
  | C => w.2.2

def fee (_ : Signal) := 1
def total (w : Row) := Int.ofNat (slots.map (fun q => read q w)).sum
def loss := regret total 9

theorem support :
    slots.length = 18 ∧ (worlds.map (fun w => slots.map (fun q => read q w))).Nodup ∧
    worlds.length = 4 ∧ ∀ q ∈ slots, (∀ w ∈ worlds, read q w ≤ 1) ∧
      (∃ w ∈ worlds, read q w = 0) ∧ (∃ w ∈ worlds, read q w = 1) := by
  decide

-- A prefix as long as the budget includes every query affordable with unit fees.
-- Two rows agreeing on it share a feasible terminal action if the order succeeds.
private theorem common {ws : List Row} {order : List Signal} {k n : Nat} {u v : Row}
    (h : Fixed read fee loss ws order k) (hu : u ∈ ws) (hv : v ∈ ws)
    (le : k ≤ n) (same : ∀ q ∈ order.take n, read q u = read q v) :
    ∃ a, loss a u ≤ k ∧ loss a v ≤ k := by
  induction h generalizing n with
  | stop a ok => exact ⟨a, ok u hu, ok v hv⟩
  | @ask ws k q r paid _ ih =>
    unfold fee at paid
    cases n with
    | zero => omega
    | succ n =>
      have e := same q (by simp)
      have u' : u ∈ fiber read ws q (read q u) := by simp [fiber, hu]
      have v' : v ∈ fiber read ws q (read q u) := by simp [fiber, hv, e]
      obtain ⟨a, au, av⟩ := ih (read q u) u' v' (n := n)
        (by unfold fee; omega) (fun p hp => same p (by simp [hp]))
      exact ⟨a, Nat.le_trans au (Nat.sub_le ..), Nat.le_trans av (Nat.sub_le ..)⟩

private theorem two (order : List Signal) :
    ∃ i j : Signal, ∀ q ∈ order.take 2, q = i ∨ q = j := by
  match order with
  | [] => exact ⟨A, A, by simp⟩
  | [i] => exact ⟨i, i, by simp⟩
  | i :: j :: _ => exact ⟨i, j, by simp⟩

private theorem clash (i j : Signal) :
    ∃ u ∈ worlds, ∃ v ∈ worlds, read i u = read i v ∧ read j u = read j v ∧
      loss true u = 3 ∧ loss false v = 3 := by
  cases i <;> cases j <;> decide

theorem fixedBill (order : List Signal) (k : Nat) :
    Fixed read fee loss worlds order k ↔ 3 ≤ k := by
  constructor
  · intro h
    by_cases le : k ≤ 2
    · obtain ⟨i, j, cover⟩ := two order
      obtain ⟨u, hu, v, hv, ei, ej, edit, keep⟩ := clash i j
      obtain ⟨a, au, av⟩ := common h hu hv le (by
        intro q hq
        rcases cover q hq with rfl | rfl
        · exact ei
        · exact ej)
      cases a <;> omega
    · omega
  · intro hk
    have ok : ∀ w ∈ worlds, loss false w ≤ 3 := by decide
    exact .stop false (fun w hw => Nat.le_trans (ok w hw) hk)

private theorem zero {ws : List Row} {qs : List Signal} {k : Nat}
    (h : Adaptive read fee loss ws qs k) (free : k = 0) :
    Fixed read fee loss ws qs k := by
  cases h with
  | stop a ok => exact .stop a ok
  | ask _ _ _ price _ => unfold fee at price; omega

-- A budget below two cannot support a second purchase on any branch.
private theorem one {qs : List Signal} {k : Nat}
    (h : Adaptive read fee loss worlds qs k) (lt : k < 2) :
    ∃ order, Fixed read fee loss worlds order k := by
  cases h with
  | stop a ok => exact ⟨qs, .stop a ok⟩
  | ask l q r paid next =>
    refine ⟨q :: (l ++ r), .ask q _ paid ?_⟩
    intro x
    exact zero (next x) (by unfold fee; omega)

-- If A is zero, B determines the action. Otherwise C does.
private theorem leaf {x y : Nat} {q : Signal} {qs : List Signal} {k : Nat}
    (choice : q = if x = 0 then B else C) :
    Adaptive read fee loss (fiber read (fiber read worlds A x) q y) qs k := by
  apply Adaptive.stop (decide (y = 1))
  intro w hw
  simp only [fiber, List.mem_filter, decide_eq_true_eq] at hw
  obtain ⟨⟨hw, rfl⟩, rfl⟩ := hw
  subst q
  simp only [worlds, List.mem_cons, List.not_mem_nil, or_false] at hw
  rcases hw with rfl | rfl | rfl | rfl <;> exact Nat.zero_le k

theorem adaptiveBill (k : Nat) : Adaptive read fee loss worlds slots k ↔ 2 ≤ k := by
  constructor
  · intro h
    by_cases lt : k < 2
    · obtain ⟨order, f⟩ := one h lt
      have := (fixedBill order k).mp f
      omega
    · omega
  · intro le
    let rest := (List.replicate 5 [A, B, C]).flatten
    refine .ask [] A (B :: C :: rest) (by unfold fee; omega) ?_
    intro x
    by_cases hx : x = 0
    · exact .ask [] B (C :: rest) (by unfold fee; omega) (fun _ => leaf (by simp [hx]))
    · exact .ask [B] C rest (by unfold fee; omega) (fun _ => leaf (by simp [hx]))

#print axioms support
#print axioms fixedBill
#print axioms adaptiveBill

end Selection.Four
