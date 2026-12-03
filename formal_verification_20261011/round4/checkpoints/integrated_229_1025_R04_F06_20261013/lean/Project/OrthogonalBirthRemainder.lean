import Project.FrozenBirthRemainder
import Project.OrthogonalBirthControl
import Project.HessianRayleighBridge
import Mathlib.Analysis.InnerProductSpace.PiL2

set_option autoImplicit false
set_option maxHeartbeats 700000

namespace Project.OrthogonalBirthRemainder
open scoped BigOperators
open Project.NeuralGradients Project.SoftmaxCurvature
open Project.FrozenBirthRemainder

/-- Columns of the fixed output frame, stored as outgoing rows. -/
def Frame {K C : Type*} [Fintype C] [DecidableEq K] (D : K → C → ℝ) : Prop :=
  ∀ j l, (∑ c, D j c * D l c) = if j=l then 1 else 0

theorem frame_pairing {K C : Type*} [Fintype K] [Fintype C] [DecidableEq K]
    (D : K → C → ℝ) (hD : Frame D) (a b : K → ℝ) :
    (∑ c, (∑ j, D j c*a j)*(∑ l, D l c*b l)) = ∑ j, a j*b j := by
  calc
    _ = ∑ j, ∑ l, a j*b l*(∑ c, D j c*D l c) := by
      simp only [Finset.sum_mul_sum]
      simp only [Finset.mul_sum]
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl
      intro j _
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl
      intro l _
      apply Finset.sum_congr rfl
      intro c _
      ring
    _ = _ := by
      change ∀ j l, (∑ c, D j c*D l c) = if j=l then 1 else 0 at hD
      simp [hD]

theorem coordinate_range_sq {C : Type*} [Fintype C] [DecidableEq C]
    (v : C → ℝ) (c d : C) : (v c-v d)^2 ≤ 2*(∑ k, (v k)^2) := by
  by_cases h : c=d
  · subst d
    simp only [sub_self, ne_eq, OfNat.ofNat_ne_zero, not_false_eq_true, zero_pow]
    positivity
  · have hs : (v c)^2+(v d)^2 ≤ ∑ k, (v k)^2 := by
      have hh := Finset.sum_le_sum_of_subset_of_nonneg
        (s := {c,d}) (t := Finset.univ) (f := fun k => (v k)^2)
        (Finset.subset_univ _) (fun k _ _ => sq_nonneg (v k))
      simpa [h] using hh
    nlinarith [sq_nonneg (v c+v d)]

theorem classRange_sq {C : Type*} [Fintype C] [Nonempty C] [DecidableEq C]
    (v : C → ℝ) : (classRange v)^2 ≤ 2*(∑ k, (v k)^2) := by
  obtain ⟨c, _, hc⟩ := Finset.exists_mem_eq_sup' Finset.univ_nonempty v
  obtain ⟨d, _, hd⟩ := Finset.exists_mem_eq_inf' Finset.univ_nonempty v
  simpa only [classRange, classMaximum, classMinimum, hc, hd] using coordinate_range_sq v c d

theorem variance_euclidean_bound {C : Type*} [Fintype C] [Nonempty C] [DecidableEq C]
    (p v : C → ℝ) (hp : ∀ c, 0 ≤ p c) (hs : ∑ c, p c = 1) :
    variance p v ≤ (∑ c, (v c)^2)/2 := by
  have hv := variance_range_bound p v hp hs (class_extrema_bounds v)
  have hr := classRange_sq v
  change variance p v ≤ (classRange v)^2/4 at hv
  linarith

theorem frame_column_range {K C : Type*} [Fintype C] [Nonempty C]
    [DecidableEq K] [DecidableEq C] (D : K → C → ℝ) (hD : Frame D)
    (s : ℝ) (hs : 0 ≤ s) (j : K) :
    classRange (fun c => s*D j c) ≤ Real.sqrt 2*s := by
  have hn : (∑ c, (s*D j c)^2) = s^2 := by
    calc
      _ = s^2*(∑ c, D j c*D j c) := by
        rw [Finset.mul_sum]
        apply Finset.sum_congr rfl
        intro c _
        ring
      _ = s^2 := by rw [hD j j]; simp
  have hh := classRange_sq (fun c => s*D j c)
  rw [hn] at hh
  have hsqrt := Real.sq_sqrt (show (0 : ℝ) ≤ 2 by norm_num)
  have hs0 := Real.sqrt_nonneg (2 : ℝ)
  have hp : 0 ≤ Real.sqrt 2*s := mul_nonneg hs0 hs
  nlinarith [sq_nonneg (classRange (fun c => s*D j c)-Real.sqrt 2*s)]

theorem frame_residual_bound {K C : Type*} [Fintype C] [Nonempty C]
    [DecidableEq K] [DecidableEq C] (D : K → C → ℝ) (hD : Frame D)
    (s : ℝ) (hs : 0 ≤ s) (p : C → ℝ) (hp : ∀ c, 0 ≤ p c)
    (hsum : ∑ c, p c = 1) (y : C) (j : K) :
    |mean p (fun c => s*D j c)-s*D j y| ≤ Real.sqrt 2*s :=
  (mean_label_difference_bound p _ hp hsum (class_extrema_bounds _) y).trans
    (frame_column_range D hD s hs j)

/-- The actual nonlinear logit path for a direction in preactivation space. -/
noncomputable def blockLogits {K C : Type*} [Fintype K]
    (z : C → ℝ) (v : K → C → ℝ) (u a : K → ℝ) (t : ℝ) (c : C) : ℝ :=
  z c+∑ j, v j c*Real.tanh (u j+t*a j)

noncomputable def logitSlope {K C : Type*} [Fintype K]
    (v : K → C → ℝ) (u a : K → ℝ) (t : ℝ) (c : C) : ℝ :=
  ∑ j, v j c*(1-(Real.tanh (u j+t*a j))^2)*a j

noncomputable def logitCurvature {K C : Type*} [Fintype K]
    (v : K → C → ℝ) (u a : K → ℝ) (t : ℝ) (c : C) : ℝ :=
  ∑ j, v j c*(-2*Real.tanh (u j+t*a j)*(1-(Real.tanh (u j+t*a j))^2))*(a j)^2

noncomputable def blockLoss {K C : Type*} [Fintype K] [Fintype C]
    (z : C → ℝ) (v : K → C → ℝ) (u a : K → ℝ) (y : C) (t : ℝ) : ℝ :=
  crossEntropy (blockLogits z v u a t) y

noncomputable def blockSlope {K C : Type*} [Fintype K] [Fintype C]
    (z : C → ℝ) (v : K → C → ℝ) (u a : K → ℝ) (y : C) (t : ℝ) : ℝ :=
  mean (softmax (blockLogits z v u a t)) (logitSlope v u a t)-logitSlope v u a t y

noncomputable def blockCurvature {K C : Type*} [Fintype K] [Fintype C]
    (z : C → ℝ) (v : K → C → ℝ) (u a : K → ℝ) (y : C) (t : ℝ) : ℝ :=
  variance (softmax (blockLogits z v u a t)) (logitSlope v u a t)+
  mean (softmax (blockLogits z v u a t)) (logitCurvature v u a t)-logitCurvature v u a t y

theorem blockLogits_hasDerivAt {K C : Type*} [Fintype K]
    (z : C → ℝ) (v : K → C → ℝ) (u a : K → ℝ) (t : ℝ) (c : C) :
    HasDerivAt (fun r => blockLogits z v u a r c) (logitSlope v u a t c) t := by
  have h j := ((tanh_hasDerivAt (u j+t*a j)).comp t
    (by simpa only [one_mul, id_eq] using ((hasDerivAt_id t).mul_const (a j)).const_add (u j))).const_mul (v j c)
  apply ((HasDerivAt.fun_sum (u := Finset.univ) (fun j _ => h j)).const_add (z c)).congr_deriv
  unfold logitSlope
  apply Finset.sum_congr rfl
  intro j _
  ring

theorem logitSlope_hasDerivAt {K C : Type*} [Fintype K]
    (v : K → C → ℝ) (u a : K → ℝ) (t : ℝ) (c : C) :
    HasDerivAt (fun r => logitSlope v u a r c) (logitCurvature v u a t c) t := by
  have h j := (((tanh_slope_hasDerivAt (u j+t*a j)).comp t
    (by simpa only [one_mul, id_eq] using ((hasDerivAt_id t).mul_const (a j)).const_add (u j))).const_mul (v j c)).mul_const (a j)
  apply (HasDerivAt.fun_sum (u := Finset.univ) (fun j _ => h j)).congr_deriv
  unfold logitCurvature
  apply Finset.sum_congr rfl
  intro j _
  ring

theorem softmax_path_hasDerivAt {C : Type*} [Fintype C]
    (z : C → ℝ → ℝ) (dz : C → ℝ) (y k : C) (t : ℝ)
    (hz : ∀ c, HasDerivAt (z c) (dz c) t) :
    HasDerivAt (fun r => softmax (fun c => z c r) k)
      (softmax (fun c => z c t) k*(dz k-mean (softmax (fun c => z c t)) dz)) t := by
  have hden := HasDerivAt.fun_sum (u := Finset.univ) (fun c _ => (hz c).exp)
  have h := (hz k).exp.div hden (exp_sum_pos (fun c => z c t) y).ne'
  apply h.congr_deriv
  unfold softmax mean
  simp only [div_mul_eq_mul_div, ← Finset.sum_div]
  field_simp [(exp_sum_pos (fun c => z c t) y).ne']

theorem blockLoss_hasDerivAt {K C : Type*} [Fintype K] [Fintype C] [DecidableEq C]
    (z : C → ℝ) (v : K → C → ℝ) (u a : K → ℝ) (y : C) (t : ℝ) :
    HasDerivAt (blockLoss z v u a y) (blockSlope z v u a y t) t := by
  have h := crossEntropy_hasDerivAt (fun c r => blockLogits z v u a r c)
    (logitSlope v u a t) y t (blockLogits_hasDerivAt z v u a t)
  apply h.congr_deriv
  simp [blockSlope, Project.NeuralGradients.residual, mean, sub_mul, Finset.sum_sub_distrib]

theorem blockSlope_hasDerivAt {K C : Type*} [Fintype K] [Fintype C]
    (z : C → ℝ) (v : K → C → ℝ) (u a : K → ℝ) (y : C) (t : ℝ) :
    HasDerivAt (blockSlope z v u a y) (blockCurvature z v u a y t) t := by
  let p := softmax (blockLogits z v u a t)
  let d := logitSlope v u a t
  let e := logitCurvature v u a t
  have h := (HasDerivAt.fun_sum (u := Finset.univ) (fun c _ =>
    (softmax_path_hasDerivAt (fun c r => blockLogits z v u a r c) d y c t
      (blockLogits_hasDerivAt z v u a t)).mul (logitSlope_hasDerivAt v u a t c))).sub
    (logitSlope_hasDerivAt v u a t y)
  apply h.congr_deriv
  change (∑ c, ((p c*(d c-mean p d))*d c+p c*e c))-e y = _
  change _ = variance p d+mean p e-e y
  unfold variance mean
  simp only [mul_sub, Finset.sum_add_distrib, sub_mul, Finset.sum_sub_distrib]
  have he : (∑ c, p c*(∑ l, p l*d l)*d c) = (∑ c, p c*d c)^2 := by
    rw [pow_two, Finset.sum_mul]
    apply Finset.sum_congr rfl
    intro c _
    ring
  rw [he]
  congr 3
  apply Finset.sum_congr rfl
  intro c _
  ring

theorem blockLoss_second_deriv {K C : Type*} [Fintype K] [Fintype C] [DecidableEq C]
    (z : C → ℝ) (v : K → C → ℝ) (u a : K → ℝ) (y : C) (t : ℝ) :
    deriv (deriv (blockLoss z v u a y)) t = blockCurvature z v u a y t := by
  have he : deriv (blockLoss z v u a y) = blockSlope z v u a y :=
    funext (fun r => (blockLoss_hasDerivAt z v u a y r).deriv)
  rw [he]
  exact (blockSlope_hasDerivAt z v u a y t).deriv

noncomputable def blockConstant (s : ℝ) : ℝ := s^2/2+4*Real.sqrt 2*s/(3*Real.sqrt 3)

theorem logitSlope_norm {K C : Type*} [Fintype K] [Fintype C] [DecidableEq K]
    (D : K → C → ℝ) (hD : Frame D) (s : ℝ) (u a : K → ℝ) (t : ℝ) :
    (∑ c, (logitSlope (fun j c => s*D j c) u a t c)^2) ≤ s^2*(∑ j, (a j)^2) := by
  let b := fun j => s*(1-(Real.tanh (u j+t*a j))^2)*a j
  have he (c : C) : logitSlope (fun j c => s*D j c) u a t c = ∑ j, D j c*b j := by
    unfold logitSlope
    apply Finset.sum_congr rfl
    intro j _
    dsimp [b]
    ring
  simp only [he]
  have hf := frame_pairing D hD b b
  simp only [← pow_two] at hf
  rw [hf, Finset.mul_sum]
  apply Finset.sum_le_sum
  intro j _
  have ht0 : 0 ≤ 1-(Real.tanh (u j+t*a j))^2 := (sub_pos.mpr (Real.tanh_sq_lt_one _)).le
  have ht1 : 1-(Real.tanh (u j+t*a j))^2 ≤ 1 := by nlinarith [sq_nonneg (Real.tanh (u j+t*a j))]
  have ht : (1-(Real.tanh (u j+t*a j))^2)^2 ≤ 1 := by nlinarith
  calc
    (b j)^2 = (s^2*(a j)^2)*(1-(Real.tanh (u j+t*a j))^2)^2 := by dsimp [b]; ring
    _ ≤ (s^2*(a j)^2)*1 := mul_le_mul_of_nonneg_left ht (by positivity)
    _ = _ := mul_one _

theorem curvature_expansion {K C : Type*} [Fintype K] [Fintype C]
    (z : C → ℝ) (v : K → C → ℝ) (u a : K → ℝ) (y : C) (t : ℝ) :
    blockCurvature z v u a y t =
      variance (softmax (blockLogits z v u a t)) (logitSlope v u a t)+
      ∑ j, (mean (softmax (blockLogits z v u a t)) (v j)-v j y)*
        (-2*Real.tanh (u j+t*a j)*(1-(Real.tanh (u j+t*a j))^2))*(a j)^2 := by
  unfold blockCurvature
  rw [add_sub_assoc]
  congr 1
  unfold mean logitCurvature
  simp only [Finset.mul_sum]
  rw [Finset.sum_comm, ← Finset.sum_sub_distrib]
  apply Finset.sum_congr rfl
  intro j _
  rw [sub_mul, sub_mul, Finset.sum_mul, Finset.sum_mul]
  congr 1
  apply Finset.sum_congr rfl
  intro c _
  ring

theorem blockCurvature_bound {K C : Type*} [Fintype K] [Fintype C] [Nonempty C]
    [DecidableEq K] [DecidableEq C] (D : K → C → ℝ) (hD : Frame D)
    (s : ℝ) (hs : 0 ≤ s) (z : C → ℝ) (u a : K → ℝ) (y : C) (t : ℝ) :
    |blockCurvature z (fun j c => s*D j c) u a y t| ≤ blockConstant s*(∑ j, (a j)^2) := by
  let v := fun j c => s*D j c
  let p := softmax (blockLogits z v u a t)
  have hp : ∀ c, 0 ≤ p c := softmax_nonnegative _ y
  have hsum : ∑ c, p c=1 := softmax_sum _ y
  have hfirst : |variance p (logitSlope v u a t)| ≤ (s^2/2)*(∑ j, (a j)^2) := by
    rw [abs_of_nonneg (variance_nonnegative _ _ hp hsum)]
    have hv := variance_euclidean_bound p (logitSlope v u a t) hp hsum
    have hn := logitSlope_norm D hD s u a t
    dsimp [v] at hv ⊢
    nlinarith
  have hsecond : |∑ j, (mean p (v j)-v j y)*
        (-2*Real.tanh (u j+t*a j)*(1-(Real.tanh (u j+t*a j))^2))*(a j)^2| ≤
      (Real.sqrt 2*s)*(4/(3*Real.sqrt 3))*(∑ j, (a j)^2) := by
    calc
      _ ≤ ∑ j, |(mean p (v j)-v j y)*
          (-2*Real.tanh (u j+t*a j)*(1-(Real.tanh (u j+t*a j))^2))*(a j)^2| :=
        Finset.abs_sum_le_sum_abs _ _
      _ ≤ ∑ j, ((Real.sqrt 2*s)*(4/(3*Real.sqrt 3)))*(a j)^2 := by
        apply Finset.sum_le_sum
        intro j _
        rw [abs_mul, abs_mul, abs_sq]
        exact mul_le_mul_of_nonneg_right
          (mul_le_mul (frame_residual_bound D hD s hs p hp hsum y j)
            (tanh_second_bound _) (abs_nonneg _) (by positivity)) (sq_nonneg _)
      _ = _ := (Finset.mul_sum _ _ _).symm
  rw [curvature_expansion]
  refine (abs_add_le _ _).trans ((add_le_add hfirst hsecond).trans ?_)
  dsimp [blockConstant]
  apply le_of_eq
  ring

theorem blockLoss_contDiff {K C : Type*} [Fintype K] [Fintype C]
    (z : C → ℝ) (v : K → C → ℝ) (u a : K → ℝ) (y : C) :
    ContDiff ℝ 2 (blockLoss z v u a y) := by
  have hz (c : C) : ContDiff ℝ 2 (fun t => blockLogits z v u a t c) := by
    exact contDiff_const.add (ContDiff.sum (fun j _ =>
      contDiff_const.mul (tanh_contDiff.comp (contDiff_const.add (contDiff_id.mul contDiff_const)))))
  exact ((ContDiff.sum (fun c _ => (hz c).exp)).log
    (fun t => (exp_sum_pos (blockLogits z v u a t) y).ne')).sub (hz y)

/-- Incoming arrays use every augmented coordinate, including the trained bias row. -/
noncomputable def squaredNorm {K A : Type*} [Fintype K] [Fintype A]
    (E : K → A → ℝ) : ℝ := ∑ j, ∑ a, (E j a)^2

noncomputable def lineLoss {B A K C : Type*} [Fintype B] [Fintype A]
    [Fintype K] [Fintype C] (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ)
    (v : K → C → ℝ) (U E : K → A → ℝ) (t : ℝ) : ℝ :=
  Project.FrozenBirthLoss.loss X Y Z (fun j a => U j a+t*E j a) v

noncomputable def lineSlope {B A K C : Type*} [Fintype B] [Fintype A]
    [Fintype K] [Fintype C] (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ)
    (v : K → C → ℝ) (U E : K → A → ℝ) (t : ℝ) : ℝ :=
  (∑ b, blockSlope (Z b) v (fun j => preAct (X b) (U j))
    (fun j => preAct (X b) (E j)) (Y b) t)/Fintype.card B

noncomputable def lineCurvature {B A K C : Type*} [Fintype B] [Fintype A]
    [Fintype K] [Fintype C] (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ)
    (v : K → C → ℝ) (U E : K → A → ℝ) (t : ℝ) : ℝ :=
  (∑ b, blockCurvature (Z b) v (fun j => preAct (X b) (U j))
    (fun j => preAct (X b) (E j)) (Y b) t)/Fintype.card B

theorem lineLoss_eq {B A K C : Type*} [Fintype B] [Fintype A]
    [Fintype K] [Fintype C] (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ)
    (v : K → C → ℝ) (U E : K → A → ℝ) (t : ℝ) :
    lineLoss X Y Z v U E t = (∑ b, blockLoss (Z b) v
      (fun j => preAct (X b) (U j)) (fun j => preAct (X b) (E j)) (Y b) t)/Fintype.card B := by
  unfold lineLoss Project.FrozenBirthLoss.loss blockLoss
  congr 1
  apply Finset.sum_congr rfl
  intro b _
  congr 1
  funext c
  unfold logits blockLogits activation
  rw [add_comm]
  congr 1
  apply Finset.sum_congr rfl
  intro j _
  rw [mul_comm]
  congr 1
  unfold preAct
  simp only [mul_add, Finset.sum_add_distrib]
  rw [Finset.mul_sum]
  congr 2
  apply Finset.sum_congr rfl
  intro a _
  ring

theorem lineLoss_hasDerivAt {B A K C : Type*} [Fintype B] [Fintype A]
    [Fintype K] [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ)
    (v : K → C → ℝ) (U E : K → A → ℝ) (t : ℝ) :
    HasDerivAt (lineLoss X Y Z v U E) (lineSlope X Y Z v U E t) t := by
  have he := funext (lineLoss_eq X Y Z v U E)
  rw [he]
  exact (HasDerivAt.fun_sum (u := Finset.univ) (fun b _ =>
    blockLoss_hasDerivAt (Z b) v _ _ (Y b) t)).div_const _

theorem lineSlope_hasDerivAt {B A K C : Type*} [Fintype B] [Fintype A]
    [Fintype K] [Fintype C]
    (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ)
    (v : K → C → ℝ) (U E : K → A → ℝ) (t : ℝ) :
    HasDerivAt (lineSlope X Y Z v U E) (lineCurvature X Y Z v U E t) t :=
  (HasDerivAt.fun_sum (u := Finset.univ) (fun b _ =>
    blockSlope_hasDerivAt (Z b) v _ _ (Y b) t)).div_const _

theorem lineLoss_second_deriv {B A K C : Type*} [Fintype B] [Fintype A]
    [Fintype K] [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ)
    (v : K → C → ℝ) (U E : K → A → ℝ) (t : ℝ) :
    deriv (deriv (lineLoss X Y Z v U E)) t = lineCurvature X Y Z v U E t := by
  have he : deriv (lineLoss X Y Z v U E) = lineSlope X Y Z v U E :=
    funext (fun r => (lineLoss_hasDerivAt X Y Z v U E r).deriv)
  rw [he]
  exact (lineSlope_hasDerivAt X Y Z v U E t).deriv

theorem lineLoss_contDiff {B A K C : Type*} [Fintype B] [Fintype A]
    [Fintype K] [Fintype C] (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ)
    (v : K → C → ℝ) (U E : K → A → ℝ) : ContDiff ℝ 2 (lineLoss X Y Z v U E) := by
  rw [funext (lineLoss_eq X Y Z v U E)]
  exact (ContDiff.sum (fun b _ => blockLoss_contDiff (Z b) v _ _ (Y b))).div_const _

theorem preactivation_norm_bound {A K : Type*} [Fintype A] [Fintype K]
    (x : A → ℝ) (E : K → A → ℝ) :
    (∑ j, (preAct x (E j))^2) ≤ (∑ a, (x a)^2)*squaredNorm E := by
  calc
    _ ≤ ∑ j, (∑ a, (x a)^2)*(∑ a, (E j a)^2) :=
      Finset.sum_le_sum (fun j _ => Finset.sum_mul_sq_le_sq_mul_sq Finset.univ x (E j))
    _ = _ := (Finset.mul_sum _ _ _).symm

theorem lineCurvature_bound {B A K C : Type*} [Fintype B] [Nonempty B] [Fintype A]
    [Fintype K] [Fintype C] [Nonempty C] [DecidableEq K] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ)
    (D : K → C → ℝ) (hD : Frame D) (s : ℝ) (hs : 0 ≤ s)
    (U E : K → A → ℝ) (t : ℝ) :
    |lineCurvature X Y Z (fun j c => s*D j c) U E t| ≤
      (inputMoment X*blockConstant s)*squaredNorm E := by
  have hn : (0 : ℝ) < Fintype.card B := Nat.cast_pos.mpr Fintype.card_pos
  have hc : 0 ≤ blockConstant s := by unfold blockConstant; positivity
  unfold lineCurvature
  rw [abs_div, abs_of_pos hn]
  calc
    _ ≤ (∑ b, |blockCurvature (Z b) (fun j c => s*D j c)
        (fun j => preAct (X b) (U j)) (fun j => preAct (X b) (E j)) (Y b) t|)/Fintype.card B :=
      div_le_div_of_nonneg_right (Finset.abs_sum_le_sum_abs _ _) hn.le
    _ ≤ (∑ b, blockConstant s*((∑ a, (X b a)^2)*squaredNorm E))/Fintype.card B := by
      apply div_le_div_of_nonneg_right _ hn.le
      apply Finset.sum_le_sum
      intro b _
      exact (blockCurvature_bound D hD s hs (Z b) _ _ (Y b) t).trans
        (mul_le_mul_of_nonneg_left (preactivation_norm_bound (X b) E) hc)
    _ = _ := by
      have he : (∑ b, blockConstant s*((∑ a, (X b a)^2)*squaredNorm E)) =
          (blockConstant s*squaredNorm E)*(∑ b, ∑ a, (X b a)^2) := by
        rw [Finset.mul_sum]
        apply Finset.sum_congr rfl
        intro b _
        ring
      rw [he]
      unfold inputMoment
      ring

theorem lineLoss_remainder {B A K C : Type*} [Fintype B] [Nonempty B] [Fintype A]
    [Fintype K] [Fintype C] [Nonempty C] [DecidableEq K] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ)
    (D : K → C → ℝ) (hD : Frame D) (s : ℝ) (hs : 0 ≤ s)
    (U E : K → A → ℝ) (t : ℝ) :
    |lineLoss X Y Z (fun j c => s*D j c) U E t-
      lineLoss X Y Z (fun j c => s*D j c) U E 0-
      lineSlope X Y Z (fun j c => s*D j c) U E 0*t| ≤
      (inputMoment X*blockConstant s)/2*t^2*squaredNorm E := by
  let H := (inputMoment X*blockConstant s)*squaredNorm E
  have hh := Project.GeneralLossCurvature.bregman_curvature
    (a := min 0 t) (b := max 0 t) (m := -H) (M := H)
    (lineLoss_contDiff X Y Z (fun j c => s*D j c) U E).contDiffOn
    (lineLoss_hasDerivAt X Y Z (fun j c => s*D j c) U E 0).differentiableAt
    (fun r _ => by rw [lineLoss_second_deriv]; exact abs_le.mp (lineCurvature_bound X Y Z D hD s hs U E r))
    (show (0 : ℝ) ∈ Set.Icc (min 0 t) (max 0 t) from ⟨min_le_left _ _,le_max_left _ _⟩)
    (show t ∈ Set.Icc (min 0 t) (max 0 t) from ⟨min_le_right _ _,le_max_right _ _⟩)
  simp only [Project.GeneralLossCurvature.bregman, sub_zero,
    (lineLoss_hasDerivAt X Y Z (fun j c => s*D j c) U E 0).deriv] at hh
  dsimp [H] at hh
  apply abs_le.mpr
  constructor <;> nlinarith [hh.1,hh.2]

theorem fresh_direction_remainder {B A K C : Type*} [Fintype B] [Nonempty B] [Fintype A]
    [Fintype K] [Fintype C] [Nonempty C] [DecidableEq K] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ)
    (D : K → C → ℝ) (hD : Frame D) (s : ℝ) (hs : 0 ≤ s)
    (ψ : K → A → ℝ) (η : ℝ) :
    |Project.FrozenBirthLoss.loss X Y Z (fun j a => -η*ψ j a) (fun j c => s*D j c)-
      Project.FrozenBirthLoss.loss X Y Z (fun _ _ => 0) (fun j c => s*D j c)+
      η*(∑ j, ∑ a, Project.BirthStep.incoming (Project.FrozenBirthLoss.moment X Y Z)
        (fun j c => s*D j c) j a*ψ j a)| ≤
      (inputMoment X*blockConstant s)/2*η^2*squaredNorm ψ := by
  let v := fun j c => s*D j c
  have he : lineLoss X Y Z v (fun _ _ => 0) (fun j a => -ψ j a) =
      fun t => Project.FrozenBirthLoss.loss X Y Z (fun j a => -t*ψ j a) v := by
    funext t
    simp [lineLoss, mul_neg, neg_mul]
  have hd := lineLoss_hasDerivAt X Y Z v (fun _ _ => 0) (fun j a => -ψ j a) 0
  rw [he] at hd
  have hc := (Project.FrozenBirthLoss.fixed_logits_path_derivative X Y Z v ψ).unique hd
  have hh := lineLoss_remainder X Y Z D hD s hs (fun _ _ => 0) (fun j a => -ψ j a) η
  change |lineLoss X Y Z v _ _ η-lineLoss X Y Z v _ _ 0-
    lineSlope X Y Z v _ _ 0*η| ≤ _ at hh
  rw [he, ← hc] at hh
  simpa only [neg_zero, zero_mul, squaredNorm, neg_sq, sub_neg_eq_add, neg_mul,
    mul_comm η] using hh

theorem newborn_block_adam_remainder {B A K C : Type*} [Fintype B] [Nonempty B] [Fintype A]
    [Fintype K] [Fintype C] [Nonempty C] [DecidableEq K] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ)
    (D : K → C → ℝ) (hD : Frame D) (s : ℝ) (hs : 0 < s)
    (ε α η : ℝ) (_hε : 0 < ε) (_hα : 0 < α) (_hη : 0 ≤ η) :
    let g := Project.BirthStep.incoming (Project.FrozenBirthLoss.moment X Y Z) (fun j c => s*D j c)
    let ψ := fun j a => Project.BirthStep.phi (ε/α) (g j a)
    |Project.FrozenBirthLoss.loss X Y Z (fun j a => -η*ψ j a) (fun j c => s*D j c)-
      Project.FrozenBirthLoss.loss X Y Z (fun _ _ => 0) (fun j c => s*D j c)+
      η*(∑ j, Project.BirthStep.score (ε/α) (g j))| ≤
      (inputMoment X*blockConstant s)/2*η^2*squaredNorm ψ := by
  dsimp only
  simpa only [Project.BirthStep.mul_phi, Project.BirthStep.score] using
    fresh_direction_remainder X Y Z D hD s hs.le
      (fun j a => Project.BirthStep.phi (ε/α)
        (Project.BirthStep.incoming (Project.FrozenBirthLoss.moment X Y Z) (fun j c => s*D j c) j a)) η

theorem frame_rotate {K C : Type*} [Fintype K] [Fintype C] [DecidableEq K]
    (D : K → C → ℝ) (hD : Frame D) (Q : K → K → ℝ)
    (hQ : Project.OrthogonalBirthControl.Orthogonal Q) :
    Frame (Project.OrthogonalBirthControl.rotate D Q) := by
  intro j l
  simpa only [one_pow] using Project.OrthogonalBirthControl.rotated_scaled_frame_gram D 1
    (fun j l => by simpa only [one_pow] using hD j l) Q hQ j l

/-- Euclidean vectorization gives the Frobenius norm of the full incoming array. -/
noncomputable def euclideanLoss {B A K C : Type*} [Fintype B] [Fintype A]
    [Fintype K] [Fintype C] (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ)
    (v : K → C → ℝ) (U : EuclideanSpace ℝ (K × A)) : ℝ :=
  Project.FrozenBirthLoss.loss X Y Z (fun j a => U (j,a)) v

theorem euclideanLoss_contDiff {B A K C : Type*} [Fintype B] [Fintype A]
    [Fintype K] [Fintype C] (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ)
    (v : K → C → ℝ) : ContDiff ℝ 2 (euclideanLoss X Y Z v) := by
  have hp (b : B) (j : K) : ContDiff ℝ 2
      (fun U : EuclideanSpace ℝ (K × A) => preAct (X b) (fun a => U (j,a))) :=
    ContDiff.sum (fun a _ => contDiff_const.mul (EuclideanSpace.proj (𝕜 := ℝ) (j,a)).contDiff)
  have hz (b : B) (c : C) : ContDiff ℝ 2
      (fun U : EuclideanSpace ℝ (K × A) => logits (X b) (fun j a => U (j,a)) v (Z b) c) :=
    (ContDiff.sum (fun j _ => (tanh_contDiff.comp (hp b j)).mul contDiff_const)).add contDiff_const
  exact (ContDiff.sum (fun b _ =>
    ((ContDiff.sum (fun c _ => (hz b c).exp)).log
      (fun U => (exp_sum_pos (logits (X b) (fun j a => U (j,a)) v (Z b)) (Y b)).ne')).sub (hz b (Y b)))).div_const _

theorem euclideanLoss_line {B A K C : Type*} [Fintype B] [Fintype A]
    [Fintype K] [Fintype C] (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ)
    (v : K → C → ℝ) (U E : EuclideanSpace ℝ (K × A)) :
    (fun t : ℝ => euclideanLoss X Y Z v (U+t • E)) =
      lineLoss X Y Z v (fun j a => U (j,a)) (fun j a => E (j,a)) := by
  funext t
  rfl

theorem squaredNorm_euclidean {K A : Type*} [Fintype K] [Fintype A]
    (E : EuclideanSpace ℝ (K × A)) : squaredNorm (fun j a => E (j,a)) = ‖E‖^2 := by
  simp only [EuclideanSpace.real_norm_sq_eq, Fintype.sum_prod_type, squaredNorm]

/-- The CE covariance bound is also an explicit bound on the actual
Euclidean cross-entropy Hessian, before composition with the newborn block. -/
theorem softmax_hessian_norm {C : Type*} [Fintype C] [Nonempty C] [DecidableEq C]
    (y : C) (z : EuclideanSpace ℝ C) :
    ‖fderiv ℝ (fderiv ℝ (fun w : EuclideanSpace ℝ C => crossEntropy (fun c => w c) y)) z‖ ≤ (1 : ℝ)/2 := by
  let f := fun w : EuclideanSpace ℝ C => crossEntropy (fun c => w c) y
  have hf : ContDiff ℝ 2 f := by
    exact ((ContDiff.sum (fun c _ => (EuclideanSpace.proj (𝕜 := ℝ) c).contDiff.exp)).log
      (fun w => (exp_sum_pos (fun c => w c) y).ne')).sub (EuclideanSpace.proj (𝕜 := ℝ) y).contDiff
  apply Project.HessianRayleighBridge.hessian_norm_le_of_directional_second f hf z (by norm_num)
  intro v
  have he : (fun t : ℝ => f (z+t • v)) = directionalLoss (fun c => z c) (fun c => v c) y := rfl
  rw [he, loss_second_deriv]
  have hp := softmax_nonnegative (directionLogits (fun c => z c) (fun c => v c) 0) y
  have hs := softmax_sum (directionLogits (fun c => z c) (fun c => v c) 0) y
  rw [abs_of_nonneg (variance_nonnegative _ _ hp hs), EuclideanSpace.real_norm_sq_eq]
  have hh := variance_euclidean_bound _ (fun c => v c) hp hs
  linarith

/-- Equation (12): the actual Euclidean Hessian of the nonlinear mean CE.
The constant is derived from the orthonormal frame, CE covariance, tanh,
actual augmented inputs, and nonempty finite averaging. -/
theorem newborn_block_hessian_norm {B A K C : Type*} [Fintype B] [Nonempty B] [Fintype A]
    [Fintype K] [Fintype C] [Nonempty C] [DecidableEq K] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ)
    (D : K → C → ℝ) (hD : Frame D) (s : ℝ) (hs : 0 ≤ s)
    (U : EuclideanSpace ℝ (K × A)) :
    ‖fderiv ℝ (fderiv ℝ (euclideanLoss X Y Z (fun j c => s*D j c))) U‖ ≤
      inputMoment X*blockConstant s := by
  apply Project.HessianRayleighBridge.hessian_norm_le_of_directional_second
    _ (euclideanLoss_contDiff X Y Z _) U
  · unfold inputMoment blockConstant
    positivity
  · intro E
    rw [euclideanLoss_line, lineLoss_second_deriv]
    have hh := lineCurvature_bound X Y Z D hD s hs (fun j a => U (j,a)) (fun j a => E (j,a)) 0
    rwa [squaredNorm_euclidean] at hh

/-- Equation (14) for the actual rotated outgoing frame. Its gradient is
proved to be GQ; it is not supplied as an independent array. -/
theorem rotated_newborn_adam_remainder {B A K C : Type*} [Fintype B] [Nonempty B] [Fintype A]
    [Fintype K] [Fintype C] [Nonempty C] [DecidableEq K] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (Z : B → C → ℝ)
    (D : K → C → ℝ) (hD : Frame D) (s : ℝ) (hs : 0 < s)
    (Q : K → K → ℝ) (hQ : Project.OrthogonalBirthControl.Orthogonal Q)
    (ε α η : ℝ) (hε : 0 < ε) (hα : 0 < α) (hη : 0 ≤ η) :
    let v := fun j c => s*D j c
    let g := Project.BirthStep.incoming (Project.FrozenBirthLoss.moment X Y Z) v
    let gQ := Project.OrthogonalBirthControl.rotate g Q
    let vQ := Project.OrthogonalBirthControl.rotate v Q
    let ψ := fun j a => Project.BirthStep.phi (ε/α) (gQ j a)
    |Project.FrozenBirthLoss.loss X Y Z (fun j a => -η*ψ j a) vQ-
      Project.FrozenBirthLoss.loss X Y Z (fun _ _ => 0) vQ+
      η*(∑ j, Project.BirthStep.score (ε/α) (gQ j))| ≤
      (inputMoment X*blockConstant s)/2*η^2*squaredNorm ψ := by
  dsimp only
  have hv : (fun j c => s*Project.OrthogonalBirthControl.rotate D Q j c) =
      Project.OrthogonalBirthControl.rotate (fun j c => s*D j c) Q := by
    funext j c
    exact (Project.OrthogonalBirthControl.rotate_scaled_frame (fun c j => D j c) s Q j c).symm
  have hh := newborn_block_adam_remainder X Y Z (Project.OrthogonalBirthControl.rotate D Q)
    (frame_rotate D hD Q hQ) s hs ε α η hε hα hη
  dsimp only at hh
  rw [hv, Project.OrthogonalBirthControl.incoming_rotate] at hh
  exact hh

end Project.OrthogonalBirthRemainder
