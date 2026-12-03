import Mathlib.Analysis.Convex.Jensen
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Tactic
set_option autoImplicit false

/-! Distribution-free finite algebra used by the hierarchy and pilot arguments.
These declarations do not assert the unresolved entropy perturbation or degree bounds. -/
namespace Project.FiniteHierarchy
open Finset
variable {I : Type*} [Fintype I]

/-- A positive finite probability mixture has an atom no larger than its mean bound. -/
theorem exists_le_of_weighted_le [Nonempty I] (w f : I → ℝ) (b : ℝ)
    (hw : ∀ i, 0 ≤ w i) (hsum : ∑ i, w i = 1)
    (hb : ∑ i, w i * f i ≤ b) : ∃ i, f i ≤ b := by
  by_contra h
  push Not at h
  have hpos : ∃ i, 0 < w i := by
    by_contra hh
    push Not at hh
    have : ∀ i, w i = 0 := fun i => le_antisymm (hh i) (hw i)
    simp [this] at hsum
  obtain ⟨i, hi⟩ := hpos
  have hlt : ∑ j, w j * b < ∑ j, w j * f j := by
    apply Finset.sum_lt_sum
    · intro j _; exact mul_le_mul_of_nonneg_left (le_of_lt (h j)) (hw j)
    · exact ⟨i, mem_univ i, mul_lt_mul_of_pos_left (h i) hi⟩
  rw [← Finset.sum_mul, hsum, one_mul] at hlt
  linarith

/-- The deterministic table selection step for any finite number of capacities. -/
theorem simultaneous_rounding [Nonempty I] {K : Type*} [Fintype K] [Nonempty K]
    (w : I → ℝ) (cost : I → K → ℝ) (R : ℝ)
    (hw : ∀ i, 0 ≤ w i) (hsum : ∑ i, w i = 1)
    (hcost : ∀ i k, 0 ≤ cost i k)
    (hmean : ∀ k, ∑ i, w i * cost i k ≤ R) :
    ∃ i, ∀ k, cost i k ≤ Fintype.card K * R := by
  have htotal : ∑ i, w i * (∑ k, cost i k) ≤ Fintype.card K * R := by
    simp_rw [Finset.mul_sum]
    rw [Finset.sum_comm]
    calc
      ∑ k, ∑ i, w i * cost i k ≤ ∑ _k : K, R := Finset.sum_le_sum (fun k _ => hmean k)
      _ = Fintype.card K * R := by simp
  obtain ⟨i, hi⟩ := exists_le_of_weighted_le w (fun i => ∑ k, cost i k)
    (Fintype.card K * R) hw hsum htotal
  refine ⟨i, fun k => (Finset.single_le_sum (fun j _ => hcost i j) (mem_univ k)).trans hi⟩

/-- Finite convex risk is nonnegative above its centroid. -/
theorem jensen_gap_nonnegative (w x : I → ℝ) (φ : ℝ → ℝ) (S : Set ℝ)
    (hw : ∀ i, 0 ≤ w i) (hsum : ∑ i, w i = 1)
    (hx : ∀ i, x i ∈ S) (hφ : ConvexOn ℝ S φ) :
    0 ≤ (∑ i, w i * φ (x i)) - φ (∑ i, w i * x i) := by
  have h := hφ.map_sum_le (t := Finset.univ) (w := w) (p := x)
    (fun i _ => hw i) hsum (fun i _ => hx i)
  simp only [smul_eq_mul] at h
  linarith

/-- Exact Bregman-centroid decomposition. Derivative interpretation is optional
for this identity; differentiability and convexity enter in the analytic claims. -/
theorem bregman_centroid_identity (w x : I → ℝ) (φ dφ : ℝ → ℝ) (a : ℝ)
    (hsum : ∑ i, w i = 1) :
    (∑ i, w i * (φ (x i) - φ a - dφ a * (x i - a))) =
    (∑ i, w i * φ (x i)) - φ (∑ i, w i * x i) +
      (φ (∑ i, w i * x i) - φ a - dφ a * ((∑ i, w i * x i) - a)) := by
  simp_rw [mul_sub, Finset.sum_sub_distrib]
  simp_rw [← Finset.sum_mul, hsum, one_mul]
  have hid : ∑ i, w i * (dφ a * x i) = dφ a * ∑ i, w i * x i := by
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro i _
    ring
  rw [hid]
  ring

/-- Exact two-cluster weighted-square merge cost, including unequal weights. -/
theorem quadratic_merge_identity (p q x y : ℝ) (hpq : p+q ≠ 0) :
    p*x^2+q*y^2-(p+q)*((p*x+q*y)/(p+q))^2 = p*q/(p+q)*(x-y)^2 := by
  field_simp
  ring

/-- Adding a common nonnegative irreducible risk preserves a factor at least one. -/
theorem baseline_transfer (D A B K : ℝ) (hD : D ≤ K*A) (hB : 0 ≤ B) (hK : 1 ≤ K) :
    B+D ≤ K*(B+A) := by nlinarith

/-- Sharp algebraic balancing used in the source-mass upper bound. -/
theorem source_mass_balance (u C : ℝ) (hu : 0 < u) (hC : 0 ≤ C) :
    min u (4+4*C/u) ≤ 2+2*Real.sqrt (1+C) := by
  have hs0 := Real.sqrt_nonneg (1+C)
  have hs2 := Real.sq_sqrt (show 0 ≤ 1+C by linarith)
  by_cases h : u ≤ 2+2*Real.sqrt (1+C)
  · exact (min_le_left _ _).trans h
  · have hgt : 2+2*Real.sqrt (1+C) < u := lt_of_not_ge h
    have ha : 0 ≤ 2*Real.sqrt (1+C)-2 := by
      have : 1 ≤ Real.sqrt (1+C) := by nlinarith
      linarith
    have hb := mul_le_mul_of_nonneg_left (le_of_lt hgt) ha
    have hd : 4+4*C/u ≤ 2+2*Real.sqrt (1+C) := by
      apply (mul_le_mul_iff_left₀ hu).mp
      have he : (4+4*C/u)*u = 4*u+4*C := by field_simp
      rw [he]
      nlinarith
    exact (min_le_right _ _).trans hd

end Project.FiniteHierarchy
