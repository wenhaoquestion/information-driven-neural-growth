import Project.SoftmaxCurvature
import Project.GeneralLossCurvature

set_option autoImplicit false
set_option maxHeartbeats 600000

namespace Project.FrozenBirthRemainder
open scoped BigOperators
open Project.NeuralGradients Project.SoftmaxCurvature

noncomputable def tanhLoss {C : Type*} [Fintype C]
    (z v : C → ℝ) (y : C) (a : ℝ) : ℝ := directionalLoss z v y (Real.tanh a)

noncomputable def slope {C : Type*} [Fintype C]
    (z v : C → ℝ) (y : C) (a : ℝ) : ℝ :=
  (mean (softmax (directionLogits z v (Real.tanh a))) v-v y)*(1-(Real.tanh a)^2)

noncomputable def curvature {C : Type*} [Fintype C]
    (z v : C → ℝ) (y : C) (a : ℝ) : ℝ :=
  variance (softmax (directionLogits z v (Real.tanh a))) v*(1-(Real.tanh a)^2)^2 +
  (mean (softmax (directionLogits z v (Real.tanh a))) v-v y)*
    (-2*Real.tanh a*(1-(Real.tanh a)^2))

noncomputable def curvatureConstant (D : ℝ) : ℝ := D^2/4+4*D/(3*Real.sqrt 3)

theorem tanhLoss_hasDerivAt {C : Type*} [Fintype C] [DecidableEq C]
    (z v : C → ℝ) (y : C) (a : ℝ) : HasDerivAt (tanhLoss z v y) (slope z v y a) a :=
  (loss_hasDerivAt z v y (Real.tanh a)).comp a (tanh_hasDerivAt a)

theorem slope_hasDerivAt {C : Type*} [Fintype C]
    (z v : C → ℝ) (y : C) (a : ℝ) : HasDerivAt (slope z v y) (curvature z v y a) a := by
  have hmean := ((mean_linear_hasDerivAt z v y (Real.tanh a)).comp a
    (tanh_hasDerivAt a)).sub_const (v y)
  have h := hmean.mul (tanh_slope_hasDerivAt a)
  apply h.congr_deriv
  unfold curvature
  dsimp only [Function.comp_apply]
  ring

theorem tanhLoss_deriv {C : Type*} [Fintype C] [DecidableEq C]
    (z v : C → ℝ) (y : C) : deriv (tanhLoss z v y) = slope z v y := by
  funext a
  exact (tanhLoss_hasDerivAt z v y a).deriv

theorem tanhLoss_second_deriv {C : Type*} [Fintype C] [DecidableEq C]
    (z v : C → ℝ) (y : C) (a : ℝ) : deriv (deriv (tanhLoss z v y)) a = curvature z v y a := by
  rw [tanhLoss_deriv]
  exact (slope_hasDerivAt z v y a).deriv

theorem curvature_bound {C : Type*} [Fintype C]
    (z v : C → ℝ) (y : C) {m M : ℝ}
    (hv : ∀ k, m ≤ v k ∧ v k ≤ M) (a : ℝ) :
    |curvature z v y a| ≤ curvatureConstant (M-m) := by
  let p := softmax (directionLogits z v (Real.tanh a))
  have hp : ∀ k, 0 ≤ p k := softmax_nonnegative _ y
  have hs : ∑ k, p k = 1 := softmax_sum _ y
  have hvar0 := variance_nonnegative p v hp hs
  have hvar := variance_range_bound p v hp hs hv
  have hmean := mean_label_difference_bound p v hp hs hv y
  have hd : 0 ≤ M-m := by linarith [(hv y).1,(hv y).2]
  have ht0 : 0 ≤ 1-(Real.tanh a)^2 := (sub_pos.mpr (Real.tanh_sq_lt_one a)).le
  have ht1 : 1-(Real.tanh a)^2 ≤ 1 := by nlinarith [sq_nonneg (Real.tanh a)]
  have htsq : (1-(Real.tanh a)^2)^2 ≤ 1 := by nlinarith
  have hfirst : |variance p v*(1-(Real.tanh a)^2)^2| ≤ (M-m)^2/4 := by
    rw [abs_of_nonneg (mul_nonneg hvar0 (sq_nonneg _))]
    exact (mul_le_of_le_one_right hvar0 htsq).trans hvar
  have hsecond : |(mean p v-v y)*(-2*Real.tanh a*(1-(Real.tanh a)^2))| ≤
      (M-m)*(4/(3*Real.sqrt 3)) := by
    rw [abs_mul]
    exact mul_le_mul hmean (tanh_second_bound a) (abs_nonneg _) hd
  unfold curvature curvatureConstant
  refine (abs_add_le _ _).trans ?_
  calc
    _ ≤ (M-m)^2/4+(M-m)*(4/(3*Real.sqrt 3)) := add_le_add hfirst hsecond
    _ = _ := by ring

theorem tanhLoss_contDiff {C : Type*} [Fintype C]
    (z v : C → ℝ) (y : C) : ContDiff ℝ 2 (tanhLoss z v y) :=
  (directionalLoss_contDiff z v y).comp tanh_contDiff

/-- Taylor's theorem is applied to the actual composed log-sum-exp/tanh loss.
The coordinate interval bound is uniform in all base logits and all real a. -/
theorem scalar_remainder {C : Type*} [Fintype C] [DecidableEq C]
    (z v : C → ℝ) (y : C) {m M : ℝ}
    (hv : ∀ k, m ≤ v k ∧ v k ≤ M) (a : ℝ) :
    |tanhLoss z v y a-tanhLoss z v y 0-slope z v y 0*a| ≤
      curvatureConstant (M-m)/2*a^2 := by
  have hc := Project.GeneralLossCurvature.bregman_curvature
    (a := min 0 a) (b := max 0 a) (m := -curvatureConstant (M-m))
    (M := curvatureConstant (M-m))
    (tanhLoss_contDiff z v y).contDiffOn
    (tanhLoss_hasDerivAt z v y 0).differentiableAt
    (fun t _ => by rw [tanhLoss_second_deriv]; exact abs_le.mp (curvature_bound z v y hv t))
    (show (0 : ℝ) ∈ Set.Icc (min 0 a) (max 0 a) from ⟨min_le_left _ _,le_max_left _ _⟩)
    (show a ∈ Set.Icc (min 0 a) (max 0 a) from ⟨min_le_right _ _,le_max_right _ _⟩)
  simp only [Project.GeneralLossCurvature.bregman, tanhLoss_deriv, sub_zero] at hc
  apply abs_le.mpr
  constructor <;> linarith [hc.1,hc.2]

noncomputable def loss {B A C : Type*} [Fintype B] [Fintype A] [Fintype C]
    (X : B → A → ℝ) (Y : B → C) (Z₀ : B → C → ℝ) (v : C → ℝ) (u : A → ℝ) : ℝ :=
  (∑ b, tanhLoss (Z₀ b) v (Y b) (preAct (X b) u)) / Fintype.card B

theorem loss_eq_frozen {B A C : Type*} [Fintype B] [Fintype A] [Fintype C]
    (X : B → A → ℝ) (Y : B → C) (Z₀ : B → C → ℝ) (v : C → ℝ) (u : A → ℝ) :
    loss X Y Z₀ v u = Project.FrozenBirthLoss.loss X Y Z₀
      (fun _ : Unit => u) (fun _ : Unit => v) := by
  unfold loss Project.FrozenBirthLoss.loss tanhLoss directionalLoss
  congr 1
  apply Finset.sum_congr rfl
  intro b _
  congr 1
  funext k
  simp [logits, activation, directionLogits, add_comm]

noncomputable def inputMoment {B A : Type*} [Fintype B] [Fintype A]
    (X : B → A → ℝ) : ℝ := (∑ b, ∑ a, (X b a)^2) / Fintype.card B

noncomputable def incoming {B A C : Type*} [Fintype B] [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (Z₀ : B → C → ℝ) (v : C → ℝ) (a : A) : ℝ :=
  ∑ k, Project.FrozenBirthLoss.moment X Y Z₀ a k*v k

theorem slope_zero {C : Type*} [Fintype C] (z v : C → ℝ) (y : C) :
    slope z v y 0 = mean (softmax z) v-v y := by
  unfold slope directionLogits
  simp

theorem mean_slope_pairing {B A C : Type*} [Fintype B] [Fintype A]
    [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (Z₀ : B → C → ℝ)
    (v : C → ℝ) (ψ : A → ℝ) :
    (∑ b, slope (Z₀ b) v (Y b) 0*preAct (X b) ψ) / Fintype.card B =
      ∑ a, incoming X Y Z₀ v a*ψ a := by
  have hres (b : B) : slope (Z₀ b) v (Y b) 0 = ∑ k, Project.NeuralGradients.residual (Z₀ b) (Y b) k*v k := by
    simp [slope_zero, Project.NeuralGradients.residual, mean, sub_mul, Finset.sum_sub_distrib]
  simp only [hres, preAct, incoming, Project.FrozenBirthLoss.moment,
    Finset.mul_sum, Finset.sum_mul, Finset.sum_div, div_mul_eq_mul_div]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro a _
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro k _
  apply Finset.sum_congr rfl
  intro b _
  ring

theorem preAct_scaled {A : Type*} [Fintype A] (x ψ : A → ℝ) (η : ℝ) :
    preAct x (fun a => -η*ψ a) = -η*preAct x ψ := by
  unfold preAct
  rw [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro a _
  ring

theorem batch_remainder {B A C : Type*} [Fintype B] [Nonempty B] [Fintype A]
    [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (Z₀ : B → C → ℝ)
    (v : C → ℝ) {m M : ℝ} (hv : ∀ k, m ≤ v k ∧ v k ≤ M)
    (ψ : A → ℝ) (η : ℝ) :
    |loss X Y Z₀ v (fun a => -η*ψ a)-loss X Y Z₀ v (fun _ => 0)+
      η*(∑ a, incoming X Y Z₀ v a*ψ a)| ≤
      (inputMoment X*curvatureConstant (M-m))/2*η^2*(∑ a, (ψ a)^2) := by
  have hn : (0 : ℝ) < Fintype.card B := Nat.cast_pos.mpr Fintype.card_pos
  obtain ⟨b₀⟩ := ‹Nonempty B›
  have hd : 0 ≤ M-m := by linarith [(hv (Y b₀)).1,(hv (Y b₀)).2]
  have hc : 0 ≤ curvatureConstant (M-m) := by unfold curvatureConstant; positivity
  let r := fun b => tanhLoss (Z₀ b) v (Y b) (-η*preAct (X b) ψ)-
    tanhLoss (Z₀ b) v (Y b) 0+η*(slope (Z₀ b) v (Y b) 0*preAct (X b) ψ)
  have heq : loss X Y Z₀ v (fun a => -η*ψ a)-loss X Y Z₀ v (fun _ => 0)+
      η*(∑ a, incoming X Y Z₀ v a*ψ a) = (∑ b, r b)/Fintype.card B := by
    rw [← mean_slope_pairing X Y Z₀ v ψ]
    unfold loss
    simp only [preAct_scaled]
    have hzero (b : B) : preAct (X b) (fun _ : A => 0) = 0 := by simp [preAct]
    simp only [hzero, r, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum]
    ring
  have hr (b : B) : |r b| ≤ curvatureConstant (M-m)/2*η^2*
      ((∑ a, (X b a)^2)*(∑ a, (ψ a)^2)) := by
    have ht := scalar_remainder (Z₀ b) v (Y b) hv (-η*preAct (X b) ψ)
    have he : tanhLoss (Z₀ b) v (Y b) (-η*preAct (X b) ψ)-
        tanhLoss (Z₀ b) v (Y b) 0-slope (Z₀ b) v (Y b) 0*(-η*preAct (X b) ψ) = r b := by
      dsimp [r]
      ring
    rw [he] at ht
    have hcs := Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (X b) ψ
    calc
      |r b| ≤ curvatureConstant (M-m)/2*(-η*preAct (X b) ψ)^2 := ht
      _ = (curvatureConstant (M-m)/2*η^2)*(preAct (X b) ψ)^2 := by ring
      _ ≤ _ := mul_le_mul_of_nonneg_left hcs (by positivity)
  rw [heq, abs_div, abs_of_pos hn]
  calc
    |∑ b, r b|/(Fintype.card B : ℝ) ≤ (∑ b, |r b|)/(Fintype.card B : ℝ) :=
      div_le_div_of_nonneg_right (Finset.abs_sum_le_sum_abs _ _) hn.le
    _ ≤ (∑ b, curvatureConstant (M-m)/2*η^2*
      ((∑ a, (X b a)^2)*(∑ a, (ψ a)^2)))/(Fintype.card B : ℝ) :=
      div_le_div_of_nonneg_right (Finset.sum_le_sum (fun b _ => hr b)) hn.le
    _ = _ := by
      have he : (∑ b, curvatureConstant (M-m)/2*η^2*
          ((∑ a, (X b a)^2)*(∑ a, (ψ a)^2))) =
          (curvatureConstant (M-m)/2*η^2*(∑ a, (ψ a)^2))*(∑ b, ∑ a, (X b a)^2) := by
        rw [Finset.mul_sum]
        apply Finset.sum_congr rfl
        intro b _
        ring
      rw [he]
      unfold inputMoment
      ring

noncomputable def classMinimum {C : Type*} [Fintype C] [Nonempty C] (v : C → ℝ) : ℝ :=
  Finset.univ.inf' Finset.univ_nonempty v
noncomputable def classMaximum {C : Type*} [Fintype C] [Nonempty C] (v : C → ℝ) : ℝ :=
  Finset.univ.sup' Finset.univ_nonempty v
noncomputable def classRange {C : Type*} [Fintype C] [Nonempty C] (v : C → ℝ) : ℝ :=
  classMaximum v-classMinimum v

theorem class_extrema_bounds {C : Type*} [Fintype C] [Nonempty C]
    (v : C → ℝ) (k : C) : classMinimum v ≤ v k ∧ v k ≤ classMaximum v :=
  ⟨Finset.inf'_le _ (Finset.mem_univ _), Finset.le_sup' _ (Finset.mem_univ _)⟩

/-- Source B2: the exact actual mean-CE path after the fresh incoming Adam
update, with arbitrary fixed base logits and an explicit global remainder.
It holds for every real step size, hence in particular for nonnegative ones. -/
theorem newborn_adam_remainder {B A C : Type*} [Fintype B] [Nonempty B]
    [Fintype A] [Fintype C] [Nonempty C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (Z₀ : B → C → ℝ)
    (v : C → ℝ) (ε α η : ℝ) :
    let g := incoming X Y Z₀ v
    let ψ := fun a => Project.BirthStep.phi (ε/α) (g a)
    let H := inputMoment X * ((classRange v)^2/4+4*classRange v/(3*Real.sqrt 3))
    |Project.FrozenBirthLoss.loss X Y Z₀ (fun _ : Unit => fun a => -η*ψ a)
        (fun _ : Unit => v)-
      Project.FrozenBirthLoss.loss X Y Z₀ (fun _ : Unit => fun _ => 0)
        (fun _ : Unit => v)+η*Project.BirthStep.score (ε/α) g| ≤
      H/2*η^2*(∑ a, (ψ a)^2) := by
  dsimp only
  rw [← loss_eq_frozen, ← loss_eq_frozen]
  have h := batch_remainder X Y Z₀ v (class_extrema_bounds v)
    (fun a => Project.BirthStep.phi (ε/α) (incoming X Y Z₀ v a)) η
  simpa only [Project.BirthStep.mul_phi, Project.BirthStep.score,
    curvatureConstant, classRange] using h

end Project.FrozenBirthRemainder
