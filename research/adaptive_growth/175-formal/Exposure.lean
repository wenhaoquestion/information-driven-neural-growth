import Draw

namespace Stagger
open BatchGap

variable (p : Tree) (b : Nat) (xs : List Nat)

-- Force the marked edit f to be selected. Count each originally
-- selected edit through list three, allowing double counting at f.
def early (f : Nat) (a : Mask) (i : Nat) :=
  p.posted (setBit a f true) (some f) 3 i

def picked (f : Nat) (a : Mask) (i : Nat) :=
  if a i then early p f a i else 0

def marked (f : Nat) (a : Mask) :=
  p.posted (setBit a f true) (some f) 4 f

theorem unchanged (f i : Nat) (a : Mask) :
    early p f (setBit a i true) i = early p f a i := by
  by_cases h : i = f
  · subst i
    unfold early
    rw [Tree.third, Tree.third]
  · unfold early
    rw [commute a f i true true h, Tree.third]

private theorem sumBound (ys : List Nat) (g h : Nat → Nat) (s : Nat)
    (le : ∀ i ∈ ys, s * g i ≤ h i) :
    s * total g ys ≤ total h ys := by
  induction ys with
  | nil => simp [total]
  | cons i is ih =>
    rw [total, total, Nat.mul_add]
    exact Nat.add_le_add (le i (by simp)) (ih (fun j hj => le j (by simp [hj])))

theorem earlyBound (f : Nat) (K : Nat) (nd : xs.Nodup)
    (cap : ∀ a, p.spent a (some f) ≤ K) :
    (b+1) * draw b xs (fun a => total (picked p f a) xs) ≤ (b+1)^xs.length * K := by
  have per (i : Nat) (mem : i ∈ xs) :
      (b+1) * draw b xs (fun a => picked p f a i) ≤ draw b xs (fun a => early p f a i) := by
    unfold picked
    rw [force b xs i mem (fun a => early p f a i)]
    simp only [unchanged, Nat.le_refl]
  rw [drawTotal]
  apply Nat.le_trans (sumBound xs _ _ (b+1) per)
  rw [← drawTotal b xs xs (early p f), ← drawConst]
  apply drawLe
  intro a
  exact Nat.le_trans (Tree.account _ _ _ _ xs nd) (cap _)

theorem markedBound (K : Nat) (nd : xs.Nodup)
    (cap : ∀ a, p.spent a none ≤ K) :
    total (fun f => draw b xs (marked p f)) xs ≤ (b+1) * ((b+1)^xs.length * K) := by
  let part := fun (a : Mask) (i : Nat) => p.posted a none 4 i
  have per (i : Nat) (mem : i ∈ xs) :
      draw b xs (marked p i) ≤ (b+1) * draw b xs (fun a => part a i) := by
    have comp := force b xs i mem (fun a => part a i)
    unfold marked
    simp only [Tree.fourth]
    unfold part at comp ⊢
    rw [← comp]
    apply Nat.mul_le_mul_left
    apply drawLe
    intro a
    split <;> simp
  have sum (ys : List Nat) (sub : ∀ i ∈ ys, i ∈ xs) :
      total (fun i => draw b xs (marked p i)) ys ≤
        (b+1)*total (fun i => draw b xs (fun a => part a i)) ys := by
    induction ys with
    | nil => simp [total]
    | cons i is ih =>
      rw [total, total, Nat.mul_add]
      exact Nat.add_le_add (per i (sub i (by simp))) (ih (fun j hj => sub j (by simp [hj])))
  apply Nat.le_trans (sum xs (fun _ hi => hi))
  apply Nat.mul_le_mul_left
  rw [← drawTotal b xs xs part, ← drawConst]
  apply drawLe
  intro a
  exact Nat.le_trans (Tree.account _ _ _ _ xs nd) (cap _)

-- Divide by s * m * s^m for a uniform mark and iid selection
-- probability 1/s, where s=b+1 and m=xs.length.
def exposure (f : Nat) := draw b xs (fun a => total (picked p f a) xs + marked p f a)

theorem localBudget (K : Nat) (nd : xs.Nodup)
    (cap : ∀ a f, p.spent a f ≤ K) :
    (b+1) * total (exposure p b xs) xs ≤
      (xs.length + (b+1)*(b+1)) * ((b+1)^xs.length * K) := by
  let C := (b+1)^xs.length * K
  have both (ys : List Nat) :
      (b+1) * total (exposure p b xs) ys ≤
        ys.length * C + (b+1) * total (fun f => draw b xs (marked p f)) ys := by
    induction ys with
    | nil => simp [total]
    | cons i is ih =>
      rw [total, total, exposure, drawAdd, List.length_cons, Nat.succ_mul is.length,
        Nat.mul_add, Nat.mul_add, Nat.mul_add]
      have e : (b+1) * draw b xs (fun a => total (picked p i a) xs) ≤ C :=
        earlyBound p b xs i K nd (fun a => cap a _)
      unfold C at *
      omega
  apply Nat.le_trans (both xs)
  rw [Nat.add_mul xs.length, Nat.mul_assoc (b+1) (b+1)]
  exact Nat.add_le_add (Nat.le_refl _) (Nat.mul_le_mul_left _
    (markedBound p b xs K nd (fun a => cap a none)))

#print axioms unchanged
#print axioms earlyBound
#print axioms markedBound
#print axioms localBudget

end Stagger
