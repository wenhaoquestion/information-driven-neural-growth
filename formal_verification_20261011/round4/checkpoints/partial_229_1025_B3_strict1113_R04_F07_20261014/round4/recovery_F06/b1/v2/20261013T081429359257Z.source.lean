import Project.BirthStep
import Project.FrozenBirthLoss
import Mathlib.Analysis.InnerProductSpace.Rayleigh
import Mathlib.Analysis.InnerProductSpace.PiL2

set_option autoImplicit false
set_option maxHeartbeats 600000

noncomputable section
namespace Project.BirthSGDSpectral
open scoped BigOperators InnerProductSpace
open Project.BirthStep Project.NeuralGradients

section Spectral
variable {E F : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
  [FiniteDimensional ℝ E] [NormedAddCommGroup F] [InnerProductSpace ℝ F]
  [FiniteDimensional ℝ F]

/-- The greatest Rayleigh value of the actual Gram operator M* M. -/
def topSquared (M : E →ₗ[ℝ] F) : ℝ :=
  ⨆ v : {v : E // v ≠ 0}, ‖M v‖^2 / ‖(v : E)‖^2

lemma gram_inner (M : E →ₗ[ℝ] F) (v : E) :
    inner ℝ ((M.adjoint ∘ₗ M) v) v = ‖M v‖^2 := by
  rw [LinearMap.comp_apply, M.adjoint_inner_left, real_inner_self_eq_norm_sq]

omit [FiniteDimensional ℝ F] in
lemma quotient_bddAbove (M : E →ₗ[ℝ] F) :
    BddAbove (Set.range (fun v : {v : E // v ≠ 0} => ‖M v‖^2 / ‖(v : E)‖^2)) := by
  refine ⟨‖M.toContinuousLinearMap‖^2, ?_⟩
  rintro _ ⟨v, rfl⟩
  apply (div_le_iff₀ (sq_pos_of_pos (norm_pos_iff.mpr v.property))).mpr
  have h := M.toContinuousLinearMap.le_opNorm v
  change ‖M v‖ ≤ ‖M.toContinuousLinearMap‖ * ‖(v : E)‖ at h
  calc
    ‖M v‖^2 ≤ (‖M.toContinuousLinearMap‖ * ‖(v : E)‖)^2 := sq_le_sq₀ (norm_nonneg _) (by positivity) |>.mpr h
    _ = _ := mul_pow _ _ _

omit [FiniteDimensional ℝ F] in
theorem coefficient_le_top (M : E →ₗ[ℝ] F) (v : E) :
    ‖M v‖^2 ≤ topSquared M * ‖v‖^2 := by
  by_cases hv : v = 0
  · simp [hv]
  · have h := le_ciSup (quotient_bddAbove M) (⟨v,hv⟩ : {v : E // v ≠ 0})
    exact (div_le_iff₀ (sq_pos_of_pos (norm_pos_iff.mpr hv))).mp h

/-- The bound is an actual eigenvalue, rather than an assumed norm bound. -/
theorem top_is_eigenvalue [Nontrivial E] (M : E →ₗ[ℝ] F) :
    Module.End.HasEigenvalue (M.adjoint ∘ₗ M) (topSquared M) := by
  have h := M.isSymmetric_adjoint_comp_self.hasEigenvalue_iSup_of_finiteDimensional
  simpa only [topSquared, gram_inner, RCLike.re_to_real, RCLike.ofReal_real_eq_id, id_eq] using h

/-- Every actual Gram eigenvalue is at most the attained greatest one. -/
theorem eigenvalue_le_top (M : E →ₗ[ℝ] F) (eigenval : ℝ)
    (heigen : Module.End.HasEigenvalue (M.adjoint ∘ₗ M) eigenval) : eigenval ≤ topSquared M := by
  obtain ⟨v, hv⟩ := heigen.exists_hasEigenvector
  have he : (M.adjoint ∘ₗ M) v = eigenval • v := Module.End.mem_eigenspace_iff.mp hv.1
  have hi := gram_inner M v
  rw [he, real_inner_smul_left, real_inner_self_eq_norm_sq] at hi
  have hb := coefficient_le_top M v
  have hp : 0 < ‖v‖^2 := sq_pos_of_pos (norm_pos_iff.mpr hv.2)
  nlinarith

/-- Any unit top right singular direction attains the exact fixed-radius
maximum.  The singular-direction condition is the Gram eigen-equation. -/
theorem top_direction_maximizes (M : E →ₗ[ℝ] F) (q : E)
    (hq : ‖q‖ = 1) (he : (M.adjoint ∘ₗ M) q = topSquared M • q)
    (r : ℝ) :
    ‖M (r • q)‖^2 = topSquared M * r^2 ∧
    ∀ v : E, ‖v‖ = |r| → ‖M v‖^2 ≤ ‖M (r • q)‖^2 := by
  have hi := gram_inner M q
  rw [he, real_inner_smul_left, real_inner_self_eq_norm_sq, hq] at hi
  have hval : ‖M (r • q)‖^2 = topSquared M * r^2 := by
    rw [map_smul, norm_smul, Real.norm_eq_abs, mul_pow, sq_abs]
    nlinarith
  refine ⟨hval, ?_⟩
  intro v hv
  rw [hval]
  simpa only [hv, sq_abs] using coefficient_le_top M v

/-- A unit top right singular direction exists, including for the zero map. -/
theorem exists_top_direction [Nontrivial E] (M : E →ₗ[ℝ] F) :
    ∃ q : E, ‖q‖ = 1 ∧ (M.adjoint ∘ₗ M) q = topSquared M • q := by
  obtain ⟨v, hv⟩ := (top_is_eigenvalue M).exists_hasEigenvector
  have hn : ‖v‖ ≠ 0 := norm_ne_zero_iff.mpr hv.2
  refine ⟨‖v‖⁻¹ • v, ?_, ?_⟩
  · simp [norm_smul, hn]
  · rw [map_smul, Module.End.mem_eigenspace_iff.mp hv.1]
    exact smul_comm _ _ _
end Spectral

section Model
variable {B A J K C : Type*} [Fintype B] [Nonempty B]
  [Fintype A] [Fintype J] [Fintype K] [Fintype C] [DecidableEq C]

/-- The actual frozen-old CE derivative under an unclipped or scalar-clipped
newborn SGD step, for every finite newborn block. -/
theorem newborn_sgd_derivative
    (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ) (V : J → C → ℝ)
    (c : C → ℝ) (v : K → C → ℝ) (α : ℝ) :
    HasDerivAt (fun η => batchLoss X Y
      (appendU u (fun j a => -η * (α * incoming (residualMoment X Y u V c) v j a)))
      (appendV V v) c)
      (-α * (∑ j, ∑ a, (incoming (residualMoment X Y u V c) v j a)^2)) 0 := by
  convert block_path_hasDerivAt X Y u V c v
    (fun j a => α * incoming (residualMoment X Y u V c) v j a) using 1
  rw [neg_mul]
  congr 1
  simp only [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro j _
  apply Finset.sum_congr rfl
  intro a _
  ring
end Model

section MatrixBridge
variable {A C : Type*} [Fintype A] [Fintype C] [DecidableEq C]

def coefficient (M : Matrix A C ℝ) (v : C → ℝ) : ℝ :=
  ∑ a, (∑ k, M a k * v k)^2

/-- The coordinate incoming-gradient objective is exactly the Euclidean
squared norm of the matrix linear map, with no rescaling. -/
theorem coefficient_eq_norm (M : Matrix A C ℝ) (v : EuclideanSpace ℝ C) :
    coefficient M v = ‖M.toEuclideanLin v‖^2 := by
  rw [EuclideanSpace.real_norm_sq_eq]
  rfl

/-- The adjoint Gram operator is precisely the source matrix transpose times M. -/
theorem gram_eq_transpose [DecidableEq A] (M : Matrix A C ℝ) :
    M.toEuclideanLin.adjoint ∘ₗ M.toEuclideanLin =
      (M.transpose * M).toEuclideanLin := by
  rw [← Matrix.toEuclideanLin_conjTranspose_eq_adjoint]
  simpa only [Matrix.conjTranspose_eq_transpose_of_trivial] using
    (Matrix.toLpLin_mul 2 2 2 M.conjTranspose M).symm

/-- Arbitrary top singular directions, not just a chosen maximizing witness,
solve the fixed Euclidean norm problem for the exact coordinate objective. -/
theorem matrix_top_direction_maximizes (M : Matrix A C ℝ)
    (q : EuclideanSpace ℝ C) (hq : ‖q‖ = 1)
    (he : (M.toEuclideanLin.adjoint ∘ₗ M.toEuclideanLin) q =
      topSquared M.toEuclideanLin • q) (r : ℝ) :
    coefficient M (r • q : EuclideanSpace ℝ C) = topSquared M.toEuclideanLin * r^2 ∧
    ∀ v : EuclideanSpace ℝ C, ‖v‖ = |r| →
      coefficient M v ≤ coefficient M (r • q : EuclideanSpace ℝ C) := by
  simpa only [coefficient_eq_norm] using top_direction_maximizes M.toEuclideanLin q hq he r
end MatrixBridge

section SourceBridge
variable {B A J C : Type*} [Fintype B] [Nonempty B]
  [Fintype A] [Fintype J] [Fintype C] [DecidableEq C]

/-- Single-neuron SGD uses the actual mean-CE newborn gradient; this is not
an abstract quadratic objective substituted for the loss. -/
theorem single_newborn_sgd_derivative
    (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ) (V : J → C → ℝ)
    (c : C → ℝ) (v : C → ℝ) (α : ℝ) :
    HasDerivAt (fun η => batchLoss X Y
      (appendU u (fun (_ : Unit) a => -η * (α * ∑ k, residualMoment X Y u V c a k * v k)))
      (appendV V (fun _ : Unit => v)) c)
      (-α * coefficient (residualMoment X Y u V c) v) 0 := by
  simpa only [incoming, coefficient, Fintype.sum_unique] using
    newborn_sgd_derivative X Y u V c (fun _ : Unit => v) α

/-- Full original SGD comparison: existence of a unit top right singular
vector of the actual augmented residual moment, the genuine CE derivative
at every fixed outgoing radius, and domination of every feasible direction.
The incoming index A may include the hidden bias coordinate as in the source. -/
theorem source_sgd_spectral_maximum [Nonempty C]
    (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ) (V : J → C → ℝ)
    (c : C → ℝ) (r : ℝ) :
    let M : Matrix A C ℝ := residualMoment X Y u V c
    ∃ q : EuclideanSpace ℝ C, ‖q‖ = 1 ∧
      (M.toEuclideanLin.adjoint ∘ₗ M.toEuclideanLin) q = topSquared M.toEuclideanLin • q ∧
      HasDerivAt (fun η => batchLoss X Y
        (appendU u (fun (_ : Unit) a => -η * (∑ k, M a k * (r • q) k)))
        (appendV V (fun _ : Unit => (r • q))) c)
        (-(topSquared M.toEuclideanLin * r^2)) 0 ∧
      ∀ v : EuclideanSpace ℝ C, ‖v‖ = |r| →
        coefficient M v ≤ coefficient M (r • q : EuclideanSpace ℝ C) := by
  dsimp only
  let M : Matrix A C ℝ := residualMoment X Y u V c
  obtain ⟨q, hq, he⟩ := exists_top_direction M.toEuclideanLin
  obtain ⟨hval, hmax⟩ := matrix_top_direction_maximizes M q hq he r
  refine ⟨q, hq, he, ?_, hmax⟩
  have hd := single_newborn_sgd_derivative X Y u V c (r • q : EuclideanSpace ℝ C) 1
  simp only [one_mul, neg_one_mul] at hd
  change HasDerivAt _ (-coefficient M (r • q : EuclideanSpace ℝ C)) 0 at hd
  rw [hval] at hd
  exact hd
end SourceBridge

section ArbitraryFixedLogits
variable {B A C : Type*} [Fintype B] [Nonempty B] [Fintype A]
  [Fintype C] [DecidableEq C]

/-- Literal source-domain SGD formula for arbitrary fixed old logits Z₀,
without an old-network representability assumption. -/
theorem fixed_logits_single_sgd_derivative
    (X : B → A → ℝ) (Y : B → C) (Z₀ : B → C → ℝ)
    (v : C → ℝ) (α : ℝ) :
    HasDerivAt (fun η => Project.FrozenBirthLoss.loss X Y Z₀
      (fun (_ : Unit) a => -η * (α * ∑ k, Project.FrozenBirthLoss.moment X Y Z₀ a k * v k))
      (fun _ : Unit => v))
      (-α * coefficient (Project.FrozenBirthLoss.moment X Y Z₀) v) 0 := by
  convert Project.FrozenBirthLoss.fixed_logits_path_derivative X Y Z₀
    (fun _ : Unit => v)
    (fun (_ : Unit) a => α * ∑ k, Project.FrozenBirthLoss.moment X Y Z₀ a k * v k) using 1
  simp only [Fintype.sum_unique, incoming, coefficient]
  rw [neg_mul]
  congr 1
  rw [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro a _
  ring

/-- Original B1 SGD comparison on its full arbitrary fixed-logit domain.
This includes every fixed outgoing radius and every competing direction. -/
theorem fixed_logits_sgd_spectral_maximum [Nonempty C]
    (X : B → A → ℝ) (Y : B → C) (Z₀ : B → C → ℝ) (r : ℝ) :
    let M : Matrix A C ℝ := Project.FrozenBirthLoss.moment X Y Z₀
    ∃ q : EuclideanSpace ℝ C, ‖q‖ = 1 ∧
      (M.toEuclideanLin.adjoint ∘ₗ M.toEuclideanLin) q = topSquared M.toEuclideanLin • q ∧
      HasDerivAt (fun η => Project.FrozenBirthLoss.loss X Y Z₀
        (fun (_ : Unit) a => -η * (∑ k, M a k * (r • q) k))
        (fun _ : Unit => (r • q)))
        (-(topSquared M.toEuclideanLin * r^2)) 0 ∧
      ∀ v : EuclideanSpace ℝ C, ‖v‖ = |r| →
        coefficient M v ≤ coefficient M (r • q : EuclideanSpace ℝ C) := by
  dsimp only
  let M : Matrix A C ℝ := Project.FrozenBirthLoss.moment X Y Z₀
  obtain ⟨q, hq, he⟩ := exists_top_direction M.toEuclideanLin
  obtain ⟨hval, hmax⟩ := matrix_top_direction_maximizes M q hq he r
  refine ⟨q, hq, he, ?_, hmax⟩
  have hd := fixed_logits_single_sgd_derivative X Y Z₀ (r • q : EuclideanSpace ℝ C) 1
  simp only [one_mul, neg_one_mul] at hd
  change HasDerivAt _ (-coefficient M (r • q : EuclideanSpace ℝ C)) 0 at hd
  rw [hval] at hd
  exact hd
end ArbitraryFixedLogits

end Project.BirthSGDSpectral

set_option format.width 140
#check @Project.BirthSGDSpectral.topSquared
#print axioms Project.BirthSGDSpectral.topSquared
#check @Project.BirthSGDSpectral.gram_inner
#print axioms Project.BirthSGDSpectral.gram_inner
#check @Project.BirthSGDSpectral.quotient_bddAbove
#print axioms Project.BirthSGDSpectral.quotient_bddAbove
#check @Project.BirthSGDSpectral.coefficient_le_top
#print axioms Project.BirthSGDSpectral.coefficient_le_top
#check @Project.BirthSGDSpectral.top_is_eigenvalue
#print axioms Project.BirthSGDSpectral.top_is_eigenvalue
#check @Project.BirthSGDSpectral.eigenvalue_le_top
#print axioms Project.BirthSGDSpectral.eigenvalue_le_top
#check @Project.BirthSGDSpectral.top_direction_maximizes
#print axioms Project.BirthSGDSpectral.top_direction_maximizes
#check @Project.BirthSGDSpectral.exists_top_direction
#print axioms Project.BirthSGDSpectral.exists_top_direction
#check @Project.BirthSGDSpectral.newborn_sgd_derivative
#print axioms Project.BirthSGDSpectral.newborn_sgd_derivative
#check @Project.BirthSGDSpectral.coefficient
#print axioms Project.BirthSGDSpectral.coefficient
#check @Project.BirthSGDSpectral.coefficient_eq_norm
#print axioms Project.BirthSGDSpectral.coefficient_eq_norm
#check @Project.BirthSGDSpectral.gram_eq_transpose
#print axioms Project.BirthSGDSpectral.gram_eq_transpose
#check @Project.BirthSGDSpectral.matrix_top_direction_maximizes
#print axioms Project.BirthSGDSpectral.matrix_top_direction_maximizes
#check @Project.BirthSGDSpectral.single_newborn_sgd_derivative
#print axioms Project.BirthSGDSpectral.single_newborn_sgd_derivative
#check @Project.BirthSGDSpectral.source_sgd_spectral_maximum
#print axioms Project.BirthSGDSpectral.source_sgd_spectral_maximum
#check @Project.BirthSGDSpectral.fixed_logits_single_sgd_derivative
#print axioms Project.BirthSGDSpectral.fixed_logits_single_sgd_derivative
#check @Project.BirthSGDSpectral.fixed_logits_sgd_spectral_maximum
#print axioms Project.BirthSGDSpectral.fixed_logits_sgd_spectral_maximum
