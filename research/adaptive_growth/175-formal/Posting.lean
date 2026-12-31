import Batches

namespace Stagger
open BatchGap

abbrev Mask := Nat → Bool

def setBit (a : Mask) (i : Nat) (b : Bool) : Mask :=
  fun j => if j = i then b else a j

-- After freezing the seed, auxiliary rows and raw flips, each node
-- posts a local list. Its child can first depend on membership at
-- depth three and on the mark at depth four. All earlier replies may
-- already be encoded in the tree. No global round order is imposed.
inductive Tree where
  | stop
  | ask (edit depth fee : Nat) (next : Bool → Bool → Tree)

namespace Tree

def reveal (j k : Nat) (a : Mask) := if k < 3 then false else a j
def flag (j k : Nat) (f : Option Nat) := if k < 4 then false else decide (f = some j)

def spent (a : Mask) (f : Option Nat) : Tree → Nat
  | .stop => 0
  | .ask j k c next => c + spent a f (next (reveal j k a) (flag j k f))

-- Count through the charge at depth h, before its replies.
def posted (a : Mask) (f : Option Nat) (h i : Nat) : Tree → Nat
  | .stop => 0
  | .ask j k c next =>
    (if j = i then c else 0) +
    if j = i ∧ h ≤ k then 0 else posted a f h i (next (reveal j k a) (flag j k f))

theorem third (p : Tree) (a : Mask) (f : Option Nat) (i : Nat) (b : Bool) :
    p.posted (setBit a i b) f 3 i = p.posted a f 3 i := by
  induction p with
  | stop => rfl
  | ask j k c next ih =>
    rw [posted, posted]
    by_cases done : j = i ∧ 3 ≤ k
    · simp [done]
    have same : reveal j k (setBit a i b) = reveal j k a := by
      by_cases eq : j = i
      · have lt : k < 3 := Nat.lt_of_not_ge (fun h => done ⟨eq, h⟩)
        simp [reveal, lt]
      · simp [reveal, setBit, eq]
    rw [ite_eq_right done, ite_eq_right done, same]
    exact congrArg (_ + ·) (ih _ _)

theorem fourth (p : Tree) (a : Mask) (i : Nat) :
    p.posted a (some i) 4 i = p.posted a none 4 i := by
  induction p with
  | stop => rfl
  | ask j k c next ih =>
    rw [posted, posted]
    by_cases done : j = i ∧ 4 ≤ k
    · simp [done]
    have same : flag j k (some i) = flag j k none := by
      by_cases eq : j = i
      · have lt : k < 4 := Nat.lt_of_not_ge (fun h => done ⟨eq, h⟩)
        simp [flag, lt]
      · simp [flag, Ne.symm eq]
    rw [ite_eq_right done, ite_eq_right done, same]
    exact congrArg (_ + ·) (ih _ _)

private theorem oneFee (xs : List Nat) (nd : xs.Nodup) (j c : Nat) :
    total (fun i => if j = i then c else 0) xs ≤ c := by
  have absent (ys : List Nat) (miss : j ∉ ys) :
      total (fun i => if j = i then c else 0) ys = 0 := by
    induction ys with
    | nil => rfl
    | cons i is ih =>
      simp only [List.mem_cons, not_or] at miss
      simp [total, miss.1, ih miss.2]
  induction xs with
  | nil => simp [total]
  | cons i is ih =>
    obtain ⟨fresh, rest⟩ := List.nodup_cons.mp nd
    by_cases eq : j = i
    · subst i
      simp [total, absent is fresh]
    · simpa [total, eq] using ih rest

theorem account (p : Tree) (a : Mask) (f : Option Nat) (h : Nat)
    (xs : List Nat) (nd : xs.Nodup) :
    total (fun i => p.posted a f h i) xs ≤ p.spent a f := by
  induction p with
  | stop =>
    clear nd
    induction xs with
    | nil => exact Nat.le_refl _
    | cons i is ih => simpa [total, posted, spent] using ih
  | ask j k c next ih =>
    let q := next (reveal j k a) (flag j k f)
    have splitPrice (ys : List Nat) :
        total (fun i => (ask j k c next).posted a f h i) ys ≤
          total (fun i => if j = i then c else 0) ys + total (fun i => q.posted a f h i) ys := by
      induction ys with
      | nil => exact Nat.le_refl _
      | cons i is hy =>
        rw [total, total, total, posted]
        unfold q at *
        split <;> split <;> omega
    rw [spent]
    exact Nat.le_trans (splitPrice xs) (Nat.add_le_add (oneFee xs nd j c) (ih _ _))

#print axioms third
#print axioms fourth
#print axioms account

end Tree
end Stagger
