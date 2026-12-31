import Odds

namespace Contact

-- Raw counts record replies 0 and 1 respectively. Orient them toward
-- the proposed word, implicitly padding missing bits with zeros.
def orient : Counts → List Bool → Counts
  | [], _ => []
  | p :: xs, [] => p :: xs
  | (a,b) :: xs, bit :: bits =>
    (if bit then (b,a) else (a,b)) :: orient xs bits

theorem orientInvariant (xs : Counts) (word : List Bool) :
    (orient xs word).length = xs.length ∧ mass (orient xs word) = mass xs := by
  induction xs generalizing word with
  | nil => simp [orient]
  | cons p xs ih =>
    obtain ⟨a,b⟩ := p
    cases word with
    | nil => simp [orient]
    | cons bit bits =>
      obtain ⟨len, same⟩ := ih bits
      cases bit <;> simp [orient, mass, len, same, Nat.add_comm]

def bump (reply : Bool) : Nat → Counts → Counts
  | _, [] => []
  | 0, (a,b) :: xs => (if reply then (a,b+1) else (a+1,b)) :: xs
  | i+1, p :: xs => p :: bump reply i xs

theorem bumpLength (reply : Bool) (i : Nat) (xs : Counts) :
    (bump reply i xs).length = xs.length := by
  induction xs generalizing i with
  | nil => simp [bump]
  | cons p xs ih =>
    obtain ⟨a,b⟩ := p
    cases i <;> simp [bump, ih]

theorem splitMass (i : Nat) (xs : Counts) (valid : i < xs.length) :
    mass (bump false i xs) + mass (bump true i xs) = 8 * mass xs := by
  induction xs generalizing i with
  | nil => simp at valid
  | cons p xs ih =>
    obtain ⟨a,b⟩ := p
    cases i with
    | zero =>
      simp only [bump, Bool.false_eq_true, ite_false, ite_true, mass, Nat.pow_succ]
      rw [← Nat.add_mul, ← Nat.mul_assoc]
      congr 1
      omega
    | succ j =>
      have recStep := ih j (Nat.lt_of_succ_lt_succ valid)
      simp only [bump, mass]
      rw [← Nat.mul_add, recStep, Nat.mul_left_comm]

-- At most one candidate per node, chosen before seeing either answer.
-- A dummy word can fill any unused opportunity. Index out of range
-- means a constant noiseless zero. Reverse children for complements.
inductive Tree where
  | stop
  | ask (word : List Bool) (index : Nat) (zero one : Tree)

def award (xs : Counts) (word : List Bool) (z : Nat) : Nat :=
  let ys := orient xs word
  if yes ys ≤ no ys + z then point ys else 0

-- Multiply each prefix's contribution by 8^(remaining horizon).
-- No normalization or division is needed, even at a stopping node.
def opportunities (z : Nat) : Nat → Counts → Tree → Nat
  | 0, _, _ => 0
  | _+1, _, .stop => 0
  | h+1, xs, .ask word i left right =>
    8^(h+1) * award xs word z +
    if i < xs.length then
      opportunities z h (bump false i xs) left + opportunities z h (bump true i xs) right
    else
      7 * opportunities z h xs left + opportunities z h xs right

theorem adaptive (t l v z c : Nat)
    (cap : c ≤ 7^v) (ratio : c * (7^t)^l ≤ (7^t+1)^l)
    (h : Nat) (xs : Counts) (tree : Tree)
    (budget : z + v + l*t ≤ xs.length * t) :
    c * opportunities z h xs tree ≤ h * 8^h * mass xs := by
  induction h generalizing xs tree with
  | zero => simp [opportunities]
  | succ h ih =>
    cases tree with
    | stop => simp [opportunities]
    | ask word i left right =>
      have localBound : c * award xs word z ≤ mass xs := by
        obtain ⟨len, same⟩ := orientInvariant xs word
        simp only [award]
        split
        · next low =>
          rw [← same]
          exact lowPoint _ t l v z c (by rw [len]; exact budget) cap ratio low
        · simp
      rw [opportunities, Nat.mul_add, Nat.mul_left_comm c, Nat.succ_mul h, Nat.add_mul _ _ (mass xs),
        Nat.add_comm _ (8^(h+1) * mass xs)]
      apply Nat.add_le_add (Nat.mul_le_mul_left _ localBound)
      rw [Nat.pow_succ, ← Nat.mul_assoc h, Nat.mul_assoc (h * 8^h)]
      split
      · next valid =>
        rw [Nat.mul_add, ← splitMass i xs valid, Nat.mul_add (h * 8^h)]
        exact Nat.add_le_add
          (ih _ left (by rw [bumpLength]; exact budget))
          (ih _ right (by rw [bumpLength]; exact budget))
      · rw [Nat.mul_add c, Nat.mul_left_comm c]
        have bound := Nat.add_le_add (Nat.mul_le_mul_left 7 (ih xs left budget))
          (ih xs right budget)
        rw [Nat.mul_left_comm (h * 8^h)]
        omega

theorem initialMass (k : Nat) : mass (List.replicate k (0,0)) = 2^k := by
  induction k with
  | zero => rfl
  | succ k ih => simp [List.replicate_succ, mass, ih, Nat.pow_succ, Nat.mul_comm]

theorem uniformBound (t l v z c k h : Nat) (tree : Tree)
    (budget : z + v + l*t ≤ k*t)
    (cap : c ≤ 7^v) (ratio : c * (7^t)^l ≤ (7^t+1)^l) :
    c * opportunities z h (List.replicate k (0,0)) tree ≤ h * 8^h * 2^k := by
  rw [← initialMass k]
  exact adaptive t l v z c cap ratio h _ tree (by simpa using budget)

#print axioms orientInvariant
#print axioms bumpLength
#print axioms splitMass
#print axioms adaptive
#print axioms initialMass
#print axioms uniformBound

end Contact
