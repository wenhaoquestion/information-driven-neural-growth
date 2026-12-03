import Project.OrientationWitnessGeometry
import Project.OrientationWitnessModel
import Project.BirthWitnessSpectral

set_option autoImplicit false
set_option maxHeartbeats 800000

namespace Project.OrientationWitnessBounds
open scoped BigOperators
open Project.BirthWitnessGeometry Project.OrientationWitnessGeometry
open Project.OrthogonalBirthRemainder Project.OrthogonalBirthControl

noncomputable def epsilon : ℝ := 1/100000000
noncomputable def rate : ℝ := 3/1000
noncomputable def updateBlock (v : Fin 2 → Fin 3 → ℝ) (j : Fin 2) (a : Fin 3) : ℝ :=
  Project.BirthStep.phi epsilon (gradient (v j) a)
noncomputable def afterLoss (v : Fin 2 → Fin 3 → ℝ) : ℝ :=
  Project.FrozenBirthLoss.loss inputs labels baseLogits
    (fun j a => -rate*updateBlock v j a) v

theorem curvature_bound : 16*blockConstant 1<26 := by
  have h2 : 0<Real.sqrt 2 := by positivity
  have s2 : (Real.sqrt 2)^2=2 := by norm_num
  have h3 : 0<Real.sqrt 3 := by positivity
  have s3 : (Real.sqrt 3)^2=3 := by norm_num
  have h2b : Real.sqrt 2<10/7 := by nlinarith
  have h3b : 12/7<Real.sqrt 3 := by nlinarith
  have ht : 64*Real.sqrt 2/(3*Real.sqrt 3)<18 := by
    apply (div_lt_iff₀ (by positivity)).2
    nlinarith
  unfold blockConstant
  calc
    _ = 8+64*Real.sqrt 2/(3*Real.sqrt 3) := by ring
    _ < 26 := by linarith

theorem actual_hessian_bound (v : Fin 2 → Fin 3 → ℝ) (hv : Frame v)
    (U : EuclideanSpace ℝ (Fin 2 × Fin 3)) :
    ‖fderiv ℝ (fderiv ℝ (euclideanLoss inputs labels baseLogits v)) U‖<26 := by
  have h := newborn_block_hessian_norm inputs labels baseLogits v hv 1 (by norm_num) U
  simp only [one_mul, Project.BirthWitnessGeometry.input_moment] at h
  exact h.trans_lt curvature_bound

theorem initial_loss (v : Fin 2 → Fin 3 → ℝ) :
    Project.FrozenBirthLoss.loss inputs labels baseLogits (fun _ _ => 0) v=Real.log 3 := by
  norm_num [Project.FrozenBirthLoss.loss,Project.FrozenBirthLoss.zero_logits,
    baseLogits,labels,Project.NeuralGradients.crossEntropy,Fin.sum_univ_three]

theorem actual_remainder (v : Fin 2 → Fin 3 → ℝ) (hv : Frame v) :
    |afterLoss v-Real.log 3+rate*blockScore epsilon (fun j => gradient (v j))| ≤
      (16*blockConstant 1)/2*rate^2*squaredNorm (updateBlock v) := by
  have h := newborn_block_adam_remainder inputs labels baseLogits v hv 1
    (by norm_num) epsilon 1 rate (by norm_num [epsilon]) (by norm_num)
    (by norm_num [rate])
  simp only [one_mul,div_one] at h
  rw [initial_loss,Project.BirthWitnessGeometry.input_moment,actual_moment] at h
  exact h

theorem same_projector (c d : Fin 3) :
    (∑ j, rotated j c*rotated j d)=(∑ j, D j c*D j d) :=
  rotate_projector D Q orthogonal_Q c d

theorem same_span (w : Fin 3 → ℝ) :
    (∃ a : Fin 2 → ℝ, ∀ c, w c=∑ j, a j*rotated j c) ↔
      (∃ b : Fin 2 → ℝ, ∀ c, w c=∑ j, b j*D j c) :=
  rotate_linear_combinations D Q orthogonal_Q w

theorem same_unit_scale (j : Fin 2) :
    Real.sqrt (∑ c, (D j c)^2)=1 ∧ Real.sqrt (∑ c, (rotated j c)^2)=1 := by
  simpa only [one_mul,rotated] using scaled_frame_row_norm (fun c j => D j c)
    frame_D (by norm_num : (0:ℝ)<1) Q orthogonal_Q j

theorem source_svd_directions :
    Project.BirthWitnessSpectral.sourceLeftGram q₁=(fun k => 4*q₁ k) ∧
    Project.BirthWitnessSpectral.sourceLeftGram q₂=q₂ := by
  simp only [Project.BirthWitnessSpectral.source_left_gram_eq]
  exact ⟨Project.BirthWitnessSpectral.gram_basis.1,Project.BirthWitnessSpectral.gram_basis.2.1⟩

theorem complete_norms :
    Project.DuplicationConjugacy.norm (Project.DuplicationConjugacy.rawGradient
      Project.BirthWitnessModel.batch (Project.OrientationWitnessModel.initial D))=Real.sqrt 5 ∧
    Project.DuplicationConjugacy.norm (Project.DuplicationConjugacy.rawGradient
      Project.BirthWitnessModel.batch (Project.OrientationWitnessModel.initial rotated))=Real.sqrt 5 := by
  rw [Project.OrientationWitnessModel.actual_gradient_norm,
    Project.OrientationWitnessModel.actual_gradient_norm]
  exact ⟨congrArg Real.sqrt gradient_squaredNorm.1,congrArg Real.sqrt gradient_squaredNorm.2⟩

theorem complete_norms_below_five :
    Project.DuplicationConjugacy.norm (Project.DuplicationConjugacy.rawGradient
      Project.BirthWitnessModel.batch (Project.OrientationWitnessModel.initial D))<5 ∧
    Project.DuplicationConjugacy.norm (Project.DuplicationConjugacy.rawGradient
      Project.BirthWitnessModel.batch (Project.OrientationWitnessModel.initial rotated))<5 := by
  rw [complete_norms.1,complete_norms.2]
  constructor <;> rw [Real.sqrt_lt' (by norm_num : (0:ℝ)<5)] <;> norm_num

theorem update_norms : squaredNorm (updateBlock D)≤2 ∧
    squaredNorm (updateBlock rotated)≤4 :=
  phi_norm_bounds epsilon (by norm_num [epsilon])

theorem combined_remainder_strict :
    |afterLoss D-Real.log 3+rate*blockScore epsilon g|+
    |afterLoss rotated-Real.log 3+rate*blockScore epsilon gRot|<78*rate^2 := by
  have hc : 0≤(16*blockConstant 1)/2*rate^2 := by unfold blockConstant; positivity
  have h1 := mul_le_mul_of_nonneg_left update_norms.1 hc
  have h2 := mul_le_mul_of_nonneg_left update_norms.2 hc
  have h1' : (16*blockConstant 1)/2*rate^2*squaredNorm (updateBlock D)<26*rate^2 := by
    have h := curvature_bound
    norm_num [rate] at *
    linarith
  have h2' : (16*blockConstant 1)/2*rate^2*squaredNorm (updateBlock rotated)<52*rate^2 := by
    have h := curvature_bound
    norm_num [rate] at *
    linarith
  calc
    _ < 26*rate^2+52*rate^2 := add_lt_add ((actual_remainder D frame_D).trans_lt h1')
      ((actual_remainder rotated frame_rotated).trans_lt h2')
    _ = 78*rate^2 := by ring

theorem frozen_loss_gap : afterLoss D-afterLoss rotated>1509/500000 := by
  have hr := combined_remainder_strict
  have hg := epsilon_score_gap
  have hl := neg_abs_le (afterLoss D-Real.log 3+rate*blockScore epsilon g)
  have hu := le_abs_self (afterLoss rotated-Real.log 3+rate*blockScore epsilon gRot)
  change blockScore epsilon gRot-blockScore epsilon g>31/25 at hg
  norm_num [rate] at *
  linarith

noncomputable def sourceAfter (v : Fin 2 → Fin 3 → ℝ) :=
  Project.OrientationWitnessModel.after (9/10) (999/1000) epsilon rate v

theorem source_complete_step_loss (v : Fin 2 → Fin 3 → ℝ)
    (hv : Project.DuplicationConjugacy.norm (Project.DuplicationConjugacy.rawGradient
      Project.BirthWitnessModel.batch (Project.OrientationWitnessModel.initial v))≤5) :
    Project.DuplicationConjugacy.evaluationCE (sourceAfter v) Project.BirthWitnessModel.batch=afterLoss v := by
  exact Project.OrientationWitnessModel.complete_step_loss (by norm_num) (by norm_num)
    epsilon rate v hv

/-- Original O3's actual finite-rate endpoint, with no added premises. -/
theorem source_adam_strict_CE_gap :
    Project.DuplicationConjugacy.evaluationCE (sourceAfter D) Project.BirthWitnessModel.batch-
      Project.DuplicationConjugacy.evaluationCE (sourceAfter rotated) Project.BirthWitnessModel.batch>
      1509/500000 := by
  rw [source_complete_step_loss D complete_norms_below_five.1.le,
    source_complete_step_loss rotated complete_norms_below_five.2.le]
  exact frozen_loss_gap

end Project.OrientationWitnessBounds
