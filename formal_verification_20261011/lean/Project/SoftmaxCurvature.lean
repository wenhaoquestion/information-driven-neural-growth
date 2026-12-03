import Project.FrozenBirthLoss
import Project.FiniteEvidence

set_option autoImplicit false
set_option maxHeartbeats 500000

namespace Project.SoftmaxCurvature
open scoped BigOperators
open Project.NeuralGradients

noncomputable def mean {C : Type*} [Fintype C] (p v : C → ℝ) : ℝ :=
  ∑ k, p k * v k

noncomputable def variance {C : Type*} [Fintype C] (p v : C → ℝ) : ℝ :=
  (∑ k, p k * (v k)^2) - (mean p v)^2

theorem mean_bounds {C : Type*} [Fintype C] (p v : C → ℝ)
    (hp : ∀ k, 0 ≤ p k) (hs : ∑ k, p k = 1) {m M : ℝ}
    (hv : ∀ k, m ≤ v k ∧ v k ≤ M) : m ≤ mean p v ∧ mean p v ≤ M := by
  constructor
  · calc
      m = ∑ k, p k * m := by rw [← Finset.sum_mul, hs, one_mul]
      _ ≤ mean p v := Finset.sum_le_sum (fun k _ => mul_le_mul_of_nonneg_left (hv k).1 (hp k))
  · calc
      mean p v ≤ ∑ k, p k * M :=
        Finset.sum_le_sum (fun k _ => mul_le_mul_of_nonneg_left (hv k).2 (hp k))
      _ = M := by rw [← Finset.sum_mul, hs, one_mul]

theorem variance_nonnegative {C : Type*} [Fintype C] (p v : C → ℝ)
    (hp : ∀ k, 0 ≤ p k) (hs : ∑ k, p k = 1) : 0 ≤ variance p v :=
  Project.FiniteEvidence.variance_nonnegative p v hs hp

/-- Popoviciu's bound is derived from the finite distribution and its actual
coordinate interval, including a constant direction. -/
theorem variance_range_bound {C : Type*} [Fintype C] (p v : C → ℝ)
    (hp : ∀ k, 0 ≤ p k) (hs : ∑ k, p k = 1) {m M : ℝ}
    (hv : ∀ k, m ≤ v k ∧ v k ≤ M) : variance p v ≤ (M-m)^2/4 := by
  have hpoint (k : C) : (v k)^2 ≤ (m+M)*v k-m*M := by
    nlinarith [mul_nonneg (sub_nonneg.mpr (hv k).1) (sub_nonneg.mpr (hv k).2)]
  have hsum := Finset.sum_le_sum (s := Finset.univ)
    (fun k _ => mul_le_mul_of_nonneg_left (hpoint k) (hp k))
  have heq : (∑ k, p k*((m+M)*v k-m*M)) = (m+M)*mean p v-m*M := by
    simp only [mul_sub, Finset.sum_sub_distrib, ← Finset.sum_mul, hs, one_mul]
    congr 1
    unfold mean
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro k _
    ring
  rw [heq] at hsum
  unfold variance
  nlinarith [sq_nonneg (mean p v-(m+M)/2)]

theorem mean_label_difference_bound {C : Type*} [Fintype C] (p v : C → ℝ)
    (hp : ∀ k, 0 ≤ p k) (hs : ∑ k, p k = 1) {m M : ℝ}
    (hv : ∀ k, m ≤ v k ∧ v k ≤ M) (y : C) : |mean p v-v y| ≤ M-m := by
  have hm := mean_bounds p v hp hs hv
  exact abs_le.mpr ⟨by linarith [(hv y).2], by linarith [(hv y).1]⟩

theorem softmax_nonnegative {C : Type*} [Fintype C] (z : C → ℝ) (y k : C) :
    0 ≤ softmax z k := (div_pos (Real.exp_pos _) (exp_sum_pos z y)).le

noncomputable def directionLogits {C : Type*} (z v : C → ℝ) (t : ℝ) (k : C) : ℝ :=
  z k+t*v k

noncomputable def directionalLoss {C : Type*} [Fintype C]
    (z v : C → ℝ) (y : C) (t : ℝ) : ℝ := crossEntropy (directionLogits z v t) y

theorem softmax_linear_hasDerivAt {C : Type*} [Fintype C]
    (z v : C → ℝ) (y k : C) (t : ℝ) :
    HasDerivAt (fun s => softmax (directionLogits z v s) k)
      (softmax (directionLogits z v t) k *
        (v k-mean (softmax (directionLogits z v t)) v)) t := by
  have hz (l : C) : HasDerivAt (fun s : ℝ => z l+s*v l) (v l) t := by
    simpa only [one_mul, id_eq] using ((hasDerivAt_id t).mul_const (v l)).const_add (z l)
  have hden := HasDerivAt.fun_sum (u := Finset.univ) (fun l _ => (hz l).exp)
  have h := (hz k).exp.div hden (exp_sum_pos (directionLogits z v t) y).ne'
  apply h.congr_deriv
  unfold softmax mean directionLogits
  simp only [div_mul_eq_mul_div, ← Finset.sum_div]
  have hs : (∑ l, Real.exp (z l+t*v l)) ≠ 0 :=
    (exp_sum_pos (fun l => z l+t*v l) y).ne'
  field_simp [hs]

theorem mean_linear_hasDerivAt {C : Type*} [Fintype C]
    (z v : C → ℝ) (y : C) (t : ℝ) :
    HasDerivAt (fun s => mean (softmax (directionLogits z v s)) v)
      (variance (softmax (directionLogits z v t)) v) t := by
  have h := HasDerivAt.fun_sum (u := Finset.univ)
    (fun k _ => (softmax_linear_hasDerivAt z v y k t).mul_const (v k))
  apply h.congr_deriv
  unfold variance mean
  simp only [sub_mul, mul_sub, Finset.sum_sub_distrib]
  congr 1
  · apply Finset.sum_congr rfl
    intro k _
    ring
  · calc
      (∑ k, softmax (directionLogits z v t) k *
        (∑ l, softmax (directionLogits z v t) l*v l)*v k) =
        (∑ k, softmax (directionLogits z v t) k*v k)*
        (∑ l, softmax (directionLogits z v t) l*v l) := by
          rw [Finset.sum_mul]
          apply Finset.sum_congr rfl
          intro k _
          ring
      _ = _ := by ring

theorem loss_hasDerivAt {C : Type*} [Fintype C] [DecidableEq C]
    (z v : C → ℝ) (y : C) (t : ℝ) :
    HasDerivAt (directionalLoss z v y)
      (mean (softmax (directionLogits z v t)) v-v y) t := by
  have h := crossEntropy_hasDerivAt (fun k s => z k+s*v k) v y t
    (fun k => by simpa only [one_mul, id_eq] using
      ((hasDerivAt_id t).mul_const (v k)).const_add (z k))
  apply h.congr_deriv
  unfold mean directionLogits
  simp [Project.NeuralGradients.residual, sub_mul, Finset.sum_sub_distrib]

theorem loss_deriv {C : Type*} [Fintype C] [DecidableEq C]
    (z v : C → ℝ) (y : C) :
    deriv (directionalLoss z v y) =
      fun t => mean (softmax (directionLogits z v t)) v-v y := by
  funext t
  exact (loss_hasDerivAt z v y t).deriv

theorem loss_second_deriv {C : Type*} [Fintype C] [DecidableEq C]
    (z v : C → ℝ) (y : C) (t : ℝ) :
    deriv (deriv (directionalLoss z v y)) t =
      variance (softmax (directionLogits z v t)) v := by
  rw [loss_deriv]
  exact ((mean_linear_hasDerivAt z v y t).sub_const (v y)).deriv

theorem directionalLoss_contDiff {C : Type*} [Fintype C]
    (z v : C → ℝ) (y : C) : ContDiff ℝ 2 (directionalLoss z v y) := by
  unfold directionalLoss crossEntropy directionLogits
  refine ((ContDiff.sum (fun k _ =>
    (contDiff_const.add (contDiff_id.mul contDiff_const)).exp)).log ?_).sub
    (contDiff_const.add (contDiff_id.mul contDiff_const))
  intro t
  exact (exp_sum_pos (fun k => z k+t*v k) y).ne'

theorem tanh_contDiff : ContDiff ℝ 2 Real.tanh := by
  have hf : Real.tanh = fun t => Real.sinh t/Real.cosh t := funext Real.tanh_eq_sinh_div_cosh
  rw [hf]
  exact Real.contDiff_sinh.div Real.contDiff_cosh (fun t => (Real.cosh_pos t).ne')

theorem tanh_slope_hasDerivAt (a : ℝ) :
    HasDerivAt (fun t => 1-(Real.tanh t)^2)
      (-2*Real.tanh a*(1-(Real.tanh a)^2)) a := by
  convert (hasDerivAt_const a (1 : ℝ)).sub ((tanh_hasDerivAt a).pow 2) using 1
  ring

/-- Exact universal second-derivative constant, obtained by a cubic
factorization on |tanh a| in [0,1]. -/
theorem tanh_second_bound (a : ℝ) :
    |-2*Real.tanh a*(1-(Real.tanh a)^2)| ≤ 4/(3*Real.sqrt 3) := by
  let u := |Real.tanh a|
  let s := Real.sqrt 3
  have hu0 : 0 ≤ u := abs_nonneg _
  have hu1 : u ≤ 1 := (Real.abs_tanh_lt_one a).le
  have hs : 0 < s := Real.sqrt_pos.mpr (by norm_num)
  have hs2 : s^2=3 := Real.sq_sqrt (by norm_num)
  have hs3 : s^3=3*s := by calc
    s^3=s*s^2 := by ring
    _=3*s := by rw [hs2]; ring
  have hid : (s*u-1)^2*(s*u+2)=3*s*(u^3-u)+2 := by
    calc
      _ = s^3*u^3-3*s*u+2 := by ring
      _ = _ := by rw [hs3]; ring
  have hpoly : 0 ≤ 3*s*(u^3-u)+2 := by
    rw [← hid]
    exact mul_nonneg (sq_nonneg _) (by positivity)
  have hbound : 2*u*(1-u^2) ≤ 4/(3*s) := by
    apply (le_div_iff₀ (by positivity : 0 < 3*s)).mpr
    nlinarith
  have hnonneg : 0 ≤ 1-(Real.tanh a)^2 := (sub_pos.mpr (Real.tanh_sq_lt_one a)).le
  simpa only [abs_mul, abs_neg, show |(2 : ℝ)|=2 by norm_num,
    abs_of_nonneg hnonneg, u, sq_abs] using hbound

end Project.SoftmaxCurvature
