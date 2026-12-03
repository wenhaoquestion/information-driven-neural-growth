import Mathlib.Analysis.InnerProductSpace.Rayleigh
import Mathlib.Analysis.InnerProductSpace.Dual
import Mathlib.Analysis.Calculus.FDeriv.Symmetric
import Mathlib.Analysis.Calculus.Deriv.Mul

set_option autoImplicit false

noncomputable section
namespace Project.HessianRayleighBridge

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]

lemma hasDerivAt_affine_line (x v : E) (t : ℝ) :
    HasDerivAt (fun s : ℝ => x+s • v) v t := by
  simpa using ((hasDerivAt_id t).smul_const v).const_add x

/-- The scalar second derivative of an actual affine-line restriction is
the diagonal of the actual second Fréchet derivative. -/
theorem second_deriv_affine_line (f : E → ℝ) (hf : ContDiff ℝ 2 f) (x v : E) :
    deriv (deriv (fun t : ℝ => f (x+t • v))) 0 = fderiv ℝ (fderiv ℝ f) x v v := by
  have hdiff : Differentiable ℝ f := hf.differentiable (by norm_num)
  have hfirst (t : ℝ) : HasDerivAt (fun s : ℝ => f (x+s • v))
      (fderiv ℝ f (x+t • v) v) t := by
    simpa only [Function.comp_def] using
      (hdiff (x+t • v)).hasFDerivAt.comp_hasDerivAt t (hasDerivAt_affine_line x v t)
  have he : deriv (fun t : ℝ => f (x+t • v)) =
      fun t : ℝ => fderiv ℝ f (x+t • v) v := funext (fun t => (hfirst t).deriv)
  rw [he]
  have hcont : ContDiff ℝ 1 (fderiv ℝ f) := hf.fderiv_right (by norm_num)
  have hdiff' := hcont.differentiable (by norm_num)
  have hsecond : HasDerivAt (fun t : ℝ => fderiv ℝ f (x+t • v))
      (fderiv ℝ (fderiv ℝ f) x v) 0 := by
    have hh := (hdiff' (x+(0:ℝ) • v)).hasFDerivAt.comp_hasDerivAt 0
      (hasDerivAt_affine_line x v 0)
    simpa only [Function.comp_def,zero_smul,add_zero] using hh
  have hh := hsecond.clm_apply (hasDerivAt_const (0:ℝ) v)
  simpa only [map_zero,add_zero] using hh.deriv

variable [CompleteSpace E]

/-- A symmetric real bilinear form has the exact Rayleigh-quotient operator
bound. There is no dimension factor or loss from polarization. -/
theorem symmetric_bilinear_norm_le (B : E →L[ℝ] E →L[ℝ] ℝ) {H : ℝ} (hH : 0 ≤ H)
    (hsymm : ∀ v w : E,B v w = B w v)
    (hdiag : ∀ v : E,|B v v| ≤ H*‖v‖^2) : ‖B‖ ≤ H := by
  let T := InnerProductSpace.continuousLinearMapOfBilin B
  have hnorm : ‖T‖ = ‖B‖ := by
    dsimp [T,InnerProductSpace.continuousLinearMapOfBilin]
    exact (InnerProductSpace.toDual ℝ E).symm.toLinearIsometry.norm_toContinuousLinearMap_comp
  have hinner (v w : E) : inner ℝ (T v) w = B v w :=
    InnerProductSpace.continuousLinearMapOfBilin_apply B v w
  have hs : T.IsSymmetric := by
    intro v w
    calc
      inner ℝ (T v) w = B v w := hinner v w
      _ = B w v := hsymm v w
      _ = inner ℝ (T w) v := (hinner w v).symm
      _ = inner ℝ v (T w) := real_inner_comm _ _
  rw [← hnorm,T.norm_eq_iSup_rayleighQuotient hs]
  apply ciSup_le
  intro v
  by_cases hv : v = 0
  · subst v
    simpa using hH
  · have hvnorm : 0 < ‖v‖^2 := sq_pos_of_pos (norm_pos_iff.mpr hv)
    change |inner ℝ (T v) v/‖v‖^2| ≤ H
    rw [hinner,abs_div,abs_sq]
    exact (div_le_iff₀ hvnorm).mpr (hdiag v)

/-- A C² function's genuine Hessian norm is controlled by its genuine
one-dimensional second derivatives along every direction at the point. -/
theorem hessian_norm_le_of_directional_second (f : E → ℝ) (hf : ContDiff ℝ 2 f)
    (x : E) {H : ℝ} (hH : 0 ≤ H)
    (hbound : ∀ v : E,|deriv (deriv (fun t : ℝ => f (x+t • v))) 0| ≤ H*‖v‖^2) :
    ‖fderiv ℝ (fderiv ℝ f) x‖ ≤ H := by
  apply symmetric_bilinear_norm_le _ hH
  · exact (hf.contDiffAt.isSymmSndFDerivAt (by simp)).eq
  · intro v
    rw [← second_deriv_affine_line f hf x v]
    exact hbound v

theorem hessian_norm_bound_on (f : E → ℝ) (hf : ContDiff ℝ 2 f)
    (S : Set E) {H : ℝ} (hH : 0 ≤ H)
    (hbound : ∀ x ∈ S,∀ v : E,
      |deriv (deriv (fun t : ℝ => f (x+t • v))) 0| ≤ H*‖v‖^2) :
    ∀ x ∈ S,‖fderiv ℝ (fderiv ℝ f) x‖ ≤ H :=
  fun x hx => hessian_norm_le_of_directional_second f hf x hH (hbound x hx)

end Project.HessianRayleighBridge
