import Cap

namespace Sharing
open BatchGap Noisy Reserve

variable {d m : Nat}

-- Replies are in reverse order. A missing global purchase pads an
-- early stop. A missing local purchase may also serve a different edit.
abbrev Schedule (m d : Nat) := List Bool → Option (Fin m × Column d)
abbrev Local (d : Nat) := List Bool → Option (Column d)

def select (s : Schedule m d) (i : Fin m) : Local d := fun ys =>
  match s ys with
  | none => none
  | some (j,q) => if j = i then some q else none

def global (s : Schedule m d) (truth : Fin m → Column d → Bool)
    (ys : List Bool) : Bool :=
  match s ys with
  | none => false
  | some (j,q) => truth j q

-- The outside signal may depend on the entire earlier history.
def signal (a : Local d) (outside : List Bool → Bool)
    (truth : Column d → Bool) (ys : List Bool) : Bool :=
  match a ys with
  | none => outside ys
  | some q => truth q

theorem embedding (s : Schedule m d) (i : Fin m) (ext : Fin m → Column d → Bool)
    (truth : Column d → Bool) :
    global s (fun j => if j = i then truth else ext j) =
      signal (select s i) (global s ext) truth := by
  funext ys
  simp only [global, signal, select]
  cases s ys with
  | none => rfl
  | some p =>
    obtain ⟨j,q⟩ := p
    by_cases h : j = i <;> simp [h]

def mass (f : List Bool → Bool) : List Bool → Nat
  | [] => 1
  | y :: ys => (if f ys = y then 7 else 1) * mass f ys

theorem normalization (k : Nat) (f : List Bool → Bool) :
    paths k (mass f) = 8^k := by
  induction k with
  | zero => rfl
  | succ k ih =>
    have eq : (fun ys => mass f (false :: ys) + mass f (true :: ys)) =
        fun ys => 8 * mass f ys + 0 * mass f ys := by
      funext ys
      rw [mass, mass]
      cases f ys <;> simp <;> omega
    rw [paths, eq, linear, ih, Nat.pow_succ]
    simp [Nat.mul_comm]

def columns (a : Local d) : List Bool → List (Column d)
  | [] => []
  | _ :: ys =>
    match a ys with
    | none => columns a ys
    | some q => q :: columns a ys

def repliesHere (a : Local d) : List Bool → List Bool
  | [] => []
  | y :: ys =>
    match a ys with
    | none => repliesHere a ys
    | some _ => y :: repliesHere a ys

def elsewhere (a : Local d) (ext : List Bool → Bool) : List Bool → Nat
  | [] => 1
  | y :: ys =>
    match a ys with
    | none => (if ext ys = y then 7 else 1) * elsewhere a ext ys
    | some _ => elsewhere a ext ys

theorem factor (a : Local d) (ext : List Bool → Bool)
    (truth : Column d → Bool) (ys : List Bool) :
    mass (signal a ext truth) ys =
      elsewhere a ext ys * weight ((columns a ys).map truth) (repliesHere a ys) := by
  induction ys with
  | nil => rfl
  | cons y ys ih =>
    rw [mass, ih, signal, columns, repliesHere, elsewhere]
    cases a ys with
    | none => simp only [Nat.mul_assoc]
    | some q =>
      simp only [List.map_cons, weight]
      rw [Nat.mul_left_comm]

theorem lengthBound (a : Local d) (ys : List Bool) :
    (columns a ys).length ≤ ys.length := by
  induction ys with
  | nil => exact Nat.le_refl _
  | cons y ys ih =>
    rw [columns, List.length_cons]
    cases a ys <;> simp <;> omega

#print axioms embedding
#print axioms normalization
#print axioms factor
#print axioms lengthBound

end Sharing
