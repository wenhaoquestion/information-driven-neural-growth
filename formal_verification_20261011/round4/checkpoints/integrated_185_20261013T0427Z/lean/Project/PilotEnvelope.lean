import Mathlib.Analysis.Complex.Exponential
import Mathlib.Data.Finset.Lattice.Fold
import Mathlib.Tactic
set_option autoImplicit false

namespace Project.PilotEnvelope
open Finset

noncomputable def finiteMin {I : Type*} [Fintype I] [Nonempty I] (f : I → ℝ) : ℝ :=
  Finset.univ.inf' Finset.univ_nonempty f
noncomputable def finiteMax {I : Type*} [Fintype I] [Nonempty I] (f : I → ℝ) : ℝ :=
  Finset.univ.sup' Finset.univ_nonempty f

variable {I J : Type*} [Fintype I] [Nonempty I] [Fintype J] [Nonempty J]

theorem finiteMin_mono (f g : I → ℝ) (h : ∀ i, f i ≤ g i) : finiteMin f ≤ finiteMin g := by
  exact Finset.inf'_mono_fun (fun i _ => h i)

theorem finiteMax_mono (f g : I → ℝ) (h : ∀ i, f i ≤ g i) : finiteMax f ≤ finiteMax g := by
  exact Finset.sup'_mono_fun (fun i _ => h i)

/-- All contrasts share one event; optimizing them introduces no additional
logical coverage event. Probabilistic coverage is a separate dependency. -/
theorem minmax_enclosure (lo value hi : I → J → ℝ)
    (hl : ∀ i j, lo i j ≤ value i j) (hu : ∀ i j, value i j ≤ hi i j) :
    finiteMin (fun i => finiteMax (lo i)) ≤ finiteMin (fun i => finiteMax (value i)) ∧
    finiteMin (fun i => finiteMax (value i)) ≤ finiteMin (fun i => finiteMax (hi i)) := by
  exact ⟨finiteMin_mono _ _ (fun i => finiteMax_mono _ _ (hl i)),
    finiteMin_mono _ _ (fun i => finiteMax_mono _ _ (hu i))⟩

theorem finiteMax_translate (f : I → ℝ) (c : ℝ) :
    finiteMax (fun i => f i+c) = finiteMax f+c := by
  apply le_antisymm
  · apply Finset.sup'_le
    intro i _
    have h : f i ≤ finiteMax f := Finset.le_sup' f (mem_univ i)
    linarith
  · have h : finiteMax f ≤ finiteMax (fun i => f i+c)-c := by
      apply Finset.sup'_le
      intro i _
      have := Finset.le_sup' (fun i => f i+c) (mem_univ i)
      change f i+c ≤ finiteMax (fun i => f i+c) at this
      linarith
    linarith

theorem finiteMin_translate (f : I → ℝ) (c : ℝ) :
    finiteMin (fun i => f i+c) = finiteMin f+c := by
  apply le_antisymm
  · have h : finiteMin (fun i => f i+c)-c ≤ finiteMin f := by
      apply Finset.le_inf'
      intro i _
      have := Finset.inf'_le (fun i => f i+c) (mem_univ i)
      change finiteMin (fun i => f i+c) ≤ f i+c at this
      linarith
    linarith
  · apply Finset.le_inf'
    intro i _
    have h : finiteMin f ≤ f i := Finset.inf'_le f (mem_univ i)
    linarith

/-- Uniform contrast perturbations remain uniform after the actual finite
minimum-over-hierarchies, maximum-over-comparisons program. -/
theorem minmax_lipschitz (f g : I → J → ℝ) (ε : ℝ)
    (h : ∀ i j, |f i j-g i j| ≤ ε) :
    |finiteMin (fun i => finiteMax (f i))-finiteMin (fun i => finiteMax (g i))| ≤ ε := by
  have hfg : ∀ i j, f i j ≤ g i j+ε := by
    intro i j; have := (abs_le.mp (h i j)).2; linarith
  have hgf : ∀ i j, g i j ≤ f i j+ε := by
    intro i j; have := (abs_le.mp (h i j)).1; linarith
  have h1 := finiteMin_mono _ _ (fun i => finiteMax_mono _ _ (hfg i))
  have h2 := finiteMin_mono _ _ (fun i => finiteMax_mono _ _ (hgf i))
  simp_rw [finiteMax_translate, finiteMin_translate] at h1 h2
  exact abs_le.mpr ⟨by linarith, by linarith⟩

/-- Rejection of a true null implies failure of the common lower enclosure. -/
theorem rejection_requires_coverage_failure (L Δ τ : ℝ) (hnull : Δ ≤ τ)
    (hreject : τ < L) : ¬L ≤ Δ := by linarith

/-- This implication applies to the implemented moving-center lower endpoint,
not merely an infimum of the scientific target on a reference rectangle. -/
theorem moving_center_power_transfer (reference actual τ : ℝ)
    (hactual : reference ≤ actual) (hreference : τ < reference) : τ < actual :=
  hreference.trans_le hactual

/-- Exact analytic bridge from a rational Taylor sum to exp; kernel arithmetic
is used rather than native evaluation. -/
theorem coverage_exponential_constant : (160 : ℝ) < Real.exp (1269/250) := by
  have h := Real.sum_le_exp_of_nonneg (show (0 : ℝ) ≤ 1269/250 by norm_num) 25
  have hsum : (160 : ℝ) < ∑ i ∈ Finset.range 25, (1269/250 : ℝ)^i / (Nat.factorial i : ℝ) := by
    norm_num [Finset.sum_range_succ, Nat.factorial]
  exact hsum.trans_le h

theorem count_exponential_constant : (40 : ℝ) < Real.exp (3689/1000) := by
  have h := Real.sum_le_exp_of_nonneg (show (0 : ℝ) ≤ 3689/1000 by norm_num) 25
  have hsum : (40 : ℝ) < ∑ i ∈ Finset.range 25, (3689/1000 : ℝ)^i / (Nat.factorial i : ℝ) := by
    norm_num [Finset.sum_range_succ, Nat.factorial]
  exact hsum.trans_le h

theorem label_exponential_constant : (80 : ℝ) < Real.exp (4383/1000) := by
  have h := Real.sum_le_exp_of_nonneg (show (0 : ℝ) ≤ 4383/1000 by norm_num) 25
  have hsum : (80 : ℝ) < ∑ i ∈ Finset.range 25, (4383/1000 : ℝ)^i / (Nat.factorial i : ℝ) := by
    norm_num [Finset.sum_range_succ, Nat.factorial]
  exact hsum.trans_le h

/-- The four-state, two-tail error allocation appearing in the pilot. -/
theorem coverage_error_constant : 8*Real.exp (-(1269/250 : ℝ)) < 1/20 := by
  rw [Real.exp_neg]
  have h := coverage_exponential_constant
  have hp := Real.exp_pos (1269/250 : ℝ)
  have he : 8*(Real.exp (1269/250 : ℝ))⁻¹ = 8/Real.exp (1269/250 : ℝ) := by ring
  rw [he]
  apply (div_lt_iff₀ hp).mpr
  linarith

end Project.PilotEnvelope
