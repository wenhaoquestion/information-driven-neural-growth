import Mathlib.Analysis.Calculus.Taylor
import Mathlib.Order.Partition.Finpartition
import Project.PilotEnvelope

set_option autoImplicit false

namespace Project.GeneralLossCurvature
open scoped BigOperators
open Set

noncomputable def bregman (φ : ℝ → ℝ) (z x : ℝ) : ℝ :=
  φ z - φ x - deriv φ x * (z - x)

/-- The actual second derivative gives the two-sided Bregman estimate, including
coincident endpoints. No pointwise loss estimate is assumed. -/
theorem bregman_curvature {φ : ℝ → ℝ} {a b m M x z : ℝ}
    (hφ : ContDiffOn ℝ 2 φ (Icc a b)) (hd : DifferentiableAt ℝ φ x)
    (hcurv : ∀ t ∈ Icc a b, m ≤ deriv (deriv φ) t ∧ deriv (deriv φ) t ≤ M)
    (hx : x ∈ Icc a b) (hz : z ∈ Icc a b) :
    m / 2 * (z - x)^2 ≤ bregman φ z x ∧ bregman φ z x ≤ M / 2 * (z - x)^2 := by
  by_cases heq : x = z
  · subst z
    simp [bregman]
  obtain ⟨t, ht, htaylor⟩ := taylor_mean_remainder_lagrange_iteratedDeriv (n := 1) heq
    (hφ.mono (uIcc_subset_Icc hx hz))
  have hwithin : derivWithin φ (uIcc x z) x = deriv φ x :=
    hd.derivWithin (uniqueDiffOn_uIcc heq x (left_mem_uIcc))
  have hpoint := hcurv t (uIcc_subset_Icc hx hz (uIoo_subset_uIcc_self ht))
  have htaylor' : bregman φ z x = deriv (deriv φ) t * (z - x)^2 / 2 := by
    simpa [bregman, taylorWithinEval_succ, iteratedDerivWithin_one, hwithin,
      iteratedDeriv_succ, iteratedDeriv_one, Nat.factorial, smul_eq_mul, mul_comm,
      sub_sub] using htaylor
  rw [htaylor']
  constructor
  · have := mul_le_mul_of_nonneg_right hpoint.1 (sq_nonneg (z - x))
    nlinarith
  · have := mul_le_mul_of_nonneg_right hpoint.2 (sq_nonneg (z - x))
    nlinarith

noncomputable def mass {I : Type*} (p : I → ℝ) (s : Finset I) : ℝ := ∑ i ∈ s, p i
noncomputable def centroid {I : Type*} (p η : I → ℝ) (s : Finset I) : ℝ :=
  (∑ i ∈ s, p i * η i) / mass p s
noncomputable def cellDistortion {I : Type*} (φ : ℝ → ℝ) (p η : I → ℝ) (s : Finset I) : ℝ :=
  (∑ i ∈ s, p i * φ (η i)) - mass p s * φ (centroid p η s)
noncomputable def cellError {I : Type*} (p η : I → ℝ) (s : Finset I) : ℝ :=
  ∑ i ∈ s, p i * (η i - centroid p η s)^2

theorem mass_pos {I : Type*} (p : I → ℝ) (s : Finset I)
    (hp : ∀ i, 0 < p i) (hs : s.Nonempty) : 0 < mass p s :=
  Finset.sum_pos (fun i _ => hp i) hs

theorem centroid_mem_interval {I : Type*} (p η : I → ℝ) (s : Finset I)
    (hp : ∀ i, 0 < p i) (hs : s.Nonempty) {a b : ℝ} (hη : ∀ i, η i ∈ Icc a b) :
    centroid p η s ∈ Icc a b := by
  have hm := mass_pos p s hp hs
  constructor
  · apply (le_div_iff₀ hm).mpr
    calc
      a * mass p s = ∑ i ∈ s, p i * a := by simp [mass, Finset.mul_sum, mul_comm]
      _ ≤ ∑ i ∈ s, p i * η i :=
        Finset.sum_le_sum (fun i _ => mul_le_mul_of_nonneg_left (hη i).1 (hp i).le)
  · apply (div_le_iff₀ hm).mpr
    calc
      (∑ i ∈ s, p i * η i) ≤ ∑ i ∈ s, p i * b :=
        Finset.sum_le_sum (fun i _ => mul_le_mul_of_nonneg_left (hη i).2 (hp i).le)
      _ = b * mass p s := by simp [mass, Finset.mul_sum, mul_comm]

/-- The source distortion is the actual weighted Jensen gap. Cancellation of
linear terms at the weighted centroid is proved, not assumed. -/
theorem cellDistortion_eq_bregman {I : Type*} (φ : ℝ → ℝ) (p η : I → ℝ)
    (s : Finset I) (hp : ∀ i, 0 < p i) (hs : s.Nonempty) :
    cellDistortion φ p η s = ∑ i ∈ s, p i * bregman φ (η i) (centroid p η s) := by
  have hm := mass_pos p s hp hs
  have hmean : centroid p η s * mass p s = ∑ i ∈ s, p i * η i :=
    div_mul_cancel₀ _ hm.ne'
  have hlinear : (∑ i ∈ s, p i * (deriv φ (centroid p η s) * (η i - centroid p η s))) = 0 := by
    calc
      _ = deriv φ (centroid p η s) *
          ((∑ i ∈ s, p i * η i) - centroid p η s * mass p s) := by
        simp_rw [mul_sub, Finset.sum_sub_distrib, mass, Finset.mul_sum]
        congr 1
        · apply Finset.sum_congr rfl
          intro i _
          ring
        · apply Finset.sum_congr rfl
          intro i _
          ring
      _ = 0 := by rw [hmean]; ring
  simp only [mul_sub, Finset.sum_sub_distrib] at hlinear
  simp only [bregman, mul_sub, Finset.sum_sub_distrib]
  rw [hlinear, sub_zero, ← Finset.sum_mul]
  rfl

/-- Source-domain C² assumptions on the compact interval. Interior first
 differentiability identifies the endpoint Taylor derivative with φ'. -/
structure Curvature (φ : ℝ → ℝ) (a b m M : ℝ) : Prop where
  left_pos : 0 < a
  right_lt : b < 1
  ordered : a ≤ b
  smooth : ContDiffOn ℝ 2 φ (Icc a b)
  differentiable : DifferentiableOn ℝ φ (Ioo 0 1)
  lower_pos : 0 < m
  bounds : ∀ t ∈ Icc a b, m ≤ deriv (deriv φ) t ∧ deriv (deriv φ) t ≤ M

theorem cell_comparison {I : Type*} (φ : ℝ → ℝ) (p η : I → ℝ)
    (s : Finset I) (hp : ∀ i, 0 < p i) (hs : s.Nonempty)
    {a b m M : ℝ} (hφ : Curvature φ a b m M) (hη : ∀ i, η i ∈ Icc a b) :
    m / 2 * cellError p η s ≤ cellDistortion φ p η s ∧
    cellDistortion φ p η s ≤ M / 2 * cellError p η s := by
  have hcentroid := centroid_mem_interval p η s hp hs hη
  have hcentroid' : centroid p η s ∈ Ioo 0 1 :=
    ⟨hφ.left_pos.trans_le hcentroid.1, hcentroid.2.trans_lt hφ.right_lt⟩
  have hd := hφ.differentiable.differentiableAt (isOpen_Ioo.mem_nhds hcentroid')
  have hpoint (i : I) := bregman_curvature hφ.smooth hd hφ.bounds hcentroid (hη i)
  rw [cellDistortion_eq_bregman φ p η s hp hs]
  constructor
  · have hsum := Finset.sum_le_sum (fun i (_ : i ∈ s) =>
      mul_le_mul_of_nonneg_left (hpoint i).1 (hp i).le)
    simpa [cellError, Finset.mul_sum, mul_left_comm] using hsum
  · have hsum := Finset.sum_le_sum (fun i (_ : i ∈ s) =>
      mul_le_mul_of_nonneg_left (hpoint i).2 (hp i).le)
    simpa [cellError, Finset.mul_sum, mul_left_comm] using hsum

abbrev Partition (I : Type*) [Fintype I] [DecidableEq I] := Finpartition (Finset.univ : Finset I)

noncomputable def distortion {I : Type*} [Fintype I] [DecidableEq I]
    (φ : ℝ → ℝ) (p η : I → ℝ) (P : Partition I) : ℝ :=
  ∑ s ∈ P.parts, cellDistortion φ p η s
noncomputable def squaredError {I : Type*} [Fintype I] [DecidableEq I]
    (p η : I → ℝ) (P : Partition I) : ℝ := ∑ s ∈ P.parts, cellError p η s

/-- The first assertion of the original proposition, for every actual finite
partition into disjoint, covering, nonempty cells. -/
theorem partition_comparison {I : Type*} [Fintype I] [DecidableEq I]
    (φ : ℝ → ℝ) (p η : I → ℝ) (hp : ∀ i, 0 < p i)
    {a b m M : ℝ} (hφ : Curvature φ a b m M) (hη : ∀ i, η i ∈ Icc a b)
    (P : Partition I) :
    m / 2 * squaredError p η P ≤ distortion φ p η P ∧
    distortion φ p η P ≤ M / 2 * squaredError p η P := by
  have hcell (s : Finset I) (hs : s ∈ P.parts) := cell_comparison φ p η s hp
    (Finset.nonempty_iff_ne_empty.mpr (P.ne_bot hs)) hφ hη
  constructor
  · have hh := Finset.sum_le_sum (fun s hs => (hcell s hs).1)
    simpa [distortion, squaredError, Finset.mul_sum] using hh
  · have hh := Finset.sum_le_sum (fun s hs => (hcell s hs).2)
    simpa [distortion, squaredError, Finset.mul_sum] using hh

/-- A surjective labelling induces its actual collection of nonempty fibers. -/
noncomputable def fiberPartition {n k : ℕ} (f : Fin n → Fin k) (hf : Function.Surjective f) :
    Partition (Fin n) := by
  classical
  let fiber := fun j => Finset.univ.filter (fun i => f i = j)
  refine Finpartition.ofExistsUnique (Finset.univ.image fiber)
    (fun _ _ => Finset.subset_univ _) ?_ ?_
  · intro i _
    refine ⟨fiber (f i), ⟨Finset.mem_image.mpr ⟨f i, Finset.mem_univ _, rfl⟩, ?_⟩, ?_⟩
    · simp [fiber]
    · intro s hs
      obtain ⟨j, _, rfl⟩ := Finset.mem_image.mp hs.1
      have hij : f i = j := by simpa [fiber] using hs.2
      rw [hij]
  · intro he
    obtain ⟨j, _, hj⟩ := Finset.mem_image.mp he
    obtain ⟨i, hi⟩ := hf j
    have him : i ∈ fiber j := by simp [fiber, hi]
    rw [hj] at him
    exact Finset.notMem_empty i him

theorem fiberPartition_parts {n k : ℕ} (f : Fin n → Fin k) (hf : Function.Surjective f) :
    (fiberPartition f hf).parts = Finset.univ.image (fun j => Finset.univ.filter (fun i => f i = j)) := by
  rfl

theorem fiberPartition_card {n k : ℕ} (f : Fin n → Fin k) (hf : Function.Surjective f) :
    (fiberPartition f hf).parts.card = k := by
  classical
  rw [fiberPartition_parts, Finset.card_image_of_injective]
  · simp
  · intro j l hjl
    obtain ⟨i, hi⟩ := hf j
    have him : i ∈ Finset.univ.filter (fun i => f i = j) := by simp [hi]
    dsimp only at hjl
    rw [hjl] at him
    have hil : f i = l := by simpa using him
    exact hi.symm.trans hil

theorem fiberPartition_refines {n k l : ℕ} (f : Fin n → Fin k) (g : Fin n → Fin l)
    (hf : Function.Surjective f) (hg : Function.Surjective g)
    (href : ∀ i j, f i = f j → g i = g j) : fiberPartition f hf ≤ fiberPartition g hg := by
  classical
  intro s hs
  rw [fiberPartition_parts] at hs
  obtain ⟨j, _, rfl⟩ := Finset.mem_image.mp hs
  obtain ⟨i, hi⟩ := hf j
  refine ⟨Finset.univ.filter (fun u => g u = g i), ?_, ?_⟩
  · rw [fiberPartition_parts]
    exact Finset.mem_image.mpr ⟨g i, Finset.mem_univ _, rfl⟩
  · intro u hu
    have huj : f u = j := by simpa using hu
    simp only [Finset.mem_filter, Finset.mem_univ, true_and]
    exact href u i (huj.trans hi.symm)

def canonicalLabel {n : ℕ} (j : Fin n) (i : Fin n) : Fin (j.val + 1) :=
  ⟨min i.val j.val, by omega⟩

theorem canonicalLabel_surjective {n : ℕ} (j : Fin n) : Function.Surjective (canonicalLabel j) := by
  intro a
  refine ⟨⟨a.val, by omega⟩, ?_⟩
  apply Fin.ext
  simp only [canonicalLabel]
  exact min_eq_left (by omega)

noncomputable def canonicalPartition {n : ℕ} (j : Fin n) : Partition (Fin n) :=
  fiberPartition (canonicalLabel j) (canonicalLabel_surjective j)

theorem canonicalPartition_card {n : ℕ} (j : Fin n) :
    (canonicalPartition j).parts.card = j.val + 1 :=
  fiberPartition_card _ _

theorem canonicalPartition_refines {n : ℕ} (i j : Fin n) (hij : i ≤ j) :
    canonicalPartition j ≤ canonicalPartition i := by
  apply fiberPartition_refines
  intro u v huv
  apply Fin.ext
  have hvals : min u.val j.val = min v.val j.val := congrArg Fin.val huv
  have hij' : i.val ≤ j.val := hij
  change min u.val i.val = min v.val i.val
  calc
    min u.val i.val = min (min u.val j.val) i.val := by rw [min_assoc, min_eq_right hij']
    _ = min (min v.val j.val) i.val := by rw [hvals]
    _ = min v.val i.val := by rw [min_assoc, min_eq_right hij']

/-- Level j has j+1 nonempty cells. A complete nested chain visits every
cardinality; each reversed adjacent step is one binary merger. -/
def IsCompleteHierarchy {n : ℕ} (H : Fin n → Partition (Fin n)) : Prop :=
  (∀ j, (H j).parts.card = j.val + 1) ∧ (∀ i j, i ≤ j → H j ≤ H i)

abbrev CompleteHierarchy (n : ℕ) := {H : Fin n → Partition (Fin n) // IsCompleteHierarchy H}
abbrev AtLevel (n : ℕ) (j : Fin n) := {P : Partition (Fin n) // P.parts.card = j.val + 1}

noncomputable instance completeHierarchyFintype (n : ℕ) : Fintype (CompleteHierarchy n) := by
  classical
  infer_instance
noncomputable instance atLevelFintype (n : ℕ) (j : Fin n) : Fintype (AtLevel n j) := by
  classical
  infer_instance

instance completeHierarchyNonempty (n : ℕ) : Nonempty (CompleteHierarchy n) :=
  ⟨⟨canonicalPartition, canonicalPartition_card, canonicalPartition_refines⟩⟩
instance atLevelNonempty (n : ℕ) (j : Fin n) : Nonempty (AtLevel n j) :=
  ⟨⟨canonicalPartition j, canonicalPartition_card j⟩⟩

noncomputable def optimum {n : ℕ} (cost : Partition (Fin n) → ℝ) (j : Fin n) : ℝ :=
  Project.PilotEnvelope.finiteMin (fun P : AtLevel n j => cost P.val)

noncomputable def hierarchyFactor {n : ℕ} (cost : Partition (Fin n) → ℝ)
    (levels : Finset (Fin n)) (hn : levels.Nonempty) : ℝ :=
  Project.PilotEnvelope.finiteMin (fun H : CompleteHierarchy n =>
    levels.sup' hn (fun j => cost (H.val j) / optimum cost j))

/-- Scaling commutes with the attained finite minimum for nonnegative factors. -/
theorem finiteMin_mul {A : Type*} [Fintype A] [Nonempty A]
    (c : ℝ) (hc : 0 ≤ c) (f : A → ℝ) :
    Project.PilotEnvelope.finiteMin (fun i => c * f i) =
      c * Project.PilotEnvelope.finiteMin f := by
  obtain ⟨i, hi, heq⟩ := Finset.exists_mem_eq_inf' Finset.univ_nonempty f
  apply le_antisymm
  · have hh := Finset.inf'_le (fun j => c * f j) hi
    change Project.PilotEnvelope.finiteMin (fun j => c * f j) ≤ c * f i at hh
    change Project.PilotEnvelope.finiteMin f = f i at heq
    rw [heq]
    exact hh
  · apply Finset.le_inf'
    intro j _
    exact mul_le_mul_of_nonneg_left (Finset.inf'_le f (Finset.mem_univ j)) hc

theorem finiteSup_mul {A : Type*} (s : Finset A) (hs : s.Nonempty)
    (c : ℝ) (hc : 0 ≤ c) (f : A → ℝ) :
    s.sup' hs (fun i => c * f i) = c * s.sup' hs f := by
  obtain ⟨i, hi, heq⟩ := Finset.exists_mem_eq_sup' hs f
  apply le_antisymm
  · apply Finset.sup'_le
    intro j hj
    exact mul_le_mul_of_nonneg_left (Finset.le_sup' f hj) hc
  · rw [heq]
    exact Finset.le_sup' (fun j => c * f j) hi

/-- The original optimum is an actual minimum over every partition with the
specified number of cells, not an externally supplied lower bound. -/
theorem optimum_comparison {n : ℕ} (D E : Partition (Fin n) → ℝ) {A B : ℝ}
    (hA : 0 ≤ A) (hB : 0 ≤ B)
    (hpoint : ∀ P, A * E P ≤ D P ∧ D P ≤ B * E P) (j : Fin n) :
    A * optimum E j ≤ optimum D j ∧ optimum D j ≤ B * optimum E j := by
  have hl := Project.PilotEnvelope.finiteMin_mono
    (fun P : AtLevel n j => A * E P.val) (fun P : AtLevel n j => D P.val)
    (fun P => (hpoint P.val).1)
  have hu := Project.PilotEnvelope.finiteMin_mono
    (fun P : AtLevel n j => D P.val) (fun P : AtLevel n j => B * E P.val)
    (fun P => (hpoint P.val).2)
  rw [finiteMin_mul A hA] at hl
  rw [finiteMin_mul B hB] at hu
  exact ⟨hl, hu⟩

theorem normalized_cost_comparison {n : ℕ} (D E : Partition (Fin n) → ℝ) {A B : ℝ}
    (hA : 0 < A) (hB : 0 < B) (hE : ∀ P, 0 ≤ E P)
    (hpoint : ∀ P, A * E P ≤ D P ∧ D P ≤ B * E P)
    (j : Fin n) (hopt : 0 < optimum E j) (P : Partition (Fin n)) :
    A / B * (E P / optimum E j) ≤ D P / optimum D j ∧
    D P / optimum D j ≤ B / A * (E P / optimum E j) := by
  have ho := optimum_comparison D E hA.le hB.le hpoint j
  have hDopt : 0 < optimum D j := (mul_pos hA hopt).trans_le ho.1
  have hDP : 0 ≤ D P := (mul_nonneg hA.le (hE P)).trans (hpoint P).1
  constructor
  · calc
      A / B * (E P / optimum E j) = (A * E P) / (B * optimum E j) := by ring
      _ ≤ D P / (B * optimum E j) :=
        div_le_div_of_nonneg_right (hpoint P).1 (mul_nonneg hB.le hopt.le)
      _ ≤ D P / optimum D j := div_le_div_of_nonneg_left hDP hDopt ho.2
  · calc
      D P / optimum D j ≤ (B * E P) / optimum D j :=
        div_le_div_of_nonneg_right (hpoint P).2 hDopt.le
      _ ≤ (B * E P) / (A * optimum E j) :=
        div_le_div_of_nonneg_left (mul_nonneg hB.le (hE P)) (mul_pos hA hopt) ho.1
      _ = B / A * (E P / optimum E j) := by ring

/-- Both losses use the same full legal hierarchy space and same selected levels.
All optimum, maximum, and minimum comparisons are derived. -/
theorem hierarchy_comparison {n : ℕ} (D E : Partition (Fin n) → ℝ) {A B : ℝ}
    (hA : 0 < A) (hB : 0 < B) (hE : ∀ P, 0 ≤ E P)
    (hpoint : ∀ P, A * E P ≤ D P ∧ D P ≤ B * E P)
    (levels : Finset (Fin n)) (hn : levels.Nonempty)
    (hopt : ∀ j ∈ levels, 0 < optimum E j) :
    A / B * hierarchyFactor E levels hn ≤ hierarchyFactor D levels hn ∧
    hierarchyFactor D levels hn ≤ B / A * hierarchyFactor E levels hn := by
  have hlow (H : CompleteHierarchy n) :
      A / B * levels.sup' hn (fun j => E (H.val j) / optimum E j) ≤
        levels.sup' hn (fun j => D (H.val j) / optimum D j) := by
    rw [← finiteSup_mul levels hn (A / B) (div_nonneg hA.le hB.le)]
    apply Finset.sup'_mono_fun
    intro j hj
    exact (normalized_cost_comparison D E hA hB hE hpoint j (hopt j hj) (H.val j)).1
  have hupp (H : CompleteHierarchy n) :
      levels.sup' hn (fun j => D (H.val j) / optimum D j) ≤
        B / A * levels.sup' hn (fun j => E (H.val j) / optimum E j) := by
    rw [← finiteSup_mul levels hn (B / A) (div_nonneg hB.le hA.le)]
    apply Finset.sup'_mono_fun
    intro j hj
    exact (normalized_cost_comparison D E hA hB hE hpoint j (hopt j hj) (H.val j)).2
  have hl := Project.PilotEnvelope.finiteMin_mono _ _ hlow
  have hu := Project.PilotEnvelope.finiteMin_mono _ _ hupp
  rw [finiteMin_mul (A / B) (div_nonneg hA.le hB.le)] at hl
  rw [finiteMin_mul (B / A) (div_nonneg hB.le hA.le)] at hu
  exact ⟨hl, hu⟩

theorem squaredError_nonneg {I : Type*} [Fintype I] [DecidableEq I]
    (p η : I → ℝ) (hp : ∀ i, 0 < p i) (P : Partition I) : 0 ≤ squaredError p η P := by
  apply Finset.sum_nonneg
  intro s _
  exact Finset.sum_nonneg (fun i _ => mul_nonneg (hp i).le (sq_nonneg _))

/-- The full original bounded-curvature proposition, for any finite probability
source and any nonempty set of admissible cardinalities with positive benchmark.
The partition losses, optimizers, and complete merger hierarchies are concrete
finite objects. The only analytic hypotheses are the original curvature domain. -/
theorem bounded_curvature_full {n : ℕ} (φ : ℝ → ℝ) (p η : Fin n → ℝ)
    (hp : ∀ i, 0 < p i) (_hp_sum : ∑ i, p i = 1)
    {a b m M : ℝ} (hφ : Curvature φ a b m M) (hη : ∀ i, η i ∈ Icc a b)
    (levels : Finset (Fin n)) (hn : levels.Nonempty)
    (hopt : ∀ j ∈ levels, 0 < optimum (squaredError p η) j) :
    (∀ P, m / 2 * squaredError p η P ≤ distortion φ p η P ∧
      distortion φ p η P ≤ M / 2 * squaredError p η P) ∧
    (∀ j, m / 2 * optimum (squaredError p η) j ≤ optimum (distortion φ p η) j ∧
      optimum (distortion φ p η) j ≤ M / 2 * optimum (squaredError p η) j) ∧
    (∀ j ∈ levels, 0 < optimum (distortion φ p η) j) ∧
    (m / M * hierarchyFactor (squaredError p η) levels hn ≤
        hierarchyFactor (distortion φ p η) levels hn ∧
      hierarchyFactor (distortion φ p η) levels hn ≤
        M / m * hierarchyFactor (squaredError p η) levels hn) := by
  have hm := hφ.lower_pos
  have hM : 0 < M := hm.trans_le ((hφ.bounds a ⟨le_rfl, hφ.ordered⟩).1.trans
    (hφ.bounds a ⟨le_rfl, hφ.ordered⟩).2)
  have hpoint := partition_comparison φ p η hp hφ hη
  have ho := optimum_comparison (distortion φ p η) (squaredError p η)
    (show 0 ≤ m / 2 by positivity) (show 0 ≤ M / 2 by positivity) hpoint
  have hh := hierarchy_comparison (distortion φ p η) (squaredError p η)
    (show 0 < m / 2 by positivity) (show 0 < M / 2 by positivity)
    (squaredError_nonneg p η hp) hpoint levels hn hopt
  refine ⟨hpoint, ho, ?_, ?_⟩
  · intro j hj
    exact (mul_pos (show 0 < m / 2 by positivity) (hopt j hj)).trans_le (ho j).1
  · simpa only [div_div_div_cancel_right₀ (show (2 : ℝ) ≠ 0 by norm_num)] using hh

/-- A one-cell source partition necessarily consists of the whole source. -/
theorem one_cell_parts {n : ℕ} (P : Partition (Fin n)) (hP : P.parts.card = 1) :
    P.parts = {Finset.univ} := by
  obtain ⟨s, hs⟩ := Finset.card_eq_one.mp hP
  have hsup := P.sup_parts
  rw [hs, Finset.sup_singleton, id_eq] at hsup
  rw [hs, hsup]

/-- A concrete source verifies that the complete analytic and positive-benchmark
 domain is inhabited; this is not an assumed consistency premise. -/
theorem quadratic_source_nonvacuous :
    Curvature (fun x : ℝ => x^2) (1/4) (3/4) 2 2 ∧
    (∀ i : Fin 2, 0 < (fun _ : Fin 2 => (1/2 : ℝ)) i) ∧
    (∑ _i : Fin 2, (1/2 : ℝ)) = 1 ∧
    (∀ i : Fin 2, (if i = 0 then (1/4 : ℝ) else 3/4) ∈ Icc (1/4 : ℝ) (3/4)) ∧
    0 < optimum (squaredError (fun _ : Fin 2 => (1/2 : ℝ))
      (fun i : Fin 2 => if i = 0 then (1/4 : ℝ) else 3/4)) (0 : Fin 2) := by
  have hd : deriv (fun x : ℝ => x^2) = fun x : ℝ => 2*x := by
    funext x
    simp
  have hc : Curvature (fun x : ℝ => x^2) (1/4) (3/4) 2 2 := by
    refine ⟨by norm_num, by norm_num, by norm_num, ?_, ?_, by norm_num, ?_⟩
    · fun_prop
    · fun_prop
    · intro t _
      rw [hd]
      norm_num
  have hopt : optimum (squaredError (fun _ : Fin 2 => (1/2 : ℝ))
      (fun i : Fin 2 => if i = 0 then (1/4 : ℝ) else 3/4)) (0 : Fin 2) = 1/16 := by
    have hcost (P : AtLevel 2 (0 : Fin 2)) : squaredError (fun _ : Fin 2 => (1/2 : ℝ))
        (fun i : Fin 2 => if i = 0 then (1/4 : ℝ) else 3/4) P.val = 1/16 := by
      have hparts := one_cell_parts P.val P.property
      unfold squaredError
      rw [hparts]
      norm_num [cellError, centroid, mass, Fin.sum_univ_two]
    unfold optimum Project.PilotEnvelope.finiteMin
    simp_rw [hcost]
    simp
  refine ⟨hc, by norm_num, by norm_num, ?_, ?_⟩
  · intro i
    split_ifs <;> norm_num
  · rw [hopt]
    norm_num

end Project.GeneralLossCurvature
