import Star

namespace Reserve
open BatchGap Noisy

variable {d : Nat}

def spent (qs : List (Column d)) (z : Site d) := (qs.map owner).count z

theorem price (ids : List (Site d)) (nd : ids.Nodup) (qs : List (Column d)) :
    total (spent qs) ids ≤ qs.length := by
  have one (x : Site d) (xs : List (Site d)) (uniq : xs.Nodup) :
      total (fun z => if x = z then 1 else 0) xs ≤ 1 := by
    induction xs with
    | nil => simp [total]
    | cons u us ih =>
      obtain ⟨fresh,rest⟩ := List.nodup_cons.mp uniq
      rw [total]
      by_cases h : x = u
      · subst u
        have empty (ys : List (Site d)) (miss : x ∉ ys) :
            total (fun z => if x = z then 1 else 0) ys = 0 := by
          induction ys with
          | nil => rfl
          | cons v vs hy =>
            simp only [List.mem_cons, not_or] at miss
            simp [total, miss.1, hy miss.2]
        simp [empty us fresh]
      · simpa [h] using ih rest
  have add (q : Column d) (ys : List (Column d)) (xs : List (Site d)) :
      total (spent (q :: ys)) xs =
        total (fun z => if owner q = z then 1 else 0) xs + total (spent ys) xs := by
    induction xs with
    | nil => rfl
    | cons u us ih =>
      rw [total, total, total, ih]
      simp only [spent, List.map_cons, List.count_cons, beq_iff_eq]
      omega
  induction qs with
  | nil =>
    clear nd
    induction ids with
    | nil => exact Nat.le_refl _
    | cons u us ih => simpa [total, spent] using ih
  | cons q qs ih =>
    rw [add, List.length_cons]
    have := one (owner q) ids nd
    omega

theorem ratio (qs : List (Column d)) (y : List Bool) (z : Site d) (ok : allowed z)
    (b : Bool) :
    weight (qs.map refBit) y ≤ 7 ^ spent qs z * weight (qs.map (value z b)) y := by
  have bound : distance (qs.map refBit) (qs.map (value z b)) ≤ spent qs z := by
    induction qs with
    | nil => exact Nat.le_refl _
    | cons q qs ih =>
      simp only [spent, List.map_cons, List.count_cons, beq_iff_eq, distance] at ih ⊢
      by_cases h : z = owner q
      · subst z
        simp only [↓reduceIte]
        split <;> omega
      · rw [localColumn z ok b q h]
        simp
        omega
  exact Nat.le_trans (likelihood _ _ y (by simp))
    (Nat.mul_le_mul_right _ (Nat.pow_le_pow_right (by decide) bound))

-- The straight line joining consecutive powers at h and h+1 gives
-- an integer lower bound for a contribution with r allocated reads.
theorem line (r h w u : Nat) (rel : w ≤ 7^r * u) :
    (7+6*h)*w ≤ 7^(h+1)*u + 6*r*w := by
  by_cases large : h+1 ≤ r
  · by_cases eq : r = h+1
    · subst r
      rw [Nat.add_mul, Nat.mul_add 6 h, Nat.add_mul (6*h)]
      omega
    · have more : 7+6*h ≤ 6*r := by omega
      exact Nat.le_trans (Nat.mul_le_mul_right _ more) (Nat.le_add_left _ _)
  · have small : r ≤ h := by omega
    obtain ⟨t,ht⟩ := Nat.exists_eq_add_of_le small
    subst h
    have power : 7+6*t ≤ 7^(t+1) := by
      induction t with
      | zero => decide
      | succ t ih =>
        rw [Nat.pow_succ _ (t+1)]
        have p := Nat.pow_pos (n := t+1) (by decide : 0 < 7)
        omega
    have prod := Nat.mul_le_mul power rel
    rw [← Nat.mul_assoc, ← Nat.pow_add, Nat.add_comm (t+1), ← Nat.add_assoc] at prod
    rw [Nat.add_mul] at prod
    rw [Nat.mul_add, Nat.add_mul, Nat.add_mul]
    omega

theorem leaves (ids : List (Site d)) (nd : ids.Nodup)
    (valid : ∀ z ∈ ids, allowed z) (qs : List (Column d)) (y : List Bool)
    (b : Bool) (h : Nat) :
    (7+6*h) * ids.length * weight (qs.map refBit) y ≤
      7^(h+1) * total (fun z => weight (qs.map (value z b)) y) ids +
      6 * qs.length * weight (qs.map refBit) y := by
  let w := weight (qs.map refBit) y
  let f := fun z => weight (qs.map (value z b)) y
  have aux (xs : List (Site d)) (ok : ∀ z ∈ xs, allowed z) :
      (7+6*h) * xs.length * w ≤ 7^(h+1) * total f xs + 6 * total (spent qs) xs * w := by
    induction xs with
    | nil => simp [total]
    | cons z zs ih =>
      have first := line (spent qs z) h w (f z) (ratio qs y z (ok z (by simp)) b)
      have rest := ih (fun v hv => ok v (by simp [hv]))
      rw [List.length_cons, Nat.mul_succ, Nat.add_mul, total, total, Nat.mul_add,
        Nat.mul_add, Nat.add_mul (6 * spent qs z)]
      omega
  exact Nat.le_trans (aux ids valid)
    (Nat.add_le_add_left (Nat.mul_le_mul_right w (Nat.mul_le_mul_left 6 (price ids nd qs))) _)

#print axioms price
#print axioms ratio
#print axioms line
#print axioms leaves

end Reserve
