import Layer

namespace Intermediate

open BatchGap BatchGap.Nested Noisy Feedback Grouped Membership
variable {d : Nat}

-- Costs are predictable from this transcript. The observation
-- denominators are identical, so compare integer numerators first.
theorem transfer (ref legal obs : List Bool) (b : Nat)
    (len : ref.length = legal.length) (light : distance ref legal ≤ b) :
    weight ref obs ≤ 7^b * weight legal obs :=
  Nat.le_trans (likelihood ref legal obs len)
    (Nat.mul_le_mul_right _ (Nat.pow_le_pow_right (by decide) light))

-- A probe names at most one inner target on this row. Fields and
-- other blocks are allowed to count as extra coverage.
def covered (xs : List (Idx d)) (qs : List (Column d)) :=
  xs.filter fun w => decide (w ∈ qs.map inner)

theorem hits (xs : List (Idx d)) (nd : xs.Nodup) (qs : List (Column d)) :
    (covered xs qs).length ≤ qs.length := by
  have sub : covered xs qs ⊆ qs.map inner := by
    intro w h
    exact of_decide_eq_true (List.mem_filter.mp h).2
  have distinct : (covered xs qs).Nodup := nd.sublist List.filter_sublist
  simpa using distinct.length_le_of_subset sub

-- Directly pay for final coverage out of a legal read expectation.
-- In particular this does not assume the last list meets a hard cap.
theorem paidCoverage (ref legal obs : List Bool) (b : Nat)
    (len : ref.length = legal.length) (light : distance ref legal ≤ b)
    (xs : List (Idx d)) (nd : xs.Nodup) (qs : List (Column d)) :
    weight ref obs * (covered xs qs).length ≤ 7^b * (weight legal obs * qs.length) := by
  rw [← Nat.mul_assoc]
  exact Nat.mul_le_mul (transfer ref legal obs b len light) (hits xs nd qs)

-- The small-word legal comparison may differ from the reference on
-- earlier lists. For the real target, go via the idle block on the
-- marked row. This step prices the actual gated fields there.
theorem changeWord (ref obs : List Bool) (qs : List (Column d)) (u w : Idx d)
    (b : Nat) (len : ref.length = qs.length)
    (light : distance ref (qs.map (idle u)) ≤ b)
    (high : d + 2 ≤ w.val) (miss : w ∉ qs.map inner) (act : Bool) :
    weight ref obs ≤ 7^(b + total (activation u w) qs) *
      weight (replies Nested.read qs u w act) obs := by
  rw [missedTarget _ _ _ _ high miss, Nat.pow_add, Nat.mul_assoc]
  have second := likelihood (qs.map (idle u)) (qs.map (blank u w)) obs (by simp)
  rw [exactDistance] at second
  exact Nat.le_trans (transfer _ _ _ b (by simp [len]) light)
    (Nat.mul_le_mul_left _ second)

-- After six replies, keep the fixed final list even when its length
-- exceeds the ordinary budget. Its missed probes expose neither bit.
theorem terminal (ref obs : List Bool) (qs last : List (Column d))
    (u w : Idx d) (b : Nat) (len : ref.length = qs.length)
    (light : distance ref (qs.map (idle u)) ≤ b)
    (high : d + 2 ≤ w.val) (miss : w ∉ (qs ++ last).map inner)
    (n : Nat) (decideAt : List Bool → Bool) :
    weight ref obs * (8^last.length * n) ≤
    7^(b + total (activation u w) qs) *
      (weight (replies Nested.read qs u w false) obs *
          average (replies Nested.read last u w false) (fun y => if decideAt y then n else 0) +
       weight (replies Nested.read qs u w true) obs *
          average (replies Nested.read last u w true) (fun y => if decideAt y then 0 else n)) := by
  simp only [List.map_append, List.mem_append, not_or] at miss
  rw [missedTarget last u w false high miss.2, missedTarget last u w true high miss.2]
  have pair := paired (last.map (blank u w))
    (fun y => if decideAt y then n else 0) (fun y => if decideAt y then 0 else n) n
    (by intro y; cases decideAt y <;> simp)
  rw [List.length_map] at pair
  rw [← pair, Nat.mul_add, Nat.mul_add (7^_), ← Nat.mul_assoc (7^_), ← Nat.mul_assoc (7^_)]
  exact Nat.add_le_add
    (Nat.mul_le_mul_right _ (changeWord ref obs qs u w b len light high miss.1 false))
    (Nat.mul_le_mul_right _ (changeWord ref obs qs u w b len light high miss.1 true))

#print axioms transfer
#print axioms hits
#print axioms paidCoverage
#print axioms changeWord
#print axioms terminal

end Intermediate
