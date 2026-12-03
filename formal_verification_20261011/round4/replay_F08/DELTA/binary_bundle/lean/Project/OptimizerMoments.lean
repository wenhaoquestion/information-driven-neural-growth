import Mathlib.Analysis.Real.Sqrt
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic

set_option autoImplicit false

namespace Project.Optimizer

/-- The two-term weighted Cauchy bound, in a form that allows zero gradients. -/
lemma weighted_square {a b x y g : ℝ} (ha : 0<a) (hb : 0<b) :
    (x+y*g)^2 ≤ (a+b*g^2)*(x^2/a+y^2/b) := by
  apply le_of_sub_nonneg
  have hid : (a+b*g^2)*(x^2/a+y^2/b)-(x+y*g)^2 =
      (a*y-b*x*g)^2/(a*b) := by
    field_simp
    ring
  rw [hid]
  positivity

/-- The actual Adam moment-ratio recurrence, including zero second moments. -/
theorem moment_ratio_step {β₁ β₂ m v g Q : ℝ}
    (hb₂ : 0<β₂) (hb₂' : β₂<1) (hv : 0≤v) (hQ : 0≤Q)
    (hbound : m^2 ≤ Q*v) :
    (β₁*m+(1-β₁)*g)^2 ≤
      (β₂*v+(1-β₂)*g^2)*((β₁^2/β₂)*Q+(1-β₁)^2/(1-β₂)) := by
  by_cases hvpos : 0<v
  · have hw := weighted_square (a := β₂*v) (b := 1-β₂)
      (x := β₁*m) (y := 1-β₁) (g := g) (mul_pos hb₂ hvpos) (sub_pos.mpr hb₂')
    have hquot : (β₁*m)^2/(β₂*v) ≤ β₁^2/β₂*Q := by
      apply (div_le_iff₀ (mul_pos hb₂ hvpos)).2
      have hmul := mul_le_mul_of_nonneg_left hbound (sq_nonneg β₁)
      field_simp
      nlinarith [hmul]
    have hden : 0 ≤ β₂*v+(1-β₂)*g^2 := by positivity
    exact hw.trans (mul_le_mul_of_nonneg_left (add_le_add hquot le_rfl) hden)
  · have hvzero : v=0 := by linarith
    have hmzero : m=0 := by rw [hvzero, mul_zero] at hbound; nlinarith [sq_nonneg m]
    rw [hvzero, hmzero]
    have hid :
        (β₂*0+(1-β₂)*g^2)*((β₁^2/β₂)*Q+(1-β₁)^2/(1-β₂)) -
        (β₁*0+(1-β₁)*g)^2 = (1-β₂)*g^2*(β₁^2/β₂)*Q := by
      field_simp [ne_of_gt hb₂, ne_of_gt (sub_pos.mpr hb₂')]
      ring
    have hh : 0 ≤ (1-β₂)*g^2*(β₁^2/β₂)*Q := by positivity
    linarith

noncomputable def firstMoment (β m₀ : ℝ) (g : ℕ → ℝ) : ℕ → ℝ
  | 0 => m₀
  | t+1 => β*firstMoment β m₀ g t+(1-β)*g t
noncomputable def secondMoment (β v₀ : ℝ) (g : ℕ → ℝ) : ℕ → ℝ
  | 0 => v₀
  | t+1 => β*secondMoment β v₀ g t+(1-β)*(g t)^2
noncomputable def ratioEnvelope (r c Q₀ : ℝ) : ℕ → ℝ
  | 0 => Q₀
  | t+1 => r*ratioEnvelope r c Q₀ t+c

lemma secondMoment_nonneg {β v₀ : ℝ} (g : ℕ → ℝ)
    (hb : 0≤β) (hb' : β≤1) (hv : 0≤v₀) (t : ℕ) :
    0≤secondMoment β v₀ g t := by
  induction t with
  | zero => exact hv
  | succ t ih => simp only [secondMoment]; positivity

lemma ratioEnvelope_nonneg {r c Q₀ : ℝ}
    (hr : 0≤r) (hc : 0≤c) (hQ : 0≤Q₀) (t : ℕ) :
    0≤ratioEnvelope r c Q₀ t := by
  induction t with
  | zero => exact hQ
  | succ t ih => simp only [ratioEnvelope]; positivity

/-- Induction uses the true moment recurrence, not an assumed ratio conclusion. -/
theorem finite_moment_ratio {β₁ β₂ m₀ v₀ Q₀ : ℝ} (g : ℕ → ℝ)
    (hb₂ : 0<β₂) (hb₂' : β₂<1) (hv : 0≤v₀) (hQ : 0≤Q₀)
    (hbound : m₀^2≤Q₀*v₀) (t : ℕ) :
    (firstMoment β₁ m₀ g t)^2 ≤
      ratioEnvelope (β₁^2/β₂) ((1-β₁)^2/(1-β₂)) Q₀ t * secondMoment β₂ v₀ g t := by
  induction t with
  | zero => exact hbound
  | succ t ih =>
    have hv' := secondMoment_nonneg g (le_of_lt hb₂) (le_of_lt hb₂') hv t
    have hQ' := ratioEnvelope_nonneg
      (show 0≤β₁^2/β₂ by positivity)
      (show 0≤(1-β₁)^2/(1-β₂) by positivity) hQ t
    simpa only [firstMoment, secondMoment, ratioEnvelope, mul_comm] using
      moment_ratio_step hb₂ hb₂' hv' hQ' ih

/-- Clipped coordinates imply the standard exponentially weighted first-moment envelope. -/
theorem firstMoment_bound {β m₀ G : ℝ} (g : ℕ → ℝ)
    (hb : 0≤β) (hb' : β≤1) (hg : ∀ t, |g t|≤G) (t : ℕ) :
    |firstMoment β m₀ g t| ≤ β^t*|m₀|+G*(1-β^t) := by
  induction t with
  | zero => simp [firstMoment]
  | succ t ih =>
    calc
      |firstMoment β m₀ g (t+1)| ≤
          |β*firstMoment β m₀ g t|+|(1-β)*g t| := abs_add_le _ _
      _ = β*|firstMoment β m₀ g t|+(1-β)*|g t| := by
        rw [abs_mul, abs_mul, abs_of_nonneg hb, abs_of_nonneg (sub_nonneg.mpr hb')]
      _ ≤ β*(β^t*|m₀|+G*(1-β^t))+(1-β)*G :=
        add_le_add (mul_le_mul_of_nonneg_left ih hb)
          (mul_le_mul_of_nonneg_left (hg t) (sub_nonneg.mpr hb'))
      _ = β^(t+1)*|m₀|+G*(1-β^(t+1)) := by rw [pow_succ]; ring

/-- Nonnegative gradient squares provide the inherited second-moment floor. -/
theorem secondMoment_floor {β v₀ : ℝ} (g : ℕ → ℝ)
    (hb : 0≤β) (hb' : β≤1) (t : ℕ) :
    β^t*v₀ ≤ secondMoment β v₀ g t := by
  induction t with
  | zero => simp [secondMoment]
  | succ t ih =>
    have hmul := mul_le_mul_of_nonneg_left ih hb
    have hsq : 0≤(1-β)*(g t)^2 := by positivity
    simp only [secondMoment, pow_succ]
    nlinarith

/-- Exact recurrence closed form for zero future gradients; not the CE witness. -/
lemma firstMoment_zero_future (β m₀ : ℝ) (t : ℕ) :
    firstMoment β m₀ (fun _ => 0) t = β^t*m₀ := by
  induction t with
  | zero => simp [firstMoment]
  | succ t ih => simp only [firstMoment, ih, mul_zero, add_zero, pow_succ]; ring

/-- If a first moment vanishes whenever its second moment does, the initial ratio is sound. -/
theorem initial_ratio_bound {m v : ℝ} (hv : 0≤v) (hzero : v=0 → m=0) :
    m^2 ≤ (if 0<v then m^2/v else 0)*v := by
  split_ifs with h
  · rw [div_mul_cancel₀ _ (ne_of_gt h)]
  · have hv0 : v=0 := by linarith
    simp [hv0, hzero hv0]

/-- A finite sum of one-step radii encloses the displacement of any actual sequence. -/
theorem finite_displacement {θ radius : ℕ → ℝ}
    (hstep : ∀ t, |θ (t+1)-θ t|≤radius t) (K : ℕ) :
    |θ K-θ 0|≤∑ t ∈ Finset.range K, radius t := by
  induction K with
  | zero => simp
  | succ K ih =>
    calc
      |θ (K+1)-θ 0| = |(θ (K+1)-θ K)+(θ K-θ 0)| := by congr 1; ring
      _ ≤ |θ (K+1)-θ K|+|θ K-θ 0| := abs_add_le _ _
      _ ≤ radius K+∑ t ∈ Finset.range K, radius t := add_le_add (hstep K) ih
      _ = ∑ t ∈ Finset.range (K+1), radius t := by rw [Finset.sum_range_succ]; ring

/-- Global Euclidean clipping bounds each coordinate, including zero gradients
and the implementation's positive denominator floor. -/
theorem global_clipping_coordinate_bound {ι : Type*} [Fintype ι]
    (g : ι → ℝ) (i : ι) (G δ : ℝ) (hG : 0≤G) (hδ : 0<δ) :
    |min 1 (G/max (Real.sqrt (∑ j, (g j)^2)) δ)*g i|≤G := by
  have hnorm : |g i|≤Real.sqrt (∑ j, (g j)^2) := by
    apply Real.le_sqrt_of_sq_le
    rw [sq_abs]
    exact Finset.single_le_sum (fun j (_ : j∈(Finset.univ : Finset ι)) => sq_nonneg (g j))
      (Finset.mem_univ i)
  let D := max (Real.sqrt (∑ j, (g j)^2)) δ
  have hD : 0<D := lt_of_lt_of_le hδ (le_max_right _ _)
  have hx : |g i|≤D := hnorm.trans (le_max_left _ _)
  have hscale : 0≤min 1 (G/D) := le_min (by norm_num) (div_nonneg hG (le_of_lt hD))
  change |min 1 (G/D)*g i|≤G
  rw [abs_mul, abs_of_nonneg hscale]
  calc
    min 1 (G/D)*|g i|≤min 1 (G/D)*D := mul_le_mul_of_nonneg_left hx hscale
    _ ≤ (G/D)*D := mul_le_mul_of_nonneg_right (min_le_right _ _) (le_of_lt hD)
    _ = G := div_mul_cancel₀ _ (ne_of_gt hD)

end Project.Optimizer
