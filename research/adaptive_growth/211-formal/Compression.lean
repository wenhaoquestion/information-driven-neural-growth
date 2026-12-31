import Gram

namespace OneBit

variable {I X : Type}

def indicator (f : X → Bool) (x : X) : Int := if f x then 1 else 0
def yes (xs : List X) (w : X → Int) (f : X → Bool) :=
  sum xs (fun x => w x * indicator f x)
def centered (xs : List X) (w : X → Int) (f : X → Bool) (x : X) :=
  sum xs w * indicator f x - yes xs w f

theorem variance (xs : List X) (w : X → Int) (f : X → Bool) :
    dot xs w (centered xs w f) (centered xs w f) =
      sum xs w * yes xs w f * (sum xs w - yes xs w f) := by
  let Z := sum xs w
  let S := yes xs w f
  have term (x : X) : w x * centered xs w f x * centered xs w f x =
      (Z*Z - 2*Z*S) * (w x * indicator f x) + (S*S) * w x := by
    change w x * (Z * indicator f x - S) * (Z * indicator f x - S) = _
    unfold indicator
    split <;> grind
  unfold dot
  simp only [term, sumAdd, scale]
  change (Z*Z - 2*Z*S)*S + S*S*Z = Z*S*(Z-S)
  grind

theorem shift (xs : List X) (w u v : X → Int) (f : X → Bool) (c : Int)
    (mass : sum xs u = sum xs w)
    (density : ∀ x, w x * v x = c * (u x - w x)) :
    dot xs w (centered xs w f) v =
      (sum xs w * c) * (yes xs u f - yes xs w f) := by
  have term (x : X) : w x * centered xs w f x * v x =
      (sum xs w * c) * (u x * indicator f x - w x * indicator f x) -
      (yes xs w f * c) * (u x - w x) := by
    rw [Int.mul_right_comm, density]
    unfold centered
    grind
  unfold dot
  simp only [term, sumSub, scale, mass, Int.sub_self, Int.mul_zero, Int.sub_zero]
  rfl

-- Let Z be the common mass, c a denominator for the scores
-- v_i = c (u_i / w - 1), and B a row bound for their weighted Gram
-- matrix. The conclusion has no division, even for constant functions.
theorem boolean (xs : List X) (w : X → Int) (is : List I)
    (u v : I → X → Int) (f : X → Bool) (c B : Int)
    (weights : ∀ x, 0 ≤ w x) (Zpos : 0 < sum xs w)
    (mass : ∀ i, sum xs (u i) = sum xs w)
    (density : ∀ i x, w x * v i x = c * (u i x - w x))
    (hB : 0 < B) (positive : ∀ i j, 0 ≤ dot xs w (v i) (v j))
    (row : ∀ i, sum is (fun j => dot xs w (v i) (v j)) ≤ B) :
    sum xs w * c * c * sum is (fun i =>
      (yes xs (u i) f - yes xs w f) * (yes xs (u i) f - yes xs w f)) ≤
      B * yes xs w f * (sum xs w - yes xs w f) := by
  let Z := sum xs w
  let a := fun i => yes xs (u i) f - yes xs w f
  have pair (i : I) : dot xs w (centered xs w f) (v i) *
      dot xs w (centered xs w f) (v i) = (Z * (Z*c*c)) * (a i * a i) := by
    rw [shift xs w (u i) (v i) f c (mass i) (density i)]
    unfold a Z
    grind
  have h := projection xs w (centered xs w f) is v B hB weights positive row
  simp only [pair, scale, variance] at h
  apply Int.le_of_mul_le_mul_left _ Zpos
  change Z * (Z*c*c * sum is (fun i => a i * a i)) ≤ _
  unfold Z at *
  grind

#print axioms variance
#print axioms shift
#print axioms boolean

end OneBit
