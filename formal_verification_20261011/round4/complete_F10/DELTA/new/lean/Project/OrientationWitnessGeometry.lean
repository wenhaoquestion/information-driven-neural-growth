import Project.BirthWitnessGeometry
import Project.OrthogonalBirthRemainder

set_option autoImplicit false
set_option maxHeartbeats 600000

namespace Project.OrientationWitnessGeometry
open scoped BigOperators
open Project.BirthWitnessGeometry Project.OrthogonalBirthControl
open Project.OrthogonalBirthRemainder

noncomputable def D : Fin 2 → Fin 3 → ℝ := ![q₁,q₂]
noncomputable def Q : Fin 2 → Fin 2 → ℝ :=
  ![![1/Real.sqrt 2,-1/Real.sqrt 2],![1/Real.sqrt 2,1/Real.sqrt 2]]
noncomputable def rotated : Fin 2 → Fin 3 → ℝ := rotate D Q
noncomputable def g : Fin 2 → Fin 3 → ℝ := fun j => gradient (D j)
noncomputable def gRot : Fin 2 → Fin 3 → ℝ := fun j => gradient (rotated j)

private theorem sqrt_two : 0 < Real.sqrt 2 ∧ (Real.sqrt 2)^2=2 ∧
    1 < Real.sqrt 2 ∧ Real.sqrt 2 < 2 := by
  have h : 0 < Real.sqrt 2 := by positivity
  have h2 : (Real.sqrt 2)^2=2 := Real.sq_sqrt (by norm_num)
  exact ⟨h,h2,by nlinarith,by nlinarith⟩

private theorem inv_sqrt_two : 0 < 1/Real.sqrt 2 ∧
    (1/Real.sqrt 2)^2=1/2 ∧ 2/Real.sqrt 2=Real.sqrt 2 := by
  rcases sqrt_two with ⟨h,h2,_,_⟩
  refine ⟨by positivity,?_,?_⟩
  · rw [div_pow,h2]; norm_num
  · apply (div_eq_iff h.ne').2
    nlinarith

theorem frame_D : Frame D := by
  intro j l
  fin_cases j <;> fin_cases l
  · exact orthonormal.1
  · exact orthonormal.2.2.2.1
  · change dot q₂ q₁=0
    rw [dot_symm,orthonormal.2.2.2.1]
  · exact orthonormal.2.1

theorem orthogonal_Q : Orthogonal Q := by
  have hs : (Real.sqrt 2)⁻¹ ^ 2=(1:ℝ)/2 := by
    simpa only [one_div] using inv_sqrt_two.2.1
  constructor <;> intro j l <;> fin_cases j <;> fin_cases l <;>
    norm_num [Q,Fin.sum_univ_two,div_eq_mul_inv] <;> nlinarith

theorem rotation_determinant : Q 0 0*Q 1 1-Q 0 1*Q 1 0=1 := by
  have hs : (Real.sqrt 2)⁻¹ ^ 2=(1:ℝ)/2 := by
    simpa only [one_div] using inv_sqrt_two.2.1
  norm_num [Q,div_eq_mul_inv]
  nlinarith

theorem frame_rotated : Frame rotated := frame_rotate D frame_D Q orthogonal_Q

theorem g_eq : g = ![![2,0,0],![0,1,0]] := by
  have h2 : gradient q₂=![0,1,0] := by
    rw [gradient_eq,orthonormal.2.2.2.1,orthonormal.2.1]
    norm_num
  funext j
  fin_cases j <;> simp [g,D,gradient_q₁,h2]

theorem actual_incoming_D :
    Project.BirthStep.incoming (Project.FrozenBirthLoss.moment inputs labels baseLogits) D = g := by
  rw [actual_moment]
  rfl

theorem actual_incoming_rotated :
    Project.BirthStep.incoming (Project.FrozenBirthLoss.moment inputs labels baseLogits) rotated = gRot := by
  rw [actual_moment]
  rfl

theorem gRot_rotate : gRot=rotate g Q := by
  rw [← actual_incoming_rotated]
  unfold rotated
  rw [incoming_rotate,actual_incoming_D]

theorem gRot_eq : gRot =
    ![![Real.sqrt 2,1/Real.sqrt 2,0],![-Real.sqrt 2,1/Real.sqrt 2,0]] := by
  rw [gRot_rotate,g_eq]
  have he : 2*(Real.sqrt 2)⁻¹=Real.sqrt 2 := by
    simpa only [div_eq_mul_inv] using inv_sqrt_two.2.2
  funext j a
  fin_cases j <;> fin_cases a <;>
    norm_num [rotate,Q,Fin.sum_univ_two,div_eq_mul_inv] <;> nlinarith

theorem gradient_squaredNorm : squaredNorm g=5 ∧ squaredNorm gRot=5 := by
  constructor
  · rw [g_eq]; norm_num [squaredNorm,Fin.sum_univ_two,Fin.sum_univ_three]
  · rw [gRot_rotate]
    change (∑ j, ∑ a, (rotate g Q j a)^2)=5
    rw [rotate_squaredNorm g Q orthogonal_Q,g_eq]
    norm_num [Fin.sum_univ_two,Fin.sum_univ_three]

theorem score_D (τ : ℝ) : blockScore τ g=4/(2+τ)+1/(1+τ) := by
  rw [g_eq]
  norm_num [blockScore,Project.BirthStep.score,Fin.sum_univ_two,Fin.sum_univ_three]

theorem score_rotated (τ : ℝ) :
    blockScore τ gRot=4/(Real.sqrt 2+τ)+1/(1/Real.sqrt 2+τ) := by
  rw [gRot_eq]
  have h:=sqrt_two.1
  have hi:=inv_sqrt_two.1
  have hs:=sqrt_two.2.1
  have his:=inv_sqrt_two.2.1
  norm_num [blockScore,Project.BirthStep.score,Fin.sum_univ_two,Fin.sum_univ_three,
    abs_of_pos h,abs_of_pos hi,hs,his]
  ring

theorem score_strict (τ : ℝ) (hτ : 0 ≤ τ) : blockScore τ g < blockScore τ gRot := by
  rw [score_D,score_rotated]
  rcases sqrt_two with ⟨h,h2,h1,hlt⟩
  have hi : 0 < 1/Real.sqrt 2 := by positivity
  have hil : 1/Real.sqrt 2 < 1 := (div_lt_one h).2 h1
  have ha : (4:ℝ)/(2+τ) < 4/(Real.sqrt 2+τ) := by
    apply (div_lt_div_iff₀ (by positivity) (by positivity)).2
    nlinarith
  have hb : (1:ℝ)/(1+τ) < 1/(1/Real.sqrt 2+τ) := by
    apply (div_lt_div_iff₀ (by positivity) (by positivity)).2
    nlinarith
  exact add_lt_add ha hb

theorem score_zero : blockScore 0 g=3 ∧ blockScore 0 gRot=3*Real.sqrt 2 := by
  rw [score_D,score_rotated]
  have h:=sqrt_two.1
  have hs:=sqrt_two.2.1
  constructor
  · norm_num
  · norm_num
    field_simp
    nlinarith

theorem score_limits :
    Filter.Tendsto (fun ε : ℝ => blockScore ε g) (nhds 0) (nhds 3) ∧
    Filter.Tendsto (fun ε : ℝ => blockScore ε gRot) (nhds 0) (nhds (3*Real.sqrt 2)) := by
  constructor
  · have hl : (∑ j, ∑ a, |g j a|)=(3:ℝ) := by
      rw [g_eq]
      norm_num [Fin.sum_univ_two,Fin.sum_univ_three]
    simpa only [div_one,hl] using blockScore_epsilon_limit g 1
  · have h:=sqrt_two.1
    have hi:=inv_sqrt_two.1
    have he : 2*(1/Real.sqrt 2)=Real.sqrt 2 := by
      simpa only [div_eq_mul_inv,one_mul] using inv_sqrt_two.2.2
    simp only [one_div] at he
    have hl : (∑ j, ∑ a, |gRot j a|)=3*Real.sqrt 2 := by
      rw [gRot_eq]
      norm_num [Fin.sum_univ_two,Fin.sum_univ_three,abs_of_pos h,abs_of_pos hi]
      nlinarith
    simpa only [div_one,hl] using blockScore_epsilon_limit gRot 1

theorem score_gap_lower (τ : ℝ) (hτ : 0 < τ) :
    3*Real.sqrt 2-3-4*τ ≤ blockScore τ gRot-blockScore τ g := by
  have h:=sqrt_two.1
  have hi:=inv_sqrt_two.1
  have hs:=sqrt_two.2.1
  have his:=inv_sqrt_two.2.1
  have ha:=Project.BirthStep.coefficient_lower (g:=Real.sqrt 2) hτ
  have hb:=Project.BirthStep.coefficient_lower (g:=1/Real.sqrt 2) hτ
  have hu:=Project.BirthStep.coefficient_upper (g:=(2:ℝ)) hτ
  have hv:=Project.BirthStep.coefficient_upper (g:=(1:ℝ)) hτ
  simp only [abs_of_pos h,abs_of_pos hi,hs,his] at ha hb
  norm_num at hu hv
  have hv' : (1:ℝ)/(1+τ)≤1 := by simpa only [one_div] using hv
  have hi2 : 2*(1/Real.sqrt 2)=Real.sqrt 2 := by
    simpa only [div_eq_mul_inv,one_mul] using inv_sqrt_two.2.2
  rw [score_rotated,score_D]
  have hra : 4/(Real.sqrt 2+τ)=2*(2/(Real.sqrt 2+τ)) := by ring
  have hrb : 1/(1/Real.sqrt 2+τ)=2*((1/2)/(1/Real.sqrt 2+τ)) := by ring
  rw [hra,hrb]
  nlinarith [hv']

theorem epsilon_score_gap :
    (31:ℝ)/25 < blockScore (1/100000000) gRot-blockScore (1/100000000) g := by
  let ε : ℝ := 1/100000000
  have he : 0<ε := by norm_num [ε]
  have h:=sqrt_two.1
  have hi:=inv_sqrt_two.1
  have hs:=sqrt_two.2.1
  have his:=inv_sqrt_two.2.1
  have ha:=Project.BirthStep.coefficient_lower (g:=Real.sqrt 2) he
  have hb:=Project.BirthStep.coefficient_lower (g:=1/Real.sqrt 2) he
  have hu:=Project.BirthStep.coefficient_upper (g:=(2:ℝ)) he
  have hv:=Project.BirthStep.coefficient_upper (g:=(1:ℝ)) he
  simp only [abs_of_pos h,abs_of_pos hi,hs,his] at ha hb
  norm_num at hu hv
  have hr : (1414:ℝ)/1000 < Real.sqrt 2 := by nlinarith
  have hi2 : 2*(1/Real.sqrt 2)=Real.sqrt 2 := by
      simpa only [div_eq_mul_inv,one_mul] using inv_sqrt_two.2.2
  rw [score_rotated,score_D]
  change (31:ℝ)/25 < 4/(Real.sqrt 2+ε)+1/(1/Real.sqrt 2+ε)-(4/(2+ε)+1/(1+ε))
  have hra : 4/(Real.sqrt 2+ε)=2*(2/(Real.sqrt 2+ε)) := by ring
  have hrb : 1/(1/Real.sqrt 2+ε)=2*((1/2)/(1/Real.sqrt 2+ε)) := by ring
  rw [hra,hrb]
  dsimp [ε] at *
  nlinarith

theorem phi_square_le_one (τ x : ℝ) (hτ : 0 < τ) :
    (Project.BirthStep.phi τ x)^2 ≤ 1 := by
  have hd : 0 < |x|+τ := by positivity
  have ha : |Project.BirthStep.phi τ x|≤1 := by
    unfold Project.BirthStep.phi
    rw [abs_div,abs_of_pos hd]
    exact (div_le_one hd).2 (by linarith)
  nlinarith [sq_abs (Project.BirthStep.phi τ x),abs_nonneg (Project.BirthStep.phi τ x)]

theorem phi_norm_bounds (τ : ℝ) (hτ : 0 < τ) :
    squaredNorm (fun j a => Project.BirthStep.phi τ (g j a))≤2 ∧
    squaredNorm (fun j a => Project.BirthStep.phi τ (gRot j a))≤4 := by
  have h2:=phi_square_le_one τ 2 hτ
  have h1:=phi_square_le_one τ 1 hτ
  have hs:=phi_square_le_one τ (Real.sqrt 2) hτ
  have hn:=phi_square_le_one τ (-Real.sqrt 2) hτ
  have hi:=phi_square_le_one τ (1/Real.sqrt 2) hτ
  rw [g_eq,gRot_eq]
  constructor
  · have hh := add_le_add h2 h1
    norm_num at hh
    simpa [squaredNorm,Fin.sum_univ_two,Fin.sum_univ_three,Project.BirthStep.phi] using hh
  · have hh := add_le_add (add_le_add hs hi) (add_le_add hn hi)
    norm_num at hh
    simpa [squaredNorm,Fin.sum_univ_two,Fin.sum_univ_three,Project.BirthStep.phi] using hh

end Project.OrientationWitnessGeometry
