import View

namespace Sharing

open BatchGap Noisy Reserve
variable {d m : Nat}

-- Select exactly the wrong bit at each site on the realized history.
def errors (ids : List (Site d)) (a : Local d) (ext : List Bool → Bool)
    (act : List Bool → Bool) (ys : List Bool) :=
  total (fun z => mass (signal a ext (value z (!(act ys)))) ys) ids

private theorem distribute (ids : List (Site d)) (a : Local d) (ext : List Bool → Bool)
    (act : List Bool → Bool) (ys : List Bool) :
    errors ids a ext act ys = elsewhere a ext ys *
      total (fun z => weight ((columns a ys).map (value z (!(act ys)))) (repliesHere a ys)) ids := by
  unfold errors
  induction ids with
  | nil => simp [total]
  | cons z zs ih =>
    rw [total, total, factor, ih, Nat.mul_add]

-- At each leaf the price term counts local reads only. Choices of the
-- other edits and their answers may have changed subsequent local reads.
theorem leaf (ids : List (Site d)) (nd : ids.Nodup) (valid : ∀ z ∈ ids, allowed z)
    (a : Local d) (ext act : List Bool → Bool) (ys : List Bool) (h L : Nat)
    (cap : (columns a ys).length ≤ L) :
    (7+6*h) * ids.length * mass (signal a ext refBit) ys ≤
      7^(h+1) * errors ids a ext act ys + 6*L * mass (signal a ext refBit) ys := by
  rw [factor, distribute, Nat.mul_left_comm _ (elsewhere a ext ys),
    Nat.mul_left_comm (7^(h+1)) (elsewhere a ext ys),
    Nat.mul_left_comm (6*L) (elsewhere a ext ys), ← Nat.mul_add]
  apply Nat.mul_le_mul_left
  have bridge := leaves ids nd valid (columns a ys) (repliesHere a ys) (!(act ys)) h
  exact Nat.le_trans bridge
    (Nat.add_le_add_left (Nat.mul_le_mul_right _ (Nat.mul_le_mul_left 6 cap)) _)

theorem marginal (K L h : Nat) (ids : List (Site d)) (nd : ids.Nodup)
    (valid : ∀ z ∈ ids, allowed z) (a : Local d) (ext act : List Bool → Bool)
    (cap : ∀ ys, ys.length = K → (columns a ys).length ≤ L) :
    (7+6*h) * ids.length * 8^K ≤
      7^(h+1) * paths K (errors ids a ext act) + 6*L*8^K := by
  let w := mass (signal a ext refBit)
  have bd := mono K
    (fun ys => (7+6*h) * ids.length * w ys + 0 * w ys)
    (fun ys => 7^(h+1) * errors ids a ext act ys + 6*L*w ys)
    (by
      intro ys len
      rw [Nat.zero_mul, Nat.add_zero]
      exact leaf ids nd valid a ext act ys h L (cap ys len))
  rw [linear, linear] at bd
  have norm : paths K w = 8^K := normalization K _
  simpa only [norm, Nat.zero_mul, Nat.add_zero] using bd

-- The same bound using actual full-vector query laws, including arbitrary
-- fixed truths at other coordinates. L=K always works for a shared cap.
theorem interleaved (K L h : Nat) (ids : List (Site d)) (nd : ids.Nodup)
    (valid : ∀ z ∈ ids, allowed z) (s : Schedule m d) (i : Fin m)
    (ext : Fin m → Column d → Bool) (act : List Bool → Bool)
    (cap : ∀ ys, ys.length = K → (columns (select s i) ys).length ≤ L) :
    (7+6*h) * ids.length * 8^K ≤
      7^(h+1) * paths K (fun ys =>
        total (fun z => mass (global s (fun j => if j = i then value z (!(act ys))
          else ext j)) ys) ids) + 6*L*8^K := by
  simp only [embedding]
  exact marginal K L h ids nd valid (select s i) (global s ext) act cap

#print axioms leaf
#print axioms marginal
#print axioms interleaved

end Sharing
