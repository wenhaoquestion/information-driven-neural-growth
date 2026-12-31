import Geometry

namespace Reserve

open BatchGap BatchGap.Nested Noisy

-- true at word x means (x,0), false means (0,x).
abbrev Site (d : Nat) := Bool × Idx d

variable {d : Nat}

def allowed (z : Site d) : Prop :=
  (∃ p : Fin d, z.2.val = 2^p.val) ∧ (z.1 = false → d+2 ≤ z.2.val)

def value (z : Site d) (b : Bool) (q : Column d) : Bool :=
  if z.1 then Nested.read q z.2 (zero d) b
  else Nested.read q (zero d) z.2 b

def refBit : Column d → Bool
  | .address _ _ f | .probe _ _ _ f => f

def single (a : Fin d) : Idx d :=
  ⟨2^a.val, Nat.pow_lt_pow_right (by decide) a.isLt⟩

def owner : Column d → Site d
  | .address none a _ => (true, single a)
  | .address (some u) a _ => if u = zero d then (false, single a) else (true, u)
  | .probe u v _ _ => if u = zero d then (false, v) else (true, u)

theorem clearBit (x : Idx d) (a : Fin d)
    (pow : ∃ p : Fin d, x.val = 2^p.val) (off : x ≠ single a) :
    bit a x = false := by
  obtain ⟨p, hp⟩ := pow
  have ne : p.val ≠ a.val := fun h => off (Fin.ext (hp.trans (by rw [h]; rfl)))
  simp [bit, hp, ne]

theorem localColumn (z : Site d) (hz : allowed z) (b : Bool) (q : Column d)
    (other : z ≠ owner q) : value z b q = refBit q := by
  obtain ⟨side,x⟩ := z
  obtain ⟨pow,high⟩ := hz
  have nz : x ≠ zero d := by
    obtain ⟨p,hp⟩ := pow
    have pos : 0 < x.val := hp.symm ▸ Nat.two_pow_pos p.val
    exact fun eq => (Nat.ne_of_gt pos) (congrArg Fin.val eq)
  cases q with
  | address g a f =>
    cases g with
    | none =>
      cases side with
      | false => simp [value, Nested.read, field, bit, zero, refBit]
      | true =>
        have off : x ≠ single a := fun h => other (by simp [owner, h])
        simp [value, Nested.read, field, clearBit x a pow off, refBit]
    | some u =>
      by_cases h : u = zero d
      · subst u
        cases side with
        | false =>
          have off : x ≠ single a := fun he => other (by simp [owner, he])
          simp [value, Nested.read, field, clearBit x a pow off, refBit]
        | true => simp [value, Nested.read, field, nz, refBit]
      · cases side with
        | false => simp [value, Nested.read, field, Ne.symm h, refBit]
        | true =>
          have ne : x ≠ u := fun he => other (by simp [owner,h,he])
          simp [value, Nested.read, field, ne, refBit]
  | probe u v t f =>
    by_cases h : u = zero d
    · subst u
      cases side with
      | false =>
        have ne : x ≠ v := fun he => other (by simp [owner,he])
        exact tailProbe (zero d) v (zero d) x t f b (high rfl) (.inr ne)
      | true => simp [value, Nested.read, nz, refBit]
    · cases side with
      | false => simp [value, Nested.read, Ne.symm h, refBit]
      | true =>
        have ne : x ≠ u := fun he => other (by simp [owner,h,he])
        simp [value, Nested.read, ne, refBit]

#print axioms clearBit
#print axioms localColumn

end Reserve
