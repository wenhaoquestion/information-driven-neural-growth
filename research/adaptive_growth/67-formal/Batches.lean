import Init

namespace BatchGap

variable {I Q : Type}

-- Freezing all coin flips gives a first list, a function of its replies
-- choosing the second list, and a terminal action based on both transcripts.
-- Empty lists permit stopping. Even redundant queries are allowed and paid.
structure Plan (Q : Type) where
  first : List Q
  second : List Bool → List Q
  act : List Bool → List Bool → Bool

abbrev Cost (I : Type) := I → I → Bool → Nat
abbrev Table (I Q : Type) := Q → I → I → Bool → Bool

def replies (read : Table I Q) (qs : List Q) (i j : I) (b : Bool) :=
  qs.map (fun q => read q i j b)

def terminal (read : Table I Q) (loss : Bool → Cost I)
    (p : Plan Q) (xs : List Bool) (i j : I) (b : Bool) :=
  loss (p.act xs (replies read (p.second xs) i j b)) i j b

def after (read : Table I Q) (loss : Bool → Cost I) (p : Plan Q) (i j : I) (b : Bool) :=
  let xs := replies read p.first i j b
  (p.second xs).length + terminal read loss p xs i j b

def bill (read : Table I Q) (loss : Bool → Cost I) (p : Plan Q) (i j : I) (b : Bool) :=
  p.first.length + after read loss p i j b

def total {α : Type} (f : α → Nat) : List α → Nat
  | [] => 0
  | a :: xs => f a + total f xs

def block (ids : List I) (f : Cost I) (i : I) :=
  total (fun j => f i j false + f i j true) ids

-- An item is paid for by at least one listed query or by the miss cost.
-- Mapping each query to one owner can overcount coverage but cannot underpay.
theorem charge (ids : List I) (nd : ids.Nodup) (owner : Q → I)
    (qs : List Q) (f : I → Nat) (c : Nat)
    (miss : ∀ i, i ∉ qs.map owner → c ≤ f i) :
    ids.length * c ≤ qs.length * c + total f ids := by
  classical
  let hit := fun i => decide (i ∈ qs.map owner)
  have le : (ids.filter hit).length ≤ qs.length := by
    have sub : ids.filter hit ⊆ qs.map owner := by
      intro i hi
      exact of_decide_eq_true (List.mem_filter.mp hi).2
    have h := (nd.sublist List.filter_sublist).length_le_of_subset sub
    exact (List.length_map owner) ▸ h
  have bound (s : List I) : s.length * c ≤ (s.filter hit).length * c + total f s := by
    induction s with
    | nil => simp [total]
    | cons i s ih =>
      rw [List.length_cons, Nat.succ_mul, List.filter_cons, total]
      split
      · rw [List.length_cons, Nat.succ_mul]
        omega
      · next e =>
        have := miss i (fun h => e (decide_eq_true h))
        omega
  exact Nat.le_trans (bound ids) (Nat.add_le_add_right (Nat.mul_le_mul_right c le) _)

-- The fee is charged on both rows of every pair, even where the first
-- reply of a batch would have sufficed to decide the action.
private theorem addFee (ids : List I) (f : Cost I) (i : I) (k : Nat) :
    block ids (fun a j b => k + f a j b) i = k * (2 * ids.length) + block ids f i := by
  unfold block
  induction ids with
  | nil => simp [total]
  | cons j js ih =>
    simp only [total, ih, List.length_cons, Nat.mul_succ]
    omega

variable {read : Table I Q} {loss : Bool → Cost I}

-- At most one outer block can see variation in (j,b) from any given query.
-- Within a block, at most one inner pair can see a change across the two bits.
structure Local (read : Table I Q) (outer inner : Q → I) : Prop where
  outside : ∀ q i j b, i ≠ outer q → read q i j b = read q i i false
  blind : ∀ q i j, j ≠ inner q → read q i j false = read q i j true

variable {outer inner : Q → I}

theorem untouched (loc : Local read outer inner) (ids : List I) (nd : ids.Nodup)
    (gap : ∀ i j a, 2 * ids.length ≤ loss a i j false + loss a i j true)
    (p : Plan Q) (i : I) (free : i ∉ p.first.map outer) :
    ids.length * (2 * ids.length) ≤ block ids (after read loss p) i := by
  let xs := replies read p.first i i false
  have same (j : I) (b : Bool) : replies read p.first i j b = xs := by
    apply List.map_congr_left
    intro q hq
    exact loc.outside q i j b (fun e => free (List.mem_map.mpr ⟨q, hq, e.symm⟩))
  let cost := terminal read loss p xs
  have eq : block ids (after read loss p) i =
      block ids (fun a j b => (p.second xs).length + cost a j b) i := by
    simp only [block, after, same, cost]
  rw [eq, addFee]
  apply charge ids nd inner (p.second xs)
  intro j unused
  have pair : replies read (p.second xs) i j false = replies read (p.second xs) i j true := by
    apply List.map_congr_left
    intro q hq
    exact loc.blind q i j (fun e => unused (List.mem_map.mpr ⟨q, hq, e.symm⟩))
  dsimp only [cost, terminal]
  rw [pair]
  exact gap i j _

theorem deterministic (loc : Local read outer inner) (ids : List I) (nd : ids.Nodup)
    (gap : ∀ i j a, 2 * ids.length ≤ loss a i j false + loss a i j true)
    (p : Plan Q) :
    ids.length * (ids.length * (2 * ids.length)) ≤ total (block ids (bill read loss p)) ids := by
  have h := charge ids nd outer p.first (block ids (after read loss p))
    (ids.length * (2 * ids.length)) (untouched loc ids nd gap p)
  have split (s : List I) : total (block ids (bill read loss p)) s =
      s.length * (p.first.length * (2 * ids.length)) + total (block ids (after read loss p)) s := by
    induction s with
    | nil => simp [total]
    | cons i s ih =>
      have fee : block ids (bill read loss p) i =
          p.first.length * (2 * ids.length) + block ids (after read loss p) i :=
        addFee ids (after read loss p) i p.first.length
      rw [total, fee, ih, List.length_cons, Nat.succ_mul s.length, total]
      omega
  rw [split, Nat.mul_left_comm ids.length p.first.length]
  exact h

#print axioms charge
#print axioms untouched
#print axioms deterministic

end BatchGap
