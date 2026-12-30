import Capacity

namespace Stored
open BatchGap

variable {I Q : Type}

-- One deterministic plan after fixing the seed. Repeating a column is
-- allowed in this relaxation, but always incurs the full cost. Stop with [].
structure Policy (Q : Type) where
  menu : List (List Q)
  first : List Q
  second : List Bool → List Q
  third : List Bool → List Bool → List Q
  fixed : ∀ x y, third x y = [] ∨ third x y ∈ menu
  action : List Bool → List Bool → List Bool → Bool

variable (read : Table I Q) (loss : Bool → Cost I) (p : Policy Q)

def last (x y : List Bool) (i j : I) (b : Bool) : Nat :=
  let set := p.third x y
  set.length + loss (p.action x y (replies read set i j b)) i j b

def rest (x : List Bool) (i j : I) (b : Bool) : Nat :=
  let set := p.second x
  set.length + last read loss p x (replies read set i j b) i j b

def cost (i j : I) (b : Bool) : Nat :=
  let x := replies read p.first i j b
  p.first.length + rest read loss p x i j b

def pairCost (i j : I) := cost read loss p i j false + cost read loss p i j true

variable {read loss} {out inn : Q → I} [DecidableEq I] {u : Nat}

-- When earlier replies coincide, either the same final action is taken or
-- a purchased column separates the pair. Only the latter needs menu credit.
theorem finalPair (loc : Local read out inn)
    (gap : ∀ i j a, 2 * (2*u) ≤ loss a i j false + loss a i j true)
    (x y : List Bool) (i j : I) :
    2 * (2*u) ≤ last read loss p x y i j false + last read loss p x y i j true +
      credit out inn u p.menu i j := by
  let set := p.third x y
  change 2 * (2*u) ≤ (set.length + loss (p.action x y (replies read set i j false)) i j false)
    + (set.length + loss (p.action x y (replies read set i j true)) i j true) + _
  by_cases hit : ∃ q ∈ set, i = out q ∧ j = inn q
  · obtain ⟨q, hq, hi, hj⟩ := hit
    have used : set ∈ p.menu := by
      rcases p.fixed x y with empty | used
      · change set = [] at empty
        rw [empty] at hq
        contradiction
      · exact used
    have e : 2 * (2*u - set.length) ≤ entry out inn u set i j := by
      have h := atMostTotal (fun a => point out inn (2 * (2*u - set.length)) a i j) hq
      rw [point, ite_eq_left hi, ite_eq_left hj] at h
      exact h
    have c : entry out inn u set i j ≤ credit out inn u p.menu i j :=
      atMostTotal (fun s => entry out inn u s i j) used
    omega
  · have eq : replies read set i j false = replies read set i j true := by
      apply List.map_congr_left
      intro q hq
      by_cases e : i = out q
      · exact loc.blind q i j (fun h => hit ⟨q, hq, e, h⟩)
      · exact (loc.outside q i j false e).trans (loc.outside q i j true e).symm
    rw [eq]
    have := gap i j (p.action x y (replies read set i j true))
    omega

-- Pay the common second batch across the entire untouched block.
private theorem untouchedBlock (loc : Local read out inn)
    (ids : List I) (nd : ids.Nodup) (cap : 2*u ≤ ids.length)
    (gap : ∀ i j a, 2 * (2*u) ≤ loss a i j false + loss a i j true)
    (i : I) (free : i ∉ p.first.map out) :
    ids.length * (2 * (2*u)) ≤ total (fun j =>
      let x := replies read p.first i j false
      let y := replies read p.first i j true
      rest read loss p x i j false + rest read loss p y i j true + credit out inn u p.menu i j) ids := by
  let x := replies read p.first i i false
  have same (j : I) (b : Bool) : replies read p.first i j b = x := by
    apply List.map_congr_left
    intro q hq
    exact loc.outside q i j b (fun e => free (List.mem_map.mpr ⟨q, hq, e.symm⟩))
  let ys := fun j b => replies read (p.second x) i j b
  let f := fun j => last read loss p x (ys j false) i j false +
    last read loss p x (ys j true) i j true + credit out inn u p.menu i j
  have missed (j : I) (hj : j ∉ (p.second x).map inn) : 2 * (2*u) ≤ f j := by
    have pair : ys j false = ys j true := by
      apply List.map_congr_left
      intro q hq
      exact loc.blind q i j (fun e => hj (List.mem_map.mpr ⟨q, hq, e.symm⟩))
    unfold f
    rw [pair]
    exact finalPair p loc gap x (ys j true) i j
  have lower := charge ids nd inn (p.second x) f (2 * (2*u)) missed
  have paid : (p.second x).length * (2 * (2*u)) ≤ ids.length * (2 * (p.second x).length) := by
    rw [Nat.mul_left_comm, Nat.mul_left_comm ids.length, Nat.mul_comm (p.second x).length]
    exact Nat.mul_le_mul_left 2 (Nat.mul_le_mul_right _ cap)
  simp only [same]
  have eq (j : I) : rest read loss p x i j false + rest read loss p x i j true +
      credit out inn u p.menu i j = 2 * (p.second x).length + f j := by
    dsimp only [rest, f, ys]
    omega
  simp only [eq, sumAdd, sumConst]
  omega

-- The first batch is common across all rows. Its fees cover the blocks
-- it touches, leaving the previous lemma for every other block.
theorem deterministic (loc : Local read out inn)
    (ids : List I) (nd : ids.Nodup) (all : ∀ i, i ∈ ids) (cap : 2*u ≤ ids.length)
    (gap : ∀ i j a, 2 * (2*u) ≤ loss a i j false + loss a i j true) :
    ids.length * (ids.length * (2 * (2*u))) ≤
      grid ids (pairCost read loss p) + p.menu.length * (2 * (u*u)) := by
  let core := fun i j => rest read loss p (replies read p.first i j false) i j false +
    rest read loss p (replies read p.first i j true) i j true + credit out inn u p.menu i j
  have h := charge ids nd out p.first (fun i => total (core i) ids)
    (ids.length * (2 * (2*u))) (untouchedBlock p loc ids nd cap gap)
  have paid : p.first.length * (ids.length * (2 * (2*u))) ≤
      ids.length * (ids.length * (2 * p.first.length)) := by
    rw [Nat.mul_left_comm p.first.length ids.length, Nat.mul_left_comm p.first.length 2,
        Nat.mul_left_comm ids.length 2 p.first.length, Nat.mul_comm p.first.length (2*u)]
    exact Nat.mul_le_mul_left _ (Nat.mul_le_mul_left _ (Nat.mul_le_mul_right _ cap))
  have eq : (fun i j => pairCost read loss p i j + credit out inn u p.menu i j) =
      (fun i j => 2 * p.first.length + core i j) := by
    funext i j
    dsimp only [pairCost, cost, core]
    omega
  have bounded := menuCredit out inn ids nd all u p.menu
  have sum := congrArg (grid ids) eq
  rw [gridAdd, gridAdd ids (fun _ _ => 2 * p.first.length)] at sum
  have fee : grid ids (fun _ _ => 2 * p.first.length) =
      ids.length * (ids.length * (2 * p.first.length)) := by simp only [grid, sumConst]
  rw [fee] at sum
  change _ ≤ _ + grid ids core at h
  omega

#print axioms finalPair
#print axioms deterministic

end Stored
