import Project.EntropyPerturbation
import Project.FiniteHierarchy
import Project.GeneralLossCurvature

set_option autoImplicit false

/-!
Finite probability distributions, KL cell distortion and its zero-support
boundary. KL is used on the explicit domain where the second distribution
contains the support of the first. Actual cell centroids satisfy that domain;
no lower bound on posterior probabilities is imposed.
-/
noncomputable section
namespace Project.FiniteKLDistortion
open scoped BigOperators

variable {I Y : Type*} [Fintype Y]

def IsDistribution (P : Y → ℝ) : Prop :=
  (∀ y, 0 ≤ P y) ∧ ∑ y, P y = 1

def Dominates (Q P : Y → ℝ) : Prop := ∀ y, Q y = 0 → P y = 0

def xlog (x : ℝ) : ℝ := x * Real.log x

def kl (P Q : Y → ℝ) : ℝ := ∑ y, P y * Real.log (P y / Q y)

def hellingerSq (P Q : Y → ℝ) : ℝ := ∑ y, (Real.sqrt (P y) - Real.sqrt (Q y))^2

def mass (p : I → ℝ) (S : Finset I) : ℝ := ∑ i ∈ S, p i

def moment (p : I → ℝ) (P : I → Y → ℝ) (S : Finset I) (y : Y) : ℝ :=
  ∑ i ∈ S, p i * P i y

def centroid (p : I → ℝ) (P : I → Y → ℝ) (S : Finset I) (y : Y) : ℝ :=
  moment p P S y / mass p S

def labelDistortion (p : I → ℝ) (P : I → Y → ℝ) (S : Finset I) (y : Y) : ℝ :=
  (∑ i ∈ S, p i * xlog (P i y)) - mass p S * xlog (centroid p P S y)

def cellDistortion (p : I → ℝ) (P : I → Y → ℝ) (S : Finset I) : ℝ :=
  ∑ y, labelDistortion p P S y

lemma scalar_hellinger {z : ℝ} (hz : 0 ≤ z) :
    (Real.sqrt z - 1)^2 ≤ z * Real.log z - z + 1 := by
  by_cases hzero : z = 0
  · simp [hzero]
  have hx : 0 < Real.sqrt z := Real.sqrt_pos.mpr (lt_of_le_of_ne hz (Ne.symm hzero))
  have hs := Real.sq_sqrt hz
  have hl : Real.log z = 2 * Real.log (Real.sqrt z) := by
    conv_lhs => rw [← hs, Real.log_pow]
    norm_num
  have h := Real.self_sub_one_le_mul_log (le_of_lt hx)
  have hp := mul_nonneg (show 0 ≤ 2 * Real.sqrt z by positivity)
    (show 0 ≤ Real.sqrt z * Real.log (Real.sqrt z) - Real.sqrt z + 1 by linarith)
  rw [hl]
  nlinarith [hp]

lemma scalar_kl_hellinger {a b : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) (hdom : b = 0 → a = 0) :
    (Real.sqrt a - Real.sqrt b)^2 ≤ a * Real.log (a / b) - a + b := by
  by_cases hb0 : b = 0
  · simp [hb0, hdom hb0]
  have hbpos : 0 < b := lt_of_le_of_ne hb (Ne.symm hb0)
  have h := mul_le_mul_of_nonneg_left (scalar_hellinger (div_nonneg ha hb)) hb
  have hs : b * (Real.sqrt (a/b)-1)^2 = (Real.sqrt a - Real.sqrt b)^2 := by
    rw [Real.sqrt_div ha]
    have hr : Real.sqrt b ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr hbpos)
    have hsq := Real.sq_sqrt hb
    field_simp
    nlinarith [hsq]
  rw [hs] at h
  have he : b * (a/b * Real.log (a/b) - a/b + 1) = a * Real.log (a/b) - a + b := by
    field_simp
  rwa [he] at h

lemma kl_ge_hellinger (P Q : Y → ℝ) (hP : IsDistribution P) (hQ : IsDistribution Q)
    (hdom : Dominates Q P) : hellingerSq P Q ≤ kl P Q := by
  have h := Finset.sum_le_sum (s:=Finset.univ)
    (fun y _ => scalar_kl_hellinger (hP.1 y) (hQ.1 y) (hdom y))
  simp only [Finset.sum_add_distrib, Finset.sum_sub_distrib, hP.2, hQ.2, sub_add_cancel] at h
  exact h

lemma kl_nonnegative (P Q : Y → ℝ) (hP : IsDistribution P) (hQ : IsDistribution Q)
    (hdom : Dominates Q P) : 0 ≤ kl P Q :=
  (Finset.sum_nonneg (fun y _ => sq_nonneg (Real.sqrt (P y) - Real.sqrt (Q y)))).trans (kl_ge_hellinger P Q hP hQ hdom)

lemma kl_expansion (P Q : Y → ℝ) (hdom : Dominates Q P) :
    kl P Q = ∑ y, (xlog (P y) - P y * Real.log (Q y)) := by
  apply Finset.sum_congr rfl
  intro y _
  by_cases hP : P y = 0
  · simp [hP, xlog]
  · have hQ : Q y ≠ 0 := fun he => hP (hdom y he)
    rw [Real.log_div hP hQ]
    unfold xlog
    ring

lemma mass_pos (p : I → ℝ) (S : Finset I) (hp : ∀ i, 0 < p i) (hS : S.Nonempty) :
    0 < mass p S := Finset.sum_pos (fun i _ => hp i) hS

lemma centroid_nonnegative (p : I → ℝ) (P : I → Y → ℝ) (S : Finset I)
    (hp : ∀ i, 0 < p i) (hP : ∀ i, IsDistribution (P i)) (y : Y) :
    0 ≤ centroid p P S y := by
  apply div_nonneg
  · exact Finset.sum_nonneg (fun i _ => mul_nonneg (hp i).le ((hP i).1 y))
  · exact Finset.sum_nonneg (fun i _ => (hp i).le)

lemma centroid_isDistribution (p : I → ℝ) (P : I → Y → ℝ) (S : Finset I)
    (hp : ∀ i, 0 < p i) (hP : ∀ i, IsDistribution (P i)) (hS : S.Nonempty) :
    IsDistribution (centroid p P S) := by
  refine ⟨centroid_nonnegative p P S hp hP, ?_⟩
  unfold centroid moment
  rw [← Finset.sum_div, Finset.sum_comm]
  simp_rw [← Finset.mul_sum, (hP _).2, mul_one]
  exact div_self (mass_pos p S hp hS).ne'

lemma centroid_dominates_member (p : I → ℝ) (P : I → Y → ℝ) (S : Finset I)
    (hp : ∀ i, 0 < p i) (hP : ∀ i, IsDistribution (P i)) {i : I} (hi : i ∈ S) :
    Dominates (centroid p P S) (P i) := by
  intro y hy
  have hm := mass_pos p S hp ⟨i, hi⟩
  have hmoment : moment p P S y = 0 := (div_eq_zero_iff).mp hy |>.resolve_right hm.ne'
  have ht := (Finset.sum_eq_zero_iff_of_nonneg
    (fun j (_ : j ∈ S) => mul_nonneg (hp j).le ((hP j).1 y))).mp hmoment i hi
  exact (mul_eq_zero.mp ht).resolve_left (hp i).ne'

omit [Fintype Y] in
lemma centroid_dominated (p : I → ℝ) (P : I → Y → ℝ) (S : Finset I)
    (Q : Y → ℝ) (hdom : ∀ i ∈ S, Dominates Q (P i)) :
    Dominates Q (centroid p P S) := by
  intro y hy
  have hz : moment p P S y = 0 := by
    apply Finset.sum_eq_zero
    intro i hi
    rw [hdom i hi y hy, mul_zero]
  simp only [centroid, hz, zero_div]

omit [Fintype Y] in
lemma centroid_mass (p : I → ℝ) (P : I → Y → ℝ) (S : Finset I)
    (hm : mass p S ≠ 0) (y : Y) :
    mass p S * centroid p P S y = moment p P S y := by
  unfold centroid
  field_simp

/-- Exact finite KL centroid decomposition, valid with zero posterior entries. -/
theorem centroid_identity (p : I → ℝ) (P : I → Y → ℝ) (S : Finset I) (Q : Y → ℝ)
    (hp : ∀ i, 0 < p i) (hS : S.Nonempty)
    (hdom : ∀ i ∈ S, Dominates Q (P i)) :
    (∑ i ∈ S, p i * kl (P i) Q) =
      cellDistortion p P S + mass p S * kl (centroid p P S) Q := by
  have hm := (mass_pos p S hp hS).ne'
  have he : ∀ i ∈ S, p i * kl (P i) Q =
      ∑ y, (p i * xlog (P i y) - p i * P i y * Real.log (Q y)) := by
    intro i hi
    rw [kl_expansion _ _ (hdom i hi), Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro y _
    ring
  rw [Finset.sum_congr rfl he, Finset.sum_comm,
    kl_expansion _ _ (centroid_dominated p P S Q hdom)]
  unfold cellDistortion labelDistortion
  rw [Finset.mul_sum, ← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro y _
  rw [Finset.sum_sub_distrib, ← Finset.sum_mul]
  change _ - moment p P S y * Real.log (Q y) = _
  rw [← centroid_mass p P S hm y]
  ring

lemma kl_self (P : Y → ℝ) : kl P P = 0 := by
  apply Finset.sum_eq_zero
  intro y _
  by_cases h : P y = 0 <;> simp [h]

/-- The source cell distortion really is the optimized KL sum. -/
theorem cellDistortion_eq_kl (p : I → ℝ) (P : I → Y → ℝ) (S : Finset I)
    (hp : ∀ i, 0 < p i) (hP : ∀ i, IsDistribution (P i)) :
    cellDistortion p P S = ∑ i ∈ S, p i * kl (P i) (centroid p P S) := by
  by_cases hS : S.Nonempty
  · have h := centroid_identity p P S (centroid p P S) hp hS
      (fun i hi => centroid_dominates_member p P S hp hP hi)
    simpa [kl_self] using h.symm
  · have : S = ∅ := Finset.not_nonempty_iff_eq_empty.mp hS
    subst S
    simp [cellDistortion, labelDistortion, mass]

theorem cellDistortion_nonnegative (p : I → ℝ) (P : I → Y → ℝ) (S : Finset I)
    (hp : ∀ i, 0 < p i) (hP : ∀ i, IsDistribution (P i)) :
    0 ≤ cellDistortion p P S := by
  rw [cellDistortion_eq_kl p P S hp hP]
  apply Finset.sum_nonneg
  intro i hi
  exact mul_nonneg (hp i).le (kl_nonnegative _ _ (hP i)
    (centroid_isDistribution p P S hp hP ⟨i, hi⟩)
    (centroid_dominates_member p P S hp hP hi))

theorem centroid_minimizes (p : I → ℝ) (P : I → Y → ℝ) (S : Finset I) (Q : Y → ℝ)
    (hp : ∀ i, 0 < p i) (hP : ∀ i, IsDistribution (P i)) (hQ : IsDistribution Q)
    (hdom : ∀ i ∈ S, Dominates Q (P i)) :
    cellDistortion p P S ≤ ∑ i ∈ S, p i * kl (P i) Q := by
  by_cases hS : S.Nonempty
  · rw [centroid_identity p P S Q hp hS hdom]
    have h := mul_nonneg (mass_pos p S hp hS).le
      (kl_nonnegative _ _ (centroid_isDistribution p P S hp hP hS) hQ
        (centroid_dominated p P S Q hdom))
    linarith
  · have : S = ∅ := Finset.not_nonempty_iff_eq_empty.mp hS
    subst S
    simp [cellDistortion, labelDistortion, mass]

def normalizedWeights (p : I → ℝ) (S : Finset I) : S → ℝ :=
  fun i => p i.val / mass p S

lemma normalizedWeights_sum (p : I → ℝ) (S : Finset I) (hp : ∀ i, 0 < p i)
    (hS : S.Nonempty) : ∑ i : S, normalizedWeights p S i = 1 := by
  unfold normalizedWeights
  rw [Finset.sum_coe_sort S (fun i => p i / mass p S), ← Finset.sum_div]
  exact div_self (mass_pos p S hp hS).ne'

lemma labelDistortion_eq_entropy (p : I → ℝ) (P : I → Y → ℝ) (S : Finset I)
    (hp : ∀ i, 0 < p i) (hP : ∀ i, IsDistribution (P i)) (hS : S.Nonempty) (y : Y) :
    labelDistortion p P S y = mass p S * Project.EntropyPerturbation.entropy
      (normalizedWeights p S) (fun i : S => Real.sqrt (P i.val y)) := by
  have hm := (mass_pos p S hp hS).ne'
  have he : Project.EntropyPerturbation.energy (normalizedWeights p S)
      (fun i : S => Real.sqrt (P i.val y)) = centroid p P S y := by
    unfold Project.EntropyPerturbation.energy normalizedWeights centroid moment
    rw [Finset.sum_coe_sort S (fun i => p i / mass p S * (Real.sqrt (P i y))^2)]
    simp_rw [Real.sq_sqrt ((hP _).1 y), div_mul_eq_mul_div]
    rw [← Finset.sum_div]
  have hw : mass p S * (∑ i : S, normalizedWeights p S i *
      ((Real.sqrt (P i.val y))^2 * Real.log ((Real.sqrt (P i.val y))^2))) =
      ∑ i ∈ S, p i * xlog (P i y) := by
    rw [Finset.mul_sum]
    unfold normalizedWeights
    rw [Finset.sum_coe_sort S (fun i => mass p S * ((p i / mass p S) * ((Real.sqrt (P i y))^2 * Real.log ((Real.sqrt (P i y))^2))))]
    apply Finset.sum_congr rfl
    intro i _
    rw [Real.sq_sqrt ((hP i).1 y)]
    unfold xlog
    field_simp
  unfold Project.EntropyPerturbation.entropy
  rw [he, mul_sub, hw]
  rfl

lemma labelDistortion_nonnegative (p : I → ℝ) (P : I → Y → ℝ) (S : Finset I)
    (hp : ∀ i, 0 < p i) (hP : ∀ i, IsDistribution (P i)) (y : Y) :
    0 ≤ labelDistortion p P S y := by
  by_cases hS : S.Nonempty
  · rw [labelDistortion_eq_entropy p P S hp hP hS y]
    apply mul_nonneg (mass_pos p S hp hS).le
    exact Project.EntropyPerturbation.entropy_nonneg _ _
      (fun i => div_nonneg (hp i.val).le (mass_pos p S hp hS).le)
      (normalizedWeights_sum p S hp hS)
  · have : S = ∅ := Finset.not_nonempty_iff_eq_empty.mp hS
    subst S
    simp [labelDistortion, mass]

lemma mass_le_one [Fintype I] (p : I → ℝ) (S : Finset I)
    (hp : ∀ i, 0 < p i) (hsum : ∑ i, p i = 1) : mass p S ≤ 1 := by
  have h := Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ S)
    (fun i _ _ => (hp i).le)
  rwa [hsum] at h

lemma normalizedWeights_lower_bound [Fintype I] (p : I → ℝ) (S : Finset I)
    (hp : ∀ i, 0 < p i) (hsum : ∑ i, p i = 1) (hS : S.Nonempty)
    {γ : ℝ} (hγ : 0 ≤ γ) (hpg : ∀ i, γ ≤ p i) (i : S) :
    γ ≤ normalizedWeights p S i := by
  apply (le_div_iff₀ (mass_pos p S hp hS)).mpr
  exact (mul_le_mul_of_nonneg_left (mass_le_one p S hp hsum) hγ).trans (by simpa using hpg i.val)

/-- A label-coordinate version of the source entropy perturbation, on the
actual cell weights. Its hypotheses allow every posterior coordinate to vanish. -/
theorem label_root_perturbation [Fintype I] (p : I → ℝ) (P Q : I → Y → ℝ)
    (S : Finset I) (hp : ∀ i, 0 < p i) (hsum : ∑ i, p i = 1)
    (hP : ∀ i, IsDistribution (P i)) (hQ : ∀ i, IsDistribution (Q i))
    {γ : ℝ} (hγ : 0 < γ) (hγ1 : γ ≤ 1) (hpg : ∀ i, γ ≤ p i) (y : Y) :
    Real.sqrt (labelDistortion p P S y) ≤ Real.sqrt (labelDistortion p Q S y) +
      Real.sqrt ((2+Real.log (1/γ)) *
        (∑ i ∈ S, p i * (Real.sqrt (P i y) - Real.sqrt (Q i y))^2)) := by
  by_cases hS : S.Nonempty
  · have : Nonempty S := ⟨⟨hS.choose, hS.choose_spec⟩⟩
    have hm := mass_pos p S hp hS
    have hC : 0 ≤ 2+Real.log (1/γ) := by
      have h := Real.log_nonneg ((le_div_iff₀ hγ).mpr (by simpa using hγ1) : 1 ≤ 1/γ)
      linarith
    have h := Project.EntropyPerturbation.lipschitz_nonnegative_lower_bound
      (normalizedWeights p S) (fun i : S => Real.sqrt (Q i.val y))
      (fun i : S => Real.sqrt (P i.val y)) γ hγ hγ1
      (normalizedWeights_lower_bound p S hp hsum hS hγ.le hpg)
      (normalizedWeights_sum p S hp hS) (fun _ => Real.sqrt_nonneg _)
      (fun _ => Real.sqrt_nonneg _)
    have hspeed : mass p S * Project.EntropyPerturbation.energy (normalizedWeights p S)
      (fun i : S => Real.sqrt (P i.val y) - Real.sqrt (Q i.val y)) =
        ∑ i ∈ S, p i * (Real.sqrt (P i y) - Real.sqrt (Q i y))^2 := by
      unfold Project.EntropyPerturbation.energy
      rw [Finset.mul_sum]
      unfold normalizedWeights
      rw [Finset.sum_coe_sort S (fun i => mass p S * ((p i / mass p S) * (Real.sqrt (P i y) - Real.sqrt (Q i y))^2))]
      apply Finset.sum_congr rfl
      intro i _
      field_simp
    have hbound := mul_le_mul_of_nonneg_left (le_trans (le_abs_self _) h) (Real.sqrt_nonneg (mass p S))
    rw [labelDistortion_eq_entropy p P S hp hP hS,
      labelDistortion_eq_entropy p Q S hp hQ hS, Real.sqrt_mul hm.le, Real.sqrt_mul hm.le]
    have hroot : Real.sqrt ((2+Real.log (1/γ)) *
      (∑ i ∈ S, p i * (Real.sqrt (P i y) - Real.sqrt (Q i y))^2)) =
        Real.sqrt (mass p S) * (Real.sqrt (2+Real.log (1/γ)) *
          Real.sqrt (Project.EntropyPerturbation.energy (normalizedWeights p S)
            (fun i : S => Real.sqrt (P i.val y) - Real.sqrt (Q i.val y)))) := by
      rw [← hspeed, Real.sqrt_mul hC, Real.sqrt_mul hm.le]
      ring
    rw [hroot]
    unfold Project.EntropyPerturbation.rootEntropy at hbound
    nlinarith
  · have : S = ∅ := Finset.not_nonempty_iff_eq_empty.mp hS
    subst S
    simp [labelDistortion, mass]

lemma root_sum_triangle (a b c : Y → ℝ) (ha : ∀ y, 0 ≤ a y)
    (hb : ∀ y, 0 ≤ b y) (hc : ∀ y, 0 ≤ c y)
    (h : ∀ y, Real.sqrt (a y) ≤ Real.sqrt (b y) + Real.sqrt (c y)) :
    Real.sqrt (∑ y, a y) ≤ Real.sqrt (∑ y, b y) + Real.sqrt (∑ y, c y) := by
  have hp : ∀ y, a y ≤ b y + c y + 2 * (Real.sqrt (b y) * Real.sqrt (c y)) := by
    intro y
    have hh := h y
    have hs1 := Real.sq_sqrt (ha y)
    have hs2 := Real.sq_sqrt (hb y)
    have hs3 := Real.sq_sqrt (hc y)
    have hz1 := Real.sqrt_nonneg (a y)
    have hz2 := Real.sqrt_nonneg (b y)
    have hz3 := Real.sqrt_nonneg (c y)
    nlinarith
  have hs := Finset.sum_le_sum (s:=Finset.univ) (fun y _ => hp y)
  simp only [Finset.sum_add_distrib, ← Finset.mul_sum] at hs
  have hcs := Real.sum_sqrt_mul_sqrt_le Finset.univ hb hc
  have hsb := Real.sq_sqrt (Finset.sum_nonneg (s:=Finset.univ) (fun y _ => hb y))
  have hsc := Real.sq_sqrt (Finset.sum_nonneg (s:=Finset.univ) (fun y _ => hc y))
  apply (Real.sqrt_le_left (by positivity)).mpr
  nlinarith

/-- Perturbation of a whole genuine cell, aggregated across all label coordinates. -/
theorem cell_root_perturbation [Fintype I] (p : I → ℝ) (P Q : I → Y → ℝ)
    (S : Finset I) (hp : ∀ i, 0 < p i) (hsum : ∑ i, p i = 1)
    (hP : ∀ i, IsDistribution (P i)) (hQ : ∀ i, IsDistribution (Q i))
    {γ : ℝ} (hγ : 0 < γ) (hγ1 : γ ≤ 1) (hpg : ∀ i, γ ≤ p i) :
    Real.sqrt (cellDistortion p P S) ≤ Real.sqrt (cellDistortion p Q S) +
      Real.sqrt ((2+Real.log (1/γ)) * (∑ i ∈ S, p i * hellingerSq (P i) (Q i))) := by
  have hC : 0 ≤ 2+Real.log (1/γ) := by
    have h := Real.log_nonneg ((le_div_iff₀ hγ).mpr (by simpa using hγ1) : 1 ≤ 1/γ)
    linarith
  have h := root_sum_triangle (labelDistortion p P S) (labelDistortion p Q S)
    (fun y => (2+Real.log (1/γ)) *
      (∑ i ∈ S, p i * (Real.sqrt (P i y) - Real.sqrt (Q i y))^2))
    (labelDistortion_nonnegative p P S hp hP) (labelDistortion_nonnegative p Q S hp hQ)
    (fun y => mul_nonneg hC (Finset.sum_nonneg (fun i _ => mul_nonneg (hp i).le (sq_nonneg _))))
    (label_root_perturbation p P Q S hp hsum hP hQ hγ hγ1 hpg)
  have he : (∑ y, (2+Real.log (1/γ)) *
      (∑ i ∈ S, p i * (Real.sqrt (P i y) - Real.sqrt (Q i y))^2)) =
      (2+Real.log (1/γ)) * (∑ i ∈ S, p i * hellingerSq (P i) (Q i)) := by
    rw [← Finset.mul_sum, Finset.sum_comm]
    simp only [hellingerSq, Finset.mul_sum]
  rwa [he] at h

lemma hellinger_self (P : Y → ℝ) : hellingerSq P P = 0 := by simp [hellingerSq]

lemma cellDistortion_empty (p : I → ℝ) (P : I → Y → ℝ) :
    cellDistortion p P ∅ = 0 := by simp [cellDistortion, labelDistortion, mass]

lemma cellDistortion_singleton [DecidableEq I] (p : I → ℝ) (P : I → Y → ℝ) (i : I)
    (hp : ∀ i, 0 < p i) : cellDistortion p P {i} = 0 := by
  have hc : centroid p P {i} = P i := by
    funext y
    simp only [centroid, moment, mass, Finset.sum_singleton]
    field_simp [(hp i).ne']
  simp [cellDistortion, labelDistortion, mass, hc]

/-- Removing source atoms from a cell cannot increase its optimized distortion. -/
theorem cellDistortion_mono {p : I → ℝ} {P : I → Y → ℝ}
    (hp : ∀ i, 0 < p i) (hP : ∀ i, IsDistribution (P i))
    {S T : Finset I} (hST : S ⊆ T) : cellDistortion p P S ≤ cellDistortion p P T := by
  by_cases hT : T.Nonempty
  · have hc := centroid_isDistribution p P T hp hP hT
    calc
      cellDistortion p P S ≤ ∑ i ∈ S, p i * kl (P i) (centroid p P T) :=
        centroid_minimizes p P S _ hp hP hc (fun i hi => centroid_dominates_member p P T hp hP (hST hi))
      _ ≤ ∑ i ∈ T, p i * kl (P i) (centroid p P T) :=
        Finset.sum_le_sum_of_subset_of_nonneg hST (fun i hi _ =>
          mul_nonneg (hp i).le (kl_nonnegative _ _ (hP i) hc (centroid_dominates_member p P T hp hP hi)))
      _ = cellDistortion p P T := (cellDistortion_eq_kl p P T hp hP).symm
  · have ht : T = ∅ := Finset.not_nonempty_iff_eq_empty.mp hT
    have hs : S = ∅ := Finset.subset_empty.mp (ht ▸ hST)
    simp [ht, hs]

def replacePosterior [DecidableEq I] (P : I → Y → ℝ) (i j : I) : I → Y → ℝ :=
  fun k => if k = i then P j else P k

omit [Fintype Y] in
lemma replacePosterior_at [DecidableEq I] (P : I → Y → ℝ) (i j : I) :
    replacePosterior P i j i = P j := by simp [replacePosterior]

omit [Fintype Y] in
lemma replacePosterior_ne [DecidableEq I] (P : I → Y → ℝ) (i j k : I) (hki : k ≠ i) :
    replacePosterior P i j k = P k := by simp [replacePosterior, hki]

lemma replacePosterior_isDistribution [DecidableEq I] (P : I → Y → ℝ)
    (hP : ∀ i, IsDistribution (P i)) (i j : I) (k : I) :
    IsDistribution (replacePosterior P i j k) := by
  unfold replacePosterior
  split_ifs <;> exact hP _

/-- The exact one-coordinate artificial-cell perturbation used by the source proof. -/
theorem replacement_root_perturbation [Fintype I] [DecidableEq I]
    (p : I → ℝ) (P : I → Y → ℝ) (S : Finset I) (i j : I) (hi : i ∈ S)
    (hp : ∀ i, 0 < p i) (hsum : ∑ i, p i = 1) (hP : ∀ i, IsDistribution (P i))
    {γ : ℝ} (hγ : 0 < γ) (hγ1 : γ ≤ 1) (hpg : ∀ i, γ ≤ p i) :
    Real.sqrt (cellDistortion p P S) ≤
      Real.sqrt (cellDistortion p (replacePosterior P i j) S) +
        Real.sqrt ((2+Real.log (1/γ)) * p i * hellingerSq (P i) (P j)) := by
  have h := cell_root_perturbation p P (replacePosterior P i j) S hp hsum hP
    (replacePosterior_isDistribution P hP i j) hγ hγ1 hpg
  have he : (∑ k ∈ S, p k * hellingerSq (P k) (replacePosterior P i j k)) =
      p i * hellingerSq (P i) (P j) := by
    rw [Finset.sum_eq_single i]
    · simp [replacePosterior]
    · intro k _ hki
      simp [replacePosterior, hki, hellinger_self]
    · exact fun hnot => False.elim (hnot hi)
  simpa only [he, mul_assoc] using h

lemma weighted_square_lower_bound {a b x y z : ℝ} (ha : 0 < a) (hb : 0 < b) :
    a*b/(a+b)*(x-y)^2 ≤ a*(x-z)^2+b*(y-z)^2 := by
  have hab : a+b ≠ 0 := ne_of_gt (add_pos ha hb)
  have he : a*(x-z)^2+b*(y-z)^2 - a*b/(a+b)*(x-y)^2 =
      (a*(x-z)+b*(y-z))^2/(a+b) := by field_simp; ring
  have hn : 0 ≤ (a*(x-z)+b*(y-z))^2/(a+b) := div_nonneg (sq_nonneg _) (add_pos ha hb).le
  linarith

/-- The actual two-atom KL merge cost dominates weighted squared Hellinger distance. -/
theorem pair_hellinger_lower_bound [DecidableEq I] (p : I → ℝ) (P : I → Y → ℝ)
    (hp : ∀ i, 0 < p i) (hP : ∀ i, IsDistribution (P i)) (i j : I) (hij : i ≠ j) :
    p i * p j / (p i + p j) * hellingerSq (P i) (P j) ≤ cellDistortion p P {i,j} := by
  let Q := centroid p P {i,j}
  have hQ := centroid_isDistribution p P {i,j} hp hP (by simp)
  have hi := kl_ge_hellinger (P i) Q (hP i) hQ
    (centroid_dominates_member p P {i,j} hp hP (by simp))
  have hj := kl_ge_hellinger (P j) Q (hP j) hQ
    (centroid_dominates_member p P {i,j} hp hP (by simp))
  have hs := Finset.sum_le_sum (s:=Finset.univ) (fun y _ =>
    weighted_square_lower_bound (x:=Real.sqrt (P i y)) (y:=Real.sqrt (P j y))
      (z:=Real.sqrt (Q y)) (hp i) (hp j))
  simp only [Finset.sum_add_distrib, ← Finset.mul_sum] at hs
  change p i * p j / (p i + p j) * hellingerSq (P i) (P j) ≤
    p i * hellingerSq (P i) Q + p j * hellingerSq (P j) Q at hs
  have h1 := mul_le_mul_of_nonneg_left hi (hp i).le
  have h2 := mul_le_mul_of_nonneg_left hj (hp j).le
  rw [cellDistortion_eq_kl p P {i,j} hp hP]
  simp only [Finset.sum_pair hij]
  exact hs.trans (add_le_add h1 h2)

theorem smaller_weight_hellinger_bound [DecidableEq I] (p : I → ℝ) (P : I → Y → ℝ)
    (hp : ∀ i, 0 < p i) (hP : ∀ i, IsDistribution (P i)) (i j : I)
    (hij : i ≠ j) (hijmass : p i ≤ p j) :
    p i * hellingerSq (P i) (P j) ≤ 2 * cellDistortion p P {i,j} := by
  have h := pair_hellinger_lower_bound p P hp hP i j hij
  have hc : p i ≤ 2 * (p i * p j / (p i + p j)) := by
    rw [← mul_div_assoc]
    apply (le_div_iff₀ (add_pos (hp i) (hp j))).mpr
    nlinarith [mul_nonneg (hp i).le (sub_nonneg.mpr hijmass)]
  have hH : 0 ≤ hellingerSq (P i) (P j) := Finset.sum_nonneg (fun y _ => sq_nonneg _)
  have hmul := mul_le_mul_of_nonneg_right hc hH
  linarith

/-- The artificial cell is bounded by evaluating its KL objective at the
original centroid, with the duplicated posterior carrying at most twice its mass. -/
theorem artificial_cell_bound [DecidableEq I] (p : I → ℝ) (P : I → Y → ℝ)
    (T : Finset I) (i j : I) (hi : i ∉ T) (hj : j ∈ T)
    (hp : ∀ i, 0 < p i) (hP : ∀ i, IsDistribution (P i)) (hijmass : p i ≤ p j) :
    cellDistortion p (replacePosterior P i j) (insert i T) ≤ 2 * cellDistortion p P T := by
  let Q := centroid p P T
  have hQ : IsDistribution Q := centroid_isDistribution p P T hp hP ⟨j, hj⟩
  have hdom : ∀ k ∈ insert i T, Dominates Q (replacePosterior P i j k) := by
    intro k hk
    by_cases hki : k = i
    · subst k
      rw [replacePosterior_at]
      exact centroid_dominates_member p P T hp hP hj
    · have hkT : k ∈ T := (Finset.mem_insert.mp hk).resolve_left hki
      rw [replacePosterior_ne P i j k hki]
      exact centroid_dominates_member p P T hp hP hkT
  have hmin := centroid_minimizes p (replacePosterior P i j) (insert i T) Q hp
    (replacePosterior_isDistribution P hP i j) hQ hdom
  have he : (∑ k ∈ insert i T, p k * kl (replacePosterior P i j k) Q) =
      p i * kl (P j) Q + cellDistortion p P T := by
    rw [Finset.sum_insert hi, cellDistortion_eq_kl p P T hp hP]
    rw [replacePosterior_at]
    congr 1
    apply Finset.sum_congr rfl
    intro k hk
    have hki : k ≠ i := fun he => hi (he ▸ hk)
    rw [replacePosterior_ne P i j k hki]
  have hkl := kl_nonnegative (P j) Q (hP j) hQ (centroid_dominates_member p P T hp hP hj)
  have hs : p j * kl (P j) Q ≤ cellDistortion p P T := by
    rw [cellDistortion_eq_kl p P T hp hP]
    exact Finset.single_le_sum (fun k hk => mul_nonneg (hp k).le
      (kl_nonnegative _ _ (hP k) hQ (centroid_dominates_member p P T hp hP hk))) hj
  have hmass := mul_le_mul_of_nonneg_right hijmass hkl
  rw [he] at hmin
  linarith

/-- Regrouping bound for the actual enlarged cell. -/
theorem enlarged_cell_bound [Fintype I] [DecidableEq I]
    (p : I → ℝ) (P : I → Y → ℝ) (T : Finset I) (i j : I)
    (hi : i ∉ T) (hj : j ∈ T) (hp : ∀ i, 0 < p i) (hsum : ∑ i, p i = 1)
    (hP : ∀ i, IsDistribution (P i)) (hijmass : p i ≤ p j)
    {γ : ℝ} (hγ : 0 < γ) (hγ1 : γ ≤ 1) (hpg : ∀ i, γ ≤ p i) :
    cellDistortion p P (insert i T) ≤
      (Real.sqrt (2 * cellDistortion p P T) +
        Real.sqrt (2 * (2+Real.log (1/γ)) * cellDistortion p P {i,j}))^2 := by
  have hij : i ≠ j := fun he => hi (he ▸ hj)
  have hC : 0 ≤ 2+Real.log (1/γ) := by
    have h := Real.log_nonneg ((le_div_iff₀ hγ).mpr (by simpa using hγ1) : 1 ≤ 1/γ)
    linarith
  have hroot := replacement_root_perturbation p P (insert i T) i j (Finset.mem_insert_self _ _)
    hp hsum hP hγ hγ1 hpg
  have ha := Real.sqrt_le_sqrt (artificial_cell_bound p P T i j hi hj hp hP hijmass)
  have hb := Real.sqrt_le_sqrt (mul_le_mul_of_nonneg_left
    (smaller_weight_hellinger_bound p P hp hP i j hij hijmass) hC)
  have hs := Real.sq_sqrt (cellDistortion_nonnegative p P (insert i T) hp hP)
  have hz := Real.sqrt_nonneg (cellDistortion p P (insert i T))
  have ht : Real.sqrt (cellDistortion p P (insert i T)) ≤
      Real.sqrt (2 * cellDistortion p P T) +
        Real.sqrt (2 * (2+Real.log (1/γ)) * cellDistortion p P {i,j}) := by
    have hb' : Real.sqrt ((2+Real.log (1/γ))*p i*hellingerSq (P i) (P j)) ≤
        Real.sqrt (2*(2+Real.log (1/γ))*cellDistortion p P {i,j}) := by
      simpa only [mul_assoc, mul_left_comm, mul_comm] using hb
    exact hroot.trans (add_le_add ha hb')
  nlinarith

end Project.FiniteKLDistortion
