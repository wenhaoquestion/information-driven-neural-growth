import Project.FrozenBirthRemainder
import Project.OrdinaryDuplicationWitness

set_option autoImplicit false
set_option maxHeartbeats 600000

namespace Project.BirthWitnessGeometry
open scoped BigOperators
open Project.NeuralGradients

noncomputable def q₁ : Fin 3 → ℝ := ![1/Real.sqrt 2,-1/Real.sqrt 2,0]
noncomputable def q₂ : Fin 3 → ℝ := ![1/Real.sqrt 6,1/Real.sqrt 6,-2/Real.sqrt 6]
noncomputable def q₀ : Fin 3 → ℝ := fun _ => 1/Real.sqrt 3
noncomputable def vStar : Fin 3 → ℝ := fun k => (2*q₁ k+q₂ k)/Real.sqrt 5
noncomputable def dot (u v : Fin 3 → ℝ) : ℝ := ∑ k, u k*v k
noncomputable def normSq (v : Fin 3 → ℝ) : ℝ := dot v v
noncomputable def inputs (b a : Fin 3) : ℝ := ![-6*q₁ b,-3*q₂ b,1] a
noncomputable def labels : Fin 3 → Fin 3 := id
noncomputable def baseLogits : Fin 3 → Fin 3 → ℝ := fun _ _ => 0
noncomputable def moment (a k : Fin 3) : ℝ := ![2*q₁ k,q₂ k,0] a
noncomputable def gradient (v : Fin 3 → ℝ) (a : Fin 3) : ℝ := ∑ k, moment a k*v k

private theorem sqrtFacts :
    0 < Real.sqrt 2 ∧ (Real.sqrt 2)^2=2 ∧
    0 < Real.sqrt 3 ∧ (Real.sqrt 3)^2=3 ∧
    0 < Real.sqrt 5 ∧ (Real.sqrt 5)^2=5 ∧
    0 < Real.sqrt 6 ∧ (Real.sqrt 6)^2=6 := by
  norm_num [Real.sq_sqrt, Real.sqrt_pos.2]

theorem q₁_centered : ∑ k, q₁ k = 0 := by simp [q₁,Fin.sum_univ_three]; ring
theorem q₂_centered : ∑ k, q₂ k = 0 := by simp [q₂,Fin.sum_univ_three]; ring

theorem dot_symm (u v : Fin 3 → ℝ) : dot u v=dot v u := by
  unfold dot
  apply Finset.sum_congr rfl
  intro k _
  ring

theorem dot_linear_right (u v w : Fin 3 → ℝ) (a b : ℝ) :
    dot u (fun k => a*v k+b*w k)=a*dot u v+b*dot u w := by
  simp only [dot, mul_add, Finset.sum_add_distrib, Finset.mul_sum]
  congr 1 <;> apply Finset.sum_congr rfl <;> intro k _ <;> ring

theorem orthonormal :
    dot q₁ q₁=1 ∧ dot q₂ q₂=1 ∧ dot q₀ q₀=1 ∧
    dot q₁ q₂=0 ∧ dot q₁ q₀=0 ∧ dot q₂ q₀=0 := by
  rcases sqrtFacts with ⟨h2,s2,h3,s3,h5,s5,h6,s6⟩
  norm_num [dot,q₁,q₂,q₀,Fin.sum_univ_three]
  field_simp
  constructor
  · nlinarith
  constructor
  · nlinarith
  constructor
  · nlinarith
  constructor
  · ring
  constructor <;> ring

theorem gradient_eq (v : Fin 3 → ℝ) : gradient v=![2*dot q₁ v,dot q₂ v,0] := by
  funext a
  fin_cases a <;> simp [gradient,moment,dot,Finset.mul_sum,mul_assoc]

theorem gradient_q₁ : gradient q₁=![2,0,0] := by
  rw [gradient_eq,orthonormal.1,dot_symm q₂ q₁,orthonormal.2.2.2.1]
  norm_num

theorem dot_vStar (u : Fin 3 → ℝ) :
    dot u vStar=(2*dot u q₁+dot u q₂)/Real.sqrt 5 := by
  simp [dot,vStar,Fin.sum_univ_three]
  ring

theorem gradient_vStar : gradient vStar=![4/Real.sqrt 5,1/Real.sqrt 5,0] := by
  rw [gradient_eq,dot_vStar,dot_vStar,orthonormal.1,orthonormal.2.1,
    dot_symm q₂ q₁,orthonormal.2.2.2.1]
  ext a
  fin_cases a <;> simp
  ring

theorem vStar_unit : normSq vStar=1 := by
  have h5 := sqrtFacts.2.2.2.2.1
  have s5 := sqrtFacts.2.2.2.2.2.1
  unfold normSq
  rw [dot_vStar,dot_symm vStar q₁,dot_symm vStar q₂,dot_vStar,dot_vStar,
    orthonormal.1,orthonormal.2.1,dot_symm q₂ q₁,orthonormal.2.2.2.1]
  field_simp
  nlinarith

theorem zero_softmax (k : Fin 3) : softmax (fun _ : Fin 3 => 0) k=1/3 := by
  norm_num [softmax,Fin.sum_univ_three]

theorem zero_residual (b k : Fin 3) :
    residual (fun _ : Fin 3 => 0) b k=1/3-(if k=b then 1 else 0) := by
  simp [NeuralGradients.residual,zero_softmax]

theorem actual_moment : Project.FrozenBirthLoss.moment inputs labels baseLogits=moment := by
  unfold Project.FrozenBirthLoss.moment baseLogits
  funext a k
  fin_cases a <;> fin_cases k <;>
    norm_num [inputs,labels,zero_residual,moment,q₁,q₂,Fin.sum_univ_three] <;> ring

theorem actual_incoming (v : Fin 3 → ℝ) :
    Project.FrozenBirthRemainder.incoming inputs labels baseLogits v=gradient v := by
  funext a
  unfold Project.FrozenBirthRemainder.incoming
  rw [actual_moment]
  rfl

theorem gradient_norms : normSq (gradient q₁)=4 ∧ normSq (gradient vStar)=17/5 := by
  rw [gradient_q₁,gradient_vStar]
  have s5 := sqrtFacts.2.2.2.2.2.1
  constructor
  · norm_num [normSq,dot,Fin.sum_univ_three]
  · norm_num [normSq,dot,Fin.sum_univ_three]
    field_simp
    nlinarith

theorem input_moment : Project.FrozenBirthRemainder.inputMoment inputs=16 := by
  have h1 := orthonormal.1
  have h2 := orthonormal.2.1
  unfold Project.FrozenBirthRemainder.inputMoment inputs
  norm_num [Fin.sum_univ_three]
  simp only [dot,Fin.sum_univ_three] at h1 h2
  nlinarith

/-- The displayed three orthonormal vectors span all class directions. -/
theorem basis_expansion (v : Fin 3 → ℝ) (k : Fin 3) :
    v k = dot q₁ v*q₁ k + dot q₂ v*q₂ k + dot q₀ v*q₀ k := by
  rcases sqrtFacts with ⟨h2,s2,h3,s3,h5,s5,h6,s6⟩
  fin_cases k <;> simp [dot,q₁,q₂,q₀,Fin.sum_univ_three]
  all_goals field_simp
  all_goals ring_nf
  all_goals norm_num [s2,s3,s6]

/-- Parseval for the complete class basis, including the class-constant direction. -/
theorem parseval (v : Fin 3 → ℝ) :
    normSq v = (dot q₁ v)^2 + (dot q₂ v)^2 + (dot q₀ v)^2 := by
  have h : normSq v = dot q₁ v * dot v q₁ + dot q₂ v * dot v q₂ +
      dot q₀ v * dot v q₀ := by
    unfold normSq dot
    calc
      _ = ∑ k, v k * (dot q₁ v*q₁ k + dot q₂ v*q₂ k + dot q₀ v*q₀ k) := by
        apply Finset.sum_congr rfl
        intro k _
        rw [← basis_expansion v k]
      _ = _ := by simp only [mul_add,Finset.sum_add_distrib,Finset.mul_sum]; ring
  rw [h,dot_symm v q₁,dot_symm v q₂,dot_symm v q₀]
  ring

theorem candidate_norms : normSq q₀=1 ∧ normSq q₁=1 ∧ normSq vStar=1 :=
  ⟨orthonormal.2.2.1, orthonormal.1, vStar_unit⟩

end Project.BirthWitnessGeometry
