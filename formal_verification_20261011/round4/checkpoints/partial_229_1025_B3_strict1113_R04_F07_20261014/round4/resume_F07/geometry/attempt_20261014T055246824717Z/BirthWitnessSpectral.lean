import Project.BirthWitnessGeometry

set_option autoImplicit false
set_option maxHeartbeats 600000

namespace Project.BirthWitnessSpectral
open scoped BigOperators
open Project.BirthWitnessGeometry Project.NeuralGradients

/-- The actual augmented moment matrix's right Gram action. -/
noncomputable def gram (v : Fin 3 → ℝ) (k : Fin 3) : ℝ :=
  ∑ a, moment a k * gradient v a

/-- The source proposal uses residual-transpose times the two unaugmented input columns. -/
noncomputable def sourceProposal (k : Fin 3) (a : Fin 2) : ℝ :=
  (∑ b, residual (baseLogits b) (labels b) k * inputs b a.castSucc)/3

noncomputable def sourceLeftGram (v : Fin 3 → ℝ) (k : Fin 3) : ℝ :=
  ∑ a, sourceProposal k a * ∑ l, sourceProposal l a * v l

private theorem dot_scale (u v : Fin 3 → ℝ) (r : ℝ) :
    dot u (fun k => r*v k)=r*dot u v := by
  simp only [dot,Fin.sum_univ_three]
  ring

theorem gram_formula (v : Fin 3 → ℝ) :
    gram v = fun k => 4*dot q₁ v*q₁ k + dot q₂ v*q₂ k := by
  funext k
  simp [gram,gradient_eq,Fin.sum_univ_three,moment]
  ring

theorem gram_basis :
    gram q₁=(fun k => 4*q₁ k) ∧ gram q₂=q₂ ∧ gram q₀=0 := by
  rcases orthonormal with ⟨h11,h22,h00,h12,h10,h20⟩
  constructor
  · funext k
    simp [gram_formula,h11,dot_symm q₂ q₁,h12]
  constructor
  · funext k
    simp [gram_formula,h12,h22]
  · funext k
    simp [gram_formula,h10,h20]

theorem gram_projections (v : Fin 3 → ℝ) :
    dot q₁ (gram v)=4*dot q₁ v ∧
    dot q₂ (gram v)=dot q₂ v ∧ dot q₀ (gram v)=0 := by
  have h (u : Fin 3 → ℝ) : dot u (gram v)=
      4*dot q₁ v*dot u q₁+dot q₂ v*dot u q₂ := by
    rw [gram_formula]
    simp only [dot,Fin.sum_univ_three]
    ring
  rcases orthonormal with ⟨h11,h22,h00,h12,h10,h20⟩
  simp [h,h11,h22,h12,dot_symm q₂ q₁,dot_symm q₀ q₁,dot_symm q₀ q₂,h10,h20]

/-- Complete eigenspectrum, without assuming a desired singular decomposition. -/
theorem gram_eigenvalues (mu : ℝ) :
    (∃ v : Fin 3 → ℝ, v≠0 ∧ gram v=(fun k => mu*v k)) ↔
      mu=4 ∨ mu=1 ∨ mu=0 := by
  constructor
  · rintro ⟨v,hv,he⟩
    by_contra hn
    push Not at hn
    have h1 := gram_projections v |>.1
    have h2 := gram_projections v |>.2.1
    have h0 := gram_projections v |>.2.2
    rw [he,dot_scale] at h1 h2 h0
    have e1 : dot q₁ v=0 := by
      have hh : (mu-4)*dot q₁ v=0 := by linarith
      exact (mul_eq_zero.mp hh).resolve_left (sub_ne_zero.mpr hn.1)
    have e2 : dot q₂ v=0 := by
      have hh : (mu-1)*dot q₂ v=0 := by linarith
      exact (mul_eq_zero.mp hh).resolve_left (sub_ne_zero.mpr hn.2.1)
    have e0 : dot q₀ v=0 := (mul_eq_zero.mp h0).resolve_left hn.2.2
    apply hv
    funext k
    simpa [e1,e2,e0] using basis_expansion v k
  · intro h
    have nz (q : Fin 3 → ℝ) (hq : normSq q=1) : q≠0 := by
      intro hz
      simp [hz,normSq,dot] at hq
    rcases h with h|h|h
    · subst mu
      exact ⟨q₁,nz q₁ orthonormal.1,gram_basis.1⟩
    · subst mu
      exact ⟨q₂,nz q₂ orthonormal.2.1,by simpa using gram_basis.2.1⟩
    · subst mu
      refine ⟨q₀,nz q₀ orthonormal.2.2.1,?_⟩
      funext k
      have hh:=congrFun gram_basis.2.2 k
      simpa using hh

/-- Singular values are the nonnegative square roots of all right-Gram eigenvalues. -/
theorem singular_values (sigma : ℝ) :
    (0≤sigma ∧ ∃ v : Fin 3 → ℝ, v≠0 ∧ gram v=(fun k => sigma^2*v k)) ↔
      sigma=2 ∨ sigma=1 ∨ sigma=0 := by
  rw [gram_eigenvalues]
  constructor
  · rintro ⟨hs,h|h|h⟩
    · left; nlinarith
    · right; left; nlinarith
    · right; right; nlinarith
  · rintro (rfl|rfl|rfl) <;> norm_num

theorem gradient_norm_formula (v : Fin 3 → ℝ) :
    normSq (gradient v)=4*(dot q₁ v)^2+(dot q₂ v)^2 := by
  rw [gradient_eq]
  simp [normSq,dot,Fin.sum_univ_three]
  ring

/-- The entire unit sphere has squared gradient norm at most 4. -/
theorem gradient_norm_max (v : Fin 3 → ℝ) (hv : normSq v=1) :
    normSq (gradient v)≤4 := by
  rw [gradient_norm_formula]
  have hp:=parseval v
  nlinarith [sq_nonneg (dot q₂ v),sq_nonneg (dot q₀ v)]

/-- Equality in the top squared singular value forces the two possible signs of q1. -/
theorem unique_top_direction (v : Fin 3 → ℝ) (hv : normSq v=1) :
    normSq (gradient v)=4 ↔ v=q₁ ∨ v=(fun k => -q₁ k) := by
  constructor
  · intro hg
    rw [gradient_norm_formula] at hg
    have hp:=parseval v
    have h2 : dot q₂ v=0 := by nlinarith [sq_nonneg (dot q₀ v),sq_nonneg (dot q₂ v)]
    have h0 : dot q₀ v=0 := by nlinarith [sq_nonneg (dot q₀ v),sq_nonneg (dot q₂ v)]
    have h1 : dot q₁ v=1 ∨ dot q₁ v= -1 := by
      have hs : (dot q₁ v-1)*(dot q₁ v+1)=0 := by nlinarith
      rcases mul_eq_zero.mp hs with he|he
      · left; linarith
      · right; linarith
    rcases h1 with he|he
    · left; funext k
      simpa [he,h2,h0] using basis_expansion v k
    · right; funext k
      simpa [he,h2,h0] using basis_expansion v k
  · rintro (rfl|rfl)
    · exact gradient_norms.1
    · rw [gradient_norm_formula]
      have hn (u : Fin 3 → ℝ) : dot u (fun k => -q₁ k)= -dot u q₁ := by
        simp only [dot,Fin.sum_univ_three]
        ring
      rw [hn,hn]
      rw [orthonormal.1,dot_symm q₂ q₁,orthonormal.2.2.2.1]
      norm_num

/-- Transpose bridge to the actual source's unaugmented two-column proposal. -/
theorem source_proposal_eq (k : Fin 3) (a : Fin 2) :
    sourceProposal k a=moment a.castSucc k := by
  have h:=congrFun (congrFun actual_moment a.castSucc) k
  unfold Project.FrozenBirthLoss.moment at h
  simpa [sourceProposal,Fin.sum_univ_three,mul_comm] using h

theorem source_left_gram_eq (v : Fin 3 → ℝ) : sourceLeftGram v=gram v := by
  funext k
  simp [sourceLeftGram,source_proposal_eq,gram,gradient,moment,
    Fin.sum_univ_two,Fin.sum_univ_three,Fin.castSucc]

/-- The three-dimensional left Gram space retains its class-constant null direction. -/
theorem source_left_gram_singular_squares (sigma : ℝ) :
    (0≤sigma ∧ ∃ v : Fin 3 → ℝ, v≠0 ∧ sourceLeftGram v=(fun k => sigma^2*v k)) ↔
      sigma=2 ∨ sigma=1 ∨ sigma=0 := by
  simpa only [source_left_gram_eq] using singular_values sigma

/-- This Gram action is formed from the actual mean-CE residual moment. -/
theorem actual_gram (v : Fin 3 → ℝ) (k : Fin 3) :
    gram v k = ∑ a, Project.FrozenBirthLoss.moment inputs labels baseLogits a k *
      ∑ l, Project.FrozenBirthLoss.moment inputs labels baseLogits a l * v l := by
  rw [actual_moment]
  rfl

theorem gram_energy (v : Fin 3 → ℝ) : dot v (gram v)=normSq (gradient v) := by
  rw [gram_formula,gradient_norm_formula]
  simp only [dot,Fin.sum_univ_three]
  ring

theorem unit_top_gram_direction (v : Fin 3 → ℝ) (hv : normSq v=1) :
    gram v=(fun k => 4*v k) ↔ v=q₁ ∨ v=(fun k => -q₁ k) := by
  constructor
  · intro he
    have h:=gram_energy v
    rw [he,dot_scale] at h
    change 4*normSq v=normSq (gradient v) at h
    rw [hv] at h
    apply (unique_top_direction v hv).mp
    linarith
  · rintro (rfl|rfl)
    · exact gram_basis.1
    · funext k
      rw [gram_formula]
      have hn (u : Fin 3 → ℝ) : dot u (fun k => -q₁ k)= -dot u q₁ := by
        simp only [dot,Fin.sum_univ_three]
        ring
      rw [hn,hn,orthonormal.1,dot_symm q₂ q₁,orthonormal.2.2.2.1]
      ring

/-- The rectangular source matrix has positive singular values exactly 2 and 1. -/
theorem source_positive_singular_values (sigma : ℝ) :
    (0<sigma ∧ ∃ v : Fin 3 → ℝ, v≠0 ∧ sourceLeftGram v=(fun k => sigma^2*v k)) ↔
      sigma=2 ∨ sigma=1 := by
  simp only [source_left_gram_eq,gram_eigenvalues]
  constructor
  · rintro ⟨hs,h|h|h⟩
    · left; nlinarith
    · right; nlinarith
    · nlinarith
  · rintro (rfl|rfl) <;> norm_num

/-- Exactly the same two unit leading outgoing directions are selected by the source Gram. -/
theorem source_unique_top_direction (v : Fin 3 → ℝ) (hv : normSq v=1) :
    sourceLeftGram v=(fun k => 4*v k) ↔ v=q₁ ∨ v=(fun k => -q₁ k) := by
  rw [source_left_gram_eq]
  exact unit_top_gram_direction v hv

noncomputable def l1Gradient (v : Fin 3 → ℝ) : ℝ := ∑ a, |gradient v a|

theorem l1_formula (v : Fin 3 → ℝ) :
    l1Gradient v=2*|dot q₁ v|+|dot q₂ v| := by
  simp [l1Gradient,gradient_eq,Fin.sum_univ_three,abs_mul]

theorem l1_unit_ball_bound (v : Fin 3 → ℝ) (hv : normSq v≤1) :
    l1Gradient v≤Real.sqrt 5 := by
  rw [l1_formula]
  have hp:=parseval v
  have hab : (dot q₁ v)^2+(dot q₂ v)^2≤1 := by
    nlinarith [sq_nonneg (dot q₀ v)]
  have hs : (2*|dot q₁ v|+|dot q₂ v|)^2≤5 := by
    nlinarith [sq_abs (dot q₁ v),sq_abs (dot q₂ v),
      sq_nonneg (|dot q₁ v|-2*|dot q₂ v|)]
  have hroot : (Real.sqrt 5)^2=5 := by norm_num
  have hpos : 0≤Real.sqrt 5 := Real.sqrt_nonneg _
  nlinarith [abs_nonneg (dot q₁ v),abs_nonneg (dot q₂ v)]

theorem l1_vStar : l1Gradient vStar=Real.sqrt 5 := by
  rw [l1_formula,dot_vStar,dot_vStar,orthonormal.1,orthonormal.2.1,
    dot_symm q₂ q₁,orthonormal.2.2.2.1]
  have h5 : 0<Real.sqrt 5 := by positivity
  have s5 : (Real.sqrt 5)^2=5 := by norm_num
  norm_num [abs_of_pos h5,abs_of_nonneg (by positivity : (0:ℝ)≤2/Real.sqrt 5),
    abs_of_nonneg (by positivity : (0:ℝ)≤1/Real.sqrt 5)]
  field_simp
  nlinarith

/-- Exact unit-ball L1 optimum, including attainment by the specified source candidate. -/
theorem l1_unit_ball_optimum :
    normSq vStar=1 ∧ l1Gradient vStar=Real.sqrt 5 ∧
      ∀ v : Fin 3 → ℝ, normSq v≤1 → l1Gradient v≤l1Gradient vStar := by
  refine ⟨vStar_unit,l1_vStar,?_⟩
  intro v hv
  rw [l1_vStar]
  exact l1_unit_ball_bound v hv

end Project.BirthWitnessSpectral
