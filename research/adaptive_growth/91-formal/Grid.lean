import Decision

namespace Noisy
open BatchGap
open BatchGap.Nested

variable {d : Nat}

private theorem splitSum {I : Type} (ids : List I) (f g : I → Nat) :
    total (fun k => f k + g k) ids = total f ids + total g ids := by
  induction ids with
  | nil => rfl
  | cons a ids ih => simp only [total, ih]; omega

-- Sum costs across candidates, counting each purchased copy separately.
private theorem sumDistance (xs : List (Column d)) (i j : Idx d) (ids : List (Idx d))
    (e : Nat) (per : ∀ q ∈ xs, total (fun k => delta i j k q) ids ≤ e) :
    total (fun k => total (delta i j k) xs) ids ≤ xs.length * e := by
  induction xs with
  | nil =>
    simp only [total]
    simpa using bounded ids (fun _ => 0) 0 (fun _ _ => Nat.le_refl 0)
  | cons q xs ih =>
    simp only [total, List.length_cons, Nat.succ_mul]
    rw [splitSum, Nat.add_comm (xs.length * e)]
    exact Nat.add_le_add (per q (by simp)) (ih (fun a ha => per a (by simp [ha])))

-- A grid of 2m by 2m possible two-bit changes. The caller supplies its
-- distinct addresses and the per-column incidence bound, independent of noise.
def Grid (xs qs : List (Column d)) (i j : Idx d) (miss : List (Idx d)) (m : Nat) :=
  ∃ ids : List (Idx d), ids.Nodup ∧ ids.length = 4*(m*m) ∧
    (∀ q ∈ xs, total (fun k => delta i j k q) ids ≤ m+m) ∧
    (∀ k ∈ ids, k ∉ (xs ++ qs).map inner → k ∈ miss)

theorem witness (xs qs : List (Column d)) (i j : Idx d) (miss : List (Idx d)) (m : Nat)
    (second : xs.length < m*m) (last : qs.length < m*m)
    (grid : Grid xs qs i j miss m) :
    ∃ k ∈ miss, total (delta i j k) xs ≤ m+m := by
  obtain ⟨ids, nd, len, per, inside⟩ := grid
  apply Classical.byContradiction
  intro none
  let f := fun k => if k ∈ ids then total (delta i j k) xs else m+m
  have bound := charge ids nd inner (xs ++ qs) f (m+m) (by
    intro k hk
    unfold f
    split
    · next mem =>
      exact Nat.le_of_lt (Nat.lt_of_not_le (fun h => none ⟨k, inside k mem hk, h⟩))
    · exact Nat.le_refl _)
  have same (ks : List (Idx d)) (sub : ks ⊆ ids) :
      total f ks = total (fun k => total (delta i j k) xs) ks := by
    induction ks with
    | nil => rfl
    | cons k ks ih =>
      rw [total, total, ih (fun a ha => sub (by simp [ha]))]
      simp [f, sub (show k ∈ k :: ks by simp)]
  rw [same ids (fun _ h => h), len, List.length_append] at bound
  have small := sumDistance xs i j ids (m+m) per
  have pos : 0 < m+m := by
    by_cases zero : m = 0
    · simp [zero] at second
    · omega
  have arithmetic : xs.length + qs.length + xs.length < 4*(m*m) := by omega
  have lt := Nat.mul_lt_mul_of_pos_right arithmetic pos
  rw [Nat.add_mul] at lt
  omega

theorem quadratic (xs qs : List (Column d)) (y : List Bool) (act : List Bool → Bool)
    (i : Idx d) (hit miss : List (Idx d)) (m : Nat)
    (depth : 10*m + 1 ≤ d) (second : xs.length < m*m)
    (clean : ∀ j ∈ hit ++ miss, d + 2 ≤ j.val ∧ avoids xs i j)
    (unchanged : ∀ k ∈ miss, avoids qs i k)
    (size : hit.length ≤ qs.length)
    (grid : ∀ j ∈ hit, Grid xs qs i j miss m) :
    let w := priorWeight xs y i
    let cost := fun j => bill qs act i j * w j
    scale qs * (m*m) * (total w hit + total w miss) ≤ total cost hit + total cost miss := by
  exact conditional xs qs y act i hit miss (m*m) (m+m) (margin m d depth)
    clean unchanged size (fun last j hj => witness xs qs i j miss m second last (grid j hj))

#print axioms witness
#print axioms quadratic

end Noisy
