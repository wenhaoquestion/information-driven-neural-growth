import Project.OptimizerCoupling
import Mathlib.Analysis.SpecialFunctions.Trigonometric.DerivHyp
import Mathlib.Analysis.Calculus.MeanValue

set_option autoImplicit false

namespace Project.Optimizer
open scoped BigOperators

/-- The actual hyperbolic tangent derivative, including its positive denominator. -/
theorem tanh_hasDerivAt (x : ℝ) : HasDerivAt Real.tanh (1 / (Real.cosh x)^2) x := by
  have hh := (Real.hasDerivAt_sinh x).div (Real.hasDerivAt_cosh x) (Real.cosh_pos x).ne'
  have hn : Real.cosh x * Real.cosh x - Real.sinh x * Real.sinh x = 1 := by
    nlinarith [Real.cosh_sq_sub_sinh_sq x]
  have hf : Real.sinh / Real.cosh = Real.tanh := by
    funext z
    exact (Real.tanh_eq_sinh_div_cosh (x := z)).symm
  simpa only [hf, hn] using hh

/-- Global one-Lipschitz inequality is derived from the actual derivative. -/
theorem tanh_abs_sub_le (x y : ℝ) : |Real.tanh x - Real.tanh y| ≤ |x - y| := by
  have hl : LipschitzWith 1 Real.tanh := lipschitzWith_of_nnnorm_deriv_le
    (fun z => (tanh_hasDerivAt z).differentiableAt) (by
      intro z
      change |deriv Real.tanh z| ≤ 1
      rw [(tanh_hasDerivAt z).deriv, abs_of_nonneg (by positivity)]
      apply (div_le_one (sq_pos_of_pos (Real.cosh_pos z))).mpr
      nlinarith [Real.cosh_sq z, sq_nonneg (Real.sinh z)])
  simpa only [Real.dist_eq, NNReal.coe_one, one_mul] using hl.dist_le_mul x y

/-- The source's loose hidden error and hidden magnitude, from a genuine
preactivation error, include hidden-feature motion in both product factors. -/
theorem tanh_coupled_bounds {a a₀ q : ℝ} (hq : |a - a₀| ≤ q) :
    |Real.tanh a - Real.tanh a₀| ≤ min q 2 ∧
    |Real.tanh a| ≤ min 1 (|Real.tanh a₀| + min q 2) := by
  have he : |Real.tanh a - Real.tanh a₀| ≤ min q 2 := by
    refine le_min ((tanh_abs_sub_le a a₀).trans hq) ?_
    exact (abs_sub _ _).trans (by linarith [Real.abs_tanh_lt_one a, Real.abs_tanh_lt_one a₀])
  refine ⟨he, le_min (Real.abs_tanh_lt_one a).le ?_⟩
  calc
    |Real.tanh a| = |Real.tanh a₀ + (Real.tanh a - Real.tanh a₀)| := by congr 1; ring
    _ ≤ |Real.tanh a₀| + |Real.tanh a - Real.tanh a₀| := abs_add_le _ _
    _ ≤ |Real.tanh a₀| + min q 2 := add_le_add le_rfl he

/-- Absolute value and absolute distance on a real interval are maximized at
its endpoints; this supplies the implementation's exact tanh endpoint radii. -/
theorem interval_absolute_bounds {l u x c : ℝ} (hl : l ≤ x) (hu : x ≤ u) :
    |x - c| ≤ max |l - c| |u - c| ∧ |x| ≤ max |l| |u| := by
  constructor
  · apply abs_le.mpr
    constructor
    · have hh := (neg_abs_le (l - c)).trans (sub_le_sub_right hl c)
      exact (neg_le_neg (le_max_left _ _)).trans hh
    · exact ((sub_le_sub_right hu c).trans (le_abs_self _)).trans (le_max_right _ _)
  · apply abs_le.mpr
    constructor
    · exact (neg_le_neg (le_max_left _ _)).trans ((neg_abs_le l).trans hl)
    · exact (hu.trans (le_abs_self u)).trans (le_max_right _ _)

theorem tanh_endpoint_bounds {a a₀ q : ℝ} (hq : |a - a₀| ≤ q) :
    |Real.tanh a - Real.tanh a₀| ≤
      max |Real.tanh (a₀ - q) - Real.tanh a₀| |Real.tanh (a₀ + q) - Real.tanh a₀| ∧
    |Real.tanh a| ≤ max |Real.tanh (a₀ - q)| |Real.tanh (a₀ + q)| := by
  have hh := abs_le.mp hq
  exact interval_absolute_bounds
    (tanh_monotone (by linarith : a₀ - q ≤ a))
    (tanh_monotone (by linarith : a ≤ a₀ + q))

/-- The implementation's exact endpoints give radii no larger than the
loose source bounds, not merely a second unrelated valid enclosure. -/
theorem tanh_exact_radii_le_loose (a₀ q : ℝ) (hq : 0 ≤ q) :
    max |Real.tanh (a₀ - q) - Real.tanh a₀| |Real.tanh (a₀ + q) - Real.tanh a₀| ≤ min q 2 ∧
    max |Real.tanh (a₀ - q)| |Real.tanh (a₀ + q)| ≤ min 1 (|Real.tanh a₀| + min q 2) := by
  have hl : |(a₀ - q) - a₀| ≤ q := by
    have he : (a₀ - q) - a₀ = -q := by ring
    rw [he, abs_neg, abs_of_nonneg hq]
  have hu : |(a₀ + q) - a₀| ≤ q := by
    have he : (a₀ + q) - a₀ = q := by ring
    rw [he, abs_of_nonneg hq]
  have hlo := tanh_coupled_bounds hl
  have hup := tanh_coupled_bounds hu
  exact ⟨max_le hlo.1 hup.1, max_le hlo.2 hup.2⟩

/-- Product perturbation retaining the surrogate's exact outgoing contrast. -/
theorem coupled_product_bound {h ht v vt e u r : ℝ}
    (he : |h - ht| ≤ e) (hu : |h| ≤ u) (hr : |v - vt| ≤ r) :
    |h * v - ht * vt| ≤ e * |vt| + u * r := by
  have hid : h * v - ht * vt = (h - ht) * vt + h * (v - vt) := by ring
  rw [hid]
  calc
    _ ≤ |(h - ht) * vt| + |h * (v - vt)| := abs_add_le _ _
    _ = |h - ht| * |vt| + |h| * |v - vt| := by rw [abs_mul, abs_mul]
    _ ≤ e * |vt| + u * r := add_le_add
      (mul_le_mul_of_nonneg_right he (abs_nonneg _))
      (mul_le_mul hu hr (abs_nonneg _) ((abs_nonneg _).trans hu))

noncomputable def coupledContrastRadius {J C : Type*} [Fintype J]
    (e u : J → ℝ) (Vt rV : J → C → ℝ) (rc : C → ℝ) (y k : C) : ℝ :=
  (∑ j, (e j * |Vt j k - Vt j y| + u j * (rV j k + rV j y))) + rc k + rc y

noncomputable def hiddenLogits {J C : Type*} [Fintype J]
    (H : J → ℝ) (V : J → C → ℝ) (c : C → ℝ) (k : C) : ℝ :=
  (∑ j, H j * V j k) + c k

/-- The direct logit-coordinate radius in the source proof, before taking
the sharper class contrast. -/
theorem coupled_logit_bound {J C : Type*} [Fintype J]
    (H Ht e u : J → ℝ) (V Vt rV : J → C → ℝ) (c ct rc : C → ℝ) (k : C)
    (he : ∀ j, |H j - Ht j| ≤ e j) (hu : ∀ j, |H j| ≤ u j)
    (hV : ∀ j k, |V j k - Vt j k| ≤ rV j k) (hc : ∀ k, |c k - ct k| ≤ rc k) :
    |hiddenLogits H V c k - hiddenLogits Ht Vt ct k| ≤
      (∑ j, (e j * |Vt j k| + u j * rV j k)) + rc k := by
  have hid : hiddenLogits H V c k - hiddenLogits Ht Vt ct k =
      (∑ j, (H j * V j k - Ht j * Vt j k)) + (c k - ct k) := by
    simp only [hiddenLogits, Finset.sum_sub_distrib]
    ring
  rw [hid]
  calc
    _ ≤ |∑ j, (H j * V j k - Ht j * Vt j k)| + |c k - ct k| := abs_add_le _ _
    _ ≤ (∑ j, |H j * V j k - Ht j * Vt j k|) + rc k :=
      add_le_add (Finset.abs_sum_le_sum_abs _ _) (hc k)
    _ ≤ (∑ j, (e j * |Vt j k| + u j * rV j k)) + rc k :=
      add_le_add (Finset.sum_le_sum (fun j _ => coupled_product_bound (he j) (hu j) (hV j k))) le_rfl

theorem hiddenLogits_contrast {J C : Type*} [Fintype J]
    (H : J → ℝ) (V : J → C → ℝ) (c : C → ℝ) (y k : C) :
    hiddenLogits H V c k - hiddenLogits H V c y =
      (∑ j, H j * (V j k - V j y)) + (c k - c y) := by
  simp only [hiddenLogits, mul_sub, Finset.sum_sub_distrib]
  ring

theorem coupled_contrast_bound {J C : Type*} [Fintype J]
    (H Ht e u : J → ℝ) (V Vt rV : J → C → ℝ) (c ct rc : C → ℝ) (y k : C)
    (he : ∀ j, |H j - Ht j| ≤ e j) (hu : ∀ j, |H j| ≤ u j)
    (hV : ∀ j k, |V j k - Vt j k| ≤ rV j k) (hc : ∀ k, |c k - ct k| ≤ rc k) :
    |(hiddenLogits H V c k - hiddenLogits H V c y) -
      (hiddenLogits Ht Vt ct k - hiddenLogits Ht Vt ct y)| ≤
      coupledContrastRadius e u Vt rV rc y k := by
  have hv (j : J) : |(V j k - V j y) - (Vt j k - Vt j y)| ≤ rV j k + rV j y := by
    have hid : (V j k - V j y) - (Vt j k - Vt j y) =
        (V j k - Vt j k) - (V j y - Vt j y) := by ring
    rw [hid]
    exact (abs_sub _ _).trans (add_le_add (hV j k) (hV j y))
  have hb : |(c k - c y) - (ct k - ct y)| ≤ rc k + rc y := by
    have hid : (c k - c y) - (ct k - ct y) = (c k - ct k) - (c y - ct y) := by ring
    rw [hid]
    exact (abs_sub _ _).trans (add_le_add (hc k) (hc y))
  have hp (j : J) := coupled_product_bound (he j) (hu j) (hv j)
  rw [hiddenLogits_contrast, hiddenLogits_contrast]
  have hid : ((∑ j, H j * (V j k - V j y)) + (c k - c y)) -
      ((∑ j, Ht j * (Vt j k - Vt j y)) + (ct k - ct y)) =
      (∑ j, (H j * (V j k - V j y) - Ht j * (Vt j k - Vt j y))) +
      ((c k - c y) - (ct k - ct y)) := by
    rw [Finset.sum_sub_distrib]
    ring
  rw [hid]
  calc
    _ ≤ |∑ j, (H j * (V j k - V j y) - Ht j * (Vt j k - Vt j y))| +
        |(c k - c y) - (ct k - ct y)| := abs_add_le _ _
    _ ≤ (∑ j, |H j * (V j k - V j y) - Ht j * (Vt j k - Vt j y)|) + (rc k + rc y) :=
      add_le_add (Finset.abs_sum_le_sum_abs _ _) hb
    _ ≤ (∑ j, (e j * |Vt j k - Vt j y| + u j * (rV j k + rV j y))) + (rc k + rc y) :=
      add_le_add (Finset.sum_le_sum (fun j _ => hp j)) le_rfl
    _ = coupledContrastRadius e u Vt rV rc y k := by unfold coupledContrastRadius; ring

noncomputable def contrastCELower {C : Type*} [Fintype C] [DecidableEq C]
    (zt R : C → ℝ) (y : C) : ℝ :=
  Real.log (1 + ∑ k ∈ Finset.univ.erase y, Real.exp (zt k - zt y - R k))
noncomputable def contrastCEUpper {C : Type*} [Fintype C] [DecidableEq C]
    (zt R : C → ℝ) (y : C) : ℝ :=
  Real.log (1 + ∑ k ∈ Finset.univ.erase y, Real.exp (zt k - zt y + R k))

/-- CE enclosure from the directly coupled incorrect-class contrasts. -/
theorem coupled_contrast_ce {C : Type*} [Fintype C] [DecidableEq C]
    (z zt R : C → ℝ) (y : C)
    (hR : ∀ k ≠ y, |(z k - z y) - (zt k - zt y)| ≤ R k) :
    contrastCELower zt R y ≤ Real.log (∑ k, Real.exp (z k)) - z y ∧
    Real.log (∑ k, Real.exp (z k)) - z y ≤ contrastCEUpper zt R y := by
  rw [← gapCE_eq_standard z y]
  have hl : (∑ k ∈ Finset.univ.erase y, Real.exp (zt k - zt y - R k)) ≤
      ∑ k ∈ Finset.univ.erase y, Real.exp (z k - z y) := by
    apply Finset.sum_le_sum
    intro k hk
    have hh := (abs_le.mp (hR k (Finset.mem_erase.mp hk).1)).1
    exact Real.exp_le_exp.mpr (by linarith)
  have hu : (∑ k ∈ Finset.univ.erase y, Real.exp (z k - z y)) ≤
      ∑ k ∈ Finset.univ.erase y, Real.exp (zt k - zt y + R k) := by
    apply Finset.sum_le_sum
    intro k hk
    have hh := (abs_le.mp (hR k (Finset.mem_erase.mp hk).1)).2
    exact Real.exp_le_exp.mpr (by linarith)
  have hlo : 0 < 1 + ∑ k ∈ Finset.univ.erase y, Real.exp (zt k - zt y - R k) := by
    have := Finset.sum_nonneg (fun k (_ : k ∈ Finset.univ.erase y) => (Real.exp_pos (zt k - zt y - R k)).le)
    linarith
  have hmid : 0 < 1 + ∑ k ∈ Finset.univ.erase y, Real.exp (z k - z y) := by
    have := Finset.sum_nonneg (fun k (_ : k ∈ Finset.univ.erase y) => (Real.exp_pos (z k - z y)).le)
    linarith
  exact ⟨Real.log_le_log hlo (add_le_add le_rfl hl), Real.log_le_log hmid (add_le_add le_rfl hu)⟩

noncomputable def coupledHiddenError {I J : Type*} [Fintype I]
    (x : I → ℝ) (rW : I → J → ℝ) (rb : J → ℝ) (j : J) : ℝ :=
  min (preRadius x rW rb j) 2
noncomputable def coupledHiddenSize {I J : Type*} [Fintype I]
    (x : I → ℝ) (Wt rW : I → J → ℝ) (bt rb : J → ℝ) (j : J) : ℝ :=
  min 1 (|Real.tanh (preAct x Wt bt j)| + coupledHiddenError x rW rb j)
noncomputable def exactHiddenError {I J : Type*} [Fintype I]
    (x : I → ℝ) (Wt rW : I → J → ℝ) (bt rb : J → ℝ) (j : J) : ℝ :=
  max |hiddenLower x Wt rW bt rb j - Real.tanh (preAct x Wt bt j)|
    |hiddenUpper x Wt rW bt rb j - Real.tanh (preAct x Wt bt j)|
noncomputable def exactHiddenSize {I J : Type*} [Fintype I]
    (x : I → ℝ) (Wt rW : I → J → ℝ) (bt rb : J → ℝ) (j : J) : ℝ :=
  max |hiddenLower x Wt rW bt rb j| |hiddenUpper x Wt rW bt rb j|

theorem coupled_nonlinear_logit_error {I J C : Type*} [Fintype I] [Fintype J]
    (x : I → ℝ) (W Wt rW : I → J → ℝ) (b bt rb : J → ℝ)
    (V Vt rV : J → C → ℝ) (c ct rc : C → ℝ)
    (hW : ∀ i j, |W i j - Wt i j| ≤ rW i j) (hb : ∀ j, |b j - bt j| ≤ rb j)
    (hV : ∀ j k, |V j k - Vt j k| ≤ rV j k) (hc : ∀ k, |c k - ct k| ≤ rc k) :
    ∀ k, |networkLogits x W b V c k - networkLogits x Wt bt Vt ct k| ≤
      (∑ j, (coupledHiddenError x rW rb j * |Vt j k| +
        coupledHiddenSize x Wt rW bt rb j * rV j k)) + rc k := by
  have hh (j : J) := tanh_coupled_bounds (affine_radius x
    (fun i => W i j) (fun i => Wt i j) (fun i => rW i j)
    (b j) (bt j) (rb j) (fun i => hW i j) (hb j))
  intro k
  exact coupled_logit_bound (fun j => Real.tanh (preAct x W b j))
    (fun j => Real.tanh (preAct x Wt bt j))
    (coupledHiddenError x rW rb) (coupledHiddenSize x Wt rW bt rb)
    V Vt rV c ct rc k (fun j => (hh j).1) (fun j => (hh j).2) hV hc

/-- Full R3-C2: all actual W,b,V,c endpoint error bounds propagate through the
moving tanh features and exact outgoing class contrasts to standard CE. -/
theorem coupled_nonlinear_loss_full {I J C : Type*} [Fintype I] [Fintype J]
    [Fintype C] [DecidableEq C]
    (x : I → ℝ) (W Wt rW : I → J → ℝ) (b bt rb : J → ℝ)
    (V Vt rV : J → C → ℝ) (c ct rc : C → ℝ) (y : C)
    (hW : ∀ i j, |W i j - Wt i j| ≤ rW i j) (hb : ∀ j, |b j - bt j| ≤ rb j)
    (hV : ∀ j k, |V j k - Vt j k| ≤ rV j k) (hc : ∀ k, |c k - ct k| ≤ rc k) :
    let R := coupledContrastRadius (coupledHiddenError x rW rb)
      (coupledHiddenSize x Wt rW bt rb) Vt rV rc y
    let zt := networkLogits x Wt bt Vt ct
    let actual := Real.log (∑ k, Real.exp (networkLogits x W b V c k)) - networkLogits x W b V c y
    contrastCELower zt R y ≤ actual ∧ actual ≤ contrastCEUpper zt R y := by
  have hh (j : J) := tanh_coupled_bounds (affine_radius x
    (fun i => W i j) (fun i => Wt i j) (fun i => rW i j)
    (b j) (bt j) (rb j) (fun i => hW i j) (hb j))
  apply coupled_contrast_ce
  intro k _
  exact coupled_contrast_bound (fun j => Real.tanh (preAct x W b j))
    (fun j => Real.tanh (preAct x Wt bt j))
    (coupledHiddenError x rW rb) (coupledHiddenSize x Wt rW bt rb)
    V Vt rV c ct rc y k (fun j => (hh j).1) (fun j => (hh j).2) hV hc

/-- Full R3-C2a: exact monotone tanh interval endpoints replace the loose hidden
radius and magnitude while preserving the same coupled class-contrast formula. -/
theorem exact_endpoint_nonlinear_loss_full {I J C : Type*} [Fintype I] [Fintype J]
    [Fintype C] [DecidableEq C]
    (x : I → ℝ) (W Wt rW : I → J → ℝ) (b bt rb : J → ℝ)
    (V Vt rV : J → C → ℝ) (c ct rc : C → ℝ) (y : C)
    (hW : ∀ i j, |W i j - Wt i j| ≤ rW i j) (hb : ∀ j, |b j - bt j| ≤ rb j)
    (hV : ∀ j k, |V j k - Vt j k| ≤ rV j k) (hc : ∀ k, |c k - ct k| ≤ rc k) :
    let R := coupledContrastRadius (exactHiddenError x Wt rW bt rb)
      (exactHiddenSize x Wt rW bt rb) Vt rV rc y
    let zt := networkLogits x Wt bt Vt ct
    let actual := Real.log (∑ k, Real.exp (networkLogits x W b V c k)) - networkLogits x W b V c y
    contrastCELower zt R y ≤ actual ∧ actual ≤ contrastCEUpper zt R y := by
  have hh (j : J) := tanh_endpoint_bounds (affine_radius x
    (fun i => W i j) (fun i => Wt i j) (fun i => rW i j)
    (b j) (bt j) (rb j) (fun i => hW i j) (hb j))
  apply coupled_contrast_ce
  intro k _
  exact coupled_contrast_bound (fun j => Real.tanh (preAct x W b j))
    (fun j => Real.tanh (preAct x Wt bt j))
    (exactHiddenError x Wt rW bt rb) (exactHiddenSize x Wt rW bt rb)
    V Vt rV c ct rc y k (fun j => (hh j).1) (fun j => (hh j).2) hV hc

end Project.Optimizer
