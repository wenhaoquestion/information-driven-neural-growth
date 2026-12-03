import Project.BirthWitnessModel

set_option autoImplicit false
set_option maxHeartbeats 800000

namespace Project.BirthWitnessBounds
open scoped BigOperators
open Project.NeuralGradients Project.BirthWitnessGeometry Project.FrozenBirthRemainder

noncomputable def epsilon : ℝ := 1/100000000
noncomputable def rate : ℝ := 3/1000
noncomputable def updateVector (v : Fin 3 → ℝ) (a : Fin 3) : ℝ :=
  Project.BirthStep.phi epsilon (gradient v a)
noncomputable def width (v : Fin 3 → ℝ) : ℝ := v 0-v 1

private theorem roots :
    0 < Real.sqrt 2 ∧ (Real.sqrt 2)^2=2 ∧
    0 < Real.sqrt 3 ∧ (Real.sqrt 3)^2=3 ∧
    0 < Real.sqrt 5 ∧ (Real.sqrt 5)^2=5 ∧
    0 < Real.sqrt 6 ∧ (Real.sqrt 6)^2=6 := by
  norm_num [Real.sq_sqrt,Real.sqrt_pos.2]

theorem width_values : width q₁=2/Real.sqrt 2 ∧
    width vStar=4/(Real.sqrt 2*Real.sqrt 5) := by
  change (1/Real.sqrt 2-(-1/Real.sqrt 2)=2/Real.sqrt 2) ∧
    (2*(1/Real.sqrt 2)+1/Real.sqrt 6)/Real.sqrt 5-
    (2*(-1/Real.sqrt 2)+1/Real.sqrt 6)/Real.sqrt 5=4/(Real.sqrt 2*Real.sqrt 5)
  constructor <;> ring

theorem width_squares : (width q₁)^2=2 ∧ (width vStar)^2=8/5 := by
  rcases roots with ⟨h2,s2,h3,s3,h5,s5,h6,s6⟩
  rw [width_values.1,width_values.2]
  constructor
  · field_simp
    nlinarith
  · field_simp
    nlinarith [sq_nonneg (Real.sqrt 2*Real.sqrt 5)]

theorem width_positive : 0<width q₁ ∧ 0<width vStar := by
  rw [width_values.1,width_values.2]
  constructor <;> positivity

theorem candidate_intervals :
    (∀ k, q₁ 1≤q₁ k ∧ q₁ k≤q₁ 0) ∧
    (∀ k, vStar 1≤vStar k ∧ vStar k≤vStar 0) := by
  rcases roots with ⟨h2,s2,h3,s3,h5,s5,h6,s6⟩
  have hcomp : 3*Real.sqrt 2≤2*Real.sqrt 6 := by nlinarith
  constructor
  · intro k
    fin_cases k <;> constructor <;> norm_num [q₁]
    all_goals field_simp
    all_goals nlinarith
  · intro k
    fin_cases k <;> constructor <;> norm_num [vStar,q₁,q₂]
    all_goals apply (div_le_div_iff_of_pos_right h5).2
    all_goals field_simp
    all_goals nlinarith

theorem curvature_bounds :
    16*curvatureConstant (width q₁)<26 ∧
    16*curvatureConstant (width vStar)<23 := by
  have h3 := roots.2.2.1
  have s3 := roots.2.2.2.1
  have h3b : 12/7<Real.sqrt 3 := by nlinarith
  have hD1 : width q₁<10/7 := by nlinarith [width_squares.1,width_positive.1]
  have hDs : width vStar<13/10 := by nlinarith [width_squares.2,width_positive.2]
  have ht1 : 64*width q₁/(3*Real.sqrt 3)<18 := by
    apply (div_lt_iff₀ (by positivity)).2
    nlinarith
  have hts : 64*width vStar/(3*Real.sqrt 3)<83/5 := by
    apply (div_lt_iff₀ (by positivity)).2
    nlinarith
  unfold curvatureConstant
  rw [width_squares.1,width_squares.2]
  constructor
  · calc
      _ = 8+64*width q₁/(3*Real.sqrt 3) := by ring
      _ < 26 := by linarith
  · calc
      _ = 32/5+64*width vStar/(3*Real.sqrt 3) := by ring
      _ < 23 := by linarith

theorem l1_gradients :
    (∑ a, |gradient q₁ a|)=2 ∧ (∑ a, |gradient vStar a|)=Real.sqrt 5 := by
  rw [gradient_q₁,gradient_vStar]
  have h5 := roots.2.2.2.2.1
  have s5 := roots.2.2.2.2.2.1
  constructor
  · norm_num [Fin.sum_univ_three]
  · norm_num [Fin.sum_univ_three,abs_of_pos h5,abs_of_pos (by positivity : (0:ℝ)<4/Real.sqrt 5),
      abs_of_pos (by positivity : (0:ℝ)<1/Real.sqrt 5)]
    field_simp
    nlinarith

theorem epsilon_score_gap_lower :
    Real.sqrt 5-2-2*epsilon ≤ Project.BirthStep.score epsilon (gradient vStar)-
      Project.BirthStep.score epsilon (gradient q₁) := by
  have he : 0<epsilon := by norm_num [epsilon]
  have hu := (Project.BirthStep.score_bounds (gradient q₁) he).2
  rw [l1_gradients.1] at hu
  have h5 := roots.2.2.2.2.1
  have s5 := roots.2.2.2.2.2.1
  have ha := Project.BirthStep.coefficient_lower (g:=4/Real.sqrt 5) he
  have hb := Project.BirthStep.coefficient_lower (g:=1/Real.sqrt 5) he
  rw [abs_of_pos (by positivity : (0:ℝ)<4/Real.sqrt 5)] at ha
  rw [abs_of_pos (by positivity : (0:ℝ)<1/Real.sqrt 5)] at hb
  have hs : 4/Real.sqrt 5+1/Real.sqrt 5=Real.sqrt 5 := by field_simp; nlinarith
  have hsc : Project.BirthStep.score epsilon (gradient vStar)=
      (4/Real.sqrt 5)^2/(4/Real.sqrt 5+epsilon)+
      (1/Real.sqrt 5)^2/(1/Real.sqrt 5+epsilon) := by
    rw [gradient_vStar]
    norm_num [Project.BirthStep.score,Fin.sum_univ_three,abs_of_pos h5,
      abs_of_pos (by positivity : (0:ℝ)<4/Real.sqrt 5),
      abs_of_pos (by positivity : (0:ℝ)<1/Real.sqrt 5)]
  rw [hsc]
  linarith

theorem positive_epsilon_score_gap :
    236/1000 < Project.BirthStep.score epsilon (gradient vStar)-
      Project.BirthStep.score epsilon (gradient q₁) := by
  have he : 0<epsilon := by norm_num [epsilon]
  have hu := (Project.BirthStep.score_bounds (gradient q₁) he).2
  rw [l1_gradients.1] at hu
  have h5 := roots.2.2.2.2.1
  have s5 := roots.2.2.2.2.2.1
  have h5b : 44721/20000<Real.sqrt 5 := by nlinarith
  have ha := Project.BirthStep.coefficient_lower (g:=4/Real.sqrt 5) he
  have hb := Project.BirthStep.coefficient_lower (g:=1/Real.sqrt 5) he
  rw [abs_of_pos (by positivity : (0:ℝ)<4/Real.sqrt 5)] at ha
  rw [abs_of_pos (by positivity : (0:ℝ)<1/Real.sqrt 5)] at hb
  have hs : 4/Real.sqrt 5+1/Real.sqrt 5=Real.sqrt 5 := by field_simp; nlinarith
  have hsc : Project.BirthStep.score epsilon (gradient vStar)=
      (4/Real.sqrt 5)^2/(4/Real.sqrt 5+epsilon)+
      (1/Real.sqrt 5)^2/(1/Real.sqrt 5+epsilon) := by
    rw [gradient_vStar]
    norm_num [Project.BirthStep.score,Fin.sum_univ_three,abs_of_pos h5,
      abs_of_pos (by positivity : (0:ℝ)<4/Real.sqrt 5),
      abs_of_pos (by positivity : (0:ℝ)<1/Real.sqrt 5)]
  rw [hsc]
  unfold epsilon at *
  linarith

theorem phi_square_le_one (g : ℝ) : (Project.BirthStep.phi epsilon g)^2≤1 := by
  have he : 0<epsilon := by norm_num [epsilon]
  have hd : 0 < |g| + epsilon := add_pos_of_nonneg_of_pos (abs_nonneg g) he
  have ha : |Project.BirthStep.phi epsilon g|≤1 := by
    unfold Project.BirthStep.phi
    rw [abs_div,abs_of_pos hd]
    exact (div_le_one hd).2 (by linarith)
  nlinarith [sq_abs (Project.BirthStep.phi epsilon g),abs_nonneg (Project.BirthStep.phi epsilon g)]

theorem update_norms : (∑ a, (updateVector q₁ a)^2)≤1 ∧
    (∑ a, (updateVector vStar a)^2)≤2 := by
  unfold updateVector
  rw [gradient_q₁,gradient_vStar]
  constructor
  · simpa [Fin.sum_univ_three,Project.BirthStep.phi] using phi_square_le_one 2
  · have h1:=phi_square_le_one (4/Real.sqrt 5)
    have h2:=phi_square_le_one (1/Real.sqrt 5)
    have hh := add_le_add h1 h2
    norm_num at hh
    simpa [Fin.sum_univ_three,Project.BirthStep.phi] using hh

theorem initial_loss (v : Fin 3 → ℝ) :
    loss inputs labels baseLogits v (fun _ => 0)=Real.log 3 := by
  norm_num [loss,tanhLoss,Project.SoftmaxCurvature.directionalLoss,
    Project.SoftmaxCurvature.directionLogits,baseLogits,preAct,crossEntropy,
    Fin.sum_univ_three]

theorem actual_remainder (v : Fin 3 → ℝ) (hv : ∀ k, v 1≤v k ∧ v k≤v 0) :
    |loss inputs labels baseLogits v (fun a => -rate*updateVector v a)-Real.log 3+
      rate*Project.BirthStep.score epsilon (gradient v)| ≤
      (16*curvatureConstant (width v))/2*rate^2*(∑ a, (updateVector v a)^2) := by
  have h:=batch_remainder inputs labels baseLogits v hv (updateVector v) rate
  rw [actual_incoming,initial_loss,input_moment] at h
  simpa only [updateVector,Project.BirthStep.mul_phi,Project.BirthStep.score,width] using h

/-- The sum of the two actual absolute Taylor remainders is strictly below the source bound. -/
theorem combined_remainder_strict :
    |loss inputs labels baseLogits q₁ (fun a => -rate*updateVector q₁ a)-Real.log 3+
      rate*Project.BirthStep.score epsilon (gradient q₁)|+
    |loss inputs labels baseLogits vStar (fun a => -rate*updateVector vStar a)-Real.log 3+
      rate*Project.BirthStep.score epsilon (gradient vStar)| < 36*rate^2 := by
  have hr : 0<rate^2 := by norm_num [rate]
  have hc (v : Fin 3 → ℝ) (hv : 0<width v) : 0≤16*curvatureConstant (width v)/2*rate^2 := by
    unfold curvatureConstant
    positivity
  have h1 := mul_le_mul_of_nonneg_left update_norms.1 (hc q₁ width_positive.1)
  have hs := mul_le_mul_of_nonneg_left update_norms.2 (hc vStar width_positive.2)
  have h1' : (16*curvatureConstant (width q₁))/2*rate^2*(∑ a, (updateVector q₁ a)^2)<13*rate^2 := by
    nlinarith [mul_pos (sub_pos.mpr curvature_bounds.1) hr]
  have hs' : (16*curvatureConstant (width vStar))/2*rate^2*(∑ a, (updateVector vStar a)^2)<23*rate^2 := by
    nlinarith [mul_pos (sub_pos.mpr curvature_bounds.2) hr]
  have hb := add_lt_add ((actual_remainder q₁ candidate_intervals.1).trans_lt h1')
    ((actual_remainder vStar candidate_intervals.2).trans_lt hs')
  linarith

theorem frozen_loss_gap :
    loss inputs labels baseLogits q₁ (fun a => -rate*updateVector q₁ a)-
      loss inputs labels baseLogits vStar (fun a => -rate*updateVector vStar a) >
      384/1000000 := by
  have h1:=actual_remainder q₁ candidate_intervals.1
  have hs:=actual_remainder vStar candidate_intervals.2
  have h1c:=curvature_bounds.1
  have hsc:=curvature_bounds.2
  have h1u:=update_norms.1
  have hsu:=update_norms.2
  have hnon (v : Fin 3 → ℝ) : 0≤∑ a, (updateVector v a)^2 := Finset.sum_nonneg (fun _ _ => sq_nonneg _)
  have h1upper : (16*curvatureConstant (width q₁))/2*rate^2*(∑ a, (updateVector q₁ a)^2)≤13*rate^2 := by
    unfold rate
    nlinarith [mul_nonneg (sub_nonneg.mpr h1c.le) (hnon q₁)]
  have hsupper : (16*curvatureConstant (width vStar))/2*rate^2*(∑ a, (updateVector vStar a)^2)≤23*rate^2 := by
    unfold rate
    nlinarith [mul_nonneg (sub_nonneg.mpr hsc.le) (hnon vStar)]
  have hl:= (abs_le.mp (h1.trans h1upper)).1
  have hu:= (abs_le.mp (hs.trans hsupper)).2
  have hg:=positive_epsilon_score_gap
  unfold rate at *
  nlinarith

theorem complete_ordinary_adam_loss_gap {β₁ β₂ : ℝ} (hb₁ : β₁<1) (hb₂ : β₂<1) :
    Project.DuplicationConjugacy.evaluationCE
        (Project.BirthWitnessModel.after β₁ β₂ epsilon rate q₁) Project.BirthWitnessModel.batch-
      Project.DuplicationConjugacy.evaluationCE
        (Project.BirthWitnessModel.after β₁ β₂ epsilon rate vStar) Project.BirthWitnessModel.batch >
      384/1000000 := by
  rw [Project.BirthWitnessModel.complete_step_loss hb₁ hb₂ epsilon rate q₁
    Project.BirthWitnessModel.norms_below_five.1.le,
    Project.BirthWitnessModel.complete_step_loss hb₁ hb₂ epsilon rate vStar
    Project.BirthWitnessModel.norms_below_five.2.le]
  exact frozen_loss_gap

theorem class_range_eq_width (v : Fin 3 → ℝ) (hv : ∀ k, v 1≤v k ∧ v k≤v 0) :
    classRange v=width v := by
  have hlo : classMinimum v=v 1 :=
    le_antisymm (class_extrema_bounds v 1).1
      (Finset.le_inf' Finset.univ_nonempty v (fun k _ => (hv k).1))
  have hhi : classMaximum v=v 0 :=
    le_antisymm (Finset.sup'_le Finset.univ_nonempty v (fun k _ => (hv k).2))
      (class_extrema_bounds v 0).2
  simp only [classRange,hlo,hhi,width]

theorem class_range_values : classRange q₁=Real.sqrt 2 ∧
    classRange vStar=2*Real.sqrt (2/5) := by
  rw [class_range_eq_width q₁ candidate_intervals.1,
    class_range_eq_width vStar candidate_intervals.2]
  have hs1 : (Real.sqrt 2)^2=2 := Real.sq_sqrt (by norm_num)
  have hs2 : (Real.sqrt (2/5))^2=2/5 := Real.sq_sqrt (by norm_num)
  constructor
  · nlinarith [width_squares.1,width_positive.1,Real.sqrt_nonneg 2]
  · nlinarith [width_squares.2,width_positive.2,Real.sqrt_nonneg (2/5)]

theorem curvature_exact :
    16*curvatureConstant (classRange q₁)=8+64/3*Real.sqrt (2/3) ∧
    16*curvatureConstant (classRange vStar)=32/5+128/3*Real.sqrt (2/15) := by
  have hs1 : Real.sqrt (2/3)=Real.sqrt 2/Real.sqrt 3 := Real.sqrt_div (by norm_num) _
  have hs2 : Real.sqrt (2/15)=Real.sqrt (2/5)/Real.sqrt 3 := by
    rw [← Real.sqrt_div (by norm_num : (0:ℝ)≤2/5)]
    norm_num
  have hw1 : (classRange q₁)^2=2 := by
    rw [class_range_eq_width q₁ candidate_intervals.1]
    exact width_squares.1
  have hws : (classRange vStar)^2=8/5 := by
    rw [class_range_eq_width vStar candidate_intervals.2]
    exact width_squares.2
  unfold curvatureConstant
  rw [hw1,hws,class_range_values.1,class_range_values.2,hs1,hs2]
  constructor <;> ring

/-- Exact rational constants for .9, .999, 1e-8, .003 and the source norm floor. -/
noncomputable def sourceAfter (v : Fin 3 → ℝ) :
    Project.DuplicationConjugacy.State (Fin 3) (Fin 2) (Fin 3) :=
  Project.BirthWitnessModel.floorAfter (9/10) (999/1000) epsilon rate v

theorem source_hyperparameters :
    (0:ℝ)<9/10 ∧ (9/10:ℝ)<1 ∧ (0:ℝ)<999/1000 ∧ (999/1000:ℝ)<1 ∧
    epsilon=1/100000000 ∧ 0<epsilon ∧ rate=3/1000 ∧ 0<rate := by
  norm_num [epsilon,rate]

theorem source_denominators_positive (v : Fin 3 → ℝ) :
    Project.DuplicationConjugacy.PositiveDenominators (999/1000) epsilon
      (Project.BirthWitnessModel.initial v)
      (Project.DuplicationConjugacy.clippedGradient
        (Project.DuplicationConjugacy.floorClipFactor 5 Project.BirthWitnessModel.sourceNormFloor)
        (Project.DuplicationConjugacy.rawGradient Project.BirthWitnessModel.batch
          (Project.BirthWitnessModel.initial v))) :=
  Project.DuplicationConjugacy.positive_epsilon_denominators (by norm_num [epsilon]) _ _

theorem source_complete_step_loss (v : Fin 3 → ℝ)
    (hv : Project.DuplicationConjugacy.norm
      (Project.DuplicationConjugacy.rawGradient Project.BirthWitnessModel.batch
        (Project.BirthWitnessModel.initial v))≤5) :
    Project.DuplicationConjugacy.evaluationCE (sourceAfter v) Project.BirthWitnessModel.batch=
      loss inputs labels baseLogits v (fun a => -rate*updateVector v a) := by
  unfold sourceAfter
  rw [Project.BirthWitnessModel.floor_after_eq_after _ _ _ _ v hv]
  exact Project.BirthWitnessModel.complete_step_loss (by norm_num) (by norm_num) epsilon rate v hv

/-- Actual all-parameter Adam CE at the source constants; no reachability or gradient premise. -/
theorem source_adam_strict_CE_gap :
    Project.DuplicationConjugacy.evaluationCE (sourceAfter q₁) Project.BirthWitnessModel.batch-
      Project.DuplicationConjugacy.evaluationCE (sourceAfter vStar) Project.BirthWitnessModel.batch >
      384/1000000 := by
  rw [source_complete_step_loss q₁ Project.BirthWitnessModel.norms_below_five.1.le,
    source_complete_step_loss vStar Project.BirthWitnessModel.norms_below_five.2.le]
  exact frozen_loss_gap

end Project.BirthWitnessBounds

