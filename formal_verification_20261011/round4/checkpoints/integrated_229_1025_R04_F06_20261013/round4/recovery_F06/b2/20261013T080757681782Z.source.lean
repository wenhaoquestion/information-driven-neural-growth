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

theorem meanLoss_hessian_norm {B A C : Type*} [Fintype B] [Nonempty B] [Fintype A]
    [Fintype C] [Nonempty C] [DecidableEq C]
    (X : B → EuclideanSpace ℝ A) (Y : B → C) (Z : B → C → ℝ) (v : C → ℝ) (u : EuclideanSpace ℝ A) :
    ‖fderiv ℝ (fderiv ℝ (meanLoss X Y Z v)) u‖ ≤
      ((∑ b, ‖X b‖^2) / Fintype.card B) * curvatureConstant (classRange v) := by
  have hn : (0 : ℝ) ≤ (Fintype.card B : ℝ)⁻¹ := by positivity
  rw [meanLoss_hessian]
  calc
    _ ≤ ‖(Fintype.card B : ℝ)⁻¹‖ * ‖∑ b,
        curvature (Z b) v (Y b) (inner ℝ (X b) u) • rankOneBilinear (X b)‖ :=
      by
        exact ContinuousLinearMap.opNorm_smul_le _ _
    _ = (Fintype.card B : ℝ)⁻¹ * ‖∑ b,
        curvature (Z b) v (Y b) (inner ℝ (X b) u) • rankOneBilinear (X b)‖ := by
      rw [Real.norm_eq_abs, abs_of_nonneg hn]
    _ ≤ (Fintype.card B : ℝ)⁻¹ * ∑ b,
        ‖curvature (Z b) v (Y b) (inner ℝ (X b) u) • rankOneBilinear (X b)‖ :=
      by
        have hsum := norm_sum_le Finset.univ (fun b : B =>
          curvature (Z b) v (Y b) (inner ℝ (X b) u) • rankOneBilinear (X b))
        exact mul_le_mul_of_nonneg_left hsum hn
    _ ≤ (Fintype.card B : ℝ)⁻¹ * ∑ b, curvatureConstant (classRange v)*‖X b‖^2 := by
      apply mul_le_mul_of_nonneg_left _ hn
      apply Finset.sum_le_sum
      intro b _
      have hb := exampleLoss_hessian_norm (X b) u (Z b) v (Y b)
      rw [exampleLoss_hessian] at hb
      exact hb
    _ = _ := by
      rw [← Finset.mul_sum]
      ring

/-- The Euclidean coordinates are exactly the original incoming vector, including bias. -/
def euclideanLoss {B A C : Type*} [Fintype B] [Fintype A] [Fintype C]
    (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ) (v : C → ℝ)
    (u : EuclideanSpace ℝ A) : ℝ :=
  Project.FrozenBirthLoss.loss X Y Z (fun _ : Unit => fun a => u a) (fun _ : Unit => v)

theorem euclideanLoss_eq_mean {B A C : Type*} [Fintype B] [Fintype A] [Fintype C]
    (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ) (v : C → ℝ) :
    euclideanLoss X Y Z v = meanLoss (fun b => WithLp.toLp 2 (X b)) Y Z v := by
  funext u
  unfold euclideanLoss
  rw [← loss_eq_frozen]
  unfold meanLoss loss exampleLoss
  simp only [PiLp.inner_apply, RCLike.inner_apply, conj_trivial, preAct]
  simp only [mul_comm, div_eq_mul_inv]

theorem frozenLoss_hessian_norm {B A C : Type*} [Fintype B] [Nonempty B]
    [Fintype A] [Fintype C] [Nonempty C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ) (v : C → ℝ)
    (u : EuclideanSpace ℝ A) :
    ‖fderiv ℝ (fderiv ℝ (euclideanLoss X Y Z v)) u‖ ≤
      inputMoment X * curvatureConstant (classRange v) := by
  rw [euclideanLoss_eq_mean]
  have hh := meanLoss_hessian_norm (fun b => WithLp.toLp 2 (X b)) Y Z v u
  simpa only [EuclideanSpace.real_norm_sq_eq, PiLp.toLp_apply, inputMoment] using hh

/-- The entire B2 endpoint, with actual frozen logits, arbitrary outgoing v,
all augmented coordinates, and every nonnegative first-step size. -/
theorem newborn_adam_full_B2 {B A C : Type*} [Fintype B] [Nonempty B]
    [Fintype A] [Fintype C] [Nonempty C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ) (v : C → ℝ)
    (ε α η : ℝ) (_hε : 0 < ε) (_hα : 0 < α) (_hη : 0 ≤ η) :
    let g := incoming X Y Z v
    let ψ := fun a => Project.BirthStep.phi (ε/α) (g a)
    let H := inputMoment X * curvatureConstant (classRange v)
    (∀ u : EuclideanSpace ℝ A, ‖fderiv ℝ (fderiv ℝ (euclideanLoss X Y Z v)) u‖ ≤ H) ∧
    |Project.FrozenBirthLoss.loss X Y Z (fun _ : Unit => fun a => -η*ψ a) (fun _ : Unit => v) -
      Project.FrozenBirthLoss.loss X Y Z (fun _ : Unit => fun _ => 0) (fun _ : Unit => v) +
      η*Project.BirthStep.score (ε/α) g| ≤ H/2*η^2*(∑ a, (ψ a)^2) := by
  dsimp only
  exact ⟨frozenLoss_hessian_norm X Y Z v,
    Project.FrozenBirthRemainder.newborn_adam_remainder X Y Z v ε α η⟩

end Project.BirthGeneralRemainder

#check @Project.BirthGeneralRemainder.rankOneBilinear
#print axioms Project.BirthGeneralRemainder.rankOneBilinear
#check @Project.BirthGeneralRemainder.rankOneBilinear_apply
#print axioms Project.BirthGeneralRemainder.rankOneBilinear_apply
#check @Project.BirthGeneralRemainder.rankOneBilinear_norm
#print axioms Project.BirthGeneralRemainder.rankOneBilinear_norm
#check @Project.BirthGeneralRemainder.rankOne_operator_norm
#print axioms Project.BirthGeneralRemainder.rankOne_operator_norm
#check @Project.BirthGeneralRemainder.rankOneBilinear_operator
#print axioms Project.BirthGeneralRemainder.rankOneBilinear_operator
#check @Project.BirthGeneralRemainder.exampleLoss
#print axioms Project.BirthGeneralRemainder.exampleLoss
#check @Project.BirthGeneralRemainder.exampleLoss_hasFDerivAt
#print axioms Project.BirthGeneralRemainder.exampleLoss_hasFDerivAt
#check @Project.BirthGeneralRemainder.exampleLoss_fderiv
#print axioms Project.BirthGeneralRemainder.exampleLoss_fderiv
#check @Project.BirthGeneralRemainder.exampleLoss_fderiv_hasFDerivAt
#print axioms Project.BirthGeneralRemainder.exampleLoss_fderiv_hasFDerivAt
#check @Project.BirthGeneralRemainder.exampleLoss_hessian
#print axioms Project.BirthGeneralRemainder.exampleLoss_hessian
#check @Project.BirthGeneralRemainder.exampleLoss_hessian_apply
#print axioms Project.BirthGeneralRemainder.exampleLoss_hessian_apply
#check @Project.BirthGeneralRemainder.exampleLoss_hessian_norm
#print axioms Project.BirthGeneralRemainder.exampleLoss_hessian_norm
#check @Project.BirthGeneralRemainder.meanLoss
#print axioms Project.BirthGeneralRemainder.meanLoss
#check @Project.BirthGeneralRemainder.meanLoss_hasFDerivAt
#print axioms Project.BirthGeneralRemainder.meanLoss_hasFDerivAt
#check @Project.BirthGeneralRemainder.meanLoss_fderiv
#print axioms Project.BirthGeneralRemainder.meanLoss_fderiv
#check @Project.BirthGeneralRemainder.meanLoss_hessian
#print axioms Project.BirthGeneralRemainder.meanLoss_hessian
#check @Project.BirthGeneralRemainder.meanLoss_hessian_norm
#print axioms Project.BirthGeneralRemainder.meanLoss_hessian_norm
#check @Project.BirthGeneralRemainder.euclideanLoss
#print axioms Project.BirthGeneralRemainder.euclideanLoss
#check @Project.BirthGeneralRemainder.euclideanLoss_eq_mean
#print axioms Project.BirthGeneralRemainder.euclideanLoss_eq_mean
#check @Project.BirthGeneralRemainder.frozenLoss_hessian_norm
#print axioms Project.BirthGeneralRemainder.frozenLoss_hessian_norm
#check @Project.BirthGeneralRemainder.newborn_adam_full_B2
#print axioms Project.BirthGeneralRemainder.newborn_adam_full_B2
