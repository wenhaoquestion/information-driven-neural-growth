namespace OneBit

variable {I X : Type}

def sum (xs : List X) (f : X → Int) : Int :=
  match xs with
  | [] => 0
  | x :: rest => f x + sum rest f

theorem congrSum (xs : List X) {f g : X → Int} (e : ∀ x, f x = g x) :
    sum xs f = sum xs g := by rw [funext e]

theorem sumLe (xs : List X) {f g : X → Int} (h : ∀ x, f x ≤ g x) :
    sum xs f ≤ sum xs g := by
  induction xs with
  | nil => exact Int.le_refl _
  | cons x xs ih => exact Int.add_le_add (h x) ih

theorem sumAdd (xs : List X) (f g : X → Int) :
    sum xs (fun x => f x + g x) = sum xs f + sum xs g := by
  induction xs with
  | nil => simp [sum]
  | cons x xs ih => simp only [sum, ih]; omega

theorem sumSub (xs : List X) (f g : X → Int) :
    sum xs (fun x => f x - g x) = sum xs f - sum xs g := by
  induction xs with
  | nil => simp [sum]
  | cons x xs ih => simp only [sum, ih]; omega

theorem scale (xs : List X) (a : Int) (f : X → Int) :
    sum xs (fun x => a * f x) = a * sum xs f := by
  induction xs with
  | nil => simp [sum]
  | cons x xs ih => simp only [sum, ih, Int.mul_add]

theorem swap (xs : List X) (is : List I) (f : X → I → Int) :
    sum xs (fun x => sum is (f x)) = sum is (fun i => sum xs (fun x => f x i)) := by
  induction xs with
  | nil =>
    induction is with
    | nil => rfl
    | cons i is ih => simp only [sum] at *; omega
  | cons x xs ih => simp only [sum, ih, sumAdd]

theorem square (z : Int) : 0 ≤ z*z := by
  by_cases h : 0 ≤ z
  · exact Int.mul_nonneg h h
  · have n : 0 ≤ -z := by omega
    have nn := Int.mul_nonneg n n
    grind

-- A symmetric entrywise nonnegative matrix is bounded as a quadratic
-- form by its largest row sum. All arithmetic is over the integers.
theorem rowBound (is : List I) (G : I → I → Int) (a : I → Int) (B : Int)
    (sym : ∀ i j, G i j = G j i)
    (pos : ∀ i j, 0 ≤ G i j)
    (row : ∀ i, sum is (G i) ≤ B) :
    sum is (fun i => sum is (fun j => a i * a j * G i j)) ≤
      B * sum is (fun i => a i * a i) := by
  let t := fun i j => a i * a i * G i j
  have cross : sum is (fun i => sum is (fun j => t j i)) =
      sum is (fun i => sum is (t i)) := swap is is (fun i j => t j i)
  have bound : sum is (fun i => sum is (t i)) ≤ B * sum is (fun i => a i * a i) := by
    rw [← scale]
    apply sumLe
    intro i
    unfold t
    rw [scale, Int.mul_comm B]
    exact Int.mul_le_mul_of_nonneg_left (row i) (square _)
  have pair : 2 * sum is (fun i => sum is (fun j => a i * a j * G i j)) ≤
      sum is (fun i => sum is (t i)) + sum is (fun i => sum is (fun j => t j i)) := by
    rw [← sumAdd, ← scale]
    apply sumLe
    intro i
    rw [← sumAdd, ← scale]
    apply sumLe
    intro j
    have h := Int.mul_nonneg (square (a i - a j)) (pos i j)
    unfold t
    rw [sym j i]
    grind
  omega

def dot (xs : List X) (w f g : X → Int) :=
  sum xs (fun x => w x * f x * g x)

def mix (is : List I) (v : I → X → Int) (a : I → Int) (x : X) :=
  sum is (fun i => a i * v i x)

theorem bilinear (xs : List X) (w f : X → Int) (is : List I)
    (v : I → X → Int) (a : I → Int) :
    dot xs w f (mix is v a) = sum is (fun i => a i * dot xs w f (v i)) := by
  unfold dot mix
  simp only [← scale]
  rw [swap]
  apply congrSum
  intro i
  apply congrSum
  intro x
  grind

theorem symmetry (xs : List X) (w f g : X → Int) :
    dot xs w f g = dot xs w g f := by
  apply congrSum
  intro x
  grind

-- A finite Bessel inequality allowing overlapping score vectors.
-- In the application v i is a scaled centered likelihood ratio.
theorem projection (xs : List X) (w f : X → Int) (is : List I) (v : I → X → Int)
    (B : Int) (hB : 0 < B) (weights : ∀ x, 0 ≤ w x)
    (positive : ∀ i j, 0 ≤ dot xs w (v i) (v j))
    (row : ∀ i, sum is (fun j => dot xs w (v i) (v j)) ≤ B) :
    sum is (fun i => dot xs w f (v i) * dot xs w f (v i)) ≤ B * dot xs w f f := by
  let a := fun i => dot xs w f (v i)
  let g := mix is v a
  let mass := sum is (fun i => a i * a i)
  have eq : dot xs w f g = mass := bilinear xs w f is v a
  have lim : dot xs w g g ≤ B * mass := by
    have h := rowBound is (fun i j => dot xs w (v i) (v j)) a B
      (fun i j => symmetry xs w (v i) (v j)) positive row
    rw [show dot xs w g g = sum is (fun i => a i * dot xs w g (v i)) from
      bilinear xs w g is v a]
    refine Int.le_trans (Int.le_of_eq ?_) h
    apply congrSum
    intro i
    rw [symmetry, show dot xs w (v i) g = _ from bilinear xs w (v i) is v a, ← scale]
    apply congrSum
    intro j
    grind
  have residue : 2 * B * dot xs w f g ≤ B * B * dot xs w f f + dot xs w g g := by
    unfold dot
    rw [← scale, ← scale, ← sumAdd]
    apply sumLe
    intro x
    have h := Int.mul_nonneg (weights x) (square (B * f x - g x))
    grind
  change mass ≤ _
  apply Int.le_of_mul_le_mul_left _ hB
  rw [eq] at residue
  grind

#print axioms rowBound
#print axioms projection

end OneBit
