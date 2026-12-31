import Geometry

namespace Contact

open BatchGap.Nested Noisy
variable {d : Nat}

-- The guard is tested before the current answer. A terminal action
-- has no column and hence no contact.
inductive Policy (d : Nat) where
  | stop (decision : Bool)
  | buy (q : Column d) (left right : Policy d)

def traceTo (miss : Column d → Prop) [DecidablePred miss]
    (truth : Column d → Bool) :
    List Bool → Policy d → List (Column d × Option Bool)
  | [], _ => []
  | _ :: _, .stop _ => []
  | e :: es, .buy q left right =>
    if miss q then
      let y := truth q ^^ e
      (q, some y) :: traceTo miss truth es (if y then right else left)
    else [(q, none)]

theorem couple (miss : Column d → Prop) [DecidablePred miss]
    (truth shadow : Column d → Bool)
    (same : ∀ q, miss q → truth q = shadow q)
    (flips : List Bool) (policy : Policy d) :
    traceTo miss truth flips policy = traceTo miss shadow flips policy := by
  induction flips generalizing policy with
  | nil => rfl
  | cons e es ih =>
    cases policy with
    | stop => rfl
    | buy q left right =>
      by_cases h : miss q
      · simp only [traceTo, h, ↓reduceIte, same q h, ih]
      · simp [traceTo, h]

def outside (i : Idx d) : Column d → Prop
  | .address none _ _ => True
  | .address (some u) _ _ | .probe u _ _ _ => i ≠ u

def outerShadow (i : Idx d) : Column d → Bool
  | .address none a f => bit a i ^^ f
  | .address (some _) _ f | .probe _ _ _ f => f

def innerShadow (i j : Idx d) : Column d → Bool
  | .address g a f => field g a i j ^^ f
  | .probe _ _ _ f => f

def actual (i j : Idx d) (b : Bool) (q : Column d) := BatchGap.Nested.read q i j b

-- Include the index of the first matching purchase but no answer to it.
theorem beforeBlock (i j : Idx d) (b : Bool) [DecidablePred (outside i)]
    (flips : List Bool) (policy : Policy d) :
    traceTo (outside i) (actual i j b) flips policy =
      traceTo (outside i) (outerShadow i) flips policy := by
  apply couple
  intro q h
  cases q with
  | address g a f =>
    cases g with
    | none => rfl
    | some u =>
      change i ≠ u at h
      simp [actual, BatchGap.Nested.read, field, h, outerShadow]
  | probe u v t f =>
    change i ≠ u at h
    simp [actual, BatchGap.Nested.read, h, outerShadow]

theorem beforePair (i j : Idx d) (b : Bool) [DecidablePred (off i j)]
    (high : d + 2 ≤ j.val) (flips : List Bool) (policy : Policy d) :
    traceTo (off i j) (actual i j b) flips policy =
      traceTo (off i j) (innerShadow i j) flips policy := by
  apply couple
  intro q h
  cases q with
  | address => rfl
  | probe u v t f => exact tailProbe u v i j t f b high h

#print axioms couple
#print axioms beforeBlock
#print axioms beforePair

end Contact
