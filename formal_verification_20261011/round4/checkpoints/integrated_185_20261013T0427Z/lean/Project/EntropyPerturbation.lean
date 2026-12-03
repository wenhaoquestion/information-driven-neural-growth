import Project.LogMoment
import Mathlib.Analysis.SpecialFunctions.Log.NegMulLog
import Mathlib.Analysis.Calculus.MeanValue
import Mathlib.Analysis.SpecialFunctions.Sqrt
set_option autoImplicit false

noncomputable section
namespace Project.EntropyPerturbation
open Finset Set Filter
open scoped Topology
variable {I : Type*} [Fintype I]

def energy (μ u : I → ℝ) : ℝ := ∑ i, μ i * (u i)^2

/-- Homogeneous finite entropy, in a form continuous even at the zero vector. -/
def entropy (μ u : I → ℝ) : ℝ :=
  (∑ i, μ i * ((u i)^2 * Real.log ((u i)^2))) -
    energy μ u * Real.log (energy μ u)

def rootEntropy (μ u : I → ℝ) : ℝ := Real.sqrt (entropy μ u)

theorem energy_nonneg (μ u : I → ℝ) (hμ : ∀ i, 0 ≤ μ i) : 0 ≤ energy μ u :=
  Finset.sum_nonneg (fun i _ => mul_nonneg (hμ i) (sq_nonneg (u i)))

theorem energy_pos [Nonempty I] (μ u : I → ℝ)
    (hμ : ∀ i, 0 < μ i) (hu : ∀ i, 0 < u i) : 0 < energy μ u := by
  exact Finset.sum_pos (fun i _ => mul_pos (hμ i) (sq_pos_of_pos (hu i))) Finset.univ_nonempty

theorem continuous_energy (μ : I → ℝ) : Continuous (energy μ) := by
  unfold energy
  exact continuous_finsetSum _ (fun i _ => continuous_const.mul ((continuous_apply i).pow 2))

theorem continuous_entropy (μ : I → ℝ) : Continuous (entropy μ) := by
  unfold entropy
  exact (continuous_finsetSum _ (fun i _ => continuous_const.mul
    (Real.continuous_mul_log.comp ((continuous_apply i).pow 2)))).sub
    (Real.continuous_mul_log.comp (continuous_energy μ))

theorem continuous_rootEntropy (μ : I → ℝ) : Continuous (rootEntropy μ) :=
  Real.continuous_sqrt.comp (continuous_entropy μ)

theorem energy_zero (μ : I → ℝ) : energy μ 0 = 0 := by simp [energy]
theorem entropy_zero (μ : I → ℝ) : entropy μ 0 = 0 := by simp [entropy, energy_zero]
theorem rootEntropy_zero (μ : I → ℝ) : rootEntropy μ 0 = 0 := by
  simp [rootEntropy, entropy_zero]

theorem entropy_normalized (μ u : I → ℝ) (hq : 0 < energy μ u) :
    entropy μ u = ∑ i, μ i * (u i)^2 * Real.log ((u i)^2 / energy μ u) := by
  have hi : ∀ i, (u i)^2 * Real.log ((u i)^2 / energy μ u) =
      (u i)^2 * Real.log ((u i)^2) - (u i)^2 * Real.log (energy μ u) := by
    intro i
    by_cases hz : u i = 0
    · simp [hz]
    · rw [Real.log_div (pow_ne_zero 2 hz) (ne_of_gt hq)]; ring
  simp_rw [mul_assoc, hi, mul_sub]
  rw [Finset.sum_sub_distrib]
  simp_rw [← mul_assoc]
  rw [← Finset.sum_mul]
  simp [entropy, energy, mul_assoc]

theorem normalized_mean (μ u : I → ℝ) (hq : energy μ u ≠ 0) :
    ∑ i, μ i * ((u i)^2 / energy μ u) = 1 := by
  simp_rw [← mul_div_assoc]
  rw [← Finset.sum_div]
  exact div_self hq

theorem entropy_nonneg_of_energy_pos (μ u : I → ℝ)
    (hμ : ∀ i, 0 ≤ μ i) (hsum : ∑ i, μ i = 1) (hq : 0 < energy μ u) :
    0 ≤ entropy μ u := by
  have h := Finset.sum_le_sum (s := Finset.univ) (fun i _ =>
    mul_le_mul_of_nonneg_left
      (Real.self_sub_one_le_mul_log (div_nonneg (sq_nonneg (u i)) (le_of_lt hq))) (hμ i))
  simp_rw [mul_sub, mul_one] at h
  rw [Finset.sum_sub_distrib, normalized_mean μ u (ne_of_gt hq), hsum] at h
  have heq : energy μ u * (∑ i, μ i * ((u i)^2 / energy μ u *
      Real.log ((u i)^2 / energy μ u))) = entropy μ u := by
    rw [entropy_normalized μ u hq, Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro i _
    field_simp [ne_of_gt hq]
  have hp := mul_nonneg (le_of_lt hq) (by linarith :
    0 ≤ ∑ i, μ i * ((u i)^2 / energy μ u * Real.log ((u i)^2 / energy μ u)))
  rwa [heq] at hp

theorem entropy_nonneg (μ u : I → ℝ)
    (hμ : ∀ i, 0 ≤ μ i) (hsum : ∑ i, μ i = 1) : 0 ≤ entropy μ u := by
  rcases (energy_nonneg μ u hμ).eq_or_lt with hq | hq
  · have hz : ∀ i, μ i * (u i)^2 = 0 := by
      have hh : ∑ i, μ i * (u i)^2 = 0 := hq.symm
      exact fun i => (Finset.sum_eq_zero_iff_of_nonneg
        (fun j _ => mul_nonneg (hμ j) (sq_nonneg (u j)))).mp hh i (mem_univ i)
    have he : entropy μ u = 0 := by
      unfold entropy
      rw [← hq]
      simp only [zero_mul, sub_zero]
      apply Finset.sum_eq_zero
      intro i _
      rw [← mul_assoc, hz i, zero_mul]
    rw [he]
  · exact entropy_nonneg_of_energy_pos μ u hμ hsum hq

/-- Weighted logarithmic second moment, derived from the checked scalar inequality. -/
theorem logarithmic_second_moment (μ u : I → ℝ) (γ : ℝ)
    (hγ : 0 < γ) (hγ1 : γ ≤ 1) (hμ : ∀ i, γ ≤ μ i)
    (hsum : ∑ i, μ i = 1) (hq : 0 < energy μ u) :
    (∑ i, μ i * (u i)^2 * (Real.log ((u i)^2 / energy μ u))^2) ≤
      (2 + Real.log (1/γ)) * entropy μ u := by
  have hm : ∀ i, 0 ≤ μ i := fun i => le_trans (le_of_lt hγ) (hμ i)
  have hM : 1 ≤ 1/γ := (le_div_iff₀ hγ).mpr (by simpa)
  have hz : ∀ i, (u i)^2 / energy μ u ≤ 1/γ := by
    intro i
    apply (div_le_div_iff₀ hq hγ).mpr
    have ht : μ i * (u i)^2 ≤ energy μ u :=
      Finset.single_le_sum (fun j _ => mul_nonneg (hm j) (sq_nonneg (u j))) (mem_univ i)
    have hh := mul_le_mul_of_nonneg_right (hμ i) (sq_nonneg (u i))
    nlinarith
  have hi : ∀ i, μ i * (u i)^2 * (Real.log ((u i)^2 / energy μ u))^2 ≤
      (2 + Real.log (1/γ)) *
        (μ i * (u i)^2 * Real.log ((u i)^2 / energy μ u) - μ i * (u i)^2 + μ i * energy μ u) := by
    intro i
    have h := mul_le_mul_of_nonneg_left
      (Project.LogMoment.scalar_logarithmic_moment (1/γ) ((u i)^2 / energy μ u)
        hM (div_nonneg (sq_nonneg (u i)) (le_of_lt hq)) (hz i))
      (mul_nonneg (hm i) (le_of_lt hq))
    convert h using 1 <;> field_simp [ne_of_gt hq]
  have h := Finset.sum_le_sum (s := Finset.univ) (fun i _ => hi i)
  rw [← Finset.mul_sum] at h
  simp_rw [Finset.sum_add_distrib, Finset.sum_sub_distrib] at h
  rw [← Finset.sum_mul, hsum, one_mul, ← entropy_normalized μ u hq] at h
  change _ ≤ (2+Real.log (1/γ)) * (entropy μ u - energy μ u + energy μ u) at h
  simpa only [sub_add_cancel] using h

def logPairing (μ u d : I → ℝ) : ℝ :=
  ∑ i, μ i * u i * Real.log ((u i)^2 / energy μ u) * d i

theorem logPairing_sq_le (μ u d : I → ℝ) (γ : ℝ)
    (hγ : 0 < γ) (hγ1 : γ ≤ 1) (hμ : ∀ i, γ ≤ μ i)
    (hsum : ∑ i, μ i = 1) (hq : 0 < energy μ u) :
    (logPairing μ u d)^2 ≤
      ((2+Real.log (1/γ)) * entropy μ u) * energy μ d := by
  have hm : ∀ i, 0 ≤ μ i := fun i => le_trans (le_of_lt hγ) (hμ i)
  have h := Finset.sum_sq_le_sum_mul_sum_of_sq_le_mul Finset.univ
    (r := fun i => μ i * u i * Real.log ((u i)^2 / energy μ u) * d i)
    (f := fun i => μ i * (u i)^2 * (Real.log ((u i)^2 / energy μ u))^2)
    (g := fun i => μ i * (d i)^2)
    (fun i _ => mul_nonneg (mul_nonneg (hm i) (sq_nonneg (u i))) (sq_nonneg _))
    (fun i _ => mul_nonneg (hm i) (sq_nonneg (d i)))
    (fun i _ => by ring_nf; exact le_refl _)
  exact h.trans (mul_le_mul_of_nonneg_right
    (logarithmic_second_moment μ u γ hγ hγ1 hμ hsum hq) (energy_nonneg μ d hm))

theorem logPairing_regularized_bound (μ u d : I → ℝ) (γ δ : ℝ)
    (hγ : 0 < γ) (hγ1 : γ ≤ 1) (hμ : ∀ i, γ ≤ μ i)
    (hsum : ∑ i, μ i = 1) (hq : 0 < energy μ u) (hδ : 0 < δ) :
    |logPairing μ u d / Real.sqrt (entropy μ u + δ)| ≤
      Real.sqrt (2+Real.log (1/γ)) * Real.sqrt (energy μ d) := by
  have hm : ∀ i, 0 ≤ μ i := fun i => le_trans (le_of_lt hγ) (hμ i)
  have he := entropy_nonneg μ u hm hsum
  have hb := energy_nonneg μ d hm
  have hC : 0 ≤ 2+Real.log (1/γ) := by
    have hl := Real.log_nonneg ((le_div_iff₀ hγ).mpr (by simpa using hγ1) : 1 ≤ 1/γ)
    linarith
  have hs : 0 < Real.sqrt (entropy μ u + δ) := Real.sqrt_pos.mpr (by linarith)
  have hsq := logPairing_sq_le μ u d γ hγ hγ1 hμ hsum hq
  have hupper : (logPairing μ u d)^2 ≤
      (Real.sqrt (2+Real.log (1/γ)) * Real.sqrt (energy μ d) *
        Real.sqrt (entropy μ u + δ))^2 := by
    rw [mul_pow, mul_pow, Real.sq_sqrt hC, Real.sq_sqrt hb, Real.sq_sqrt (by linarith)]
    have hmore := mul_nonneg (mul_nonneg hC hb) (le_of_lt hδ)
    nlinarith
  have habs := abs_le_of_sq_le_sq hupper
    (mul_nonneg (mul_nonneg (Real.sqrt_nonneg _) (Real.sqrt_nonneg _)) (Real.sqrt_nonneg _))
  rw [abs_div, abs_of_pos hs]
  exact (div_le_iff₀ hs).mpr habs

/-- Exact derivative of the finite entropy along an arbitrary differentiable path. -/
theorem hasDerivAt_entropy_path [Nonempty I] (μ : I → ℝ) (w : I → ℝ → ℝ)
    (d : I → ℝ) (t : ℝ) (hμ : ∀ i, 0 < μ i)
    (hw : ∀ i, HasDerivAt (w i) (d i) t) (hpos : ∀ i, 0 < w i t) :
    HasDerivAt (fun s => entropy μ (fun i => w i s))
      (2 * logPairing μ (fun i => w i t) d) t := by
  have hq := energy_pos μ (fun i => w i t) hμ hpos
  have hdq : HasDerivAt (fun s => energy μ (fun i => w i s))
      (2 * ∑ i, μ i * w i t * d i) t := by
    convert! HasDerivAt.fun_sum (u := Finset.univ)
      (fun i _ => ((hw i).pow 2).const_mul (μ i)) using 1
    norm_num only [Nat.cast_ofNat, Nat.reduceSub, pow_one]
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro i _
    ring
  have hds : HasDerivAt (fun s => ∑ i, μ i * ((w i s)^2 * Real.log ((w i s)^2)))
      (∑ i, μ i * ((Real.log ((w i t)^2)+1) * (2*w i t*d i))) t := by
    convert! HasDerivAt.fun_sum (u := Finset.univ) (fun i _ =>
      ((Real.hasDerivAt_mul_log (pow_ne_zero 2 (ne_of_gt (hpos i)))).comp t
        ((hw i).pow 2)).const_mul (μ i)) using 1
    norm_num only [Nat.cast_ofNat, Nat.reduceSub, pow_one]
  have hdl := (Real.hasDerivAt_mul_log (ne_of_gt hq)).comp t hdq
  have hd := hds.sub hdl
  apply hd.congr_deriv
  change (∑ i, μ i * ((Real.log ((w i t)^2)+1) * (2*w i t*d i))) -
    (Real.log (energy μ (fun i => w i t))+1) * (2*∑ i, μ i*w i t*d i) = _
  calc
    _ = ∑ i, (μ i * ((Real.log ((w i t)^2)+1) * (2*w i t*d i)) -
        (Real.log (energy μ (fun i => w i t))+1) * (2*(μ i*w i t*d i))) := by
      simp only [Finset.sum_sub_distrib, Finset.mul_sum]
    _ = 2*logPairing μ (fun i => w i t) d := by
      unfold logPairing
      rw [Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro i _
      rw [Real.log_div (pow_ne_zero 2 (ne_of_gt (hpos i))) (ne_of_gt hq)]
      ring

theorem regularized_lipschitz_positive [Nonempty I] (μ u v : I → ℝ) (γ δ : ℝ)
    (hγ : 0 < γ) (hγ1 : γ ≤ 1) (hμ : ∀ i, γ ≤ μ i)
    (hsum : ∑ i, μ i = 1) (hu : ∀ i, 0 < u i) (hv : ∀ i, 0 < v i)
    (hδ : 0 < δ) :
    |Real.sqrt (entropy μ v + δ) - Real.sqrt (entropy μ u + δ)| ≤
      Real.sqrt (2+Real.log (1/γ)) * Real.sqrt (energy μ (fun i => v i-u i)) := by
  let w : ℝ → I → ℝ := fun t i => u i + t*(v i-u i)
  have hm : ∀ i, 0 < μ i := fun i => lt_of_lt_of_le hγ (hμ i)
  have hp : ∀ t ∈ Icc (0:ℝ) 1, ∀ i, 0 < w t i := by
    intro t ht i
    by_cases ht1 : t = 1
    · simpa [w, ht1] using hv i
    have hh : 0 < 1-t := by rcases ht with ⟨_, ht⟩; have : t < 1 := lt_of_le_of_ne ht ht1; linarith
    have h := add_pos_of_pos_of_nonneg (mul_pos hh (hu i))
      (mul_nonneg ht.1 (le_of_lt (hv i)))
    dsimp [w]
    nlinarith
  have hd : ∀ t ∈ Icc (0:ℝ) 1,
      HasDerivWithinAt (fun s => Real.sqrt (entropy μ (w s)+δ))
        (logPairing μ (w t) (fun i => v i-u i) / Real.sqrt (entropy μ (w t)+δ))
        (Icc (0:ℝ) 1) t := by
    intro t ht
    have hw : ∀ i, HasDerivAt (fun s => w s i) (v i-u i) t := by
      intro i
      simpa [w] using ((hasDerivAt_id t).mul_const (v i-u i)).const_add (u i)
    have he := hasDerivAt_entropy_path μ (fun i s => w s i)
      (fun i => v i-u i) t hm hw (hp t ht)
    have he0 := entropy_nonneg μ (w t) (fun i => le_of_lt (hm i)) hsum
    have hroot := (he.add_const δ).sqrt (ne_of_gt (by linarith : 0 < entropy μ (w t)+δ))
    have hnew : HasDerivAt (fun s => Real.sqrt (entropy μ (w s)+δ))
        (logPairing μ (w t) (fun i => v i-u i) / Real.sqrt (entropy μ (w t)+δ)) t := by
      convert hroot using 1
      ring
    exact hnew.hasDerivWithinAt
  have h := norm_image_sub_le_of_norm_deriv_le_segment_01' hd (fun t ht => by
    rw [Real.norm_eq_abs]
    exact logPairing_regularized_bound μ (w t) (fun i => v i-u i) γ δ hγ hγ1 hμ hsum
      (energy_pos μ (w t) hm (hp t ⟨ht.1,le_of_lt ht.2⟩)) hδ)
  simpa [w, Real.norm_eq_abs] using h

theorem lipschitz_positive [Nonempty I] (μ u v : I → ℝ) (γ : ℝ)
    (hγ : 0 < γ) (hγ1 : γ ≤ 1) (hμ : ∀ i, γ ≤ μ i)
    (hsum : ∑ i, μ i = 1) (hu : ∀ i, 0 < u i) (hv : ∀ i, 0 < v i) :
    |rootEntropy μ v - rootEntropy μ u| ≤
      Real.sqrt (2+Real.log (1/γ)) * Real.sqrt (energy μ (fun i => v i-u i)) := by
  have hc : ContinuousAt (fun δ : ℝ =>
      |Real.sqrt (entropy μ v+δ)-Real.sqrt (entropy μ u+δ)|) 0 := by fun_prop
  have ht := hc.tendsto.mono_left (nhdsWithin_le_nhds : 𝓝[>] (0:ℝ) ≤ 𝓝 0)
  simp only [add_zero] at ht
  apply le_of_tendsto ht
  filter_upwards [self_mem_nhdsWithin] with δ hδ
  exact regularized_lipschitz_positive μ u v γ δ hγ hγ1 hμ hsum hu hv hδ

/-- Full closed-orthant result with any positive lower bound on probability masses. -/
theorem lipschitz_nonnegative_lower_bound [Nonempty I] (μ u v : I → ℝ) (γ : ℝ)
    (hγ : 0 < γ) (hγ1 : γ ≤ 1) (hμ : ∀ i, γ ≤ μ i)
    (hsum : ∑ i, μ i = 1) (hu : ∀ i, 0 ≤ u i) (hv : ∀ i, 0 ≤ v i) :
    |rootEntropy μ v - rootEntropy μ u| ≤
      Real.sqrt (2+Real.log (1/γ)) * Real.sqrt (energy μ (fun i => v i-u i)) := by
  have hc : ContinuousAt (fun ε : ℝ =>
      |rootEntropy μ (fun i => v i+ε)-rootEntropy μ (fun i => u i+ε)|) 0 := by
    apply Continuous.continuousAt
    apply Continuous.abs
    apply Continuous.sub
    · exact (continuous_rootEntropy μ).comp (continuous_pi (fun i => continuous_const.add continuous_id))
    · exact (continuous_rootEntropy μ).comp (continuous_pi (fun i => continuous_const.add continuous_id))
  have ht := hc.tendsto.mono_left (nhdsWithin_le_nhds : 𝓝[>] (0:ℝ) ≤ 𝓝 0)
  simp only [add_zero] at ht
  apply le_of_tendsto ht
  filter_upwards [self_mem_nhdsWithin] with ε hε
  have h := lipschitz_positive μ (fun i => u i+ε) (fun i => v i+ε) γ hγ hγ1 hμ hsum
    (fun i => add_pos_of_nonneg_of_pos (hu i) hε)
    (fun i => add_pos_of_nonneg_of_pos (hv i) hε)
  simpa only [add_sub_add_right_eq_sub] using h

theorem energy_eq_zero_iff (μ u : I → ℝ) (hμ : ∀ i, 0 < μ i) :
    energy μ u = 0 ↔ u = 0 := by
  constructor
  · intro hq
    have hz : ∀ i, μ i * (u i)^2 = 0 := fun i =>
      (Finset.sum_eq_zero_iff_of_nonneg
        (fun j _ => mul_nonneg (le_of_lt (hμ j)) (sq_nonneg (u j)))).mp hq i (mem_univ i)
    funext i
    exact (sq_eq_zero_iff).mp ((mul_eq_zero.mp (hz i)).resolve_left (ne_of_gt (hμ i)))
  · intro hu
    rw [hu, energy_zero]

/-- Equality to the source ratio expression, also when the entire vector is zero. -/
theorem entropy_source_formula (μ u : I → ℝ) (hμ : ∀ i, 0 < μ i) :
    entropy μ u = ∑ i, μ i * (u i)^2 * Real.log ((u i)^2 / energy μ u) := by
  rcases (energy_nonneg μ u (fun i => le_of_lt (hμ i))).eq_or_lt with hq | hq
  · have hu := (energy_eq_zero_iff μ u hμ).mp hq.symm
    simp [hu, entropy_zero]
  · exact entropy_normalized μ u hq

/-- The complete original entropy perturbation lemma, with its exact minimum-mass constant. -/
theorem square_root_entropy_perturbation [Nonempty I] (μ u v : I → ℝ)
    (hμ : ∀ i, 0 < μ i) (hsum : ∑ i, μ i = 1)
    (hu : ∀ i, 0 ≤ u i) (hv : ∀ i, 0 ≤ v i) :
    |rootEntropy μ u - rootEntropy μ v| ≤
      Real.sqrt (2+Real.log (1/(Finset.univ.inf' Finset.univ_nonempty μ))) *
        Real.sqrt (∑ i, μ i * (u i-v i)^2) := by
  classical
  let γ := Finset.univ.inf' Finset.univ_nonempty μ
  have hγ : 0 < γ := (Finset.lt_inf'_iff Finset.univ_nonempty).mpr (fun i _ => hμ i)
  have hγμ : ∀ i, γ ≤ μ i := fun i => Finset.inf'_le μ (mem_univ i)
  obtain ⟨i⟩ := ‹Nonempty I›
  have hi : μ i ≤ 1 := by
    rw [← hsum]
    exact Finset.single_le_sum (fun j _ => le_of_lt (hμ j)) (mem_univ i)
  exact lipschitz_nonnegative_lower_bound μ v u γ hγ ((hγμ i).trans hi) hγμ hsum hv hu

end Project.EntropyPerturbation
