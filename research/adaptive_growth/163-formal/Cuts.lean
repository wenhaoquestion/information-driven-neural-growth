import Joint
import Charge

namespace Synchronized

open BatchGap BatchGap.Nested Noisy Feedback
variable {d : Nat}

namespace Cut

-- The left side already prices the n-unit floor. The factors n and
-- scale clear the inner-word, bit and last-list noise denominators.
def floorMass (c : Cut d) :=
  joint Part.reference c.parts * (c.common * (2^d * (scale c.last * 2^d)))

def outlay (c : Cut d) (ids : List (Idx d)) :=
  joint Part.actual c.peers * total c.paid ids

theorem sixCut (c : Cut d) (ids : List (Idx d)) (nd : ids.Nodup)
    (size : ids.length = 2^d) :
    c.floorMass ≤ 7^c.damage * c.outlay ids := by
  have lastPrice := lastList c.last c.decideBit c.focus.alt ids nd size
  rw [size] at lastPrice
  have head := jointRatio c.parts
  unfold floorMass damage outlay
  rw [remaining]
  apply Nat.le_trans (Nat.mul_le_mul head (Nat.mul_le_mul_left c.common lastPrice))
  rw [parts, joint]
  exact Nat.le_of_eq (by ac_rfl)

end Cut

-- A coefficient can absorb common outside likelihoods, auxiliary
-- choices and a common-denominator multiplier. Each cut can have its
-- own realized list lengths and distinguished edit.
structure Term (d : Nat) where
  cut : Cut d
  coeff : Nat

namespace Term

def floorMass (t : Term d) := t.coeff * t.cut.floorMass
def outlay (ids : List (Idx d)) (t : Term d) := t.coeff * t.cut.outlay ids
def weightedDamage (t : Term d) := t.cut.damage * t.floorMass

theorem line (t : Term d) (ids : List (Idx d)) (nd : ids.Nodup)
    (size : ids.length = 2^d) (h : Nat) :
    (7+6*h)*t.floorMass ≤ 7^(h+1)*outlay ids t + 6*t.weightedDamage := by
  have rel := Nat.mul_le_mul_left t.coeff (t.cut.sixCut ids nd size)
  rw [Nat.mul_left_comm t.coeff] at rel
  have bound := Reserve.line t.cut.damage h t.floorMass (outlay ids t) rel
  rw [Nat.mul_assoc 6 t.cut.damage] at bound
  exact bound

end Term

theorem sixLists (terms : List (Term d)) (ids : List (Idx d)) (nd : ids.Nodup)
    (size : ids.length = 2^d) (h : Nat) :
    (7+6*h)*total Term.floorMass terms ≤
      7^(h+1)*total (Term.outlay ids) terms + 6*total Term.weightedDamage terms := by
  induction terms with
  | nil => simp [total]
  | cons t ts ih =>
    rw [total, total, total, Nat.mul_add, Nat.mul_add, Nat.mul_add]
    have := t.line ids nd size h
    omega

#print axioms Cut.sixCut
#print axioms Term.line
#print axioms sixLists

end Synchronized
