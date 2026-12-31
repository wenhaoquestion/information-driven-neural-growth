import Transfer

namespace Synchronized

open BatchGap BatchGap.Nested Noisy Feedback
variable {d : Nat}

-- One edit's part of a fixed joint transcript. Use lists 1 to 3
-- for each peer and lists 1 to 4 for the distinguished edit.
structure Part (d : Nat) where
  base : Idx d
  alt : Idx d
  qs : List (Column d)
  ref : List Bool
  ys : List Bool
  shape : ref.length = qs.length
  observed : ys.length = qs.length
  clearBlock : alt ∉ qs.map owner

namespace Part

def damage (p : Part d) :=
  distance p.ref (p.qs.map (idle p.base)) + total (changeAt p.base p.alt) p.qs

def reference (p : Part d) := weight p.ref p.ys
def actual (p : Part d) := weight (p.qs.map (idle p.alt)) p.ys

theorem same (p : Part d) (j : Idx d) (b : Bool) :
    weight (replies Nested.read p.qs p.alt j b) p.ys = p.actual := by
  rw [idleReplies _ _ _ _ p.clearBlock]
  rfl

theorem ratio (p : Part d) : p.reference ≤ 7^p.damage * p.actual := by
  rw [← same p p.base false]
  exact transfer p.qs p.base p.alt p.base false p.ref p.ys p.shape p.clearBlock
    _ _ (Nat.le_refl _) (Nat.le_refl _)

end Part

def joint (f : Part d → Nat) : List (Part d) → Nat
  | [] => 1
  | p :: ps => f p * joint f ps

-- This product is over occurrences grouped by edit on the same
-- answer path. The schedule itself need not factor across edits.
theorem jointRatio (ps : List (Part d)) :
    joint Part.reference ps ≤ 7^(total Part.damage ps) * joint Part.actual ps := by
  induction ps with
  | nil => simp [total, joint]
  | cons p ps ih =>
    rw [total, Nat.pow_add, joint, joint, Nat.mul_mul_mul_comm]
    exact Nat.mul_le_mul p.ratio ih

-- Fix the fifth responses and the last list they induce. The focus
-- block was still missed in list five. Decisions can depend on all
-- outside responses, fixed separately for this conditional bound.
structure Cut (d : Nat) where
  focus : Part d
  peers : List (Part d)
  fifth : List (Column d)
  answers : List Bool
  size : answers.length = fifth.length
  unseen : focus.alt ∉ fifth.map owner
  last : List (Column d)
  decideBit : List Bool → Bool

namespace Cut

def parts (c : Cut d) := c.focus :: c.peers
def damage (c : Cut d) := total Part.damage c.parts

def common (c : Cut d) := weight (c.fifth.map (idle c.focus.alt)) c.answers

def prior (c : Cut d) (j : Idx d) (b : Bool) :=
  weight (replies Nested.read c.focus.qs c.focus.alt j b) c.focus.ys *
    weight (replies Nested.read c.fifth c.focus.alt j b) c.answers

theorem hidden (c : Cut d) (j : Idx d) (b : Bool) :
    c.prior j b = c.focus.actual * c.common := by
  unfold prior common
  rw [Part.same, idleReplies _ _ _ _ c.unseen]

-- Keep both bit weights in the actual bill. The last list's fee is
-- paid once on each decision bit and on every last response path.
def paid (c : Cut d) (j : Idx d) :=
  let cost := fun b => 8^c.last.length * c.last.length +
    error c.last c.decideBit c.focus.alt j b
  c.prior j false * cost false + c.prior j true * cost true

theorem price (c : Cut d) (j : Idx d) :
    c.paid j = (c.focus.actual * c.common) * Noisy.bill c.last c.decideBit c.focus.alt j := by
  simp only [paid, hidden, ← Nat.mul_add]
  congr 1
  unfold Noisy.bill scale
  rw [Nat.mul_comm _ 2, Nat.mul_assoc 2]
  omega

theorem remaining (c : Cut d) (ids : List (Idx d)) :
    total c.paid ids =
      (c.focus.actual * c.common) * total (Noisy.bill c.last c.decideBit c.focus.alt) ids := by
  induction ids with
  | nil => simp [total]
  | cons j js ih => rw [total, total, price, ih, Nat.mul_add]

end Cut

#print axioms Part.same
#print axioms Part.ratio
#print axioms jointRatio
#print axioms Cut.hidden
#print axioms Cut.price
#print axioms Cut.remaining

end Synchronized
