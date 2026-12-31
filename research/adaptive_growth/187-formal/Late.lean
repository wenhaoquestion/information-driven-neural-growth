import Masks
import Fourth

namespace Late
open BatchGap BatchGap.Nested Noisy Feedback Width

variable {d : Nat}

-- A local function uses one gate, even with many inputs. Global fields
-- and functions get the same harmless dummy block as before.
def block : Read d → Idx d
  | .direct q => owner q
  | .localBit none _ _ => zero d
  | .localBit (some v) _ _ => v

def quiet (i : Idx d) (q : Read d) := combine q ((inputs q).map (idle i))

theorem sameOwner (q : Read d) (p : Column d) (mem : p ∈ inputs q) :
    owner p = block q := by
  cases q with
  | direct c =>
    have : p = c := by simpa [inputs] using mem
    subst p
    rfl
  | localBit g a f =>
    obtain ⟨k, _, rfl⟩ := List.mem_map.mp mem
    cases g <;> rfl

theorem hidden (xs : List (Read d)) (u j : Idx d) (b : Bool)
    (miss : u ∉ xs.map block) :
    replies readBit xs u j b = xs.map (quiet u) := by
  apply List.map_congr_left
  intro q hq
  have absent : u ∉ (inputs q).map owner := by
    intro hit
    obtain ⟨p,mem,rfl⟩ := List.mem_map.mp hit
    exact miss (List.mem_map.mpr ⟨q,hq,(sameOwner q p mem).symm⟩)
  unfold readBit quiet
  rw [idleReplies _ _ _ _ absent]

theorem coverage (alts : List (Idx d)) (nd : alts.Nodup) (xs : List (Read d)) :
    alts.length ≤ xs.length +
      total (fun u => if u ∈ xs.map block then 0 else 1) alts := by
  simpa using charge alts nd block xs
    (fun u => if u ∈ xs.map block then 0 else 1) 1 (by
      intro u miss
      simp [miss])

-- Only outer positions can change between two idle blocks. In
-- particular this list is empty for gated functions of any width.
def outerInputs : Read d → List (Column d)
  | .direct (.address none k f) => [.address none k f]
  | .localBit none a _ => a.map (fun k => .address none k false)
  | _ => []

private theorem unchanged (i u : Idx d) (cs : List (Column d))
    (h : total (changeAt i u) cs = 0) :
    cs.map (idle i) = cs.map (idle u) := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    rw [total] at h
    have one : changeAt i u c = 0 := by omega
    rw [List.map_cons, List.map_cons, ih (by omega)]
    cases c with
    | probe => rfl
    | address g p f =>
      cases g with
      | some => rfl
      | none =>
        simp [changeAt] at one
        simp [idle, one]

theorem invariant (i u : Idx d) (q : Read d)
    (h : total (changeAt i u) (outerInputs q) = 0) :
    quiet i q = quiet u q := by
  cases q with
  | direct c =>
    cases c with
    | probe => rfl
    | address g k f =>
      cases g with
      | some => rfl
      | none =>
        exact congrArg (combine (.direct (.address none k f))) (unchanged i u _ h)
  | localBit g a f =>
    cases g with
    | none =>
      exact congrArg (combine (.localBit none a f)) (unchanged i u _ h)
    | some v =>
      unfold quiet inputs
      congr 1
      simp [List.map_map, Function.comp_def, idle]

def exposure (i u : Idx d) (xs : List (Read d)) :=
  total (changeAt i u) (xs.flatMap outerInputs)

theorem distanceBound (i u : Idx d) (xs : List (Read d)) :
    distance (xs.map (quiet i)) (xs.map (quiet u)) ≤ exposure i u xs := by
  have append (as bs : List (Column d)) :
      total (changeAt i u) (as ++ bs) =
        total (changeAt i u) as + total (changeAt i u) bs := by
    induction as with
    | nil => simp [total]
    | cons c cs ih => simp [total, ih, Nat.add_assoc]
  unfold exposure
  induction xs with
  | nil => exact Nat.le_refl _
  | cons q qs ih =>
    rw [List.map_cons, List.map_cons, distance, List.flatMap_cons, append]
    apply Nat.add_le_add _ ih
    by_cases zero : total (changeAt i u) (outerInputs q) = 0
    · simp [invariant i u q zero]
    · split <;> omega

-- The exponent counts input positions. Both likelihoods still have
-- exactly ONE channel factor per paid observation.
theorem transferWide (i u j : Idx d) (b : Bool) (xs : List (Read d)) (ys : List Bool)
    (miss : u ∉ xs.map block) :
    weight (xs.map (quiet i)) ys ≤
      7^(exposure i u xs) * weight (replies readBit xs u j b) ys := by
  rw [hidden xs u j b miss]
  exact Nat.le_trans (likelihood _ _ ys (by simp))
    (Nat.mul_le_mul_right _ (Nat.pow_le_pow_right (by decide) (distanceBound i u xs)))

#print axioms sameOwner
#print axioms hidden
#print axioms coverage
#print axioms invariant
#print axioms distanceBound
#print axioms transferWide

end Late
