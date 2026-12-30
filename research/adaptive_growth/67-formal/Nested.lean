import Mixtures

namespace BatchGap.Nested

abbrev Idx (d : Nat) := Fin (2^d)

inductive Query (d m : Nat) where
  | address (gate : Option (Idx d)) (a : Fin d) (flip : Bool)
  | probe (u v : Idx d) (t : Fin m) (flip : Bool)

open Query
variable {d m : Nat}

def zero (d : Nat) : Idx d := ⟨0, Nat.two_pow_pos d⟩
def bit (a : Fin d) (i : Idx d) := i.val.testBit a.val
def pos (v j : Idx d) := if j.val < v.val then j.val else j.val - 1

def field (gate : Option (Idx d)) (a : Fin d) (i j : Idx d) : Bool :=
  match gate with
  | none => bit a i
  | some u => if i = u then bit a j else false

def read : Table (Idx d) (Query d m)
  | .address g a f, i, j, _ => field g a i j ^^ f
  | .probe u v t f, i, j, b =>
    if i = u then
      if j = v then b else t.val.testBit (pos v j) ^^ f
    else f

-- Assign global bits and nonseparating fields a dummy owner. The coverage
-- proof may give the learner credit for touching more than it actually did.
def outer : Query d m → Idx d
  | .address none _ _ => zero d
  | .address (some u) _ _ | .probe u _ _ _ => u

def inner : Query d m → Idx d
  | .address _ _ _ => zero d
  | .probe _ v _ _ => v

theorem locality : Local (read (d := d) (m := m)) outer inner := by
  constructor
  · intro q i j b h
    cases q with
    | address g a f => cases g <;> simp [outer, read, field] at h ⊢ <;> simp [h]
    | probe u v t f => simp only [outer] at h; simp [read, h]
  · intro q i j h
    cases q with
    | address => rfl
    | probe u v t f => simp only [inner] at h; simp [read, h]

-- Sum the actual two orientations of each field and probe.
def pair (q : Bool → Query d m) (i j : Idx d) (b : Bool) : Nat :=
  (read (q false) i j b).toNat + (read (q true) i j b).toNat

def fields (m : Nat) (g : Option (Idx d)) (i j : Idx d) (b : Bool) :=
  total (fun a => pair (m := m) (address g a) i j b) (List.finRange d)

def group (m : Nat) (u v i j : Idx d) (b : Bool) :=
  total (fun t => pair (probe u v t) i j b) (List.finRange m)

def score (m : Nat) (i j : Idx d) (b : Bool) :=
  let ids := List.finRange (2^d)
  fields m none i j b + total (fun u => fields m (some u) i j b) ids +
    total (fun u => total (fun v => group m u v i j b) ids) ids

def threshold (d m : Nat) := d + 2^d * d + 2^d * (2^d * m)

def loss (d m : Nat) (act : Bool) (i j : Idx d) (b : Bool) :=
  if act then threshold d m - score m i j b else score m i j b - threshold d m

private theorem uniform {X : Type} (xs : List X) (f : X → Nat) (c : Nat)
    (h : ∀ x ∈ xs, f x = c) : total f xs = xs.length * c := by
  induction xs with
  | nil => simp [total]
  | cons x xs ih =>
    rw [total, h x (by simp), ih (fun y hy => h y (by simp [hy])), List.length_cons,
      Nat.succ_mul, Nat.add_comm]

private theorem exceptOne {X : Type} (xs : List X) (nd : xs.Nodup) (x : X) (mem : x ∈ xs)
    (f : X → Nat) (c : Nat) (off : ∀ y, x ≠ y → f y = c) :
    total f xs + c = xs.length * c + f x := by
  induction xs with
  | nil => contradiction
  | cons y ys ih =>
    obtain ⟨absent, rest⟩ := List.nodup_cons.mp nd
    rw [total, List.length_cons, Nat.succ_mul ys.length]
    by_cases e : x = y
    · subst y
      have h := uniform ys f c (fun z hz => off z (fun eq => absent (eq ▸ hz)))
      omega
    · have h := ih rest ((List.mem_cons.mp mem).resolve_left e)
      rw [off y e]
      omega

private theorem fieldSum (m : Nat) (g : Option (Idx d)) (i j : Idx d) (b : Bool) :
    fields m g i j b = d := by
  unfold fields
  rw [uniform _ _ 1, List.length_finRange, Nat.mul_one]
  intro a _
  cases h : field g a i j <;> simp [pair, read, h]

private theorem groupSum (m : Nat) (u v i j : Idx d) (b : Bool) :
    group m u v i j b = if i = u ∧ j = v then (if b then 2*m else 0) else m := by
  have h : group m u v i j b =
      m * (if i = u ∧ j = v then b.toNat + b.toNat else 1) := by
    unfold group
    rw [uniform _ _ (if i = u ∧ j = v then b.toNat + b.toNat else 1), List.length_finRange]
    intro t _
    by_cases hi : i = u
    · by_cases hj : j = v
      · simp [pair, read, hi, hj]
      · cases e : t.val.testBit (pos v j) <;> simp [pair, read, hi, hj, e]
    · simp [pair, read, hi]
  rw [h]
  split <;> cases b <;> simp [Nat.mul_comm]

theorem balance (m : Nat) (i j : Idx d) (b : Bool) :
    score m i j b + m = threshold d m + (if b then 2*m else 0) := by
  let ids := List.finRange (2^d)
  let f := fun u => total (fun v => group m u v i j b) ids
  have other (u : Idx d) (e : i ≠ u) : f u = 2^d * m := by
    unfold f ids
    rw [uniform _ _ m, List.length_finRange]
    intro v _
    simp [groupSum, e]
  have top := exceptOne ids (List.nodup_finRange _) i (List.mem_finRange _) f (2^d*m) other
  have row := exceptOne ids (List.nodup_finRange _) j (List.mem_finRange _)
      (fun v => group m i v i j b) m (fun v e => by simp [groupSum, e])
  have len : ids.length = 2^d := List.length_finRange
  have center : group m i j i j b = (if b then 2*m else 0) := by simp [groupSum]
  have innerEq : f i + m = 2^d*m + (if b then 2*m else 0) := by
    rw [len, center] at row
    exact row
  rw [len] at top
  have gateSum : total (fun u => fields m (some u) i j b) ids = 2^d * d := by
    rw [uniform _ _ d, len]
    exact fun _ _ => fieldSum ..
  change fields m none i j b + total (fun u => fields m (some u) i j b) ids +
    total f ids + m = _
  rw [fieldSum, gateSum, threshold]
  omega

theorem twoBatch {Seed : Type} {lt : (Seed → Nat) → (Seed → Nat) → Prop}
    (cmp : Comparison lt) (large : 2 * 2^d ≤ m) (p : Seed → Plan (Query d m)) :
    ∃ i j b, ¬ lt (fun s => bill read (loss d m) (p s) i j b) (fun _ => 2^d) := by
  have ne : List.finRange (2^d) ≠ [] := by
    intro e
    have := List.mem_finRange (zero d)
    rw [e] at this
    contradiction
  have gap (i j : Idx d) (a : Bool) :
      2 * (List.finRange (2^d)).length ≤ loss d m a i j false + loss d m a i j true := by
    have lo := balance m i j false
    have hi := balance m i j true
    rw [List.length_finRange]
    cases a <;> simp only [loss, Bool.false_eq_true, ↓reduceIte] at lo hi ⊢ <;> omega
  simpa using randomized cmp locality (List.finRange (2^d)) ne (List.nodup_finRange _) gap p

#print axioms locality
#print axioms balance
#print axioms twoBatch

end BatchGap.Nested
