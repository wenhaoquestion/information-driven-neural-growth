import Init

namespace OrderGap

variable {I Q : Type}

-- Each of the two rows at address i has a bill. A deterministic fixed policy
-- is a stopping tree whose two successors have the very same remaining list.
abbrev Bill (I : Type) := I → Bool → Nat

inductive Fixed (read : Q → I → Bool → Bool) (loss : Bool → Bill I) :
    List Q → Bill I → Prop where
  | stop (order : List Q) (act : Bool) : Fixed read loss order (loss act)
  | ask (q : Q) (tail : List Q) (next : Bool → Bill I)
      (legal : ∀ x, Fixed read loss tail (next x)) :
      Fixed read loss (q :: tail) (fun i b => 1 + next (read q i b) i b)

def total {α : Type} (f : α → Nat) : List α → Nat
  | [] => 0
  | a :: xs => f a + total f xs

variable (read : Q → I → Bool → Bool)

def Single : Prop :=
  ∀ q i j, read q i false ≠ read q i true → read q j false ≠ read q j true → i = j

-- First differing position capped at k. When none differs, charge the cap.
def first : Nat → List Q → I → Nat
  | 0, _, _ => 0
  | k+1, [], _ => k+1
  | k+1, q :: qs, i =>
    if read q i false = read q i true then 1 + first k qs i else 1

private theorem capped (k : Nat) (qs : List Q) (i : I) : first read k qs i ≤ k := by
  induction k generalizing qs with
  | zero => simp [first]
  | succ k ih =>
    cases qs with
    | nil => simp [first]
    | cons q qs =>
      have := ih qs
      rw [first]
      split <;> omega

variable {read} {loss : Bool → Bill I} {qs : List Q} {bill : Bill I}

-- If the player stops before distinguishing the pair, one common action must
-- cover both rows. Otherwise both paths pay to reach the first differing slot.
theorem pairBound (h : Fixed read loss qs bill) (i : I) (k : Nat)
    (gap : ∀ a, 2 * k ≤ loss a i false + loss a i true) :
    2 * first read k qs i ≤ bill i false + bill i true := by
  induction h generalizing k with
  | stop order act =>
    have := capped read k order i
    have := gap act
    omega
  | ask q tail next _ ih =>
    cases k with
    | zero => simp [first]
    | succ k =>
      rw [first]
      dsimp only
      split
      · next e =>
        rw [e]
        have := ih (read q i true) k (fun a => by have := gap a; omega)
        omega
      · omega

-- Adding a query in front increases all capped positions by one if the
-- cap also rises by one, except for at most one saving of at most k.
private theorem prepend (one : Single read) (q : Q) (tail : List Q)
    (k : Nat) (ids : List I) (distinct : ids.Nodup) :
    ids.length + total (first read k tail) ids ≤
      total (first read (k+1) (q :: tail)) ids + k := by
  induction ids with
  | nil => simp [total]
  | cons i ids ih =>
    obtain ⟨absent, nd⟩ := List.nodup_cons.mp distinct
    simp only [total, List.length_cons]
    rw [first]
    split
    · have := ih nd
      omega
    · next hit =>
      have miss : ∀ j ∈ ids, read q j false = read q j true := by
        intro j hj
        apply Classical.byContradiction
        intro bad
        exact absent ((one q j i bad hit) ▸ hj)
      have eq : total (first read (k+1) (q :: tail)) ids =
          ids.length + total (first read k tail) ids := by
        clear ih absent nd distinct
        induction ids with
        | nil => rfl
        | cons j js ih =>
          have e := miss j (by simp)
          have rest := ih (fun t ht => miss t (by simp [ht]))
          simp only [total, List.length_cons, rest]
          rw [first, ite_eq_left e]
          omega
      have := capped read k tail i
      omega

private theorem emptyOrder (read : Q → I → Bool → Bool) (ids : List I) (k : Nat) :
    total (first read k []) ids = ids.length * k := by
  induction ids with
  | nil => simp [total]
  | cons i ids ih =>
    simp only [total, ih, List.length_cons, Nat.succ_mul]
    cases k <;> simp [first, Nat.add_comm]

-- Twice the sum of capped positions is at least 2nk - k(k-1).
theorem positionSum (one : Single read) (ids : List I) (distinct : ids.Nodup)
    (k : Nat) (order : List Q) :
    2 * (ids.length * k) + k ≤ 2 * total (first read k order) ids + k * k := by
  induction k generalizing order with
  | zero => simp
  | succ k ih =>
    cases order with
    | nil =>
      rw [emptyOrder]
      have : k+1 ≤ (k+1)*(k+1) := Nat.le_mul_of_pos_right _ (Nat.succ_pos k)
      omega
    | cons q tail =>
      have h := prepend one q tail k ids distinct
      have := ih tail
      simp only [Nat.mul_add, Nat.add_mul, Nat.mul_one, Nat.one_mul]
      omega

theorem deterministic (one : Single read) (ids : List I) (distinct : ids.Nodup)
    (gap : ∀ i a, 2 * ids.length ≤ loss a i false + loss a i true)
    (h : Fixed read loss qs bill) :
    ids.length * (ids.length + 1) ≤ total (fun i => bill i false + bill i true) ids := by
  have bound := positionSum one ids distinct ids.length qs
  have sum (s : List I) :
      2 * total (first read ids.length qs) s ≤ total (fun i => bill i false + bill i true) s := by
    induction s with
    | nil => simp [total]
    | cons i s ih =>
      have := pairBound h i ids.length (gap i)
      simp only [total]
      omega
  have := sum ids
  rw [Nat.mul_succ]
  omega

#print axioms pairBound
#print axioms positionSum
#print axioms deterministic

end OrderGap
