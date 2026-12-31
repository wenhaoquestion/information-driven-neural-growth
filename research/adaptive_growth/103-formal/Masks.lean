import Grid

namespace Width
open BatchGap
open BatchGap.Nested
open Noisy

-- The lower bound allows arbitrary Boolean functions of one gated field.
-- The legal masks use XOR of a nonempty list of distinct positions.
inductive Read (d : Nat) where
  | direct (q : Column d)
  | localBit (gate : Option (Idx d)) (positions : List (Fin d)) (f : List Bool → Bool)

variable {d : Nat}

def parity (g : Option (Idx d)) (a : List (Fin d)) : Read d :=
  .localBit g a (fun bits => bits.foldl Bool.xor false)

def inputs : Read d → List (Column d)
  | .direct q => [q]
  | .localBit g a _ => a.map (fun k => .address g k false)

def combine : Read d → List Bool → Bool
  | .direct _ => fun bits => bits.headD false
  | .localBit _ _ f => f

def readBit (q : Read d) (i j : Idx d) (b : Bool) :=
  combine q (replies Nested.read (inputs q) i j b)

theorem gate (g : Option (Idx d)) (a : List (Fin d)) (i j : Idx d) (b : Bool) :
    readBit (parity g a) i j b = (a.map (fun k => field g k i j)).foldl Bool.xor false := by
  simp [readBit, parity, combine, inputs, replies, Nested.read, Function.comp_def]

-- Counting list only. No noisy samples are drawn for these individual inputs.
def expand (xs : List (Read d)) := xs.flatMap inputs

def original (xs : List (Read d)) := xs.filterMap fun
  | .direct q => some q
  | .localBit _ _ _ => none

theorem originalLength (xs : List (Read d)) : (original xs).length ≤ xs.length := by
  unfold original
  apply List.length_filterMap_le

theorem aggregate (xs : List (Read d)) (s : Nat)
    (limit : ∀ q ∈ xs, (inputs q).length ≤ s) : (expand xs).length ≤ xs.length * s := by
  induction xs with
  | nil => simp [expand]
  | cons q xs ih =>
    have tail := ih (fun a ha => limit a (by simp [ha]))
    simp only [expand, List.flatMap_cons, List.length_append, List.length_cons,
      Nat.succ_mul] at tail ⊢
    rw [Nat.add_comm (xs.length * s)]
    exact Nat.add_le_add (limit q (by simp)) tail

theorem safe (xs : List (Read d)) (i j : Idx d) (h : avoids (original xs) i j) :
    avoids (expand xs) i j := by
  intro c hc
  obtain ⟨q, hq, he⟩ := List.mem_flatMap.mp hc
  cases q with
  | direct a =>
    have eq : c = a := by simpa [inputs] using he
    subst c
    exact h a (List.mem_filterMap.mpr ⟨.direct a, hq, rfl⟩)
  | localBit g a f =>
    obtain ⟨k, _, rfl⟩ := List.mem_map.mp he
    trivial

private theorem joinDistance (a b x y : List Bool) (len : a.length = b.length) :
    distance (a ++ x) (b ++ y) = distance a b + distance x y := by
  induction a generalizing b with
  | nil =>
    have : b = [] := by simpa using len.symm
    subst b
    simp [distance]
  | cons c a ih =>
    cases b with
    | nil => simp at len
    | cons e b =>
      simp only [List.cons_append, distance]
      rw [ih b (by simpa using len), Nat.add_assoc]

private theorem separate (a b : List Bool) (len : a.length = b.length)
    (zero : distance a b = 0) : a = b := by
  induction a generalizing b with
  | nil => simpa using len.symm
  | cons c a ih =>
    cases b with
    | nil => simp at len
    | cons e b =>
      rw [distance] at zero
      have eq : c = e := by split at zero <;> omega
      rw [eq, ih b (by simpa using len) (by omega)]

-- One output disagreement needs at least one input disagreement in that
-- very occurrence. No independence of the input bits is required.
theorem contraction (xs : List (Read d)) (i j k : Idx d) (b c : Bool) :
    distance (replies readBit xs i j b) (replies readBit xs i k c) ≤
    distance (replies Nested.read (expand xs) i j b) (replies Nested.read (expand xs) i k c) := by
  induction xs with
  | nil => exact Nat.le_refl _
  | cons q xs ih =>
    let a := replies Nested.read (inputs q) i j b
    let z := replies Nested.read (inputs q) i k c
    have len : a.length = z.length := by simp [a, z, replies]
    have single : (if combine q a = combine q z then 0 else 1) ≤ distance a z := by
      by_cases zero : distance a z = 0
      · rw [separate a z len zero]
        simp
      · split <;> omega
    simp only [replies, expand, List.flatMap_cons, List.map_cons, List.map_append, distance]
    simp only [a, z, replies] at len
    rw [joinDistance _ _ _ _ len]
    exact Nat.add_le_add single ih

private theorem selfDistance (a : List Bool) : distance a a = 0 := by
  induction a with
  | nil => rfl
  | cons b a ih => simp [distance, ih]

theorem same (xs : List (Read d)) (i j : Idx d) (h : avoids (original xs) i j) :
    replies readBit xs i j false = replies readBit xs i j true := by
  have le := contraction xs i j j false true
  rw [blind _ i j (safe xs i j h), selfDistance] at le
  exact separate _ _ (by simp [replies]) (Nat.eq_zero_of_le_zero le)

#print axioms gate
#print axioms aggregate
#print axioms safe
#print axioms contraction
#print axioms same

end Width
