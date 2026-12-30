import Nested

namespace Noisy
open BatchGap

-- Multiply by 8 per reply. A correct answer then has weight 7, a flip 1.
def weight : List Bool → List Bool → Nat
  | [], [] => 1
  | a :: x, b :: y => (if a = b then 7 else 1) * weight x y
  | _, _ => 0

def distance : List Bool → List Bool → Nat
  | a :: x, b :: y => (if a = b then 0 else 1) + distance x y
  | _, _ => 0

theorem likelihood (x z y : List Bool) (len : x.length = z.length) :
    weight x y ≤ 7 ^ distance x z * weight z y := by
  induction x generalizing z y with
  | nil =>
    have : z = [] := by simpa using len.symm
    subst z
    simp [distance]
  | cons a x ih =>
    cases z with
    | nil => simp at len
    | cons b z =>
      cases y with
      | nil => simp [weight]
      | cons c y =>
        have tail := ih z y (by simpa using len)
        have head : (if a = c then 7 else 1) ≤
            7 ^ (if a = b then 0 else 1 : Nat) * (if b = c then 7 else 1) := by
          cases a <;> cases b <;> cases c <;> decide
        rw [weight, weight, distance, Nat.pow_add, Nat.mul_mul_mul_comm]
        exact Nat.mul_le_mul head tail

-- Exact numerator of expected cost, evaluated at all noisy replies.
def average : List Bool → (List Bool → Nat) → Nat
  | [], f => f []
  | a :: x, f => 7 * average x (fun y => f (a :: y)) +
      average x (fun y => f ((!a) :: y))

theorem paired (x : List Bool) (f g : List Bool → Nat) (n : Nat)
    (gap : ∀ y, f y + g y = n) :
    average x f + average x g = 8 ^ x.length * n := by
  induction x generalizing f g with
  | nil => simpa [average] using gap []
  | cons a x ih =>
    have h := ih (fun y => f (a :: y)) (fun y => g (a :: y)) (fun y => gap _)
    have t := ih (fun y => f ((!a) :: y)) (fun y => g ((!a) :: y)) (fun y => gap _)
    rw [average, average, List.length_cons, Nat.pow_succ, Nat.mul_comm _ 8, Nat.mul_assoc]
    omega

variable {I : Type}

theorem each_le (ids : List I) (f : I → Nat) {i : I} (mem : i ∈ ids) :
    f i ≤ total f ids := by
  induction ids with
  | nil => simp at mem
  | cons a xs ih =>
    rw [total]
    rcases List.mem_cons.mp mem with rfl | rest
    · omega
    · have := ih rest
      omega

theorem bounded (ids : List I) (f : I → Nat) (c : Nat)
    (small : ∀ i ∈ ids, f i ≤ c) : total f ids ≤ ids.length * c := by
  induction ids with
  | nil => simp [total]
  | cons a xs ih =>
    rw [total, List.length_cons, Nat.succ_mul, Nat.add_comm (xs.length * c)]
    exact Nat.add_le_add (small a (by simp)) (ih (fun i hi => small i (by simp [hi])))

-- The same missing target may serve as a witness for multiple covered ones.
theorem uncovered (truth : I → List Bool) (y : List Bool) (hit miss : List I)
    (D e : Nat) (few : hit.length ≤ D)
    (near : ∀ j ∈ hit, ∃ k ∈ miss, (truth j).length = (truth k).length ∧
      distance (truth j) (truth k) ≤ e) :
    let w := fun j => weight (truth j) y
    total w hit + total w miss ≤ (1 + D * 7^e) * total w miss := by
  let w := fun j => weight (truth j) y
  have h := bounded hit w (7^e * total w miss) (by
    intro j hj
    obtain ⟨k, hk, len, dist⟩ := near j hj
    exact Nat.le_trans (likelihood _ _ y len)
      (Nat.mul_le_mul (Nat.pow_le_pow_right (by decide) dist) (each_le miss w hk)))
  have bound := Nat.le_trans h (Nat.mul_le_mul_right _ few)
  rw [← Nat.mul_assoc] at bound
  change total w hit + total w miss ≤ (1 + D * 7^e) * total w miss
  rw [Nat.add_mul, Nat.one_mul]
  omega

#print axioms likelihood
#print axioms paired
#print axioms uncovered

end Noisy
