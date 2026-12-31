import Late
import Incidence
import Joint

namespace Late
open BatchGap BatchGap.Nested Noisy Width Synchronized
variable {d : Nat}

-- A final list can include arbitrary masks. Only original probes can
-- tell the two decisions apart, and every actual read is paid.
theorem lastWide (qs : List (Read d)) (act : List Bool → Bool)
    (u : Idx d) (ids : List (Idx d)) (nd : ids.Nodup) (size : ids.length = 2^d) :
    ids.length * (factor qs * 2^d) ≤ total (price qs act u) ids := by
  let err := fun j => regret qs act u j false + regret qs act u j true
  have absent (j : Idx d) (miss : j ∉ (original qs).map inner) :
      factor qs * 2^d ≤ err j := by
    have safe : avoids (original qs) u j := by
      intro q hq
      have ne : j ≠ inner q := fun e => miss (List.mem_map.mpr ⟨q,hq,e.symm⟩)
      cases q with
      | address => trivial
      | probe => exact Or.inr ne
    have full := noProbe qs act u j safe
    unfold price at full
    rw [Nat.mul_add] at full
    unfold err
    omega
  have splitPrice (xs : List (Idx d)) :
      total (price qs act u) xs = xs.length * (factor qs * qs.length) + total err xs := by
    induction xs with
    | nil => simp [total]
    | cons j js ih =>
      rw [total, ih, total, List.length_cons, Nat.succ_mul]
      unfold price err
      omega
  have pay := charge ids nd inner (original qs) err (factor qs * 2^d) absent
  rw [splitPrice, size, Nat.mul_left_comm (2^d) (factor qs) qs.length,
    Nat.mul_comm (2^d) qs.length, ← Nat.mul_left_comm qs.length (factor qs)]
  rw [size] at pay
  exact Nat.le_trans pay (Nat.add_le_add_right
    (Nat.mul_le_mul_right _ (originalLength qs)) _)

-- The marked edit and the other selected edits have narrow prefixes.
-- The marked fourth and fifth projections now allow wide reads.
structure Path (d : Nat) where
  focus : Part d
  peers : List (Part d)
  fourth : List (Read d)
  fifth : List (Read d)
  last : List (Read d)
  y : List Bool
  z : List Bool
  shape4 : y.length = fourth.length
  shape5 : z.length = fifth.length
  miss4 : focus.alt ∉ fourth.map block
  miss5 : focus.alt ∉ fifth.map block
  act : List Bool → Bool

namespace Path

def parts (p : Path d) := p.focus :: p.peers

def damage (p : Path d) :=
  total Part.damage p.parts + exposure p.focus.base p.focus.alt p.fourth

def common (p : Path d) :=
  weight (p.fifth.map (quiet p.focus.alt)) p.z

def reference (p : Path d) :=
  joint Part.reference p.parts * weight (p.fourth.map (quiet p.focus.base)) p.y * p.common

def actual (p : Path d) :=
  joint Part.actual p.parts * weight (p.fourth.map (quiet p.focus.alt)) p.y * p.common

def likelihood (p : Path d) (j : Idx d) (b : Bool) :=
  joint Part.actual p.peers *
    weight (replies Nested.read p.focus.qs p.focus.alt j b) p.focus.ys *
    weight (replies readBit p.fourth p.focus.alt j b) p.y *
    weight (replies readBit p.fifth p.focus.alt j b) p.z

theorem same (p : Path d) (j : Idx d) (b : Bool) : p.likelihood j b = p.actual := by
  unfold likelihood actual parts common
  rw [Part.same, hidden _ _ _ _ p.miss4, hidden _ _ _ _ p.miss5, joint,
    Nat.mul_comm _ p.focus.actual]

theorem ratio (p : Path d) : p.reference ≤ 7^p.damage * p.actual := by
  have moved := transferWide p.focus.base p.focus.alt p.focus.base false p.fourth p.y p.miss4
  rw [hidden _ _ _ _ p.miss4] at moved
  have both := Nat.mul_le_mul (jointRatio p.parts) moved
  rw [Nat.mul_mul_mul_comm, ← Nat.pow_add] at both
  unfold reference actual damage
  rw [← Nat.mul_assoc (7^_) _ p.common]
  exact Nat.mul_le_mul_right _ both

-- Clear the denominator for the untouched inner address, both bits
-- and all last-list flips. Multiply by common outside factors later.
theorem payment (p : Path d) (ids : List (Idx d)) (nd : ids.Nodup)
    (size : ids.length = 2^d) :
    p.reference * (ids.length * (factor p.last * 2^d)) ≤
      7^p.damage * (p.actual * total (price p.last p.act p.focus.alt) ids) := by
  rw [← Nat.mul_assoc (7^_)]
  exact Nat.mul_le_mul p.ratio (lastWide _ _ _ _ nd size)

end Path

#print axioms lastWide
#print axioms Path.same
#print axioms Path.ratio
#print axioms Path.payment

end Late
