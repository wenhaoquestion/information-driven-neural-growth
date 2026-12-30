import Channel

namespace Noisy
open BatchGap
open BatchGap.Nested

abbrev Column (d : Nat) := Query d (2 * 2^d)

variable {d : Nat}

-- Probes in other blocks or at other targets in the active block.
def off (i j : Idx d) : Column d → Prop
  | .address _ _ _ => True
  | .probe u v _ _ => i ≠ u ∨ j ≠ v

def avoids (qs : List (Column d)) (i j : Idx d) := ∀ q ∈ qs, off i j q

theorem blind (qs : List (Column d)) (i j : Idx d) (h : avoids qs i j) :
    replies Nested.read qs i j false = replies Nested.read qs i j true := by
  apply List.map_congr_left
  intro q hq
  have safe := h q hq
  cases q with
  | address => rfl
  | probe u v t f =>
    rcases safe with hu | hv
    · simp [Nested.read, hu]
    · simp [Nested.read, hv]

-- Beyond the possible tag bits, a missed probe is just its orientation.
theorem tailProbe (u v i j : Idx d) (t : Fin (2 * 2^d)) (f b : Bool)
    (high : d + 2 ≤ j.val) (h : i ≠ u ∨ j ≠ v) :
    Nested.read (.probe u v t f) i j b = f := by
  have idx : d + 1 ≤ pos v j := by unfold pos; split <;> omega
  have upper : t.val < 2 ^ pos v j := by
    have ht := t.isLt
    have ht' : t.val < 2 ^ (d+1) := by rw [Nat.pow_succ]; omega
    exact Nat.lt_of_lt_of_le ht' (Nat.pow_le_pow_right (by decide) idx)
  have zero : t.val.testBit (pos v j) = false := by
    rw [Nat.testBit_eq_decide_div_mod_eq, Nat.div_eq_of_lt upper]
    decide
  rcases h with hu | hv
  · simp [Nested.read, hu]
  · simp [Nested.read, hv, zero]

-- Count every paid occurrence of a differing bit in the active gated field.
def delta (i j k : Idx d) : Column d → Nat
  | .address (some u) a _ => if i = u ∧ bit a j ≠ bit a k then 1 else 0
  | _ => 0

theorem gatedDistance (qs : List (Column d)) (i j k : Idx d)
    (hj : d + 2 ≤ j.val) (hk : d + 2 ≤ k.val)
    (sj : avoids qs i j) (sk : avoids qs i k) :
    distance (replies Nested.read qs i j false) (replies Nested.read qs i k false) =
      total (delta i j k) qs := by
  induction qs with
  | nil => rfl
  | cons q qs ih =>
    have tail := ih (fun a h => sj a (by simp [h])) (fun a h => sk a (by simp [h]))
    have a := sj q (by simp)
    have c := sk q (by simp)
    simp only [replies, List.map_cons, distance, total] at tail ⊢
    rw [tail]
    congr 1
    cases q with
    | probe u v t f =>
      rw [tailProbe u v i j t f false hj a, tailProbe u v i k t f false hk c]
      simp [delta]
    | address g r f =>
      cases g with
      | none => simp [Nested.read, field, delta]
      | some u =>
        by_cases hu : i = u
        · simp only [Nested.read, field, delta, hu, ↓reduceIte, true_and]
          cases bit r j <;> cases bit r k <;> cases f <;> decide
        · simp [Nested.read, field, delta, hu]

-- D=m² and distance cap 2m suffice for the conditional payment bound.
theorem margin (m d : Nat) (hd : 10*m + 1 ≤ d) :
    (m*m) * (1 + (m*m) * 7^(m+m)) ≤ 2^d := by
  have a : m*m ≤ 2^(m+m) := by
    rw [Nat.pow_add]
    exact Nat.mul_le_mul (Nat.le_of_lt Nat.lt_two_pow_self) (Nat.le_of_lt Nat.lt_two_pow_self)
  have b : 7^(m+m) ≤ 2^(3*(m+m)) := by
    rw [Nat.pow_mul]
    exact Nat.pow_le_pow_left (by decide) _
  have c := Nat.mul_le_mul a b
  rw [← Nat.pow_add] at c
  have h := Nat.add_le_add (Nat.two_pow_pos (m+m+3*(m+m))) c
  rw [← Nat.two_pow_succ] at h
  have step := Nat.mul_le_mul a h
  rw [← Nat.pow_add] at step
  exact Nat.le_trans step (Nat.pow_le_pow_right (by decide) (by omega))

#print axioms blind
#print axioms tailProbe
#print axioms gatedDistance
#print axioms margin

end Noisy
