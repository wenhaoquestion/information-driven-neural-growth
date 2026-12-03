import Project.StructuralGeometry
import Mathlib.LinearAlgebra.Matrix.Charpoly.Coeff
import Mathlib.LinearAlgebra.Charpoly.ToMatrix
import Mathlib.LinearAlgebra.Eigenspace.Charpoly
import Mathlib.Algebra.Polynomial.Roots

set_option autoImplicit false

/-!
The complete characteristic polynomial and root multiset of every selected
mixed Gram matrix of the concrete structural dictionary.  The rank-two
factorization determines algebraic multiplicities, not only eigenvectors.
-/
namespace Project.Structural.Spectrum

open scoped BigOperators InnerProductSpace
open Polynomial Project.Structural.Geometry

section Block
variable {ι κ : Type*} [Fintype ι] [Fintype κ] [DecidableEq ι] [DecidableEq κ]

def blockGram (c : ℝ) : Matrix (ι ⊕ κ) (ι ⊕ κ) ℝ :=
  fun u v => match u, v with
  | Sum.inl i, Sum.inl j => if i = j then 1 else 0
  | Sum.inr i, Sum.inr j => if i = j then 1 else 0
  | _, _ => c

def leftFactor : Matrix (ι ⊕ κ) (Fin 2) ℝ :=
  fun u k => Sum.elim (fun _ => if k = 0 then 1 else 0)
    (fun _ => if k = 1 then 1 else 0) u

def rightFactor (c : ℝ) : Matrix (Fin 2) (ι ⊕ κ) ℝ :=
  fun k u => Sum.elim (fun _ => if k = 1 then c else 0)
    (fun _ => if k = 0 then c else 0) u

lemma block_factorization (c : ℝ) :
    blockGram (ι:=ι) (κ:=κ) c =
      leftFactor * rightFactor c - Matrix.scalar (ι ⊕ κ) (-1) := by
  ext u v
  cases u <;> cases v <;>
    simp [blockGram, leftFactor, rightFactor, Matrix.mul_apply,
      Matrix.scalar, Matrix.diagonal_apply] <;> split_ifs <;> norm_num

omit [DecidableEq ι] [DecidableEq κ] in
lemma reversed_factors (c : ℝ) :
    rightFactor (ι:=ι) (κ:=κ) c * leftFactor =
      !![0, c * (Fintype.card κ : ℝ); c * (Fintype.card ι : ℝ), 0] := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [Matrix.mul_apply, leftFactor, rightFactor, Fintype.sum_sum_type, mul_comm]

omit [DecidableEq ι] [DecidableEq κ] in
lemma small_charpoly (c : ℝ) :
    (!![0, c * (Fintype.card κ : ℝ); c * (Fintype.card ι : ℝ), 0]).charpoly =
      X^2 - C (c^2 * (Fintype.card ι : ℝ) * (Fintype.card κ : ℝ)) := by
  rw [Matrix.charpoly_fin_two]
  simp [Matrix.trace, Matrix.det_fin_two]
  ring

/-- Exact characteristic polynomial, including every algebraic multiplicity. -/
theorem block_charpoly (c : ℝ) (hcard : 2 ≤ Fintype.card ι + Fintype.card κ) :
    (blockGram (ι:=ι) (κ:=κ) c).charpoly =
      (X - 1) ^ (Fintype.card ι + Fintype.card κ - 2) *
        ((X - 1)^2 - C (c^2 * (Fintype.card ι : ℝ) * (Fintype.card κ : ℝ))) := by
  rw [block_factorization, Matrix.charpoly_sub_scalar,
    Matrix.charpoly_mul_comm_of_le _ _ (by simpa using hcard), reversed_factors,
    small_charpoly]
  simp only [Fintype.card_sum, Fintype.card_fin, mul_comp, pow_comp, X_comp,
    sub_comp, C_comp, map_neg, map_one, ← sub_eq_add_neg]

/-- Complete factorization, with no assumption that the three roots are distinct. -/
theorem block_charpoly_factored (c : ℝ) (hcard : 2 ≤ Fintype.card ι + Fintype.card κ) :
    (blockGram (ι:=ι) (κ:=κ) c).charpoly =
      (X - C (1:ℝ)) ^ (Fintype.card ι + Fintype.card κ - 2) *
        (X - C (1 - Real.sqrt (c^2 * (Fintype.card ι : ℝ) * (Fintype.card κ : ℝ)))) *
        (X - C (1 + Real.sqrt (c^2 * (Fintype.card ι : ℝ) * (Fintype.card κ : ℝ)))) := by
  have hs := Real.sq_sqrt (show 0 ≤ c^2 * (Fintype.card ι : ℝ) * (Fintype.card κ : ℝ) by positivity)
  have hC : C (c^2 * (Fintype.card ι : ℝ) * (Fintype.card κ : ℝ)) =
      (C (Real.sqrt (c^2 * (Fintype.card ι : ℝ) * (Fintype.card κ : ℝ))) : ℝ[X])^2 := by
    rw [← map_pow, hs]
  rw [block_charpoly c hcard, hC]
  simp only [map_sub, map_add, map_one]
  ring

theorem block_roots (c : ℝ) (hcard : 2 ≤ Fintype.card ι + Fintype.card κ) :
    (blockGram (ι:=ι) (κ:=κ) c).charpoly.roots =
      (Fintype.card ι + Fintype.card κ - 2) • ({1} : Multiset ℝ) +
        {1 - Real.sqrt (c^2 * (Fintype.card ι : ℝ) * (Fintype.card κ : ℝ))} +
        {1 + Real.sqrt (c^2 * (Fintype.card ι : ℝ) * (Fintype.card κ : ℝ))} := by
  rw [block_charpoly_factored c hcard]
  rw [roots_mul (mul_ne_zero (mul_ne_zero (pow_ne_zero _ (X_sub_C_ne_zero _))
    (X_sub_C_ne_zero _)) (X_sub_C_ne_zero _))]
  rw [roots_mul (mul_ne_zero (pow_ne_zero _ (X_sub_C_ne_zero _)) (X_sub_C_ne_zero _))]
  rw [roots_pow, roots_X_sub_C, roots_X_sub_C, roots_X_sub_C]

end Block

noncomputable def selectedFeature {m n : ℕ} (A : Finset (Fin m)) (P : Finset (Fin n)) :
    A ⊕ P → Ambient m n :=
  Sum.elim (fun i => oldVector i.val) (fun j => newVector j.val)

noncomputable def selectedGram {m n : ℕ} (A : Finset (Fin m)) (P : Finset (Fin n)) :
    Matrix (A ⊕ P) (A ⊕ P) ℝ :=
  fun u v => ⟪selectedFeature A P u, selectedFeature A P v⟫_ℝ

lemma selectedGram_eq_block {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (A : Finset (Fin m)) (P : Finset (Fin n)) :
    selectedGram A P = blockGram ((scale m n)⁻¹) := by
  ext u v
  cases u with
  | inl i =>
    cases v with
    | inl j =>
      simp only [selectedGram, selectedFeature, Sum.elim_inl, blockGram, old_inner_old]
      simp only [Subtype.val_inj]
    | inr j => simp [selectedGram, selectedFeature, blockGram, old_inner_new]
  | inr i =>
    cases v with
    | inl j =>
      simp only [selectedGram, selectedFeature, Sum.elim_inr, Sum.elim_inl, blockGram]
      rw [real_inner_comm, old_inner_new]
    | inr j =>
      simp only [selectedGram, selectedFeature, Sum.elim_inr, blockGram, new_inner_new hm hn]
      simp only [Subtype.val_inj]

lemma cross_square {m n : ℕ} (a p : ℕ) :
    (scale m n)⁻¹ ^ 2 * (a:ℝ) * (p:ℝ) = (a:ℝ)*(p:ℝ)/((m:ℝ)*(n:ℝ)) := by
  rw [inv_pow, scale_sq]
  ring

/-- Full Gram polynomial for every named mixed resident subset. -/
theorem selectedGram_charpoly {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (A : Finset (Fin m)) (P : Finset (Fin n)) (hA : A.Nonempty) (hP : P.Nonempty) :
    (selectedGram A P).charpoly =
      (X - C (1:ℝ)) ^ (A.card + P.card - 2) *
        (X - C (1 - Real.sqrt ((A.card:ℝ)*(P.card:ℝ)/((m:ℝ)*(n:ℝ))))) *
        (X - C (1 + Real.sqrt ((A.card:ℝ)*(P.card:ℝ)/((m:ℝ)*(n:ℝ))))) := by
  rw [selectedGram_eq_block hm hn, block_charpoly_factored]
  · simp only [Fintype.card_coe, cross_square]
  · simp only [Fintype.card_coe]
    have := Finset.card_pos.mpr hA
    have := Finset.card_pos.mpr hP
    omega

/-- The complete eigenvalue multiset, including a+p-2 copies of one and
one copy of each exceptional value.  The full-union zero eigenvalue is included. -/
theorem selectedGram_roots {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (A : Finset (Fin m)) (P : Finset (Fin n)) (hA : A.Nonempty) (hP : P.Nonempty) :
    (selectedGram A P).charpoly.roots =
      (A.card + P.card - 2) • ({1} : Multiset ℝ) +
        {1 - Real.sqrt ((A.card:ℝ)*(P.card:ℝ)/((m:ℝ)*(n:ℝ)))} +
        {1 + Real.sqrt ((A.card:ℝ)*(P.card:ℝ)/((m:ℝ)*(n:ℝ)))} := by
  rw [selectedGram_eq_block hm hn, block_roots]
  · simp only [Fintype.card_coe, cross_square]
  · simp only [Fintype.card_coe]
    have := Finset.card_pos.mpr hA
    have := Finset.card_pos.mpr hP
    omega

/-- Pure-family Gram matrices, including the empty matrix, are identities. -/
theorem selectedGram_pure {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (A : Finset (Fin m)) (P : Finset (Fin n)) (hpure : A = ∅ ∨ P = ∅) :
    selectedGram A P = 1 := by
  rw [selectedGram_eq_block hm hn]
  ext u v
  rcases hpure with rfl | rfl
  · cases u with
    | inl i => exact False.elim (Finset.notMem_empty i.val i.property)
    | inr i =>
      cases v with
      | inl j => exact False.elim (Finset.notMem_empty j.val j.property)
      | inr j => simp [blockGram, Matrix.one_apply]
  · cases u with
    | inr i => exact False.elim (Finset.notMem_empty i.val i.property)
    | inl i =>
      cases v with
      | inr j => exact False.elim (Finset.notMem_empty j.val j.property)
      | inl j => simp [blockGram, Matrix.one_apply]

theorem selectedGram_pure_roots {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (A : Finset (Fin m)) (P : Finset (Fin n)) (hpure : A = ∅ ∨ P = ∅) :
    (selectedGram A P).charpoly.roots = (A.card + P.card) • ({1} : Multiset ℝ) := by
  rw [selectedGram_pure hm hn A P hpure, Matrix.charpoly_one]
  simp only [Fintype.card_sum, Fintype.card_coe, ← C_1, roots_pow, roots_X_sub_C]

/-- These roots are exactly the eigenvalues of the actual Gram linear map. -/
theorem selectedGram_hasEigenvalue_iff {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (A : Finset (Fin m)) (P : Finset (Fin n)) (hA : A.Nonempty) (hP : P.Nonempty)
    (μ : ℝ) :
    Module.End.HasEigenvalue (selectedGram A P).mulVecLin μ ↔
      (μ = 1 ∧ 2 < A.card + P.card) ∨
        μ = 1 - Real.sqrt ((A.card:ℝ)*(P.card:ℝ)/((m:ℝ)*(n:ℝ))) ∨
        μ = 1 + Real.sqrt ((A.card:ℝ)*(P.card:ℝ)/((m:ℝ)*(n:ℝ))) := by
  rw [Module.End.hasEigenvalue_iff_isRoot_charpoly, Matrix.charpoly_mulVecLin,
    selectedGram_charpoly hm hn A P hA hP]
  simp only [Polynomial.IsRoot, eval_mul, eval_pow, eval_sub, eval_X, eval_C,
    mul_eq_zero, pow_eq_zero_iff', sub_eq_zero]
  have he : A.card + P.card - 2 ≠ 0 ↔ 2 < A.card + P.card := by omega
  rw [he]
  tauto

/-- The full union has exactly one zero eigenvalue and one eigenvalue two;
all remaining m+n-2 eigenvalues equal one. -/
theorem full_union_roots {m n : ℕ} (hm : 0 < m) (hn : 0 < n) :
    (selectedGram (Finset.univ : Finset (Fin m)) (Finset.univ : Finset (Fin n))).charpoly.roots =
      (m + n - 2) • ({1} : Multiset ℝ) + {0} + {2} := by
  have hA : (Finset.univ : Finset (Fin m)).Nonempty := by
    exact ⟨⟨0, hm⟩, Finset.mem_univ _⟩
  have hP : (Finset.univ : Finset (Fin n)).Nonempty := by
    exact ⟨⟨0, hn⟩, Finset.mem_univ _⟩
  rw [selectedGram_roots hm hn _ _ hA hP]
  have hmn : (m:ℝ)*(n:ℝ) ≠ 0 := by positivity
  norm_num [hmn]

/-- The source mixed-set lemma in one statement: the actual attained
least-squares minimum together with the complete mixed Gram spectrum and
the identity Gram matrix in every pure-family case. -/
theorem mixed_support_risk_and_spectrum {m n : ℕ} (hn : 2 ≤ n) (hmn : n < m)
    (A : Finset (Fin m)) (P : Finset (Fin n)) :
    (∃ (c : Fin m → ℝ) (d : Fin n → ℝ),
      unitEnergy A P c d = Project.Structural.mixedRisk (m:ℝ) (n:ℝ) (A.card:ℝ) (P.card:ℝ) ∧
      ∀ (c' : Fin m → ℝ) (d' : Fin n → ℝ),
        Project.Structural.mixedRisk (m:ℝ) (n:ℝ) (A.card:ℝ) (P.card:ℝ) ≤ unitEnergy A P c' d') ∧
    (A.Nonempty → P.Nonempty → (selectedGram A P).charpoly.roots =
      (A.card + P.card - 2) • ({1} : Multiset ℝ) +
        {1 - Real.sqrt ((A.card:ℝ)*(P.card:ℝ)/((m:ℝ)*(n:ℝ)))} +
        {1 + Real.sqrt ((A.card:ℝ)*(P.card:ℝ)/((m:ℝ)*(n:ℝ)))}) ∧
    (A = ∅ ∨ P = ∅ → selectedGram A P = 1) := by
  have hm0 : 0 < m := by omega
  have hn0 : 0 < n := by omega
  exact ⟨unit_energy_attained_minimum hm0 hn0 A P,
    selectedGram_roots hm0 hn0 A P, selectedGram_pure hm0 hn0 A P⟩

end Project.Structural.Spectrum
