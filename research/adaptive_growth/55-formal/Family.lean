import Mixture

namespace OrderGap.Family

-- I indexes addresses, A their bit positions and T the tags.
variable {I A T : Type} [DecidableEq I]
variable (bit : A → I → Bool) (code : I → T → I → Bool)

inductive Column (I A T : Type) where
  | address (a : A) (flip : Bool)
  | probe (j : I) (t : T) (flip : Bool)

open Column

def read : Column I A T → I → Bool → Bool
  | .address a f, i, _ => bit a i ^^ f
  | .probe j t f, i, b => if i = j then b else code j t i ^^ f

theorem single : Single (read bit code) := by
  intro q i j hi hj
  cases q with
  | address => exact False.elim (hi rfl)
  | probe k t f =>
    have eq (x : I) (h : read bit code (probe k t f) x false ≠
        read bit code (probe k t f) x true) : x = k := by
      by_cases e : x = k
      · exact e
      · simp [read, e] at h
    exact (eq i hi).trans (eq j hj).symm

theorem full (varies : ∀ a v, ∃ i, bit a i = v) (q : Column I A T) (v : Bool) :
    ∃ i b, read bit code q i b = v := by
  cases q with
  | address a f =>
    obtain ⟨i, e⟩ := varies a (v ^^ f)
    exact ⟨i, false, by cases f <;> simp [read, e]⟩
  | probe j t f => exact ⟨j, v, by simp [read]⟩

-- Separate signed address bits and signed tags off their own target.
theorem distinct
    (bits : ∀ a f a' f', (∀ i, (bit a i ^^ f) = (bit a' i ^^ f')) → a = a' ∧ f = f')
    (codes : ∀ j t f t' f', (∀ i, i ≠ j → (code j t i ^^ f) = (code j t' i ^^ f')) →
      t = t' ∧ f = f')
    (q r : Column I A T) (eq : ∀ i b, read bit code q i b = read bit code r i b) : q = r := by
  cases q with
  | address a f =>
    cases r with
    | address a' f' =>
      obtain ⟨rfl, rfl⟩ := bits a f a' f' (fun i => eq i false)
      rfl
    | probe j t g =>
      have h := (eq j false).symm.trans (eq j true)
      simp [read] at h
  | probe j t f =>
    cases r with
    | address a g =>
      have h := (eq j false).trans (eq j true).symm
      simp [read] at h
    | probe k u g =>
      by_cases e : j = k
      · subst k
        obtain ⟨rfl, rfl⟩ := codes j t f u g (fun i hi => by
          simpa only [read, ite_eq_right hi] using eq i false)
        rfl
      · have h₀ := eq j false
        have h₁ := eq j true
        simp only [read, ite_eq_right e] at h₀ h₁
        exact False.elim (Bool.false_ne_true (h₀.trans h₁.symm))

-- Each inner sum below includes both orientations as separate columns.
def pair (q : Bool → Column I A T) (i : I) (b : Bool) : Nat :=
  (read bit code (q false) i b).toNat + (read bit code (q true) i b).toNat

def score (bits : List A) (ids : List I) (tags : List T) (i : I) (b : Bool) :=
  total (fun a => pair bit code (address a) i b) bits +
    total (fun j => total (fun t => pair bit code (probe j t) i b) tags) ids

private theorem constSum {X : Type} (xs : List X) (f : X → Nat) (c : Nat)
    (h : ∀ x ∈ xs, f x = c) : total f xs = xs.length * c := by
  induction xs with
  | nil => simp [total]
  | cons x xs ih =>
    rw [total, h x (by simp), ih (fun y hy => h y (by simp [hy])), List.length_cons,
      Nat.succ_mul, Nat.add_comm]

variable (bits : List A) (ids : List I) (tags : List T)

def threshold := bits.length + ids.length * tags.length

theorem balance (i : I) (b : Bool) (nd : ids.Nodup) (mem : i ∈ ids) :
    score bit code bits ids tags i b + tags.length =
      threshold bits ids tags + (if b then 2 * tags.length else 0) := by
  let group := fun j => total (fun t => pair bit code (probe j t) i b) tags
  have outside (j : I) (e : i ≠ j) : group j = tags.length := by
    rw [← Nat.mul_one tags.length]
    apply constSum
    intro t _
    unfold pair
    cases h : code j t i <;> simp [read, e, h]
  have inside : group i = if b then 2 * tags.length else 0 := by
    have h : group i = tags.length * (b.toNat + b.toNat) := by
      apply constSum
      intro t _
      simp [pair, read]
    rw [h]
    cases b <;> simp [Nat.mul_comm]
  have addr : total (fun a => pair bit code (address a) i b) bits = bits.length := by
    rw [← Nat.mul_one bits.length]
    apply constSum
    intro a _
    cases h : bit a i <;> simp [pair, read, h]
  have groups : total group ids + tags.length = ids.length * tags.length + group i := by
    induction ids with
    | nil => simp at mem
    | cons j js ih =>
      obtain ⟨absent, rest⟩ := List.nodup_cons.mp nd
      rw [total, List.length_cons, Nat.succ_mul]
      by_cases e : i = j
      · subst j
        have h := constSum js group tags.length (fun x hx => outside x (fun eq => absent (eq ▸ hx)))
        omega
      · have h := ih rest ((List.mem_cons.mp mem).resolve_left e)
        rw [outside j e]
        omega
  unfold score threshold
  rw [addr, Nat.add_assoc, groups, inside, Nat.add_assoc]

def regret (act : Bool) (i : I) (b : Bool) :=
  let s := score bit code bits ids tags i b
  let t := threshold bits ids tags
  if act then t - s else s - t

theorem familyBound {Seed : Type} {cheaper : (Seed → Nat) → (Seed → Nat) → Prop}
    (cmp : Comparison cheaper) (ne : ids ≠ []) (nd : ids.Nodup) (all : ∀ i, i ∈ ids)
    (enough : 2 * ids.length ≤ tags.length) (bill : Seed → Bill I)
    (legal : ∀ s, ∃ order, Fixed (read bit code) (regret bit code bits ids tags) order (bill s)) :
    ∃ i ∈ ids, ∃ b, ¬ cheaper (fun s => 2 * bill s i b) (fun _ => ids.length + 1) := by
  apply randomized cmp (single bit code) ids ne nd _ bill legal
  intro i a
  have lo := balance bit code bits ids tags i false nd (all i)
  have hi := balance bit code bits ids tags i true nd (all i)
  cases a <;> simp only [regret, Bool.false_eq_true, ↓reduceIte] at * <;> omega

#print axioms single
#print axioms full
#print axioms distinct
#print axioms balance
#print axioms familyBound

end OrderGap.Family
