import Family

namespace OrderGap.Binary

open Family Family.Column

abbrev Idx (d : Nat) := Fin (2^d)
abbrev Tag (d : Nat) := Fin (2^(d+1))
abbrev Query (d : Nat) := Column (Idx d) (Fin d) (Tag d)

variable {d : Nat}

def bit (a : Fin d) (i : Idx d) := i.val.testBit a.val
def pos (j i : Idx d) := if i.val < j.val then i.val else i.val - 1
def code (j : Idx d) (t : Tag d) (i : Idx d) := t.val.testBit (pos j i)

private theorem room (h : 3 ≤ d) : d + 3 ≤ 2^d := by
  induction d with
  | zero => omega
  | succ d ih =>
    by_cases hd : 3 ≤ d
    · have := ih hd
      rw [Nat.pow_succ]
      omega
    · have : d = 2 := by omega
      subst d
      decide

private theorem atPos (j : Idx d) (k : Nat) (lt : k+1 < 2^d) :
    ∃ i, i ≠ j ∧ pos j i = k := by
  by_cases e : k < j.val
  · exact ⟨⟨k, by omega⟩, by intro eq; have := congrArg Fin.val eq; simp at this; omega,
      by simp [pos, e]⟩
  · refine ⟨⟨k+1, lt⟩, ?_, ?_⟩
    · intro eq
      have := congrArg Fin.val eq
      simp at this
      omega
    · simp [pos, show ¬ k+1 < j.val by omega]

private theorem eqBits {n : Nat} (x y : Idx n)
    (eq : ∀ k, k < n → x.val.testBit k = y.val.testBit k) : x = y := by
  apply Fin.ext
  apply Nat.eq_of_testBit_eq
  intro k
  by_cases h : k < n
  · exact eq k h
  · have le : 2^n ≤ 2^k := Nat.pow_le_pow_right (by decide) (by omega)
    rw [Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le x.isLt le),
        Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le y.isLt le)]

private def zero (n : Nat) : Idx n := ⟨0, Nat.two_pow_pos n⟩
private def unit (a : Fin d) : Idx d :=
  ⟨2^a.val, Nat.pow_lt_pow_right (by decide) a.isLt⟩

theorem binaryFull (q : Query d) (v : Bool) : ∃ i b, read bit code q i b = v := by
  apply full
  intro a u
  cases u with
  | false => exact ⟨zero d, Nat.zero_testBit _⟩
  | true => exact ⟨unit a, by simp [bit, unit]⟩

theorem binaryDistinct (h : 3 ≤ d) (q r : Query d)
    (eq : ∀ i b, read bit code q i b = read bit code r i b) : q = r := by
  apply distinct bit code _ _ q r eq
  · intro a f a' f' same
    have flip : f = f' := by simpa [bit, zero] using same (zero d)
    subst f'
    have hu := Bool.xor_left_inj.mp (same (unit a))
    simp [bit, unit, Nat.testBit_two_pow] at hu
    exact ⟨Fin.ext hu, rfl⟩
  · intro j t f t' f' same
    have space := room h
    obtain ⟨i, ne, e⟩ := atPos j (d+1) (by omega)
    have flip : f = f' := by
      simpa [code, e, Nat.testBit_lt_two_pow t.isLt, Nat.testBit_lt_two_pow t'.isLt]
        using same i ne
    subst f'
    refine ⟨eqBits t t' ?_, rfl⟩
    intro k hk
    obtain ⟨a, ha, slot⟩ := atPos j k (by omega)
    simpa only [code, slot] using Bool.xor_left_inj.mp (same a ha)

def loss (d : Nat) :=
  regret bit code (List.finRange d) (List.finRange (2^d)) (List.finRange (2^(d+1)))

theorem binaryBound {Seed : Type} {cheaper : (Seed → Nat) → (Seed → Nat) → Prop}
    (cmp : Comparison cheaper) (bill : Seed → Bill (Idx d))
    (legal : ∀ s, ∃ order, Fixed (read bit code) (loss d) order (bill s)) :
    ∃ i b, ¬ cheaper (fun s => 2 * bill s i b) (fun _ => 2^d + 1) := by
  have ne : List.finRange (2^d) ≠ [] := by
    intro e
    have := List.mem_finRange (zero d)
    rw [e] at this
    contradiction
  have h := familyBound bit code (List.finRange d) (List.finRange (2^d))
    (List.finRange (2^(d+1))) cmp ne (List.nodup_finRange _) List.mem_finRange
    (by rw [List.length_finRange, List.length_finRange, Nat.pow_succ, Nat.mul_comm]; exact Nat.le_refl _) bill legal
  simpa using h

-- Decoding depends only on the d unflipped address replies.
noncomputable def decode (answers : Fin d → Bool) : Idx d :=
  if h : ∃ i, ∀ a, bit a i = answers a then Classical.choose h else zero d

theorem recover (i : Idx d) : decode (fun a => bit a i) = i := by
  have e : ∃ j, ∀ a, bit a j = bit a i := ⟨i, fun _ => rfl⟩
  unfold decode
  rw [dite_eq_left e]
  exact eqBits _ _ (fun k hk => Classical.choose_spec e ⟨k, hk⟩)

noncomputable def lastQuery (answers : Fin d → Bool) : Query d :=
  probe (decode answers) (zero (d+1)) false

theorem adaptiveRead (i : Idx d) (b : Bool) :
    let answers := fun a => read bit code (address a false) i b
    let q := lastQuery answers
    (∀ a, q ≠ address a false) ∧ loss d (read bit code q i b) i b = 0 := by
  dsimp only [lastQuery, Family.read, loss]
  constructor
  · intro a
    exact fun h => by contradiction
  · have eq : (fun a => bit a i ^^ false) = (fun a => bit a i) := by simp
    rw [eq, recover]
    have bal := balance bit code (List.finRange d) (List.finRange (2^d))
      (List.finRange (2^(d+1))) i b (List.nodup_finRange _) (List.mem_finRange _)
    cases b <;> simp only [regret, Bool.false_eq_true, ↓reduceIte] at bal ⊢ <;> omega

theorem rows (i j : Idx d) (b c : Bool) (eq : ∀ q, read bit code q i b = read bit code q j c) :
    i = j ∧ b = c := by
  have addr : i = j := by
    apply eqBits
    intro k hk
    exact Bool.xor_left_inj.mp (eq (address ⟨k, hk⟩ false))
  subst j
  have := eq (probe i (zero (d+1)) false)
  exact ⟨rfl, by simpa [Family.read] using this⟩

-- For any desired integer factor, choose a family member whose fixed
-- certificate exceeds that factor times the d+1-query adaptive bill.
theorem unbounded (p : Nat) : ∃ d : Nat, 3 ≤ d ∧ 2 * p * (d+1) < 2^d + 1 := by
  have aux (r : Nat) : ∃ d : Nat, 3 ≤ d ∧ 2 * (r+1) * (d+1) ≤ 2^d := by
    induction r with
    | zero => exact ⟨4, by decide, by decide⟩
    | succ r ih =>
      obtain ⟨d, hd, bound⟩ := ih
      refine ⟨d+4, by omega, ?_⟩
      rw [Nat.pow_add]
      have expand : 2 * (r+1+1) * (d+4+1) ≤ 2 * (r+1) * (d+1) * 16 := by
        simp only [Nat.mul_add, Nat.add_mul, Nat.mul_one]
        omega
      exact Nat.le_trans expand (Nat.mul_le_mul_right 16 bound)
  obtain ⟨d, hd, bound⟩ := aux p
  refine ⟨d, hd, ?_⟩
  have := Nat.mul_le_mul_right (d+1) (Nat.mul_le_mul_left 2 (Nat.le_succ p))
  exact Nat.lt_succ_of_le (Nat.le_trans this bound)

#print axioms rows
#print axioms unbounded
#print axioms binaryFull
#print axioms binaryDistinct
#print axioms binaryBound
#print axioms recover
#print axioms adaptiveRead

end OrderGap.Binary
