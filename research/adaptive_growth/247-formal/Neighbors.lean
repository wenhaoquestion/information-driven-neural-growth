import Hidden

namespace Membership

open BatchGap BatchGap.Nested Noisy Feedback Grouped
variable {d : Nat}

-- Change from inactive gates to a sparse inner word x at block u.
-- Probes are blank on both sides, even inside the changed block.
def activation (u x : Idx d) : Column d → Nat
  | .address (some v) p _ => if u = v ∧ bit p x = true then 1 else 0
  | _ => 0

theorem exactDistance (qs : List (Column d)) (u x : Idx d) :
    distance (qs.map (idle u)) (qs.map (blank u x)) = total (activation u x) qs := by
  induction qs with
  | nil => rfl
  | cons q qs ih =>
    rw [List.map_cons, List.map_cons, distance, ih, total]
    congr 1
    cases q with
    | probe => simp [blank, idle, activation]
    | address g p f =>
      cases g with
      | none => simp [blank, idle, field, activation]
      | some v =>
        by_cases h : u = v <;> cases b : bit p x <;> cases f <;>
          simp [idle, blank, field, activation, h, b]

private theorem zeros {α : Type} (xs : List α) : total (fun _ => 0) xs = 0 := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [total, ih]

private theorem once (us : List (Idx d)) (v : Idx d) (nd : us.Nodup) (C : Nat) :
    total (fun u => if u = v then C else 0) us ≤ C := by
  induction us with
  | nil => simp [total]
  | cons u us ih =>
    obtain ⟨fresh, rest⟩ := List.nodup_cons.mp nd
    by_cases h : u = v
    · subst u
      have none (ys : List (Idx d)) (hh : v ∉ ys) :
          total (fun y => if y = v then C else 0) ys = 0 := by
        induction ys with
        | nil => rfl
        | cons y ys hy =>
          simp only [List.mem_cons, not_or] at hh
          simp [total, Ne.symm hh.1, hy hh.2]
      simp [total, none us fresh]
    · simpa [total, h] using ih rest

def across (us xs : List (Idx d)) (q : Column d) :=
  total (fun u => total (fun x => activation u x q) xs) us

theorem oneGate (us xs : List (Idx d)) (nd : us.Nodup)
    (sparse : ∀ p : Fin d, d * total (fun x => if bit p x then 1 else 0) xs ≤ 8*xs.length)
    (q : Column d) : d * across us xs q ≤ 8*xs.length := by
  unfold across
  cases q with
  | probe => simp [activation, zeros]
  | address g p f =>
    cases g with
    | none => simp [activation, zeros]
    | some v =>
      let C := total (fun x => if bit p x then 1 else 0) xs
      have e : (fun u => total (fun x => activation u x (.address (some v) p f)) xs) =
          (fun u => if u = v then C else 0) := by
        funext u
        by_cases h : u = v <;> simp [h, C, activation, zeros]
      rw [e]
      exact Nat.le_trans (Nat.mul_le_mul_left d (once us v nd C)) (sparse p)

-- Divide by d * xs.length when there are d one-bit neighbors.
-- This bound allows all neighbors to be queried, with repetitions.
theorem speculative (us xs : List (Idx d)) (nd : us.Nodup)
    (sparse : ∀ p : Fin d, d * total (fun x => if bit p x then 1 else 0) xs ≤ 8*xs.length)
    (qs : List (Column d)) :
    d * total (across us xs) qs ≤ qs.length * (8*xs.length) := by
  induction qs with
  | nil => simp [total]
  | cons q qs ih =>
    rw [total, Nat.mul_add, List.length_cons, Nat.succ_mul, Nat.add_comm]
    exact Nat.add_le_add ih (oneGate us xs nd sparse q)

-- The reference can include active replies at the anchor. The true
-- row may differ again from the sparse word on the marked edit.
theorem early (qs : List (Column d)) (ref obs : List Bool)
    (i u x z : Idx d) (b : Bool) (len : ref.length = qs.length)
    (high : d + 2 ≤ z.val) (miss : z ∉ qs.map inner) :
    weight ref obs ≤ 7^(distance ref (qs.map (idle i)) +
      total (changeAt i u) qs + total (activation u x) qs + total (delta u x z) qs) *
      weight (replies Nested.read qs u z b) obs := by
  rw [missedTarget qs u z b high miss]
  have a := likelihood ref (qs.map (idle i)) obs (by simp [len])
  have b1 := likelihood (qs.map (idle i)) (qs.map (idle u)) obs (by simp)
  have c := likelihood (qs.map (idle u)) (qs.map (blank u x)) obs (by simp)
  have e := likelihood (qs.map (blank u x)) (qs.map (blank u z)) obs (by simp)
  rw [idleDistance] at b1
  rw [exactDistance] at c
  rw [difference] at e
  have h := Nat.le_trans a (Nat.mul_le_mul_left _ (Nat.le_trans b1
    (Nat.mul_le_mul_left _ (Nat.le_trans c (Nat.mul_le_mul_left _ e)))))
  simp only [Nat.pow_add, Nat.mul_assoc]
  exact h

-- List four already has its outer fields at u. No outer charge here.
theorem fourth (qs : List (Column d)) (obs : List Bool)
    (u x z : Idx d) (b : Bool) (high : d + 2 ≤ z.val) (miss : z ∉ qs.map inner) :
    weight (qs.map (idle u)) obs ≤
      7^(total (activation u x) qs + total (delta u x z) qs) *
      weight (replies Nested.read qs u z b) obs := by
  rw [missedTarget qs u z b high miss]
  have a := likelihood (qs.map (idle u)) (qs.map (blank u x)) obs (by simp)
  have b1 := likelihood (qs.map (blank u x)) (qs.map (blank u z)) obs (by simp)
  rw [exactDistance] at a
  rw [difference] at b1
  rw [Nat.pow_add, Nat.mul_assoc]
  exact Nat.le_trans a (Nat.mul_le_mul_left _ b1)

#print axioms exactDistance
#print axioms oneGate
#print axioms speculative
#print axioms early
#print axioms fourth

end Membership
