import Project.StructuralLeastSquares
import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Order.ConditionallyCompleteLattice.Basic

set_option autoImplicit false

/-!
Concrete finite Euclidean realization of the structural-recourse dictionary.
The auxiliary coordinate space has n coordinates, but every new vector has
zero auxiliary mean; no dimension or spectrum assertion is silently imported.
All resident coefficients are arbitrary signed real numbers.
-/
namespace Project.Structural.Geometry

open scoped BigOperators RealInnerProductSpace InnerProductSpace
open Project.Structural

abbrev Ambient (m n : ℕ) := EuclideanSpace ℝ (Fin m ⊕ Fin n)

noncomputable def scale (m n : ℕ) : ℝ := Real.sqrt ((m : ℝ) * (n : ℝ))

def oldCoordinates {m n : ℕ} (i : Fin m) : Fin m ⊕ Fin n → ℝ :=
  Sum.elim (fun k => if k = i then 1 else 0) (fun _ => 0)

noncomputable def scaledNewCoordinates {m n : ℕ} (j : Fin n) :
    Fin m ⊕ Fin n → ℝ :=
  Sum.elim (fun _ => 1) (fun k => scale m n * ((if k = j then 1 else 0) - 1 / (n : ℝ)))

def targetCoordinates (m n : ℕ) : Fin m ⊕ Fin n → ℝ :=
  Sum.elim (fun _ => 1) (fun _ => 0)

noncomputable def oldVector {m n : ℕ} (i : Fin m) : Ambient m n :=
  WithLp.toLp 2 (oldCoordinates i)

noncomputable def scaledNewVector {m n : ℕ} (j : Fin n) : Ambient m n :=
  WithLp.toLp 2 (scaledNewCoordinates j)

noncomputable def newVector {m n : ℕ} (j : Fin n) : Ambient m n :=
  (scale m n)⁻¹ • scaledNewVector j

noncomputable def target (m n : ℕ) : Ambient m n :=
  WithLp.toLp 2 (targetCoordinates m n)

def coordinateDot {m n : ℕ} (u v : Fin m ⊕ Fin n → ℝ) : ℝ :=
  ∑ k, u k * v k

lemma scale_pos {m n : ℕ} (hm : 0 < m) (hn : 0 < n) : 0 < scale m n := by
  unfold scale
  positivity

lemma scale_sq (m n : ℕ) : (scale m n) ^ 2 = (m : ℝ) * (n : ℝ) := by
  exact Real.sq_sqrt (by positivity)

lemma inner_from_coordinates {m n : ℕ} (u v : Fin m ⊕ Fin n → ℝ) :
    ⟪(WithLp.toLp 2 u : Ambient m n), WithLp.toLp 2 v⟫_ℝ = coordinateDot u v := by
  simp [EuclideanSpace.inner_toLp_toLp, coordinateDot, dotProduct, mul_comm]

lemma old_inner_old {m n : ℕ} (i k : Fin m) :
    ⟪(oldVector i : Ambient m n), oldVector k⟫_ℝ = if i = k then 1 else 0 := by
  rw [oldVector, oldVector, inner_from_coordinates]
  simp [coordinateDot, oldCoordinates, Fintype.sum_sum_type, mul_ite, eq_comm]

lemma old_inner_scaledNew {m n : ℕ} (i : Fin m) (j : Fin n) :
    ⟪(oldVector i : Ambient m n), scaledNewVector j⟫_ℝ = 1 := by
  rw [oldVector, scaledNewVector, inner_from_coordinates]
  simp [coordinateDot, oldCoordinates, scaledNewCoordinates, Fintype.sum_sum_type]

lemma centered_indicator_inner {n : ℕ} (hn : 0 < n) (j k : Fin n) :
    (∑ i : Fin n, ((if i = j then (1 : ℝ) else 0) - 1 / (n : ℝ)) *
       ((if i = k then (1 : ℝ) else 0) - 1 / (n : ℝ))) =
      (if j = k then 1 else 0) - 1 / (n : ℝ) := by
  have hn0 : (n : ℝ) ≠ 0 := by positivity
  simp_rw [sub_mul, mul_sub]
  simp only [Finset.sum_sub_distrib]
  simp [mul_ite, ite_mul, Finset.sum_const, eq_comm]
  field_simp
  ring

lemma scaledNew_inner_scaledNew {m n : ℕ} (hn : 0 < n) (j k : Fin n) :
    ⟪(scaledNewVector j : Ambient m n), scaledNewVector k⟫_ℝ =
      (m : ℝ) * (n : ℝ) * (if j = k then 1 else 0) := by
  rw [scaledNewVector, scaledNewVector, inner_from_coordinates]
  simp only [coordinateDot, Fintype.sum_sum_type, scaledNewCoordinates,
    Sum.elim_inl, Sum.elim_inr, Finset.sum_const,
    Finset.card_univ, Fintype.card_fin, nsmul_eq_mul, mul_one]
  have hfactor : (∑ i : Fin n,
      (scale m n * ((if i = j then (1 : ℝ) else 0) - 1 / (n : ℝ))) *
      (scale m n * ((if i = k then (1 : ℝ) else 0) - 1 / (n : ℝ)))) =
      (scale m n)^2 * (∑ i : Fin n,
      ((if i = j then (1 : ℝ) else 0) - 1 / (n : ℝ)) *
      ((if i = k then (1 : ℝ) else 0) - 1 / (n : ℝ))) := by
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro i _
    ring
  rw [hfactor, scale_sq, centered_indicator_inner hn]
  have hn0 : (n : ℝ) ≠ 0 := by positivity
  field_simp
  ring

lemma new_inner_new {m n : ℕ} (hm : 0 < m) (hn : 0 < n) (j k : Fin n) :
    ⟪(newVector j : Ambient m n), newVector k⟫_ℝ = if j = k then 1 else 0 := by
  have hs : scale m n ≠ 0 := ne_of_gt (scale_pos hm hn)
  simp only [newVector, real_inner_smul_left, real_inner_smul_right]
  rw [scaledNew_inner_scaledNew hn, ← scale_sq]
  field_simp

lemma old_inner_new {m n : ℕ} (i : Fin m) (j : Fin n) :
    ⟪(oldVector i : Ambient m n), newVector j⟫_ℝ = (scale m n)⁻¹ := by
  simp [newVector, real_inner_smul_right, old_inner_scaledNew]

@[simp]
lemma vector_sum_apply {m n : ℕ} {ι : Type*} (s : Finset ι)
    (f : ι → Ambient m n) (k : Fin m ⊕ Fin n) :
    (∑ i ∈ s, f i) k = ∑ i ∈ s, f i k := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | @insert i s hi ih => simp [hi, ih]

lemma target_norm_sq (m n : ℕ) : ‖target m n‖ ^ 2 = (m : ℝ) := by
  rw [EuclideanSpace.real_norm_sq_eq]
  simp [target, targetCoordinates, Fintype.sum_sum_type]

lemma target_old_representation (m n : ℕ) :
    target m n = ∑ i : Fin m, (oldVector i : Ambient m n) := by
  ext k
  cases k with
  | inl k => simp [target, targetCoordinates, oldVector, oldCoordinates]
  | inr k => simp [target, targetCoordinates, oldVector, oldCoordinates]

lemma target_scaledNew_representation {m n : ℕ} (hn : 0 < n) :
    target m n = (1 / (n : ℝ)) • ∑ j : Fin n, (scaledNewVector j : Ambient m n) := by
  have hn0 : (n : ℝ) ≠ 0 := by positivity
  ext k
  cases k with
  | inl k => simp [target, targetCoordinates, scaledNewVector, scaledNewCoordinates, hn0]
  | inr k =>
    simp only [target, targetCoordinates, PiLp.toLp_apply, Sum.elim_inr,
      PiLp.smul_apply, smul_eq_mul, vector_sum_apply, scaledNewVector,
      scaledNewCoordinates]
    rw [← Finset.mul_sum, Finset.sum_sub_distrib]
    simp [hn0]

noncomputable def scaledFit {m n : ℕ} (A : Finset (Fin m)) (P : Finset (Fin n))
    (c : Fin m → ℝ) (d : Fin n → ℝ) : Ambient m n :=
  (∑ i ∈ A, c i • oldVector i) + ∑ j ∈ P, d j • scaledNewVector j

noncomputable def unitFit {m n : ℕ} (A : Finset (Fin m)) (P : Finset (Fin n))
    (c : Fin m → ℝ) (d : Fin n → ℝ) : Ambient m n :=
  (∑ i ∈ A, c i • oldVector i) + ∑ j ∈ P, d j • newVector j

noncomputable def scaledEnergy {m n : ℕ} (A : Finset (Fin m)) (P : Finset (Fin n))
    (c : Fin m → ℝ) (d : Fin n → ℝ) : ℝ := ‖target m n - scaledFit A P c d‖ ^ 2

noncomputable def unitEnergy {m n : ℕ} (A : Finset (Fin m)) (P : Finset (Fin n))
    (c : Fin m → ℝ) (d : Fin n → ℝ) : ℝ := ‖target m n - unitFit A P c d‖ ^ 2

noncomputable def refitRisk {m n : ℕ} (A : Finset (Fin m)) (P : Finset (Fin n)) : ℝ :=
  sInf {r : ℝ | ∃ (c : Fin m → ℝ) (d : Fin n → ℝ), unitEnergy A P c d = r}

lemma selected_sum {n : ℕ} (P : Finset (Fin n)) (d : Fin n → ℝ) :
    (∑ k : Fin n, if k ∈ P then d k else 0) = ∑ k ∈ P, d k := by simp

lemma selected_square_sum {n : ℕ} (P : Finset (Fin n)) (d : Fin n → ℝ) :
    (∑ k : Fin n, (if k ∈ P then d k else 0)^2) = ∑ k ∈ P, (d k)^2 := by
  simp only [ite_pow, zero_pow (by decide : 2 ≠ 0)]
  simp

lemma centered_selected_square_sum {n : ℕ} (hn : 0 < n)
    (P : Finset (Fin n)) (d : Fin n → ℝ) :
    (∑ k : Fin n, ((if k ∈ P then d k else 0) - (∑ j ∈ P, d j)/(n:ℝ))^2) =
      (∑ k ∈ P, (d k)^2) - (∑ k ∈ P, d k)^2/(n:ℝ) := by
  have hn0 : (n:ℝ) ≠ 0 := by positivity
  simp_rw [sub_sq]
  simp only [Finset.sum_add_distrib, Finset.sum_sub_distrib]
  rw [selected_square_sum]
  simp only [← Finset.sum_mul, Finset.sum_const,
    Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
  rw [← Finset.mul_sum, selected_sum]
  field_simp
  ring

lemma old_residual_square_sum {m : ℕ} (A : Finset (Fin m)) (c : Fin m → ℝ) (s : ℝ) :
    (∑ k : Fin m, (1 - (if k ∈ A then c k else 0) - s)^2) =
      (∑ k ∈ A, (1 - c k - s)^2) + ((m:ℝ) - (A.card:ℝ)) * (1-s)^2 := by
  have hi (k : Fin m) : (1 - (if k ∈ A then c k else 0) - s)^2 =
      (if k ∈ A then (1-c k-s)^2-(1-s)^2 else 0) + (1-s)^2 := by
    split_ifs <;> ring
  simp_rw [hi]
  rw [Finset.sum_add_distrib]
  simp only [Finset.sum_ite_mem, Finset.univ_inter, Finset.sum_const,
    Finset.card_univ, Fintype.card_fin, nsmul_eq_mul, Finset.sum_sub_distrib]
  ring

lemma scaledFit_old_coordinate {m n : ℕ} (A : Finset (Fin m)) (P : Finset (Fin n))
    (c : Fin m → ℝ) (d : Fin n → ℝ) (k : Fin m) :
    scaledFit A P c d (Sum.inl k) = (if k ∈ A then c k else 0) + ∑ j ∈ P, d j := by
  simp [scaledFit, oldVector, oldCoordinates, scaledNewVector, scaledNewCoordinates,
    mul_ite, eq_comm]

lemma scaledFit_new_coordinate {m n : ℕ} (A : Finset (Fin m)) (P : Finset (Fin n))
    (c : Fin m → ℝ) (d : Fin n → ℝ) (k : Fin n) :
    scaledFit A P c d (Sum.inr k) =
      scale m n * ((if k ∈ P then d k else 0) - (∑ j ∈ P, d j)/(n:ℝ)) := by
  simp only [scaledFit, PiLp.add_apply, vector_sum_apply, PiLp.smul_apply,
    oldVector, scaledNewVector, oldCoordinates,
    scaledNewCoordinates, Sum.elim_inr, smul_eq_mul, mul_zero,
    Finset.sum_const_zero, zero_add]
  simp_rw [mul_sub]
  rw [Finset.sum_sub_distrib]
  simp [mul_ite, ← Finset.sum_mul]
  ring

noncomputable def coefficientEnergyOn {n : ℕ} (m n' q : ℝ)
    (P : Finset (Fin n)) (d : Fin n → ℝ) : ℝ :=
  q - 2*q*(∑ j ∈ P, d j) + m*n'*(∑ j ∈ P, (d j)^2) - (m-q)*(∑ j ∈ P, d j)^2

/-- Direct expansion of the genuine squared residual, with no assumed Gram model. -/
theorem scaled_energy_decomposition {m n : ℕ} (hn : 0 < n)
    (A : Finset (Fin m)) (P : Finset (Fin n)) (c : Fin m → ℝ) (d : Fin n → ℝ) :
    scaledEnergy A P c d =
      (∑ i ∈ A, (1-c i-(∑ j ∈ P, d j))^2) +
      coefficientEnergyOn (m:ℝ) (n:ℝ) ((m:ℝ)-(A.card:ℝ)) P d := by
  rw [scaledEnergy, EuclideanSpace.real_norm_sq_eq, Fintype.sum_sum_type]
  simp only [PiLp.sub_apply, target, targetCoordinates,
    Sum.elim_inl, Sum.elim_inr, scaledFit_old_coordinate, scaledFit_new_coordinate,
    zero_sub, neg_sq, mul_pow, sub_add_eq_sub_sub]
  rw [old_residual_square_sum, ← Finset.mul_sum, centered_selected_square_sum hn, scale_sq]
  unfold coefficientEnergyOn
  have hn0 : (n:ℝ) ≠ 0 := by positivity
  field_simp
  ring

lemma coefficient_cauchy_on {n : ℕ} (P : Finset (Fin n)) (d : Fin n → ℝ) :
    (∑ j ∈ P, d j)^2 ≤ (P.card:ℝ) * (∑ j ∈ P, (d j)^2) := by
  have hh := Finset.sum_mul_sq_le_sq_mul_sq P d (fun _ => (1:ℝ))
  simpa [mul_comm] using hh

theorem coefficient_energy_on_lower_bound {n : ℕ} {m n' q : ℝ}
    (P : Finset (Fin n)) (hm : 0 < m) (hq : 0 ≤ q) (hp : (P.card:ℝ) < n')
    (d : Fin n → ℝ) :
    deletionRisk m n' q (P.card:ℝ) ≤ coefficientEnergyOn m n' q P d := by
  have hp0 : 0 ≤ (P.card:ℝ) := Nat.cast_nonneg P.card
  have hd := risk_den_pos hm hp hp0 hq
  by_cases hP : P = ∅
  · subst P
    simp only [coefficientEnergyOn, Finset.sum_empty, Finset.card_empty,
      Nat.cast_zero, mul_zero, sub_zero, zero_pow (by decide : 2≠0)]
    unfold deletionRisk
    have hn : 0 < n' := by simpa using hp
    apply le_of_eq
    field_simp [ne_of_gt hm, ne_of_gt hn]
    ring
  · have hppos : 0 < (P.card:ℝ) := by exact_mod_cast Finset.card_pos.mpr (Finset.nonempty_iff_ne_empty.mpr hP)
    have hc := coefficient_cauchy_on P d
    have hid : coefficientEnergyOn m n' q P d - deletionRisk m n' q (P.card:ℝ) =
        (m*n'/(P.card:ℝ))*((P.card:ℝ)*(∑ j ∈ P, (d j)^2)-(∑ j ∈ P, d j)^2) +
        ((m*(n'-(P.card:ℝ))+(P.card:ℝ)*q)/(P.card:ℝ))*
          ((∑ j ∈ P, d j)-(P.card:ℝ)*q/(m*(n'-(P.card:ℝ))+(P.card:ℝ)*q))^2 := by
      unfold coefficientEnergyOn deletionRisk
      field_simp (disch := first | positivity | nlinarith)
      ring
    have hn : 0 < n' := lt_of_le_of_lt hp0 hp
    have hf : 0 ≤ (m*n'/(P.card:ℝ))*((P.card:ℝ)*(∑ j ∈ P, (d j)^2)-(∑ j ∈ P, d j)^2) :=
      mul_nonneg (by positivity) (sub_nonneg.mpr hc)
    have hs : 0 ≤ ((m*(n'-(P.card:ℝ))+(P.card:ℝ)*q)/(P.card:ℝ))*
          ((∑ j ∈ P, d j)-(P.card:ℝ)*q/(m*(n'-(P.card:ℝ))+(P.card:ℝ)*q))^2 := by positivity
    linarith

theorem coefficient_energy_on_attained {n : ℕ} {m n' q : ℝ}
    (P : Finset (Fin n)) (hm : 0 < m) (hq : 0 ≤ q) (hp : (P.card:ℝ) < n') :
    coefficientEnergyOn m n' q P (fun _ => q/(m*(n'-(P.card:ℝ))+(P.card:ℝ)*q)) =
      deletionRisk m n' q (P.card:ℝ) := by
  have hd := risk_den_pos hm hp (Nat.cast_nonneg P.card) hq
  unfold coefficientEnergyOn deletionRisk
  simp only [Finset.sum_const, nsmul_eq_mul]
  field_simp (disch := first | positivity | nlinarith)
  ring

lemma unitFit_eq_scaledFit {m n : ℕ} (A : Finset (Fin m)) (P : Finset (Fin n))
    (c : Fin m → ℝ) (d : Fin n → ℝ) :
    unitFit A P c d = scaledFit A P c (fun j => d j / scale m n) := by
  unfold unitFit scaledFit newVector
  simp only [smul_smul, div_eq_mul_inv]

lemma unitEnergy_eq_scaledEnergy {m n : ℕ} (A : Finset (Fin m)) (P : Finset (Fin n))
    (c : Fin m → ℝ) (d : Fin n → ℝ) :
    unitEnergy A P c d = scaledEnergy A P c (fun j => d j / scale m n) := by
  simp only [unitEnergy, scaledEnergy, unitFit_eq_scaledFit]

lemma support_card_le {m : ℕ} (A : Finset (Fin m)) : (A.card:ℝ) ≤ (m:ℝ) := by
  exact_mod_cast (show A.card ≤ m by simpa using A.card_le_univ)

theorem scaled_energy_lower_bound {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (A : Finset (Fin m)) (P : Finset (Fin n)) (hp : P.card < n)
    (c : Fin m → ℝ) (d : Fin n → ℝ) :
    mixedRisk (m:ℝ) (n:ℝ) (A.card:ℝ) (P.card:ℝ) ≤ scaledEnergy A P c d := by
  have hm' : 0 < (m:ℝ) := by exact_mod_cast hm
  have hp' : (P.card:ℝ) < (n:ℝ) := by exact_mod_cast hp
  have hq : 0 ≤ (m:ℝ) - (A.card:ℝ) := sub_nonneg.mpr (support_card_le A)
  rw [scaled_energy_decomposition hn, mixed_equals_deletion]
  have hc := coefficient_energy_on_lower_bound P hm' hq hp' d
  have he : 0 ≤ ∑ i ∈ A, (1-c i-(∑ j ∈ P, d j))^2 :=
    Finset.sum_nonneg (fun i _ => sq_nonneg _)
  linarith

noncomputable def minimizingCoefficient {m n : ℕ} (A : Finset (Fin m)) (P : Finset (Fin n)) : ℝ :=
  ((m:ℝ)-(A.card:ℝ)) /
    ((m:ℝ)*((n:ℝ)-(P.card:ℝ))+(P.card:ℝ)*((m:ℝ)-(A.card:ℝ)))

theorem scaled_energy_minimizer {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (A : Finset (Fin m)) (P : Finset (Fin n)) (hp : P.card < n) :
    scaledEnergy A P (fun _ => 1-(P.card:ℝ)*minimizingCoefficient A P)
      (fun _ => minimizingCoefficient A P) =
      mixedRisk (m:ℝ) (n:ℝ) (A.card:ℝ) (P.card:ℝ) := by
  rw [scaled_energy_decomposition hn]
  have he : (∑ i ∈ A,
      (1-(1-(P.card:ℝ)*minimizingCoefficient A P)-(∑ j ∈ P, minimizingCoefficient A P))^2) = 0 := by
    apply Finset.sum_eq_zero
    intro i _
    simp only [Finset.sum_const, nsmul_eq_mul]
    ring
  rw [he, zero_add, mixed_equals_deletion]
  have hm' : 0 < (m:ℝ) := by exact_mod_cast hm
  have hp' : (P.card:ℝ) < (n:ℝ) := by exact_mod_cast hp
  exact coefficient_energy_on_attained P hm'
    (sub_nonneg.mpr (support_card_le A)) hp'

theorem unit_energy_minimizer {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (A : Finset (Fin m)) (P : Finset (Fin n)) (hp : P.card < n) :
    unitEnergy A P (fun _ => 1-(P.card:ℝ)*minimizingCoefficient A P)
      (fun _ => scale m n * minimizingCoefficient A P) =
      mixedRisk (m:ℝ) (n:ℝ) (A.card:ℝ) (P.card:ℝ) := by
  rw [unitEnergy_eq_scaledEnergy]
  have hs : scale m n ≠ 0 := ne_of_gt (scale_pos hm hn)
  have he : (fun _ : Fin n => scale m n * minimizingCoefficient A P / scale m n) =
      (fun _ : Fin n => minimizingCoefficient A P) := by
    funext j
    field_simp
  rw [he]
  exact scaled_energy_minimizer hm hn A P hp

theorem complete_new_energy_zero {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (A : Finset (Fin m)) :
    unitEnergy (n:=n) A Finset.univ (fun _ => 0) (fun _ => scale m n / (n:ℝ)) = 0 := by
  rw [unitEnergy_eq_scaledEnergy]
  have hs : scale m n ≠ 0 := ne_of_gt (scale_pos hm hn)
  have he : (fun _ : Fin n => (scale m n / (n:ℝ)) / scale m n) =
      (fun _ : Fin n => 1 / (n:ℝ)) := by
    funext j
    field_simp
  rw [he]
  have hfit : scaledFit A Finset.univ (fun _ => 0) (fun _ => 1/(n:ℝ)) = target m n := by
    simpa only [scaledFit, zero_smul, Finset.sum_const_zero, zero_add,
      ← Finset.smul_sum] using (target_scaledNew_representation (m:=m) hn).symm
  rw [scaledEnergy, hfit]
  simp

/-- The original unit-vector least-squares problem has its claimed minimum,
including empty supports, complete families, and the singular full union. -/
theorem unit_energy_attained_minimum {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (A : Finset (Fin m)) (P : Finset (Fin n)) :
    ∃ (c : Fin m → ℝ) (d : Fin n → ℝ),
      unitEnergy A P c d = mixedRisk (m:ℝ) (n:ℝ) (A.card:ℝ) (P.card:ℝ) ∧
      ∀ (c' : Fin m → ℝ) (d' : Fin n → ℝ),
        mixedRisk (m:ℝ) (n:ℝ) (A.card:ℝ) (P.card:ℝ) ≤ unitEnergy A P c' d' := by
  by_cases hp : P.card < n
  · refine ⟨fun _ => 1-(P.card:ℝ)*minimizingCoefficient A P,
      fun _ => scale m n * minimizingCoefficient A P, unit_energy_minimizer hm hn A P hp, ?_⟩
    intro c d
    rw [unitEnergy_eq_scaledEnergy]
    exact scaled_energy_lower_bound hm hn A P hp c _
  · have hp_eq : P.card = n := by
      have : P.card ≤ n := by simpa using P.card_le_univ
      omega
    have hP : P = Finset.univ := P.eq_univ_of_card (by simpa using hp_eq)
    subst P
    simp only [Finset.card_univ, Fintype.card_fin, compact_risk_zero]
    refine ⟨fun _ => 0, fun _ => scale m n/(n:ℝ), complete_new_energy_zero hm hn A, ?_⟩
    intro c d
    exact sq_nonneg _

/-- The finite-dimensional squared-residual infimum is attained and equals
the source rational formula; the formula is a conclusion, not a premise. -/
theorem refitRisk_eq_mixedRisk {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (A : Finset (Fin m)) (P : Finset (Fin n)) :
    refitRisk A P = mixedRisk (m:ℝ) (n:ℝ) (A.card:ℝ) (P.card:ℝ) := by
  rcases unit_energy_attained_minimum hm hn A P with ⟨c, d, heq, hlow⟩
  apply IsLeast.csInf_eq
  refine ⟨⟨c, d, heq⟩, ?_⟩
  rintro r ⟨c', d', rfl⟩
  exact hlow c' d'

theorem old_family_orthonormal (m n : ℕ) : Orthonormal ℝ (oldVector (m:=m) (n:=n)) := by
  rw [orthonormal_iff_ite]
  exact old_inner_old

theorem new_family_orthonormal {m n : ℕ} (hm : 0 < m) (hn : 0 < n) :
    Orthonormal ℝ (newVector (m:=m) (n:=n)) := by
  rw [orthonormal_iff_ite]
  exact new_inner_new hm hn

lemma scale_div_eq_sqrt_ratio {m n : ℕ} (hm : 0 < m) (hn : 0 < n) :
    scale m n / (n:ℝ) = Real.sqrt ((m:ℝ)/(n:ℝ)) := by
  have hn0 : (n:ℝ) ≠ 0 := by positivity
  have hs : (scale m n / (n:ℝ))^2 = (m:ℝ)/(n:ℝ) := by
    rw [div_pow, scale_sq]
    field_simp
  have ha : 0 ≤ scale m n / (n:ℝ) := le_of_lt (div_pos (scale_pos hm hn) (by positivity))
  have hb := Real.sqrt_nonneg ((m:ℝ)/(n:ℝ))
  have hc := Real.sq_sqrt (show 0 ≤ (m:ℝ)/(n:ℝ) by positivity)
  nlinarith

theorem target_new_representation {m n : ℕ} (hm : 0 < m) (hn : 0 < n) :
    target m n = Real.sqrt ((m:ℝ)/(n:ℝ)) • ∑ j : Fin n, (newVector j : Ambient m n) := by
  rw [← scale_div_eq_sqrt_ratio hm hn]
  simp only [newVector, ← Finset.smul_sum, smul_smul]
  have hs : scale m n ≠ 0 := ne_of_gt (scale_pos hm hn)
  have he : scale m n / (n:ℝ) * (scale m n)⁻¹ = 1/(n:ℝ) := by field_simp
  rw [he]
  exact target_scaledNew_representation hn

noncomputable def dictionaryFeature {m n : ℕ} : Fin m ⊕ Fin n → Ambient m n :=
  Sum.elim oldVector newVector

def resident {m n : ℕ} (A : Finset (Fin m)) (P : Finset (Fin n)) : Finset (Fin m ⊕ Fin n) :=
  A.disjSum P

theorem resident_card {m n : ℕ} (A : Finset (Fin m)) (P : Finset (Fin n)) :
    (resident A P).card = A.card + P.card := Finset.card_disjSum _ _

theorem every_resident_decomposes {m n : ℕ} (S : Finset (Fin m ⊕ Fin n)) :
    resident S.toLeft S.toRight = S := Finset.toLeft_disjSum_toRight

noncomputable def objective {m n : ℕ} (price : ℝ) (A : Finset (Fin m)) (P : Finset (Fin n)) : ℝ :=
  refitRisk A P + price * ((resident A P).card:ℝ)

theorem objective_eq {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (price : ℝ) (A : Finset (Fin m)) (P : Finset (Fin n)) :
    objective price A P = mixedRisk (m:ℝ) (n:ℝ) (A.card:ℝ) (P.card:ℝ) +
      price * ((A.card:ℝ) + (P.card:ℝ)) := by
  rw [objective, refitRisk_eq_mixedRisk hm hn, resident_card, Nat.cast_add]

theorem old_objective {m n : ℕ} (hm : 0 < m) (hn : 0 < n) (price : ℝ) :
    objective (m:=m) (n:=n) price Finset.univ ∅ = price * (m:ℝ) := by
  rw [objective_eq hm hn]
  simp [old_risk_zero]

theorem compact_objective {m n : ℕ} (hm : 0 < m) (hn : 0 < n) (price : ℝ) :
    objective (m:=m) (n:=n) price ∅ Finset.univ = price * (n:ℝ) := by
  rw [objective_eq hm hn]
  simp [compact_risk_zero]

theorem objective_increment {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (price : ℝ) (A : Finset (Fin m)) (P : Finset (Fin n)) :
    objective price A P - objective (m:=m) (n:=n) price Finset.univ ∅ =
      increment (m:ℝ) (n:ℝ) ((m:ℝ)-(A.card:ℝ)) (P.card:ℝ) price := by
  rw [objective_eq hm hn, old_objective hm hn, mixed_equals_deletion]
  unfold increment
  ring

lemma support_card_lt_of_ne_univ {m : ℕ} {A : Finset (Fin m)} (hA : A ≠ Finset.univ) :
    A.card < m := by
  have hle : A.card ≤ m := by simpa using A.card_le_univ
  have hne : A.card ≠ m := by
    intro he
    exact hA (A.eq_univ_of_card (by simpa using he))
  omega

/-- Every nonempty admissible edit is worse after an actual least-squares refit. -/
theorem strict_admissible_move {m n b : ℕ} (hn : 2 ≤ n) (hmn : n < m) (hbn : b < n)
    {price : ℝ} (hprice : 0 < price) (hupper : price < threshold (m:ℝ) (n:ℝ) (b:ℝ))
    (A : Finset (Fin m)) (P : Finset (Fin n)) (hp : P.card ≤ b)
    (hne : A ≠ Finset.univ ∨ P ≠ ∅) :
    objective (m:=m) (n:=n) price Finset.univ ∅ < objective price A P := by
  have hn0 : 0 < n := by omega
  have hm0 : 0 < m := by omega
  rw [← sub_pos, objective_increment hm0 hn0]
  apply strict_replacement_trap (by exact_mod_cast hn0) (by exact_mod_cast hmn)
    (by exact_mod_cast hbn) (Nat.cast_nonneg _) (by exact_mod_cast hp)
    (sub_nonneg.mpr (support_card_le A)) (by have := Nat.cast_nonneg (α:=ℝ) A.card; linarith)
    ?_ hprice hupper
  rcases hne with hA | hP
  · right
    have ha := support_card_lt_of_ne_univ hA
    exact sub_pos.mpr (by exact_mod_cast ha)
  · left
    exact_mod_cast Finset.card_pos.mpr (Finset.nonempty_iff_ne_empty.mpr hP)

/-- Deleting the entire old family attains the threshold endpoint for any
chosen b new features, rather than merely for a formal count pair. -/
theorem sharp_endpoint_objective {m n b : ℕ} (hn : 2 ≤ n) (hmn : n < m) (hbn : b < n)
    (price : ℝ) (P : Finset (Fin n)) (hP : P.card = b) :
    objective (m:=m) price ∅ P - objective (m:=m) (n:=n) price Finset.univ ∅ =
      (threshold (m:ℝ) (n:ℝ) (b:ℝ)-price)*((m:ℝ)-(b:ℝ)) := by
  have hn0 : 0 < n := by omega
  have hm0 : 0 < m := by omega
  rw [objective_increment hm0 hn0]
  simp only [Finset.card_empty, Nat.cast_zero, sub_zero, hP]
  exact endpoint_increment (by exact_mod_cast hn0) (by exact_mod_cast hmn) (by exact_mod_cast hbn)

theorem endpoint_tie {m n b : ℕ} (hn : 2 ≤ n) (hmn : n < m) (hbn : b < n)
    (P : Finset (Fin n)) (hP : P.card = b) :
    objective (m:=m) (threshold (m:ℝ) (n:ℝ) (b:ℝ)) ∅ P =
      objective (m:=m) (n:=n) (threshold (m:ℝ) (n:ℝ) (b:ℝ)) Finset.univ ∅ := by
  have h := sharp_endpoint_objective hn hmn hbn (threshold (m:ℝ) (n:ℝ) (b:ℝ)) P hP
  simpa using sub_eq_zero.mp (by simpa using h)

theorem endpoint_improvement {m n b : ℕ} (hn : 2 ≤ n) (hmn : n < m) (hbn : b < n)
    {price : ℝ} (hprice : threshold (m:ℝ) (n:ℝ) (b:ℝ) < price)
    (P : Finset (Fin n)) (hP : P.card = b) :
    objective (m:=m) price ∅ P < objective (m:=m) (n:=n) price Finset.univ ∅ := by
  have hb : (b:ℝ) < (m:ℝ) := by exact_mod_cast lt_trans hbn hmn
  have h := sharp_endpoint_objective hn hmn hbn price P hP
  have hneg : (threshold (m:ℝ) (n:ℝ) (b:ℝ)-price)*((m:ℝ)-(b:ℝ)) < 0 :=
    mul_neg_of_neg_of_pos (sub_neg.mpr hprice) (sub_pos.mpr hb)
  linarith

lemma pure_deletion_risk {m n q : ℝ} (hm : 0 < m) (hn : 0 < n) :
    deletionRisk m n q 0 = q := by
  unfold deletionRisk
  field_simp
  ring

theorem pure_deletion_tie_at_one {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (A : Finset (Fin m)) :
    objective (n:=n) 1 A ∅ = objective (m:=m) (n:=n) 1 Finset.univ ∅ := by
  have h := objective_increment hm hn 1 A (∅ : Finset (Fin n))
  simp only [Finset.card_empty, Nat.cast_zero, increment] at h
  rw [pure_deletion_risk (by exact_mod_cast hm) (by exact_mod_cast hn)] at h
  linarith

/-- Strict uniqueness among every resident support of the concrete dictionary. -/
theorem compact_unique_global {m n : ℕ} (hn : 2 ≤ n) (hmn : n < m)
    {price : ℝ} (hprice : 0 < price) (hupper : price < (m:ℝ)/(n:ℝ))
    (A : Finset (Fin m)) (P : Finset (Fin n)) (hother : A ≠ ∅ ∨ P ≠ Finset.univ) :
    objective (m:=m) (n:=n) price ∅ Finset.univ < objective price A P := by
  have hn0 : 0 < n := by omega
  have hm0 : 0 < m := by omega
  rw [compact_objective hm0 hn0, objective_eq hm0 hn0]
  apply unique_global_counts (by exact_mod_cast hn0) (by exact_mod_cast hmn)
    (Nat.cast_nonneg _) (Nat.cast_nonneg _) (support_card_le A) (support_card_le P)
    hprice hupper
  rcases hother with hA | hP
  · left
    have ha : 0 < (A.card:ℝ) := by
      exact_mod_cast Finset.card_pos.mpr (Finset.nonempty_iff_ne_empty.mpr hA)
    exact ne_of_gt ha
  · right
    have hp := support_card_lt_of_ne_univ hP
    exact ne_of_lt (by exact_mod_cast hp)

theorem pure_addition_risk_zero {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (P : Finset (Fin n)) : refitRisk (m:=m) Finset.univ P = 0 := by
  rw [refitRisk_eq_mixedRisk hm hn]
  simp [old_risk_zero]

theorem single_old_deletion_cost {m n : ℕ} (hm : 0 < m) (hn : 0 < n) (i : Fin m) :
    refitRisk (Finset.univ.erase i) (∅ : Finset (Fin n)) = 1 := by
  rw [refitRisk_eq_mixedRisk hm hn, mixed_equals_deletion]
  simp only [Finset.card_empty, Nat.cast_zero]
  rw [pure_deletion_risk (by exact_mod_cast hm) (by exact_mod_cast hn)]
  simp [Finset.card_erase_of_mem (Finset.mem_univ i), Nat.cast_sub (by omega : 1 ≤ m)]

theorem old_compact_objective_ratio {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    {price : ℝ} (hprice : 0 < price) :
    objective (m:=m) (n:=n) price Finset.univ ∅ / objective (m:=m) (n:=n) price ∅ Finset.univ =
      (m:ℝ)/(n:ℝ) := by
  rw [old_objective hm hn, compact_objective hm hn]
  field_simp

lemma scale_gt_one {m n : ℕ} (hn : 2 ≤ n) (hmn : n < m) : 1 < scale m n := by
  have hn' : (2:ℝ) ≤ (n:ℝ) := by exact_mod_cast hn
  have hm' : (3:ℝ) ≤ (m:ℝ) := by exact_mod_cast (show 3 ≤ m by omega)
  have hs := scale_sq m n
  have hnonneg : 0 ≤ scale m n := Real.sqrt_nonneg _
  have hprod : (2:ℝ)*3 ≤ (m:ℝ)*(n:ℝ) := by nlinarith
  nlinarith

lemma old_ne_new {m n : ℕ} (hn : 2 ≤ n) (hmn : n < m) (i : Fin m) (j : Fin n) :
    (oldVector i : Ambient m n) ≠ newVector j := by
  intro he
  have hinner := old_inner_new (m:=m) (n:=n) i j
  rw [← he, old_inner_old] at hinner
  simp only [ite_true] at hinner
  have hs := scale_gt_one hn hmn
  have hz : scale m n ≠ 0 := ne_of_gt (by linarith)
  have hmul := congrArg (fun x : ℝ => x * scale m n) hinner
  simp only [one_mul, inv_mul_cancel₀ hz] at hmul
  linarith

/-- Dictionary indices denote distinct actual unit vectors; counting indices
therefore counts resident features, including zero fitted coefficients. -/
theorem dictionaryFeature_injective {m n : ℕ} (hn : 2 ≤ n) (hmn : n < m) :
    Function.Injective (dictionaryFeature (m:=m) (n:=n)) := by
  have hn0 : 0 < n := by omega
  have hm0 : 0 < m := by omega
  intro a b h
  cases a with
  | inl i =>
    cases b with
    | inl j =>
      exact congrArg Sum.inl ((old_family_orthonormal m n).linearIndependent.injective h)
    | inr j => exact False.elim (old_ne_new hn hmn i j h)
  | inr i =>
    cases b with
    | inl j => exact False.elim (old_ne_new hn hmn j i h.symm)
    | inr j =>
      exact congrArg Sum.inr ((new_family_orthonormal hm0 hn0).linearIndependent.injective h)

theorem dictionary_resident_card {m n : ℕ} (hn : 2 ≤ n) (hmn : n < m)
    (A : Finset (Fin m)) (P : Finset (Fin n)) :
    ((resident A P).map ⟨dictionaryFeature, dictionaryFeature_injective hn hmn⟩).card =
      A.card + P.card := by
  rw [Finset.card_map, resident_card]

/-- The exact threshold is also necessary for strict trapping of all
nonempty moves in the concrete finite dictionary. -/
theorem strict_trap_iff {m n b : ℕ} (hn : 2 ≤ n) (hmn : n < m) (hbn : b < n)
    {price : ℝ} (hprice : 0 < price) :
    (∀ (A : Finset (Fin m)) (P : Finset (Fin n)), P.card ≤ b →
      (A ≠ Finset.univ ∨ P ≠ ∅) →
      objective (m:=m) (n:=n) price Finset.univ ∅ < objective price A P) ↔
      price < threshold (m:ℝ) (n:ℝ) (b:ℝ) := by
  constructor
  · intro hall
    obtain ⟨P, _, hP⟩ := Finset.exists_subset_card_eq
      (s := (Finset.univ : Finset (Fin n))) (n := b) (by simpa using le_of_lt hbn)
    have hempty : (∅ : Finset (Fin m)) ≠ Finset.univ := by
      intro he
      have hc := congrArg Finset.card he
      simp only [Finset.card_empty, Finset.card_univ, Fintype.card_fin] at hc
      omega
    have hpos := hall ∅ P (le_of_eq hP) (Or.inl hempty)
    have hid := sharp_endpoint_objective hn hmn hbn price P hP
    have hmb : 0 < (m:ℝ)-(b:ℝ) := sub_pos.mpr (by exact_mod_cast lt_trans hbn hmn)
    have hp : 0 < (threshold (m:ℝ) (n:ℝ) (b:ℝ)-price)*((m:ℝ)-(b:ℝ)) := by linarith
    have : 0 < threshold (m:ℝ) (n:ℝ) (b:ℝ)-price := (mul_pos_iff_of_pos_right hmb).mp hp
    linarith
  · intro hupper A P hp hne
    exact strict_admissible_move hn hmn hbn hprice hupper A P hp hne

noncomputable def residentEnergy {m n : ℕ} (S : Finset (Fin m ⊕ Fin n))
    (w : Fin m ⊕ Fin n → ℝ) : ℝ :=
  ‖target m n - ∑ k ∈ S, w k • dictionaryFeature k‖ ^ 2

theorem residentEnergy_pair {m n : ℕ} (A : Finset (Fin m)) (P : Finset (Fin n))
    (w : Fin m ⊕ Fin n → ℝ) :
    residentEnergy (resident A P) w =
      unitEnergy A P (fun i => w (Sum.inl i)) (fun j => w (Sum.inr j)) := by
  simp only [residentEnergy, resident, Finset.sum_disjSum, dictionaryFeature,
    Sum.elim_inl, Sum.elim_inr, unitEnergy, unitFit]

theorem residentEnergy_eq {m n : ℕ} (S : Finset (Fin m ⊕ Fin n))
    (w : Fin m ⊕ Fin n → ℝ) :
    residentEnergy S w =
      unitEnergy S.toLeft S.toRight (fun i => w (Sum.inl i)) (fun j => w (Sum.inr j)) := by
  calc
    residentEnergy S w = residentEnergy (resident S.toLeft S.toRight) w := by
      rw [every_resident_decomposes]
    _ = _ := residentEnergy_pair _ _ _

/-- A minimum for an arbitrary resident subset, expressed as its actual sum
of dictionary vectors with one unrestricted signed coefficient function. -/
theorem arbitrary_resident_minimum {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (S : Finset (Fin m ⊕ Fin n)) :
    ∃ w : Fin m ⊕ Fin n → ℝ,
      residentEnergy S w = mixedRisk (m:ℝ) (n:ℝ) (S.toLeft.card:ℝ) (S.toRight.card:ℝ) ∧
      ∀ w' : Fin m ⊕ Fin n → ℝ, residentEnergy S w ≤ residentEnergy S w' := by
  rcases unit_energy_attained_minimum hm hn S.toLeft S.toRight with ⟨c,d,heq,hmin⟩
  refine ⟨Sum.elim c d, ?_, ?_⟩
  · simpa only [residentEnergy_eq, Sum.elim_inl, Sum.elim_inr] using heq
  · intro w
    simp only [residentEnergy_eq, Sum.elim_inl, Sum.elim_inr]
    rw [heq]
    exact hmin _ _

noncomputable def residentObjective {m n : ℕ} (price : ℝ)
    (S : Finset (Fin m ⊕ Fin n)) : ℝ :=
  refitRisk S.toLeft S.toRight + price * (S.card:ℝ)

theorem residentObjective_eq {m n : ℕ} (price : ℝ) (S : Finset (Fin m ⊕ Fin n)) :
    residentObjective price S = objective price S.toLeft S.toRight := by
  unfold residentObjective objective
  rw [every_resident_decomposes]

theorem residentObjective_pair {m n : ℕ} (price : ℝ)
    (A : Finset (Fin m)) (P : Finset (Fin n)) :
    residentObjective price (resident A P) = objective price A P := by
  rw [residentObjective_eq]
  simp only [resident, Finset.toLeft_disjSum, Finset.toRight_disjSum]

theorem arbitrary_resident_strict_trap {m n b : ℕ} (hn : 2 ≤ n) (hmn : n < m) (hbn : b < n)
    {price : ℝ} (hprice : 0 < price) (hupper : price < threshold (m:ℝ) (n:ℝ) (b:ℝ))
    (S : Finset (Fin m ⊕ Fin n)) (hp : S.toRight.card ≤ b)
    (hne : S ≠ resident (Finset.univ : Finset (Fin m)) (∅ : Finset (Fin n))) :
    residentObjective price (resident (Finset.univ : Finset (Fin m)) (∅ : Finset (Fin n))) <
      residentObjective price S := by
  rw [residentObjective_pair, residentObjective_eq]
  apply strict_admissible_move hn hmn hbn hprice hupper _ _ hp
  by_cases ha : S.toLeft = Finset.univ
  · right
    intro hp
    apply hne
    rw [← every_resident_decomposes S, ha, hp]
  · exact Or.inl ha

theorem arbitrary_resident_compact_unique {m n : ℕ} (hn : 2 ≤ n) (hmn : n < m)
    {price : ℝ} (hprice : 0 < price) (hupper : price < (m:ℝ)/(n:ℝ))
    (S : Finset (Fin m ⊕ Fin n))
    (hne : S ≠ resident (∅ : Finset (Fin m)) (Finset.univ : Finset (Fin n))) :
    residentObjective price (resident (∅ : Finset (Fin m)) (Finset.univ : Finset (Fin n))) <
      residentObjective price S := by
  rw [residentObjective_pair, residentObjective_eq]
  apply compact_unique_global hn hmn hprice hupper
  by_cases ha : S.toLeft = ∅
  · right
    intro hp
    apply hne
    rw [← every_resident_decomposes S, ha, hp]
  · exact Or.inl ha

theorem resident_width_ratio {m n : ℕ} :
    ((resident (Finset.univ : Finset (Fin m)) (∅ : Finset (Fin n))).card:ℝ) /
        ((resident (∅ : Finset (Fin m)) (Finset.univ : Finset (Fin n))).card:ℝ) =
      (m:ℝ)/(n:ℝ) := by
  simp [resident_card]

/-- The resident objective is the infimum of the actual squared residuals
plus resident cardinality; no rational risk is part of its definition. -/
theorem residentObjective_eq_infimum {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (price : ℝ) (S : Finset (Fin m ⊕ Fin n)) :
    residentObjective price S =
      sInf {r : ℝ | ∃ w : Fin m ⊕ Fin n → ℝ, residentEnergy S w = r} +
        price * (S.card:ℝ) := by
  rcases arbitrary_resident_minimum hm hn S with ⟨w, heq, hmin⟩
  have hinf : sInf {r : ℝ | ∃ w : Fin m ⊕ Fin n → ℝ, residentEnergy S w = r} =
      mixedRisk (m:ℝ) (n:ℝ) (S.toLeft.card:ℝ) (S.toRight.card:ℝ) := by
    apply IsLeast.csInf_eq
    refine ⟨⟨w, heq⟩, ?_⟩
    rintro r ⟨w', rfl⟩
    rw [← heq]
    exact hmin w'
  rw [residentObjective, refitRisk_eq_mixedRisk hm hn, hinf]

lemma threshold_le_one {m n b : ℕ} (hn : 2 ≤ n) (hmn : n < m) (hbn : b < n) :
    threshold (m:ℝ) (n:ℝ) (b:ℝ) ≤ 1 := by
  have hn0 : 0 < (n:ℝ) := by exact_mod_cast (show 0 < n by omega)
  have hm0 : 0 < (m:ℝ) := by exact_mod_cast (show 0 < m by omega)
  have h := threshold_antitone (m:=(m:ℝ)) (n:=(n:ℝ)) (p:=0) (b:=(b:ℝ)) hn0 (by exact_mod_cast hmn)
    (Nat.cast_nonneg (α:=ℝ) b) (by exact_mod_cast hbn)
  have hz : threshold (m:ℝ) (n:ℝ) 0 = 1 := by
    unfold threshold
    simp only [sub_zero]
    field_simp
  rwa [hz] at h

theorem compact_unique_in_strict_trap {m n b : ℕ}
    (hn : 2 ≤ n) (hmn : n < m) (hbn : b < n)
    {price : ℝ} (hprice : 0 < price) (hupper : price < threshold (m:ℝ) (n:ℝ) (b:ℝ))
    (S : Finset (Fin m ⊕ Fin n))
    (hne : S ≠ resident (∅ : Finset (Fin m)) (Finset.univ : Finset (Fin n))) :
    residentObjective price (resident (∅ : Finset (Fin m)) (Finset.univ : Finset (Fin n))) <
      residentObjective price S := by
  apply arbitrary_resident_compact_unique hn hmn hprice _ S hne
  have hone : (1:ℝ) < (m:ℝ)/(n:ℝ) := by
    apply (lt_div_iff₀ (show 0 < (n:ℝ) by exact_mod_cast (show 0 < n by omega))).2
    simpa using (show (n:ℝ) < (m:ℝ) by exact_mod_cast hmn)
  exact lt_trans (lt_of_lt_of_le hupper (threshold_le_one hn hmn hbn)) hone

/-- Exact iff at the level of all subsets of the injectively indexed dictionary. -/
theorem arbitrary_resident_strict_trap_iff {m n b : ℕ}
    (hn : 2 ≤ n) (hmn : n < m) (hbn : b < n) {price : ℝ} (hprice : 0 < price) :
    (∀ S : Finset (Fin m ⊕ Fin n), S.toRight.card ≤ b →
      S ≠ resident (Finset.univ : Finset (Fin m)) (∅ : Finset (Fin n)) →
      residentObjective price (resident (Finset.univ : Finset (Fin m)) (∅ : Finset (Fin n))) <
        residentObjective price S) ↔ price < threshold (m:ℝ) (n:ℝ) (b:ℝ) := by
  constructor
  · intro hall
    apply (strict_trap_iff hn hmn hbn hprice).mp
    intro A P hp hne
    have hS : resident A P ≠ resident (Finset.univ : Finset (Fin m)) (∅ : Finset (Fin n)) := by
      intro he
      have ha := congrArg Finset.toLeft he
      have hp := congrArg Finset.toRight he
      simp only [resident, Finset.toLeft_disjSum, Finset.toRight_disjSum] at ha hp
      rcases hne with hA | hP
      · exact hA ha
      · exact hP hp
    have h := hall (resident A P) (by simpa [resident] using hp) hS
    simpa only [residentObjective_pair] using h
  · intro hupper S hp hne
    exact arbitrary_resident_strict_trap hn hmn hbn hprice hupper S hp hne

end Project.Structural.Geometry
