import Menu
import Nested

namespace Stored
open BatchGap
open BatchGap.Nested

variable {I Seed : Type} {lt : (Seed → Nat) → (Seed → Nat) → Prop}

private theorem sumStrict (cmp : Comparison lt) (ids : List I) (ne : ids ≠ [])
    (x : Seed → I → Nat) (k : Nat) (low : ∀ i ∈ ids, lt (fun s => x s i) (fun _ => k)) :
    lt (fun s => total (x s) ids) (fun _ => ids.length * k) := by
  induction ids with
  | nil => exact False.elim (ne rfl)
  | cons i is ih =>
    have head := low i (by simp)
    by_cases empty : is = []
    · subst is
      simpa [total] using head
    · rw [List.length_cons, Nat.succ_mul, Nat.add_comm]
      exact cmp.add head (ih empty (fun j hj => low j (by simp [hj])))

private theorem sumMul (ids : List I) (n : Nat) (f : I → Nat) :
    total (fun i => n * f i) ids = n * total f ids := by
  induction ids with
  | nil => simp [total]
  | cons i is ih => rw [total, ih, total, Nat.mul_add]

private theorem affine (ids : List I) (f : I → I → Nat) (a c : Nat) :
    grid ids (fun i j => a * f i j + c) = a * grid ids f + ids.length * (ids.length * c) := by
  simp only [grid, sumAdd, sumMul, sumConst]

-- A uniform total certificate on every seed implies one fixed row whose
-- expected cost reaches the threshold. The scale and offset avoid division.
theorem commonRow (cmp : Comparison lt) (ids : List I) (ne : ids ≠ [])
    (f : Seed → Cost I) (scale offset threshold : Nat)
    (bound : ∀ s, ids.length * (ids.length * (2 * threshold)) ≤
      scale * grid ids (fun i j => f s i j false + f s i j true) +
      ids.length * (ids.length * (2 * offset))) :
    ∃ i ∈ ids, ∃ j ∈ ids, ∃ b, ¬ lt (fun s => scale * f s i j b + offset) (fun _ => threshold) := by
  apply Classical.byContradiction
  intro no
  have cheap (i : I) (hi : i ∈ ids) (j : I) (hj : j ∈ ids) (b : Bool) :
      lt (fun s => scale * f s i j b + offset) (fun _ => threshold) :=
    Classical.byContradiction (fun fail => no ⟨i, hi, j, hj, b, fail⟩)
  let pair := fun s i j => scale * (f s i j false + f s i j true) + 2*offset
  have innerSum (i : I) (hi : i ∈ ids) :
      lt (fun s => total (pair s i) ids) (fun _ => ids.length * (2 * threshold)) := by
    apply sumStrict cmp ids ne (fun s => pair s i)
    intro j hj
    simpa only [pair, Nat.mul_add, Nat.two_mul, Nat.add_comm, Nat.add_left_comm, Nat.add_assoc]
      using cmp.add (cheap i hi j hj false) (cheap i hi j hj true)
  have h := sumStrict cmp ids ne (fun s i => total (pair s i) ids)
    (ids.length * (2 * threshold)) innerSum
  apply cmp.dominated _ h
  intro s
  change _ ≤ grid ids (pair s)
  unfold pair
  rw [affine]
  exact bound s

abbrev Columns (d : Nat) := Query d (2 * 2^d)
def price {d : Nat} (p : Policy (Columns d)) := cost Nested.read (loss d (2 * 2^d)) p

-- Specialize the generic charge to the actual released binary matrix.
theorem uniform {d u k : Nat} (cap : 2*u ≤ 2^d)
    (p : Policy (Columns d)) (size : p.menu.length ≤ k) :
    let n := 2^d
    let ids := List.finRange n
    n * (n * (2 * (2*u))) ≤
      grid ids (fun i j => price p i j false + price p i j true) + k * (2 * (u*u)) := by
  let ids := List.finRange (2^d)
  have len : ids.length = 2^d := List.length_finRange
  have gap (i j : Idx d) (a : Bool) :
      2 * (2*u) ≤ loss d (2 * 2^d) a i j false + loss d (2 * 2^d) a i j true := by
    have lo := balance (2 * 2^d) i j false
    have hi := balance (2 * 2^d) i j true
    cases a <;> simp only [loss, Bool.false_eq_true, ↓reduceIte] at lo hi ⊢ <;> omega
  have h := deterministic p locality ids (List.nodup_finRange _) List.mem_finRange
    (by rw [len]; exact cap) gap
  rw [len] at h
  exact Nat.le_trans h (Nat.add_le_add_left (Nat.mul_le_mul_right _ size) _)

theorem randomized {d u k : Nat} (cmp : Comparison lt) (cap : 2*u ≤ 2^d)
    (p : Seed → Policy (Columns d)) (size : ∀ s, (p s).menu.length ≤ k) :
    let N := 2^d * 2^d
    ∃ i j b, ¬ lt (fun s => N * price (p s) i j b + k * (u*u)) (fun _ => N * (2*u)) := by
  let n := 2^d
  let ids := List.finRange n
  have len : ids.length = n := List.length_finRange
  have ne : ids ≠ [] := by
    intro nil
    have pos : 0 < n := Nat.two_pow_pos d
    rw [nil, List.length_nil] at len
    omega
  have h := commonRow cmp ids ne (fun s => price (p s)) (n*n) (k * (u*u)) (n*n * (2*u)) (by
    intro s
    rw [len]
    have t := Nat.mul_le_mul_left (n*n) (uniform cap (p s) (size s))
    rw [Nat.mul_add] at t
    simpa only [ids, n, Nat.mul_comm, Nat.mul_left_comm, Nat.mul_assoc] using t)
  simpa only [ids, n, List.mem_finRange, true_and] using h

-- At most 15 stored sets at d=4 force at least 49/4 on some row.
-- A uniform seed list with repetitions represents rational probabilities.
theorem fifteen (seeds : List Seed) (p : Seed → Policy (Columns 4))
    (size : ∀ s, (p s).menu.length ≤ 15) :
    ∃ i j b, 49 * seeds.length ≤ 4 * total (fun s => price (p s) i j b) seeds := by
  obtain ⟨i, j, b, h⟩ := randomized (u := 8) (tickets seeds) (by decide) p size
  refine ⟨i, j, b, ?_⟩
  rw [sumAdd, sumMul, sumConst, sumConst] at h
  change ¬ (256 * total (fun s => price (p s) i j b) seeds + seeds.length * 960 <
    seeds.length * 4096) at h
  omega

#print axioms fifteen
#print axioms commonRow
#print axioms uniform
#print axioms randomized

end Stored
