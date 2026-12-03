import Project.StructuralNetwork
import Mathlib.Analysis.Complex.Trigonometric

set_option autoImplicit false

namespace Project.Optimizer
open scoped BigOperators

/-- Monotonicity needed by interval propagation, proved directly from exp. -/
theorem tanh_monotone : Monotone Real.tanh := by
  intro x y hxy
  rw [Real.tanh_eq, Real.tanh_eq]
  have hx := Real.exp_pos x
  have hy := Real.exp_pos y
  have hx' := Real.exp_pos (-x)
  have hy' := Real.exp_pos (-y)
  apply (div_le_div_iff₀ (add_pos hx hx') (add_pos hy hy')).2
  have h₁ := Real.exp_le_exp.mpr hxy
  have h₂ := Real.exp_le_exp.mpr (show -y≤-x by linarith)
  have hprod := mul_le_mul h₁ h₂ (le_of_lt hy') (le_of_lt hy)
  nlinarith

lemma product_lower {a b x c : ℝ} (ha : a≤x) (hb : x≤b) :
    min (a*c) (b*c)≤x*c := by
  by_cases hc : 0≤c
  · exact (min_le_left _ _).trans (mul_le_mul_of_nonneg_right ha hc)
  · exact (min_le_right _ _).trans (mul_le_mul_of_nonpos_right hb (le_of_not_ge hc))

lemma product_upper {a b x c : ℝ} (ha : a≤x) (hb : x≤b) :
    x*c≤max (a*c) (b*c) := by
  by_cases hc : 0≤c
  · exact (mul_le_mul_of_nonneg_right hb hc).trans (le_max_right _ _)
  · exact (mul_le_mul_of_nonpos_right ha (le_of_not_ge hc)).trans (le_max_left _ _)

/-- The four-corner bilinear interval, without any independence assumptions. -/
theorem bilinear_box {a b c d x y : ℝ}
    (hxa : a≤x) (hxb : x≤b) (hyc : c≤y) (hyd : y≤d) :
    min (min (a*c) (b*c)) (min (a*d) (b*d))≤x*y ∧
    x*y≤max (max (a*c) (b*c)) (max (a*d) (b*d)) := by
  have hlc := (min_le_left (min (a*c) (b*c)) (min (a*d) (b*d))).trans (product_lower hxa hxb)
  have hld := (min_le_right (min (a*c) (b*c)) (min (a*d) (b*d))).trans (product_lower hxa hxb)
  have huc := (product_upper (c := c) hxa hxb).trans
    (le_max_left (max (a*c) (b*c)) (max (a*d) (b*d)))
  have hud := (product_upper (c := d) hxa hxb).trans
    (le_max_right (max (a*c) (b*c)) (max (a*d) (b*d)))
  by_cases hx : 0≤x
  · exact ⟨hlc.trans (mul_le_mul_of_nonneg_left hyc hx),
      (mul_le_mul_of_nonneg_left hyd hx).trans hud⟩
  · have hx' : x≤0 := le_of_not_ge hx
    exact ⟨hld.trans (mul_le_mul_of_nonpos_left hyd hx'),
      (mul_le_mul_of_nonpos_left hyc hx').trans huc⟩

/-- Parameter boxes propagate through an affine preactivation. -/
theorem affine_radius {ι : Type*} [Fintype ι] (x w w₀ ρ : ι → ℝ)
    (b b₀ ρb : ℝ) (hw : ∀ i, |w i-w₀ i|≤ρ i) (hb : |b-b₀|≤ρb) :
    |((∑ i, x i*w i)+b)-((∑ i, x i*w₀ i)+b₀)|≤(∑ i, |x i| *ρ i)+ρb := by
  have hid : ((∑ i, x i*w i)+b)-((∑ i, x i*w₀ i)+b₀) =
      (∑ i, x i*(w i-w₀ i))+(b-b₀) := by
    simp_rw [mul_sub]
    rw [Finset.sum_sub_distrib]
    ring
  rw [hid]
  calc
    |(∑ i, x i*(w i-w₀ i))+(b-b₀)| ≤ |∑ i, x i*(w i-w₀ i)|+|b-b₀| := abs_add_le _ _
    _ ≤ (∑ i, |x i*(w i-w₀ i)|)+ρb := add_le_add (Finset.abs_sum_le_sum_abs _ _) hb
    _ ≤ (∑ i, |x i| *ρ i)+ρb := by
      refine add_le_add ?_ le_rfl
      apply Finset.sum_le_sum
      intro i _
      rw [abs_mul]
      exact mul_le_mul_of_nonneg_left (hw i) (abs_nonneg _)

noncomputable def gapCE {ι : Type*} [DecidableEq ι] (s : Finset ι) (z : ι → ℝ) (y : ι) : ℝ :=
  Real.log (1+∑ k ∈ s.erase y, Real.exp (z k-z y))

/-- The loss enclosure uses relative-logit gaps, so all endpoints remain finite reals. -/
theorem cross_entropy_box {ι : Type*} [DecidableEq ι] (s : Finset ι)
    (z lower upper : ι → ℝ) (y : ι)
    (hl : ∀ k, lower k≤z k) (hu : ∀ k, z k≤upper k) :
    Real.log (1+∑ k ∈ s.erase y, Real.exp (lower k-upper y))≤gapCE s z y ∧
    gapCE s z y≤Real.log (1+∑ k ∈ s.erase y, Real.exp (upper k-lower y)) := by
  have hsum₁ : (∑ k ∈ s.erase y, Real.exp (lower k-upper y)) ≤
      ∑ k ∈ s.erase y, Real.exp (z k-z y) := by
    apply Finset.sum_le_sum
    intro k _
    exact Real.exp_le_exp.mpr (by linarith [hl k, hu y])
  have hsum₂ : (∑ k ∈ s.erase y, Real.exp (z k-z y)) ≤
      ∑ k ∈ s.erase y, Real.exp (upper k-lower y) := by
    apply Finset.sum_le_sum
    intro k _
    exact Real.exp_le_exp.mpr (by linarith [hu k, hl y])
  have hlowpos : 0<1+∑ k ∈ s.erase y, Real.exp (lower k-upper y) := by
    have := Finset.sum_nonneg (fun k (_ : k∈s.erase y) => (Real.exp_pos (lower k-upper y)).le)
    linarith
  have hmidpos : 0<1+∑ k ∈ s.erase y, Real.exp (z k-z y) := by
    have := Finset.sum_nonneg (fun k (_ : k∈s.erase y) => (Real.exp_pos (z k-z y)).le)
    linarith
  exact ⟨Real.log_le_log hlowpos (add_le_add le_rfl hsum₁),
    Real.log_le_log hmidpos (add_le_add le_rfl hsum₂)⟩

/-- The gap representation is exactly standard log-sum-exp CE when y is included. -/
theorem gapCE_eq_standard {ι : Type*} [Fintype ι] [DecidableEq ι]
    (z : ι → ℝ) (y : ι) :
    gapCE Finset.univ z y = Real.log (∑ k, Real.exp (z k))-z y := by
  have hy : y∈(Finset.univ : Finset ι) := Finset.mem_univ y
  have hsum := Finset.sum_erase_add Finset.univ (fun k => Real.exp (z k-z y)) hy
  have hid : 1+∑ k ∈ Finset.univ.erase y, Real.exp (z k-z y) =
      ∑ k, Real.exp (z k-z y) := by
    simp only [sub_self, Real.exp_zero] at hsum
    linarith
  unfold gapCE
  rw [hid]
  have : Nonempty ι := ⟨y⟩
  simpa using Project.Network.cross_entropy_shift z y (z y)

noncomputable def preAct {I J : Type*} [Fintype I]
    (x : I → ℝ) (W : I → J → ℝ) (b : J → ℝ) (j : J) : ℝ :=
  (∑ i, x i*W i j)+b j

noncomputable def preRadius {I J : Type*} [Fintype I]
    (x : I → ℝ) (rW : I → J → ℝ) (rb : J → ℝ) (j : J) : ℝ :=
  (∑ i, |x i| * rW i j)+rb j

noncomputable def hiddenLower {I J : Type*} [Fintype I]
    (x : I → ℝ) (W₀ rW : I → J → ℝ) (b₀ rb : J → ℝ) (j : J) : ℝ :=
  Real.tanh (preAct x W₀ b₀ j-preRadius x rW rb j)
noncomputable def hiddenUpper {I J : Type*} [Fintype I]
    (x : I → ℝ) (W₀ rW : I → J → ℝ) (b₀ rb : J → ℝ) (j : J) : ℝ :=
  Real.tanh (preAct x W₀ b₀ j+preRadius x rW rb j)

noncomputable def networkLogits {I J C : Type*} [Fintype I] [Fintype J]
    (x : I → ℝ) (W : I → J → ℝ) (b : J → ℝ) (V : J → C → ℝ) (c : C → ℝ) (k : C) : ℝ :=
  (∑ j, Real.tanh (preAct x W b j)*V j k)+c k

noncomputable def logitsLower {J C : Type*} [Fintype J]
    (hL hU : J → ℝ) (V₀ rV : J → C → ℝ) (c₀ rc : C → ℝ) (k : C) : ℝ :=
  (∑ j, min (min (hL j*(V₀ j k-rV j k)) (hU j*(V₀ j k-rV j k)))
    (min (hL j*(V₀ j k+rV j k)) (hU j*(V₀ j k+rV j k))))+c₀ k-rc k
noncomputable def logitsUpper {J C : Type*} [Fintype J]
    (hL hU : J → ℝ) (V₀ rV : J → C → ℝ) (c₀ rc : C → ℝ) (k : C) : ℝ :=
  (∑ j, max (max (hL j*(V₀ j k-rV j k)) (hU j*(V₀ j k-rV j k)))
    (max (hL j*(V₀ j k+rV j k)) (hU j*(V₀ j k+rV j k))))+c₀ k+rc k

/-- Full logit box from all trainable parameter coordinates, not frozen hidden features. -/
theorem nonlinear_logit_enclosure {I J C : Type*} [Fintype I] [Fintype J]
    (x : I → ℝ) (W W₀ rW : I → J → ℝ) (b b₀ rb : J → ℝ)
    (V V₀ rV : J → C → ℝ) (c c₀ rc : C → ℝ)
    (hW : ∀ i j, |W i j-W₀ i j|≤rW i j) (hb : ∀ j, |b j-b₀ j|≤rb j)
    (hV : ∀ j k, |V j k-V₀ j k|≤rV j k) (hc : ∀ k, |c k-c₀ k|≤rc k) :
    ∀ k, logitsLower (hiddenLower x W₀ rW b₀ rb) (hiddenUpper x W₀ rW b₀ rb) V₀ rV c₀ rc k
      ≤ networkLogits x W b V c k ∧
      networkLogits x W b V c k ≤
        logitsUpper (hiddenLower x W₀ rW b₀ rb) (hiddenUpper x W₀ rW b₀ rb) V₀ rV c₀ rc k := by
  have hhidden (j : J) : hiddenLower x W₀ rW b₀ rb j≤Real.tanh (preAct x W b j) ∧
      Real.tanh (preAct x W b j)≤hiddenUpper x W₀ rW b₀ rb j := by
    have hh := affine_radius x (fun i => W i j) (fun i => W₀ i j) (fun i => rW i j)
      (b j) (b₀ j) (rb j) (fun i => hW i j) (hb j)
    change |preAct x W b j-preAct x W₀ b₀ j|≤preRadius x rW rb j at hh
    have hh' := abs_le.mp hh
    constructor
    · exact tanh_monotone (by linarith : preAct x W₀ b₀ j-preRadius x rW rb j≤preAct x W b j)
    · exact tanh_monotone (by linarith : preAct x W b j≤preAct x W₀ b₀ j+preRadius x rW rb j)
  intro k
  have hterms (j : J) := bilinear_box (hhidden j).1 (hhidden j).2
    (show V₀ j k-rV j k≤V j k by have := (abs_le.mp (hV j k)).1; linarith)
    (show V j k≤V₀ j k+rV j k by have := (abs_le.mp (hV j k)).2; linarith)
  have hlow := Finset.sum_le_sum (fun j (_ : j∈(Finset.univ : Finset J)) => (hterms j).1)
  have hupp := Finset.sum_le_sum (fun j (_ : j∈(Finset.univ : Finset J)) => (hterms j).2)
  have hcb := abs_le.mp (hc k)
  unfold logitsLower logitsUpper networkLogits
  constructor <;> linarith

/-- End-to-end real CE enclosure from a simultaneous parameter rectangle. -/
theorem nonlinear_loss_enclosure {I J C : Type*} [Fintype I] [Fintype J] [Fintype C] [DecidableEq C]
    (x : I → ℝ) (W W₀ rW : I → J → ℝ) (b b₀ rb : J → ℝ)
    (V V₀ rV : J → C → ℝ) (c c₀ rc : C → ℝ) (y : C)
    (hW : ∀ i j, |W i j-W₀ i j|≤rW i j) (hb : ∀ j, |b j-b₀ j|≤rb j)
    (hV : ∀ j k, |V j k-V₀ j k|≤rV j k) (hc : ∀ k, |c k-c₀ k|≤rc k) :
    let low := logitsLower (hiddenLower x W₀ rW b₀ rb) (hiddenUpper x W₀ rW b₀ rb) V₀ rV c₀ rc
    let upp := logitsUpper (hiddenLower x W₀ rW b₀ rb) (hiddenUpper x W₀ rW b₀ rb) V₀ rV c₀ rc
    let actual := Real.log (∑ k, Real.exp (networkLogits x W b V c k))-networkLogits x W b V c y
    Real.log (1+∑ k ∈ Finset.univ.erase y, Real.exp (low k-upp y))≤actual ∧
    actual≤Real.log (1+∑ k ∈ Finset.univ.erase y, Real.exp (upp k-low y)) := by
  have hlogits := nonlinear_logit_enclosure x W W₀ rW b b₀ rb V V₀ rV c c₀ rc hW hb hV hc
  have hh := cross_entropy_box Finset.univ (networkLogits x W b V c)
    (logitsLower (hiddenLower x W₀ rW b₀ rb) (hiddenUpper x W₀ rW b₀ rb) V₀ rV c₀ rc)
    (logitsUpper (hiddenLower x W₀ rW b₀ rb) (hiddenUpper x W₀ rW b₀ rb) V₀ rV c₀ rc)
    y (fun k => (hlogits k).1) (fun k => (hlogits k).2)
  rw [gapCE_eq_standard] at hh
  exact hh

end Project.Optimizer
