import Cuts
import Fifth

namespace Seven

open BatchGap BatchGap.Nested Noisy Feedback Synchronized
variable {d : Nat}

private theorem appendWeight (x y u v : List Bool) (len : x.length = y.length) :
    weight (x ++ u) (y ++ v) = weight x y * weight u v := by
  induction x generalizing y with
  | nil =>
    cases y with
    | nil => simp [weight]
    | cons => simp at len
  | cons a x ih =>
    cases y with
    | nil => simp at len
    | cons b y =>
      simp only [List.cons_append, weight, ih y (by simpa using len), Nat.mul_assoc]

-- For each selected edit Part describes lists 1 to 3 only. In lists
-- 4 and 5 just the focus still needs a change from pivot to final block.
structure Path (d : Nat) where
  focus : Part d
  peers : List (Part d)
  later : List (Column d)
  obs : List Bool
  size : obs.length = later.length
  dest : Idx d
  miss : dest ∉ (focus.qs ++ later).map owner
  six : List (Column d)
  ans : List Bool
  len : ans.length = six.length
  unseen : dest ∉ six.map owner
  last : List (Column d)
  action : List Bool → Bool

namespace Path

def group (p : Path d) := p.focus :: p.peers
def throughFive (p : Path d) := p.focus.qs ++ p.later
def change (p : Path d) := total (changeAt p.focus.alt p.dest) p.throughFive

-- The intermediate word for this part is idle at the pivot throughout.
def finalPart (p : Path d) : Part d where
  base := p.focus.alt
  alt := p.dest
  qs := p.throughFive
  ref := p.throughFive.map (idle p.focus.alt)
  ys := p.focus.ys ++ p.obs
  shape := List.length_map _
  observed := by simp [throughFive, p.focus.observed, p.size]
  clearBlock := p.miss

def tailCut (p : Path d) : Cut d where
  focus := p.finalPart
  peers := []
  fifth := p.six
  answers := p.ans
  size := p.len
  unseen := p.unseen
  last := p.last
  decideBit := p.action

def mid (p : Path d) := weight (p.later.map (idle p.focus.alt)) p.obs
def common (p : Path d) := weight (p.six.map (idle p.dest)) p.ans

theorem pivot (p : Path d) :
    p.focus.actual * p.mid ≤ 7^p.change * p.finalPart.actual := by
  have h := likelihood (p.throughFive.map (idle p.focus.alt))
    (p.throughFive.map (idle p.dest)) (p.focus.ys ++ p.obs) (by simp)
  rw [idleDistance] at h
  change weight (p.throughFive.map (idle p.focus.alt)) (p.focus.ys ++ p.obs) ≤
    7^p.change * p.finalPart.actual at h
  unfold throughFive at h
  rw [List.map_append, appendWeight _ _ _ _ (by simp [p.focus.observed])] at h
  exact h

-- The prefix in this outlay uses true replies in the final block on
-- all six lists. Each of the two actions pays its own last-list fee.
theorem actualPrefix (p : Path d) (j : Idx d) (b : Bool) :
    weight (replies Nested.read p.throughFive p.dest j b) (p.focus.ys ++ p.obs) *
      weight (replies Nested.read p.six p.dest j b) p.ans =
      p.finalPart.actual * p.common :=
  p.tailCut.hidden j b

def floorMass (p : Path d) :=
  joint Part.reference p.group * p.mid * p.common * (2^d * (scale p.last * 2^d))

def outlay (p : Path d) (ids : List (Idx d)) :=
  joint Part.actual p.peers * total p.tailCut.paid ids

theorem sevenLists (p : Path d) (ids : List (Idx d)) (nd : ids.Nodup)
    (size : ids.length = 2^d) :
    p.floorMass ≤ 7^(total Part.damage p.group + p.change) * p.outlay ids := by
  have lastPrice := lastList p.last p.action p.dest ids nd size
  rw [size] at lastPrice
  have early := jointRatio p.group
  change joint Part.reference p.group ≤ 7^(total Part.damage p.group) *
    (p.focus.actual * joint Part.actual p.peers) at early
  have bridge : joint Part.reference p.group * p.mid ≤
      7^(total Part.damage p.group + p.change) * joint Part.actual p.peers *
      p.finalPart.actual := by
    apply Nat.le_trans (Nat.mul_le_mul_right p.mid early)
    rw [Nat.pow_add, ← Nat.mul_assoc, Nat.mul_right_comm _ p.focus.actual,
      Nat.mul_assoc]
    apply Nat.le_trans (Nat.mul_le_mul_left _ p.pivot)
    exact Nat.le_of_eq (by ac_rfl)
  unfold floorMass outlay
  rw [Cut.remaining]
  apply Nat.le_trans (Nat.mul_le_mul (Nat.mul_le_mul_right p.common bridge) lastPrice)
  change _ ≤ _ * (joint Part.actual p.peers * (p.finalPart.actual * p.common *
    total (Noisy.bill p.last p.action p.dest) ids))
  exact Nat.le_of_eq (by ac_rfl)

end Path

#print axioms Path.pivot
#print axioms Path.actualPrefix
#print axioms Path.sevenLists

end Seven
