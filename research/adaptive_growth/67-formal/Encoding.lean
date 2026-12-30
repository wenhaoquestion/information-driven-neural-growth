import Nested

namespace BatchGap.Nested
open Query
variable {d m : Nat}

private def unit (a : Fin d) : Idx d :=
  ⟨2^a.val, Nat.pow_lt_pow_right (by decide) a.isLt⟩

private theorem atPos (v : Idx d) (k : Nat) (lt : k+1 < 2^d) :
    ∃ j, j ≠ v ∧ pos v j = k := by
  by_cases e : k < v.val
  · exact ⟨⟨k, by omega⟩, by intro eq; have := congrArg Fin.val eq; simp at this; omega,
      by simp [pos, e]⟩
  · refine ⟨⟨k+1, lt⟩, ?_, ?_⟩
    · intro eq
      have := congrArg Fin.val eq
      simp at this
      omega
    · simp [pos, show ¬ k+1 < v.val by omega]

private theorem room (h : 3 ≤ d) : d + 4 ≤ 2^d := by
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

-- Extensionality on the low bits of a bounded natural number, as in #60.
private theorem eqBits {n : Nat} {x y : Nat} (hx : x < 2^n) (hy : y < 2^n)
    (eq : ∀ k, k < n → x.testBit k = y.testBit k) : x = y := by
  apply Nat.eq_of_testBit_eq
  intro k
  by_cases h : k < n
  · exact eq k h
  · have le : 2^n ≤ 2^k := Nat.pow_le_pow_right (by decide) (by omega)
    rw [Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le hx le),
        Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le hy le)]

theorem full (q : Query d m) (x : Bool) : ∃ i j b, read q i j b = x := by
  cases q with
  | probe u v t f => exact ⟨u, v, x, by simp [read]⟩
  | address g a f =>
    have existsBit : ∀ y : Bool, ∃ i, bit a i = y := by
      intro y
      cases y with
      | false => exact ⟨zero d, Nat.zero_testBit _⟩
      | true => exact ⟨unit a, by simp [bit, unit]⟩
    obtain ⟨i, e⟩ := existsBit (x ^^ f)
    cases g with
    | none => exact ⟨i, i, false, by cases f <;> simp [read, field, e]⟩
    | some u => exact ⟨u, i, false, by cases f <;> simp [read, field, e]⟩

private theorem fieldsDistinct (g g' : Option (Idx d)) (a a' : Fin d) (f f' : Bool)
    (same : ∀ i j, (field g a i j ^^ f) = (field g' a' i j ^^ f')) :
    g = g' ∧ a = a' ∧ f = f' := by
  have flip : f = f' := by
    have h := same (zero d) (zero d)
    cases g <;> cases g' <;> simpa [field, bit, zero] using h
  subst f'
  have eq (i j) := Bool.xor_left_inj.mp (same i j)
  cases g with
  | none =>
    cases g' with
    | none =>
      have h := eq (unit a) (zero d)
      simp [field, bit, unit, Nat.testBit_two_pow] at h
      exact ⟨rfl, Fin.ext h, rfl⟩
    | some u =>
      have h := eq (unit a) (zero d)
      simp [field, bit, zero, unit] at h
  | some u =>
    cases g' with
    | none =>
      have h := eq (unit a') (zero d)
      simp [field, bit, zero, unit] at h
    | some v =>
      have h := eq u (unit a)
      by_cases e : u = v
      · subst v
        simp [field, bit, unit, Nat.testBit_two_pow] at h
        exact ⟨rfl, Fin.ext h, rfl⟩
      · simp [field, bit, unit, e] at h

theorem distinct (h : 3 ≤ d) (bound : m ≤ 4 * 2^d) (q r : Query d m)
    (eq : ∀ i j b, read q i j b = read r i j b) : q = r := by
  cases q with
  | address g a f =>
    cases r with
    | address g' a' f' =>
      obtain ⟨rfl, rfl, rfl⟩ := fieldsDistinct g g' a a' f f' (fun i j => eq i j false)
      rfl
    | probe u v t f' =>
      have e := (eq u v false).symm.trans (eq u v true)
      simp [read] at e
  | probe u v t f =>
    cases r with
    | address g' a' f' =>
      have e := (eq u v false).trans (eq u v true).symm
      simp [read] at e
    | probe w x s g =>
      have e₀ := eq u v false
      have e₁ := eq u v true
      have targets : u = w ∧ v = x := by
        by_cases eu : u = w
        · by_cases ev : v = x
          · exact ⟨eu, ev⟩
          · simp only [read, ite_eq_left eu, ite_eq_right ev] at e₀ e₁
            exact False.elim (Bool.false_ne_true (e₀.trans e₁.symm))
        · simp only [read, ite_eq_right eu] at e₀ e₁
          exact False.elim (Bool.false_ne_true (e₀.trans e₁.symm))
      obtain ⟨rfl, rfl⟩ := targets
      have space := room h
      have small : m ≤ 2^(d+2) := by rw [Nat.pow_add, Nat.mul_comm]; exact bound
      have ht := Nat.lt_of_lt_of_le t.isLt small
      have hs := Nat.lt_of_lt_of_le s.isLt small
      have slot (k : Nat) (hk : k ≤ d+2) :
          (t.val.testBit k ^^ f) = (s.val.testBit k ^^ g) := by
        obtain ⟨j, ne, posEq⟩ := atPos v k (by omega)
        simpa [read, ne, posEq] using eq u j false
      have flip : f = g := by
        simpa [Nat.testBit_lt_two_pow ht, Nat.testBit_lt_two_pow hs] using slot (d+2) (by omega)
      subst g
      have sameTag : t = s := Fin.ext (eqBits ht hs (fun k hk =>
        Bool.xor_left_inj.mp (slot k (by omega))))
      subst s
      rfl

-- Two decodings from previous batches only. The last query is a new probe.
noncomputable def decode (answers : Fin d → Bool) : Idx d :=
  if h : ∃ i, ∀ a, bit a i = answers a then Classical.choose h else zero d

theorem recover (i : Idx d) : decode (fun a => bit a i) = i := by
  have e : ∃ j, ∀ a, bit a j = bit a i := ⟨i, fun _ => rfl⟩
  unfold decode
  rw [dite_eq_left e]
  exact Fin.ext (eqBits (Classical.choose e).isLt i.isLt
    (fun k hk => Classical.choose_spec e ⟨k, hk⟩))

noncomputable def selected (t : Fin m) (i j : Idx d) (b : Bool) : Query d m :=
  let u := decode (fun a => read (m := m) (address none a false) i j b)
  let v := decode (fun a => read (m := m) (address (some u) a false) i j b)
  probe u v t false

theorem threeBatch (t : Fin m) (i j : Idx d) (b : Bool) :
    selected t i j b = probe i j t false ∧ loss d m (read (selected t i j b) i j b) i j b = 0 := by
  have e : selected t i j b = probe i j t false := by
    simp [selected, Nested.read, field, recover]
  refine ⟨e, ?_⟩
  rw [e]
  have h := balance m i j b
  cases b <;> simp [Nested.read, loss] at h ⊢ <;> omega

theorem rows (t : Fin m) (i j u v : Idx d) (b c : Bool)
    (eq : ∀ q : Query d m, read q i j b = read q u v c) : i = u ∧ j = v ∧ b = c := by
  have hi : i = u := by
    apply Fin.ext
    apply eqBits i.isLt u.isLt
    intro k hk
    simpa [Nested.read, field, bit] using eq (address none ⟨k, hk⟩ false)
  subst u
  have hj : j = v := by
    apply Fin.ext
    apply eqBits j.isLt v.isLt
    intro k hk
    simpa [Nested.read, field, bit] using eq (address (some i) ⟨k, hk⟩ false)
  subst v
  exact ⟨rfl, rfl, by simpa [Nested.read] using eq (probe i j t false)⟩

-- After i is known, querying all n tag-zero representatives and taking
-- their OR is a legal two-batch alternative with zero error.
theorem scan (hm : 0 < m) (i j : Idx d) (b : Bool) :
    (∃ v, read (probe i v (⟨0, hm⟩ : Fin m) false) i j b = true) ↔ b = true := by
  constructor
  · rintro ⟨v, hv⟩
    by_cases e : j = v
    · simpa [Nested.read, e] using hv
    · simp [Nested.read, e] at hv
  · intro hb
    exact ⟨j, by simp [Nested.read, hb]⟩

-- The certified two-batch floor exceeds any integer multiple of 2d+1.
theorem unbounded (p : Nat) : ∃ d : Nat, 3 ≤ d ∧ p * (2*d+1) < 2^d := by
  have aux (r : Nat) : ∃ d : Nat, 3 ≤ d ∧ (r+1) * (2*d+1) < 2^d := by
    induction r with
    | zero => exact ⟨3, by decide, by decide⟩
    | succ r ih =>
      obtain ⟨d, hd, bound⟩ := ih
      refine ⟨d+4, by omega, ?_⟩
      rw [Nat.pow_add]
      have expand : (r+1+1) * (2*(d+4)+1) ≤ (r+1) * (2*d+1) * 16 := by
        simp only [Nat.mul_add, Nat.add_mul, Nat.mul_one, Nat.one_mul]
        omega
      exact Nat.lt_of_le_of_lt expand (Nat.mul_lt_mul_of_pos_right bound (by decide : 0 < 16))
  obtain ⟨d, hd, bound⟩ := aux p
  exact ⟨d, hd, Nat.lt_of_le_of_lt (Nat.mul_le_mul_right _ (Nat.le_succ p)) bound⟩

#print axioms scan
#print axioms unbounded
#print axioms full
#print axioms distinct
#print axioms recover
#print axioms threeBatch
#print axioms rows

end BatchGap.Nested
