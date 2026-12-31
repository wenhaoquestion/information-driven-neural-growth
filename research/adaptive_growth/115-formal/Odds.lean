import Init

namespace Contact

-- One pair per independent bit. In an oriented list, the first count
-- agrees with a proposed value, the second count disagrees.
abbrev Counts := List (Nat × Nat)

def mass : Counts → Nat
  | [] => 1
  | (a,b) :: xs => (7^a + 7^b) * mass xs

def point : Counts → Nat
  | [] => 1
  | (a,_) :: xs => 7^a * point xs

def yes : Counts → Nat
  | [] => 0
  | (a,_) :: xs => a + yes xs

def no : Counts → Nat
  | [] => 0
  | (_,b) :: xs => b + no xs

def deficit : Counts → Nat
  | [] => 0
  | (a,b) :: xs => (b-a) + deficit xs

def weak (t : Nat) : Counts → Nat
  | [] => 0
  | (a,b) :: xs => (if a ≤ b+t then 1 else 0) + weak t xs

theorem against (xs : Counts) : 7^deficit xs * point xs ≤ mass xs := by
  induction xs with
  | nil => simp [deficit, point, mass]
  | cons p xs ih =>
    obtain ⟨a,b⟩ := p
    have h : 7^(b-a) * 7^a ≤ 7^a + 7^b := by
      rw [← Nat.pow_add]
      by_cases le : a ≤ b
      · rw [Nat.sub_add_cancel le]; exact Nat.le_add_left _ _
      · rw [Nat.sub_eq_zero_of_le (by omega)]; simp
    rw [deficit, Nat.pow_add, point, mass, Nat.mul_mul_mul_comm]
    exact Nat.mul_le_mul h ih

theorem uncertain (t : Nat) (xs : Counts) :
    (7^t+1)^weak t xs * point xs ≤ (7^t)^weak t xs * mass xs := by
  induction xs with
  | nil => simp [weak, point, mass]
  | cons p xs ih =>
    obtain ⟨a,b⟩ := p
    have h : (7^t+1)^(if a ≤ b+t then 1 else 0 : Nat) * 7^a ≤
        (7^t)^(if a ≤ b+t then 1 else 0 : Nat) * (7^a + 7^b) := by
      split
      · next he =>
        rw [Nat.pow_one, Nat.pow_one, Nat.add_mul, Nat.one_mul, Nat.mul_add]
        apply Nat.add_le_add_left
        rw [← Nat.pow_add]
        exact Nat.pow_le_pow_right (by decide) (by omega)
      · simp
    rw [weak, Nat.pow_add, Nat.pow_add, point, mass, Nat.mul_mul_mul_comm,
      Nat.mul_mul_mul_comm _ _ (7^a + 7^b)]
    exact Nat.mul_le_mul h ih

theorem evidence (t : Nat) (xs : Counts) :
    xs.length * t + no xs ≤ yes xs + deficit xs + weak t xs * t := by
  induction xs with
  | nil => simp [yes, no, weak, deficit]
  | cons p xs ih =>
    obtain ⟨a,b⟩ := p
    rw [List.length_cons, Nat.succ_mul, no, yes, deficit, weak, Nat.add_mul]
    split <;> simp only [Nat.zero_mul, Nat.one_mul] <;> omega

-- Low total signed evidence means either a large negative part or many
-- uncertain positions. Both force small conditional mass at the candidate.
theorem lowPoint (xs : Counts) (t l v z c : Nat)
    (budget : z + v + l*t ≤ xs.length * t)
    (cap : c ≤ 7^v) (ratio : c * (7^t)^l ≤ (7^t+1)^l)
    (low : yes xs ≤ no xs + z) :
    c * point xs ≤ mass xs := by
  by_cases neg : v ≤ deficit xs
  · have le := Nat.le_trans cap (Nat.pow_le_pow_right (by decide) neg)
    exact Nat.le_trans (Nat.mul_le_mul_right _ le) (against xs)
  have many : l ≤ weak t xs := by
    have ev := evidence t xs
    by_cases h : l ≤ weak t xs
    · exact h
    have := Nat.mul_le_mul_right t (Nat.le_of_not_ge h)
    omega
  have odds : c * (7^t)^weak t xs ≤ (7^t+1)^weak t xs := by
    let k := weak t xs - l
    have eq : weak t xs = l+k := by unfold k; omega
    rw [eq, Nat.pow_add, Nat.pow_add, ← Nat.mul_assoc]
    exact Nat.mul_le_mul ratio (Nat.pow_le_pow_left (by omega) k)
  have bound := Nat.le_trans (Nat.mul_le_mul_right (point xs) odds) (uncertain t xs)
  rw [Nat.mul_comm c, Nat.mul_assoc] at bound
  exact Nat.le_of_mul_le_mul_left bound (Nat.pow_pos (Nat.pow_pos (by decide)))

#print axioms against
#print axioms uncertain
#print axioms evidence
#print axioms lowPoint

end Contact
