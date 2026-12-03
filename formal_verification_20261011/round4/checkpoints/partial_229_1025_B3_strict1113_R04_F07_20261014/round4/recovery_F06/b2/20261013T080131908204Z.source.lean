import Project.FrozenBirthRemainder
import Project.TanhSharpness
import Project.HessianRayleighBridge
import Mathlib.Analysis.InnerProductSpace.PiL2

set_option autoImplicit false
set_option maxHeartbeats 700000

noncomputable section
namespace Project.BirthGeneralRemainder
open scoped BigOperators
open Project.NeuralGradients Project.SoftmaxCurvature Project.FrozenBirthRemainder

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]

/-- The bilinear form of the actual rank-one operator x xᵀ. -/
def rankOneBilinear (x : E) : E →L[ℝ] E →L[ℝ] ℝ :=
  (innerSL ℝ x).smulRight (innerSL ℝ x)

theorem rankOneBilinear_apply (x a b : E) :
    rankOneBilinear x a b = inner ℝ x a * inner ℝ x b := rfl

theorem rankOneBilinear_norm (x : E) : ‖rankOneBilinear x‖ = ‖x‖^2 := by
  rw [rankOneBilinear, ContinuousLinearMap.norm_smulRight_apply,
    innerSL_apply_norm]
  ring

theorem rankOne_operator_norm (x : E) :
    ‖InnerProductSpace.rankOne ℝ x x‖ = ‖x‖^2 := by
  rw [InnerProductSpace.norm_rankOne]
  ring

theorem rankOneBilinear_operator (x a b : E) :
    rankOneBilinear x a b = inner ℝ (InnerProductSpace.rankOne ℝ x x a) b := by
  simp [rankOneBilinear_apply, InnerProductSpace.rankOne_apply, real_inner_smul_left]

/-- A single example's actual softmax CE after its fixed-v tanh birth. -/
def exampleLoss {C : Type*} [Fintype C] (x : E) (z v : C → ℝ) (y : C)
    (u : E) : ℝ := tanhLoss z v y (inner ℝ x u)

theorem exampleLoss_hasFDerivAt {C : Type*} [Fintype C] [DecidableEq C]
    (x u : E) (z v : C → ℝ) (y : C) :
    HasFDerivAt (exampleLoss x z v y)
      (slope z v y (inner ℝ x u) • innerSL ℝ x) u :=
  (tanhLoss_hasDerivAt z v y _).comp_hasFDerivAt u (innerSL ℝ x).hasFDerivAt

theorem exampleLoss_fderiv {C : Type*} [Fintype C] [DecidableEq C]
    (x : E) (z v : C → ℝ) (y : C) :
    fderiv ℝ (exampleLoss x z v y) =
      fun u => slope z v y (inner ℝ x u) • innerSL ℝ x :=
  funext (fun u => (exampleLoss_hasFDerivAt x u z v y).fderiv)

theorem exampleLoss_fderiv_hasFDerivAt {C : Type*} [Fintype C] [DecidableEq C]
    (x u : E) (z v : C → ℝ) (y : C) :
    HasFDerivAt (fderiv ℝ (exampleLoss x z v y))
      (curvature z v y (inner ℝ x u) • rankOneBilinear x) u := by
  rw [exampleLoss_fderiv]
  have hh := ((slope_hasDerivAt z v y _).comp_hasFDerivAt u
    (innerSL ℝ x).hasFDerivAt).smul_const (innerSL ℝ x)
  have he : (curvature z v y (inner ℝ x u) • innerSL ℝ x).smulRight (innerSL ℝ x) =
      curvature z v y (inner ℝ x u) • rankOneBilinear x := by
    ext a b
    simp [rankOneBilinear, mul_assoc]
  exact hh.congr_fderiv he

/-- No restrictions on v: in particular a class-constant outgoing row is allowed. -/
theorem exampleLoss_hessian {C : Type*} [Fintype C] [DecidableEq C]
    (x u : E) (z v : C → ℝ) (y : C) :
    fderiv ℝ (fderiv ℝ (exampleLoss x z v y)) u =
      curvature z v y (inner ℝ x u) • rankOneBilinear x :=
  (exampleLoss_fderiv_hasFDerivAt x u z v y).fderiv

theorem exampleLoss_hessian_apply {C : Type*} [Fintype C] [DecidableEq C]
    (x u a b : E) (z v : C → ℝ) (y : C) :
    fderiv ℝ (fderiv ℝ (exampleLoss x z v y)) u a b =
      curvature z v y (inner ℝ x u) * (inner ℝ x a * inner ℝ x b) := by
  rw [exampleLoss_hessian]
  rfl

theorem exampleLoss_hessian_norm {C : Type*} [Fintype C] [Nonempty C] [DecidableEq C]
    (x u : E) (z v : C → ℝ) (y : C) :
    ‖fderiv ℝ (fderiv ℝ (exampleLoss x z v y)) u‖ ≤
      curvatureConstant (classRange v) * ‖x‖^2 := by
  rw [exampleLoss_hessian]
  calc
    _ ≤ ‖curvature z v y (inner ℝ x u)‖ * ‖rankOneBilinear x‖ :=
      ContinuousLinearMap.opNorm_smul_le _ _
    _ = |curvature z v y (inner ℝ x u)| * ‖x‖^2 := by
      rw [Real.norm_eq_abs, rankOneBilinear_norm]
    _ ≤ _ := mul_le_mul_of_nonneg_right
      (curvature_bound z v y (class_extrema_bounds v) _) (sq_nonneg _)

/-- Averaging is over the actual examples; old logits and v stay fixed. -/
def meanLoss {B C : Type*} [Fintype B] [Fintype C]
    (X : B → E) (Y : B → C) (Z : B → C → ℝ) (v : C → ℝ) (u : E) : ℝ :=
  (Fintype.card B : ℝ)⁻¹ * ∑ b, exampleLoss (X b) (Z b) v (Y b) u

theorem meanLoss_hasFDerivAt {B C : Type*} [Fintype B] [Fintype C] [DecidableEq C]
    (X : B → E) (Y : B → C) (Z : B → C → ℝ) (v : C → ℝ) (u : E) :
    HasFDerivAt (meanLoss X Y Z v)
      ((Fintype.card B : ℝ)⁻¹ • ∑ b, slope (Z b) v (Y b) (inner ℝ (X b) u) • innerSL ℝ (X b)) u := by
  exact (HasFDerivAt.fun_sum (u := Finset.univ)
    (fun b _ => exampleLoss_hasFDerivAt (X b) u (Z b) v (Y b))).const_smul ((Fintype.card B : ℝ)⁻¹)

theorem meanLoss_fderiv {B C : Type*} [Fintype B] [Fintype C] [DecidableEq C]
    (X : B → E) (Y : B → C) (Z : B → C → ℝ) (v : C → ℝ) :
    fderiv ℝ (meanLoss X Y Z v) = fun u =>
      (Fintype.card B : ℝ)⁻¹ • ∑ b, fderiv ℝ (exampleLoss (X b) (Z b) v (Y b)) u := by
  funext u
  rw [(meanLoss_hasFDerivAt X Y Z v u).fderiv]
  simp only [exampleLoss_fderiv]

theorem meanLoss_hessian {B C : Type*} [Fintype B] [Fintype C] [DecidableEq C]
    (X : B → E) (Y : B → C) (Z : B → C → ℝ) (v : C → ℝ) (u : E) :
    fderiv ℝ (fderiv ℝ (meanLoss X Y Z v)) u =
      (Fintype.card B : ℝ)⁻¹ • ∑ b,
        curvature (Z b) v (Y b) (inner ℝ (X b) u) • rankOneBilinear (X b) := by
  rw [meanLoss_fderiv]
  exact ((HasFDerivAt.fun_sum (u := Finset.univ)
    (fun b _ => exampleLoss_fderiv_hasFDerivAt (X b) u (Z b) v (Y b))).const_smul ((Fintype.card B : ℝ)⁻¹)).fderiv

theorem meanLoss_hessian_norm {B C : Type*} [Fintype B] [Nonempty B]
    [Fintype C] [Nonempty C] [DecidableEq C]
    (X : B → E) (Y : B → C) (Z : B → C → ℝ) (v : C → ℝ) (u : E) :
    ‖fderiv ℝ (fderiv ℝ (meanLoss X Y Z v)) u‖ ≤
      ((∑ b, ‖X b‖^2) / Fintype.card B) * curvatureConstant (classRange v) := by
  have hn : (0 : ℝ) ≤ (Fintype.card B : ℝ)⁻¹ := by positivity
  rw [meanLoss_hessian]
  calc
    _ ≤ ‖(Fintype.card B : ℝ)⁻¹‖ * ‖∑ b,
        curvature (Z b) v (Y b) (inner ℝ (X b) u) • rankOneBilinear (X b)‖ :=
      ContinuousLinearMap.opNorm_smul_le _ _
    _ = (Fintype.card B : ℝ)⁻¹ * ‖∑ b,
        curvature (Z b) v (Y b) (inner ℝ (X b) u) • rankOneBilinear (X b)‖ := by
      rw [Real.norm_eq_abs, abs_of_nonneg hn]
    _ ≤ (Fintype.card B : ℝ)⁻¹ * ∑ b,
        ‖curvature (Z b) v (Y b) (inner ℝ (X b) u) • rankOneBilinear (X b)‖ :=
      mul_le_mul_of_nonneg_left (norm_sum_le _ _) hn
    _ ≤ (Fintype.card B : ℝ)⁻¹ * ∑ b, curvatureConstant (classRange v)*‖X b‖^2 := by
      apply mul_le_mul_of_nonneg_left _ hn
      apply Finset.sum_le_sum
      intro b _
      have hb := exampleLoss_hessian_norm (X b) u (Z b) v (Y b)
      rw [exampleLoss_hessian] at hb
      exact hb
    _ = _ := by rw [← Finset.mul_sum]; ring

end Project.BirthGeneralRemainder
