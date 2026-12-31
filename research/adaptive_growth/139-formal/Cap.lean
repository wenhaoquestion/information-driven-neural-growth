import Charge

namespace Reserve
open BatchGap Noisy

-- The newest reply is at the head. Its query can depend on the
-- preceding replies (the tail), including all earlier noise.
variable {d : Nat}

abbrev Policy (d : Nat) := List Bool → Column d

def lists (ask : Policy d) : List Bool → List (Column d)
  | [] => []
  | _ :: ys => ask ys :: lists ask ys

theorem length (ask : Policy d) (ys : List Bool) : (lists ask ys).length = ys.length := by
  induction ys with
  | nil => rfl
  | cons y ys ih => simp [lists, ih]

-- Sum over all binary strings of exactly the specified length.
def paths : Nat → (List Bool → Nat) → Nat
  | 0, f => f []
  | k+1, f => paths k (fun ys => f (false :: ys) + f (true :: ys))

theorem linear (k a b : Nat) (f g : List Bool → Nat) :
    paths k (fun ys => a*f ys + b*g ys) = a*paths k f + b*paths k g := by
  induction k generalizing f g with
  | zero => rfl
  | succ k ih =>
    rw [paths, paths, paths, ← ih]
    congr 1
    funext ys
    simp only [Nat.mul_add]
    omega

theorem mono (k : Nat) (f g : List Bool → Nat)
    (le : ∀ y, y.length = k → f y ≤ g y) : paths k f ≤ paths k g := by
  induction k generalizing f g with
  | zero => exact le [] rfl
  | succ k ih =>
    rw [paths, paths]
    apply ih
    intro ys h
    exact Nat.add_le_add (le _ (by simp [h])) (le _ (by simp [h]))

def raw (ask : Policy d) (truth : Column d → Bool) (ys : List Bool) :=
  weight ((lists ask ys).map truth) ys

theorem normalized (k : Nat) (ask : Policy d) (truth : Column d → Bool) :
    paths k (raw ask truth) = 8^k := by
  induction k with
  | zero => rfl
  | succ k ih =>
    have eq : (fun ys => raw ask truth (false :: ys) + raw ask truth (true :: ys)) =
        fun ys => 8 * raw ask truth ys + 0 * raw ask truth ys := by
      funext ys
      simp only [raw, lists, List.map_cons, weight]
      cases truth (ask ys) <;> simp <;> omega
    rw [paths, eq, linear, ih, Nat.pow_succ]
    simp [Nat.mul_comm]

-- Sum the likelihood numerators of exactly the wrong rows at a leaf.
-- Both bit values are in the prior. Only the opposite bit contributes.
def wrong (ids : List (Site d)) (ask : Policy d) (act : List Bool → Bool)
    (ys : List Bool) :=
  total (fun z => raw ask (value z (!(act ys))) ys) ids

-- Error probability for the uniform prior is paths k (wrong ...) / (2 m 8^k).
-- This also applies to an early stop padded by ignored replies.
theorem cap (k h : Nat) (ids : List (Site d)) (nd : ids.Nodup)
    (valid : ∀ z ∈ ids, allowed z) (ask : Policy d) (act : List Bool → Bool) :
    (7+6*h) * ids.length * 8^k ≤
      7^(h+1) * paths k (wrong ids ask act) + 6*k*8^k := by
  let w := raw ask refBit
  have bound := mono k
    (fun ys => (7+6*h) * ids.length * w ys + 0 * w ys)
    (fun ys => 7^(h+1) * wrong ids ask act ys + 6*k*w ys)
    (by
      intro ys len
      have charge := leaves ids nd valid (lists ask ys) ys (!(act ys)) h
      rw [length, len] at charge
      rw [Nat.zero_mul, Nat.add_zero]
      exact charge)
  rw [linear, linear] at bound
  have norm : paths k w = 8^k := normalized k ask refBit
  simpa only [norm, Nat.zero_mul, Nat.add_zero] using bound

#print axioms length
#print axioms linear
#print axioms mono
#print axioms normalized
#print axioms cap

end Reserve
