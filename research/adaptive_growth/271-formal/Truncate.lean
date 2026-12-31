import Geometry

namespace Ordinary

open BatchGap Noisy
variable {m d L : Nat}

abbrev Action (m : Nat) := Fin m → Bool
abbrev Batch (d m : Nat) := List (Fin m × Column d)
abbrev Tape (d m : Nat) := Nat → Batch d m → List Bool
abbrev Outcome (m : Nat) := Nat × Action m

-- After fixing the private seed, the next global purchase is determined
-- before any of its answers arrive. The index bounds remaining lists.
inductive Plan (d m : Nat) : Nat → Type where
  | stop {l} (act : Action m) : Plan d m l
  | buy {l} (qs : Batch d m) (next : List Bool → Plan d m l) : Plan d m (l+1)

def addFee (cost : Nat) (o : Outcome m) : Outcome m := (cost + o.1, o.2)

def run (env : Tape d m) : {l : Nat} → Plan d m l → Outcome m
  | _, .stop act => (0, act)
  | l+1, .buy qs next => addFee qs.length (run env (next (env l qs)))

-- Never request a partial list or inspect an unaffordable answer.
def clip (coin : Bool) (k : Nat) : {l : Nat} → Plan d m l → Plan d m l
  | _, .stop act => .stop act
  | _, .buy qs next =>
    if qs.length ≤ k then .buy qs (fun s => clip coin (k - qs.length) (next s))
    else .stop (fun _ => coin)

theorem coupled (env : Tape d m) (p : Plan d m L) (coin : Bool) (k : Nat) :
    (run env (clip coin k p)).1 ≤ k ∧
    (if (run env p).1 ≤ k then run env (clip coin k p) = run env p
     else (run env (clip coin k p)).2 = fun _ => coin) := by
  induction p generalizing k with
  | stop act => simp [clip, run]
  | @buy l qs next ih =>
    by_cases fits : qs.length ≤ k
    · simp only [clip, fits, ↓reduceIte, run]
      have recStep := ih (env l qs) (k - qs.length)
      constructor
      · simp only [addFee]
        omega
      · by_cases tailFits : (run env (next (env l qs))).1 ≤ k - qs.length
        · rw [ite_eq_left tailFits] at recStep
          rw [ite_eq_left (show (addFee qs.length (run env (next (env l qs)))).1 ≤ k by
                simp only [addFee]; omega), recStep.2]
        · rw [ite_eq_right tailFits] at recStep
          rw [ite_eq_right (show ¬ (addFee qs.length (run env (next (env l qs)))).1 ≤ k by
                simp only [addFee]; omega)]
          exact recStep.2
    · simp only [clip, fits, ↓reduceIte, run, addFee]
      have over (x : Nat) : ¬ qs.length + x ≤ k := by omega
      simp [over]

def errors (ids : List (Fin m)) (truth act : Action m) :=
  total (fun i => if act i = truth i then 0 else 1) ids

theorem opposite (ids : List (Fin m)) (truth : Action m) :
    errors ids truth (fun _ => false) + errors ids truth (fun _ => true) = ids.length := by
  unfold errors
  induction ids with
  | nil => rfl
  | cons i is ih =>
    simp only [total, List.length_cons]
    cases truth i <;> simp at ih ⊢ <;> omega

def bill (n : Nat) (ids : List (Fin m)) (truth : Action m) (o : Outcome m) :=
  o.1 + 2*n * errors ids truth o.2

-- Average over one fresh fair bit shared by all emergency actions.
-- The indicators use the ORIGINAL run, with equality remaining free.
theorem transfer (env : Tape d m) (p : Plan d m L) (k n : Nat)
    (ids : List (Fin m)) (truth : Action m) :
    bill n ids truth (run env (clip false k p)) +
    bill n ids truth (run env (clip true k p)) ≤
    2 * bill n ids truth (run env p) +
    (if k < (run env p).1 then 2*n*ids.length else 0) := by
  have a := coupled env p false k
  have b := coupled env p true k
  by_cases fits : (run env p).1 ≤ k
  · rw [ite_eq_left fits] at a b
    rw [a.2, b.2, ite_eq_right (Nat.not_lt.mpr fits)]
    omega
  · rw [ite_eq_right fits] at a b
    rw [ite_eq_left (Nat.lt_of_not_ge fits)]
    unfold bill
    rw [a.2, b.2, ← opposite ids truth, Nat.mul_add (2*n)]
    omega

#print axioms coupled
#print axioms opposite
#print axioms transfer

end Ordinary
