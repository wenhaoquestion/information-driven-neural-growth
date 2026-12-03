import Project.OptimizerFullTheorem

set_option autoImplicit false

namespace Project.Optimizer
open scoped BigOperators

/-- Exact finite solution of the actual first-moment recurrence. Index s=0
represents the source's first remaining update. -/
theorem firstMoment_history (β m₀ : ℝ) (g : ℕ → ℝ) (t : ℕ) :
    firstMoment β m₀ g t = β^t * m₀ + (1 - β) *
      ∑ s ∈ Finset.range t, β^(t - 1 - s) * g s := by
  induction t with
  | zero => simp [firstMoment]
  | succ t ih =>
    have hsum : (∑ s ∈ Finset.range t, β^(t + 1 - 1 - s) * g s) =
        β * ∑ s ∈ Finset.range t, β^(t - 1 - s) * g s := by
      rw [Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro s hs
      have hs' := Finset.mem_range.mp hs
      have hexp : t + 1 - 1 - s = (t - 1 - s) + 1 := by omega
      rw [hexp, pow_succ]
      ring
    rw [firstMoment, ih, Finset.sum_range_succ, hsum, pow_succ]
    simp only [Nat.add_sub_cancel, Nat.sub_self, pow_zero, one_mul]
    ring

theorem secondMoment_history (β v₀ : ℝ) (g : ℕ → ℝ) (t : ℕ) :
    secondMoment β v₀ g t = β^t * v₀ + (1 - β) *
      ∑ s ∈ Finset.range t, β^(t - 1 - s) * (g s)^2 := by
  have heq : ∀ u, secondMoment β v₀ g u = firstMoment β v₀ (fun s => (g s)^2) u := by
    intro u
    induction u with
    | zero => rfl
    | succ u ih => simp only [secondMoment, firstMoment, ih]
  rw [heq, firstMoment_history]

noncomputable def coupledM (β : ℝ) (ρ : ℕ → ℝ) (t : ℕ) : ℝ :=
  (1 - β) * ∑ s ∈ Finset.range t, β^(t - 1 - s) * ρ s
noncomputable def coupledB (β : ℝ) (ρ : ℕ → ℝ) (t : ℕ) : ℝ :=
  Real.sqrt ((1 - β) * ∑ s ∈ Finset.range t, β^(t - 1 - s) * (ρ s)^2)

theorem firstMoment_residual {β m₀ : ℝ} (hb : 0 ≤ β) (hb' : β ≤ 1)
    (g gt ρ : ℕ → ℝ) (t : ℕ) (hρ : ∀ s < t, |g s - gt s| ≤ ρ s) :
    |firstMoment β m₀ g t - firstMoment β m₀ gt t| ≤ coupledM β ρ t := by
  rw [firstMoment_history, firstMoment_history]
  have hid : (β^t * m₀ + (1 - β) * ∑ s ∈ Finset.range t, β^(t - 1 - s) * g s) -
      (β^t * m₀ + (1 - β) * ∑ s ∈ Finset.range t, β^(t - 1 - s) * gt s) =
      ∑ s ∈ Finset.range t, ((1 - β) * β^(t - 1 - s)) * (g s - gt s) := by
    simp only [mul_sub, Finset.sum_sub_distrib, mul_assoc, ← Finset.mul_sum]
    ring
  rw [hid]
  calc
    _ ≤ ∑ s ∈ Finset.range t, |((1 - β) * β^(t - 1 - s)) * (g s - gt s)| :=
      Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ s ∈ Finset.range t, ((1 - β) * β^(t - 1 - s)) * ρ s := by
      apply Finset.sum_le_sum
      intro s hs
      rw [abs_mul, abs_of_nonneg (show 0 ≤ (1 - β) * β^(t - 1 - s) by positivity)]
      exact mul_le_mul_of_nonneg_left (hρ s (Finset.mem_range.mp hs)) (by positivity)
    _ = coupledM β ρ t := by simp [coupledM, Finset.mul_sum, mul_assoc]

/-- Euclidean triangle inequality for the exact flattened finite-array norm. -/
theorem gradientNorm_add {ι : Type*} [Fintype ι] (f g : ι → ℝ) :
    gradientNorm (fun i => f i + g i) ≤ gradientNorm f + gradientNorm g := by
  have hf0 : 0 ≤ ∑ i, (f i)^2 := Finset.sum_nonneg (fun i _ => sq_nonneg _)
  have hg0 : 0 ≤ ∑ i, (g i)^2 := Finset.sum_nonneg (fun i _ => sq_nonneg _)
  have hc := Real.sum_mul_le_sqrt_mul_sqrt Finset.univ f g
  have he : (∑ i, (f i + g i)^2) =
      (∑ i, (f i)^2) + 2 * (∑ i, f i * g i) + (∑ i, (g i)^2) := by
    simp_rw [add_sq, Finset.sum_add_distrib, Finset.mul_sum]
    congr 1
    congr 1
    apply Finset.sum_congr rfl
    intro i _
    ring
  unfold gradientNorm
  apply Real.sqrt_le_iff.mpr
  refine ⟨by positivity, ?_⟩
  rw [he]
  nlinarith [Real.sq_sqrt hf0, Real.sq_sqrt hg0]

/-- Reverse triangle is proved for the same finite-array norm used by clipping. -/
theorem gradientNorm_reverse {ι : Type*} [Fintype ι] (f g : ι → ℝ) :
    |gradientNorm f - gradientNorm g| ≤ gradientNorm (fun i => f i - g i) := by
  have hf := gradientNorm_add (fun i => f i - g i) g
  have hg := gradientNorm_add (fun i => g i - f i) f
  have hid : gradientNorm (fun i => g i - f i) = gradientNorm (fun i => f i - g i) := by
    unfold gradientNorm
    congr 1
    apply Finset.sum_congr rfl
    intro i _
    ring
  simp only [sub_add_cancel] at hf hg
  rw [hid] at hg
  exact abs_le.mpr ⟨by linarith, by linarith⟩

/-- The weighted history retains its initial variance as a shared first component. -/
noncomputable def varianceHistory (β v₀ : ℝ) (g : ℕ → ℝ) (t : ℕ) : Option (Fin t) → ℝ
  | none => Real.sqrt (β^t * v₀)
  | some s => Real.sqrt ((1 - β) * β^(t - 1 - s.val)) * g s.val

theorem varianceHistory_norm {β v₀ : ℝ} (hb : 0 ≤ β) (hb' : β ≤ 1) (hv : 0 ≤ v₀)
    (g : ℕ → ℝ) (t : ℕ) :
    gradientNorm (varianceHistory β v₀ g t) = Real.sqrt (secondMoment β v₀ g t) := by
  unfold gradientNorm
  rw [Fintype.sum_option, secondMoment_history]
  have hs (s : Fin t) : (varianceHistory β v₀ g t (some s))^2 =
      (1 - β) * (β^(t - 1 - s.val) * (g s.val)^2) := by
    unfold varianceHistory
    rw [mul_pow, Real.sq_sqrt (show 0 ≤ (1 - β) * β^(t - 1 - s.val) by positivity)]
    ring
  simp_rw [hs]
  rw [← Finset.mul_sum]
  rw [Fin.sum_univ_eq_sum_range (fun s => β^(t - 1 - s) * (g s)^2) t]
  simp only [varianceHistory, Real.sq_sqrt (mul_nonneg (pow_nonneg hb t) hv)]

theorem varianceHistory_residual {β v₀ : ℝ} (hb : 0 ≤ β) (hb' : β ≤ 1)
    (g gt ρ : ℕ → ℝ) (t : ℕ) (hρ : ∀ s < t, |g s - gt s| ≤ ρ s) :
    gradientNorm (fun i => varianceHistory β v₀ g t i - varianceHistory β v₀ gt t i) ≤
      coupledB β ρ t := by
  unfold gradientNorm coupledB
  apply Real.sqrt_le_sqrt
  rw [Fintype.sum_option]
  simp only [varianceHistory, sub_self, zero_pow (by decide : 2 ≠ 0), zero_add]
  rw [Finset.mul_sum, ← Fin.sum_univ_eq_sum_range]
  apply Finset.sum_le_sum
  intro s _
  have hw : 0 ≤ (1 - β) * β^(t - 1 - s.val) := by positivity
  have he : (g s.val - gt s.val)^2 ≤ (ρ s.val)^2 := by
    have := mul_self_le_mul_self (abs_nonneg (g s.val - gt s.val)) (hρ s.val s.isLt)
    simpa [← sq, sq_abs] using this
  have hmul := mul_le_mul_of_nonneg_left he hw
  rw [← mul_sub, mul_pow, Real.sq_sqrt hw]
  simpa only [mul_assoc] using hmul

/-- The complete second-moment perturbation follows from the actual weighted
history vectors and Euclidean reverse triangle, including zero variance. -/
theorem secondMoment_residual {β v₀ : ℝ} (hb : 0 ≤ β) (hb' : β ≤ 1) (hv : 0 ≤ v₀)
    (g gt ρ : ℕ → ℝ) (t : ℕ) (hρ : ∀ s < t, |g s - gt s| ≤ ρ s) :
    |Real.sqrt (secondMoment β v₀ g t) - Real.sqrt (secondMoment β v₀ gt t)| ≤
      coupledB β ρ t := by
  have hh := gradientNorm_reverse (varianceHistory β v₀ g t) (varianceHistory β v₀ gt t)
  rw [varianceHistory_norm hb hb' hv, varianceHistory_norm hb hb' hv] at hh
  exact hh.trans (varianceHistory_residual hb hb' g gt ρ t hρ)

noncomputable def adamDenominator (β ε v₀ : ℝ) (age : ℕ) (g : ℕ → ℝ) (t : ℕ) : ℝ :=
  Real.sqrt (secondMoment β v₀ g (t + 1) / (1 - β^(age + t + 1))) + ε
noncomputable def coupledb (β : ℝ) (age : ℕ) (ρ : ℕ → ℝ) (t : ℕ) : ℝ :=
  coupledB β ρ (t + 1) / Real.sqrt (1 - β^(age + t + 1))
noncomputable def coupledd (β ε v₀ : ℝ) (age : ℕ) (gt ρ : ℕ → ℝ) (t : ℕ) : ℝ :=
  max (Real.sqrt (β^(t + 1) * v₀ / (1 - β^(age + t + 1))) + ε)
    (adamDenominator β ε v₀ age gt t - coupledb β age ρ t)

/-- The original two Adam recurrences allow positive time-varying learning rates. -/
noncomputable def variableAdam (η : ℕ → ℝ) (β₁ β₂ ε θ₀ m₀ v₀ : ℝ) (age : ℕ)
    (g : ℕ → ℝ) : ℕ → ℝ
  | 0 => θ₀
  | t + 1 => variableAdam η β₁ β₂ ε θ₀ m₀ v₀ age g t -
      η t * firstMoment β₁ m₀ g (t + 1) /
        ((1 - β₁^(age + t + 1)) * adamDenominator β₂ ε v₀ age g t)

noncomputable def coupledStepRadius (η : ℕ → ℝ) (β₁ β₂ ε m₀ v₀ : ℝ) (age : ℕ)
    (gt ρ : ℕ → ℝ) (t : ℕ) : ℝ :=
  η t / (1 - β₁^(age + t + 1)) *
    (coupledM β₁ ρ (t + 1) / coupledd β₂ ε v₀ age gt ρ t +
      |firstMoment β₁ m₀ gt (t + 1)| * coupledb β₂ age ρ t /
        (coupledd β₂ ε v₀ age gt ρ t * adamDenominator β₂ ε v₀ age gt t))

theorem coupled_denominator_bounds {β ε v₀ : ℝ} (hb : 0 < β) (hb' : β < 1)
    (hε : 0 < ε) (hv : 0 ≤ v₀) (age : ℕ) (g gt ρ : ℕ → ℝ)
    (t : ℕ) (hρ : ∀ s < t + 1, |g s - gt s| ≤ ρ s) :
    0 < adamDenominator β ε v₀ age gt t ∧ 0 < coupledd β ε v₀ age gt ρ t ∧
    |adamDenominator β ε v₀ age g t - adamDenominator β ε v₀ age gt t| ≤ coupledb β age ρ t ∧
    coupledd β ε v₀ age gt ρ t ≤ adamDenominator β ε v₀ age g t := by
  have hcor : 0 < 1 - β^(age + t + 1) := sub_pos.mpr (pow_lt_one₀ hb.le hb' (by omega))
  have hvt := secondMoment_nonneg g hb.le hb'.le hv (t + 1)
  have hvtt := secondMoment_nonneg gt hb.le hb'.le hv (t + 1)
  have hdtilde : 0 < adamDenominator β ε v₀ age gt t :=
    add_pos_of_nonneg_of_pos (Real.sqrt_nonneg _) hε
  have hd : 0 < coupledd β ε v₀ age gt ρ t :=
    lt_of_lt_of_le (add_pos_of_nonneg_of_pos (Real.sqrt_nonneg _) hε) (le_max_left _ _)
  have hdenerr : |adamDenominator β ε v₀ age g t - adamDenominator β ε v₀ age gt t| ≤
      coupledb β age ρ t := by
    unfold adamDenominator coupledb
    rw [Real.sqrt_div hvt, Real.sqrt_div hvtt]
    have hid (a b c : ℝ) : (a / c + ε) - (b / c + ε) = (a - b) / c := by ring
    rw [hid, abs_div, abs_of_pos (Real.sqrt_pos.mpr hcor)]
    exact div_le_div_of_nonneg_right (secondMoment_residual hb.le hb'.le hv g gt ρ (t + 1) hρ)
      (Real.sqrt_nonneg _)
  have hfloor := Real.sqrt_le_sqrt
    (div_le_div_of_nonneg_right (secondMoment_floor (v₀ := v₀) g hb.le hb'.le (t + 1)) hcor.le)
  refine ⟨hdtilde, hd, hdenerr, max_le ?_ ?_⟩
  · exact add_le_add hfloor le_rfl
  · have hh := (abs_le.mp hdenerr).1
    linarith

/-- Quotient perturbation with the derived positive denominator floor. -/
theorem coupled_quotient_bound {m mt D Dt M b d : ℝ}
    (hd : 0 < d) (hDt : 0 < Dt) (hfloor : d ≤ D)
    (hm : |m - mt| ≤ M) (hden : |D - Dt| ≤ b) :
    |m / D - mt / Dt| ≤ M / d + |mt| * b / (d * Dt) := by
  have hD : 0 < D := hd.trans_le hfloor
  have hM : 0 ≤ M := (abs_nonneg _).trans hm
  have hb : 0 ≤ b := (abs_nonneg _).trans hden
  have hid : m / D - mt / Dt = (m - mt) / D + mt * (Dt - D) / (D * Dt) := by
    field_simp
    ring
  have hfirst : |m - mt| / D ≤ M / d := calc
    |m - mt| / D ≤ M / D := div_le_div_of_nonneg_right hm hD.le
    _ ≤ M / d := div_le_div_of_nonneg_left hM hd hfloor
  have hsecond : |mt| * |D - Dt| / (D * Dt) ≤ |mt| * b / (d * Dt) := calc
    _ ≤ |mt| * b / (D * Dt) := div_le_div_of_nonneg_right
      (mul_le_mul_of_nonneg_left hden (abs_nonneg _)) (mul_nonneg hD.le hDt.le)
    _ ≤ |mt| * b / (d * Dt) := div_le_div_of_nonneg_left
      (mul_nonneg (abs_nonneg _) hb) (mul_pos hd hDt) (mul_le_mul_of_nonneg_right hfloor hDt.le)
  rw [hid]
  calc
    _ ≤ |(m - mt) / D| + |mt * (Dt - D) / (D * Dt)| := abs_add_le _ _
    _ = |m - mt| / D + |mt| * |D - Dt| / (D * Dt) := by
      rw [abs_div, abs_div, abs_mul, abs_mul, abs_of_pos hD, abs_of_pos hDt, abs_sub_comm Dt D]
    _ ≤ M / d + |mt| * b / (d * Dt) := add_le_add hfirst hsecond

theorem variableAdam_step_coupling {β₁ β₂ ε θ₀ m₀ v₀ : ℝ}
    (hb₁ : 0 < β₁) (hb₁' : β₁ < 1) (hb₂ : 0 < β₂) (hb₂' : β₂ < 1)
    (hε : 0 < ε) (hv : 0 ≤ v₀) (age : ℕ) (η g gt ρ : ℕ → ℝ)
    (t : ℕ) (hη : 0 < η t) (hρ : ∀ s < t + 1, |g s - gt s| ≤ ρ s) :
    |(variableAdam η β₁ β₂ ε θ₀ m₀ v₀ age g (t + 1) -
        variableAdam η β₁ β₂ ε θ₀ m₀ v₀ age gt (t + 1)) -
      (variableAdam η β₁ β₂ ε θ₀ m₀ v₀ age g t -
        variableAdam η β₁ β₂ ε θ₀ m₀ v₀ age gt t)| ≤
      coupledStepRadius η β₁ β₂ ε m₀ v₀ age gt ρ t := by
  have hc : 0 < 1 - β₁^(age + t + 1) := sub_pos.mpr (pow_lt_one₀ hb₁.le hb₁' (by omega))
  have hd := coupled_denominator_bounds hb₂ hb₂' hε hv age g gt ρ t hρ
  have hm := firstMoment_residual (m₀ := m₀) hb₁.le hb₁'.le g gt ρ (t + 1) hρ
  have hquot := coupled_quotient_bound hd.2.1 hd.1 hd.2.2.2 hm hd.2.2.1
  have hid : (variableAdam η β₁ β₂ ε θ₀ m₀ v₀ age g (t + 1) -
        variableAdam η β₁ β₂ ε θ₀ m₀ v₀ age gt (t + 1)) -
      (variableAdam η β₁ β₂ ε θ₀ m₀ v₀ age g t -
        variableAdam η β₁ β₂ ε θ₀ m₀ v₀ age gt t) =
      -(η t / (1 - β₁^(age + t + 1))) *
        (firstMoment β₁ m₀ g (t + 1) / adamDenominator β₂ ε v₀ age g t -
          firstMoment β₁ m₀ gt (t + 1) / adamDenominator β₂ ε v₀ age gt t) := by
    simp only [variableAdam, div_eq_mul_inv, mul_inv_rev]
    ring
  rw [hid, abs_mul, abs_neg, abs_of_pos (div_pos hη hc)]
  exact mul_le_mul_of_nonneg_left hquot (div_nonneg hη.le hc.le)

/-- Only the finite horizon is required; no residual premise concerns later steps. -/
theorem finite_displacement_upto {θ radius : ℕ → ℝ} (K : ℕ)
    (hstep : ∀ t < K, |θ (t + 1) - θ t| ≤ radius t) :
    |θ K - θ 0| ≤ ∑ t ∈ Finset.range K, radius t := by
  induction K with
  | zero => simp
  | succ K ih =>
    have hp := ih (fun t ht => hstep t (by omega))
    have hn := hstep K (by omega)
    calc
      |θ (K + 1) - θ 0| = |(θ (K + 1) - θ K) + (θ K - θ 0)| := by congr 1; ring
      _ ≤ |θ (K + 1) - θ K| + |θ K - θ 0| := abs_add_le _ _
      _ ≤ radius K + ∑ t ∈ Finset.range K, radius t := add_le_add hn hp
      _ = ∑ t ∈ Finset.range (K + 1), radius t := by rw [Finset.sum_range_succ]; ring

/-- R3-C1 in full: two actual local-age Adam recurrences with identical initial
state and only the finite source residual envelope imply every intermediate
moment/variance/denominator bound and the stated endpoint error sum. No terminal
or core recurrence bound is assumed, and no beta1²<beta2 hypothesis is needed. -/
theorem coupled_adam_full {β₁ β₂ ε θ₀ m₀ v₀ : ℝ}
    (hb₁ : 0 < β₁) (hb₁' : β₁ < 1) (hb₂ : 0 < β₂) (hb₂' : β₂ < 1)
    (hε : 0 < ε) (hv : 0 ≤ v₀) (age K : ℕ) (η g gt ρ : ℕ → ℝ)
    (hη : ∀ t < K, 0 < η t) (hρ : ∀ t < K, |g t - gt t| ≤ ρ t) :
    (∀ t ≤ K, |firstMoment β₁ m₀ g t - firstMoment β₁ m₀ gt t| ≤ coupledM β₁ ρ t ∧
      |Real.sqrt (secondMoment β₂ v₀ g t) - Real.sqrt (secondMoment β₂ v₀ gt t)| ≤ coupledB β₂ ρ t) ∧
    (∀ t < K, 0 < coupledd β₂ ε v₀ age gt ρ t ∧
      |adamDenominator β₂ ε v₀ age g t - adamDenominator β₂ ε v₀ age gt t| ≤ coupledb β₂ age ρ t ∧
      coupledd β₂ ε v₀ age gt ρ t ≤ adamDenominator β₂ ε v₀ age g t) ∧
    |variableAdam η β₁ β₂ ε θ₀ m₀ v₀ age g K - variableAdam η β₁ β₂ ε θ₀ m₀ v₀ age gt K| ≤
      ∑ t ∈ Finset.range K, coupledStepRadius η β₁ β₂ ε m₀ v₀ age gt ρ t := by
  refine ⟨?_, ?_, ?_⟩
  · intro t ht
    have hr : ∀ s < t, |g s - gt s| ≤ ρ s := fun s hs => hρ s (by omega)
    exact ⟨firstMoment_residual hb₁.le hb₁'.le g gt ρ t hr,
      secondMoment_residual hb₂.le hb₂'.le hv g gt ρ t hr⟩
  · intro t ht
    exact (coupled_denominator_bounds hb₂ hb₂' hε hv age g gt ρ t
      (fun s hs => hρ s (by omega))).2
  · have hh := finite_displacement_upto (θ := fun t =>
        variableAdam η β₁ β₂ ε θ₀ m₀ v₀ age g t - variableAdam η β₁ β₂ ε θ₀ m₀ v₀ age gt t)
      K (fun t ht => variableAdam_step_coupling hb₁ hb₁' hb₂ hb₂' hε hv age η g gt ρ t
        (hη t ht) (fun s hs => hρ s (by omega)))
    simpa only [variableAdam, sub_self, sub_zero] using hh

theorem gradientNorm_scale {ι : Type*} [Fintype ι] (a : ℝ) (g : ι → ℝ) :
    gradientNorm (fun i => a * g i) = |a| * gradientNorm g := by
  unfold gradientNorm
  simp_rw [mul_pow]
  rw [← Finset.mul_sum, Real.sqrt_mul (sq_nonneg a), Real.sqrt_sq_eq_abs]

/-- Standard radial clip, using its identity branch also at the zero vector. -/
noncomputable def standardClip {ι : Type*} [Fintype ι] (G : ℝ) (g : ι → ℝ) (i : ι) : ℝ :=
  if gradientNorm g ≤ G then g i else (G / gradientNorm g) * g i

theorem standardClip_eq_self {ι : Type*} [Fintype ι] (G : ℝ) (g : ι → ℝ)
    (hg : gradientNorm g ≤ G) : standardClip G g = g := by
  funext i
  simp [standardClip, hg]

theorem standardClip_norm {ι : Type*} [Fintype ι] (G : ℝ) (hG : 0 < G) (g : ι → ℝ) :
    gradientNorm (standardClip G g) ≤ G := by
  by_cases hg : gradientNorm g ≤ G
  · rw [standardClip_eq_self G g hg]
    exact hg
  · have hn : 0 < gradientNorm g := hG.trans (lt_of_not_ge hg)
    have heq : standardClip G g = fun i => (G / gradientNorm g) * g i := by
      funext i
      simp [standardClip, hg]
    rw [heq, gradientNorm_scale, abs_of_pos (div_pos hG hn), div_mul_cancel₀ _ hn.ne']

theorem standardClip_coordinate {ι : Type*} [Fintype ι] (G : ℝ) (hG : 0 < G)
    (g : ι → ℝ) (i : ι) : |standardClip G g i| ≤ G :=
  (norm_bound_implies_coordinate (standardClip G g) i).trans (standardClip_norm G hG g)

/-- A persistent-ID coordinate map, after ordering shared/deleted/new coordinates,
is exactly projection to shared coordinates followed by zero extension. -/
def sharedCoordinateMap {S D N : Type*} (g : S ⊕ D → ℝ) : S ⊕ N → ℝ
  | .inl i => g (.inl i)
  | .inr _ => 0

theorem sharedCoordinateMap_contracts {S D N : Type*} [Fintype S] [Fintype D] [Fintype N]
    (g : S ⊕ D → ℝ) : gradientNorm (sharedCoordinateMap (N := N) g) ≤ gradientNorm g := by
  unfold gradientNorm
  apply Real.sqrt_le_sqrt
  simp only [Fintype.sum_sum_type, sharedCoordinateMap, zero_pow (by decide : 2 ≠ 0),
    Finset.sum_const_zero, add_zero]
  exact le_add_of_nonneg_right (Finset.sum_nonneg (fun i _ => sq_nonneg _))

/-- First paid candidate gradient fixes the defect once; all later replay
values are obtained by clipping the mapped-continuation-plus-defect vector. -/
noncomputable def anchoredReplay {ι : Type*} [Fintype ι]
    (G : ℝ) (h : ℕ → ι → ℝ) (first : ι → ℝ) (t : ℕ) : ι → ℝ :=
  standardClip G (fun i => h t i + (first i - h 0 i))

theorem anchoredReplay_first {ι : Type*} [Fintype ι]
    (G : ℝ) (h : ℕ → ι → ℝ) (first : ι → ℝ) (hf : gradientNorm first ≤ G) :
    anchoredReplay G h first 0 = first := by
  have heq : (fun i => h 0 i + (first i - h 0 i)) = first := by funext i; ring
  unfold anchoredReplay
  rw [heq, standardClip_eq_self G first hf]

noncomputable def universalResidual {ι : Type*} [Fintype ι]
    (G : ℝ) (h : ℕ → ι → ℝ) (first : ι → ℝ) (t : ℕ) (i : ι) : ℝ :=
  if t = 0 then 0 else G + |anchoredReplay G h first t i|

theorem anchoredReplay_universal_residual {ι : Type*} [Fintype ι]
    (G : ℝ) (h : ℕ → ι → ℝ) (g : ℕ → ι → ℝ) (K : ℕ)
    (hg : ∀ t < K, gradientNorm (g t) ≤ G) :
    ∀ t < K, ∀ i, |g t i - anchoredReplay G h (g 0) t i| ≤ universalResidual G h (g 0) t i := by
  intro t ht i
  by_cases hz : t = 0
  · subst t
    rw [anchoredReplay_first G h (g 0) (hg 0 ht)]
    simp [universalResidual]
  · have hgcoord := (norm_bound_implies_coordinate (g t) i).trans (hg t ht)
    calc
      _ ≤ |g t i| + |anchoredReplay G h (g 0) t i| := abs_sub _ _
      _ ≤ G + |anchoredReplay G h (g 0) t i| := add_le_add hgcoord le_rfl
      _ = universalResidual G h (g 0) t i := by simp [universalResidual, hz]

/-- Equal first gradients and exact initial state give equal first Adam updates. -/
theorem anchoredReplay_first_update {ι : Type*} [Fintype ι]
    (G : ℝ) (h : ℕ → ι → ℝ) (g : ℕ → ι → ℝ) (hg : gradientNorm (g 0) ≤ G)
    (η : ℕ → ℝ) (β₁ β₂ ε θ₀ m₀ v₀ : ℝ) (age : ℕ) (i : ι) :
    variableAdam η β₁ β₂ ε θ₀ m₀ v₀ age (fun t => g t i) 1 =
      variableAdam η β₁ β₂ ε θ₀ m₀ v₀ age (fun t => anchoredReplay G h (g 0) t i) 1 := by
  simp [variableAdam, adamDenominator, firstMoment, secondMoment,
    anchoredReplay_first G h (g 0) hg]

/-- The operational universal-envelope instantiation of C1, with each candidate's
own midpoint state and age. The mapped continuation need not share this state. -/
theorem anchoredReplay_endpoint_bound {ι : Type*} [Fintype ι]
    {β₁ β₂ ε : ℝ} (hb₁ : 0 < β₁) (hb₁' : β₁ < 1)
    (hb₂ : 0 < β₂) (hb₂' : β₂ < 1) (hε : 0 < ε)
    (G : ℝ) (_hG : 0 < G) (h g : ℕ → ι → ℝ) (K : ℕ)
    (hg : ∀ t < K, gradientNorm (g t) ≤ G) (η : ℕ → ℝ) (hη : ∀ t < K, 0 < η t)
    (θ₀ m₀ v₀ : ι → ℝ) (age : ι → ℕ) (hv : ∀ i, 0 ≤ v₀ i) :
    ∀ i, |variableAdam η β₁ β₂ ε (θ₀ i) (m₀ i) (v₀ i) (age i) (fun t => g t i) K -
      variableAdam η β₁ β₂ ε (θ₀ i) (m₀ i) (v₀ i) (age i)
        (fun t => anchoredReplay G h (g 0) t i) K| ≤
      ∑ t ∈ Finset.range K, coupledStepRadius η β₁ β₂ ε (m₀ i) (v₀ i) (age i)
        (fun s => anchoredReplay G h (g 0) s i) (fun s => universalResidual G h (g 0) s i) t := by
  intro i
  exact (coupled_adam_full hb₁ hb₁' hb₂ hb₂' hε (hv i) (age i) K η
    (fun t => g t i) (fun t => anchoredReplay G h (g 0) t i)
    (fun t => universalResidual G h (g 0) t i) hη
    (fun t ht => anchoredReplay_universal_residual G h g K hg t ht i)).2.2

/-- The piecewise implementation is exactly the radial clip formula in the
source, with its explicit zero-vector convention. -/
theorem standardClip_source_formula {ι : Type*} [Fintype ι]
    (G : ℝ) (hG : 0 < G) (g : ι → ℝ) (i : ι) :
    standardClip G g i = if gradientNorm g = 0 then 0 else
      g i * min 1 (G / gradientNorm g) := by
  by_cases hz : gradientNorm g = 0
  · have hgi : g i = 0 := abs_eq_zero.mp
      (le_antisymm (by simpa [hz] using norm_bound_implies_coordinate g i) (abs_nonneg _))
    simp [standardClip, hz, hgi, hG.le]
  · have hn : 0 < gradientNorm g := lt_of_le_of_ne (Real.sqrt_nonneg _) (Ne.symm hz)
    by_cases hg : gradientNorm g ≤ G
    · have hr : 1 ≤ G / gradientNorm g := (le_div_iff₀ hn).mpr (by simpa using hg)
      simp [standardClip, hg, hz, min_eq_left hr]
    · have hr : G / gradientNorm g ≤ 1 := (div_le_iff₀ hn).mpr (by linarith)
      simp [standardClip, hg, hz, min_eq_right hr, mul_comm]

/-- An exactly zero residual gives exactly zero coupling radius, regardless of
how far either trajectory moves or of its inherited first moment. -/
theorem coupledStepRadius_zero (η : ℕ → ℝ) (β₁ β₂ ε m₀ v₀ : ℝ) (age : ℕ)
    (gt : ℕ → ℝ) (t : ℕ) :
    coupledStepRadius η β₁ β₂ ε m₀ v₀ age gt (fun _ => 0) t = 0 := by
  simp [coupledStepRadius, coupledM, coupledb, coupledB]

/-- Source operational construction in one theorem: clipped continuation is
projected on persistent shared IDs and zero-extended to new IDs; actual candidate
gradients are globally clipped; the paid first gradient anchors every coordinate
of the surrogate. The universal envelope and the final Adam bound are derived. -/
theorem mapped_clipped_replay_full {S D N : Type*}
    [Fintype S] [Fintype D] [Fintype N]
    {β₁ β₂ ε : ℝ} (hb₁ : 0 < β₁) (hb₁' : β₁ < 1)
    (hb₂ : 0 < β₂) (hb₂' : β₂ < 1) (hε : 0 < ε)
    (G : ℝ) (hG : 0 < G) (continuation : ℕ → S ⊕ D → ℝ)
    (candidate : ℕ → S ⊕ N → ℝ) (K : ℕ)
    (η : ℕ → ℝ) (hη : ∀ t < K, 0 < η t)
    (θ₀ m₀ v₀ : S ⊕ N → ℝ) (age : S ⊕ N → ℕ) (hv : ∀ i, 0 ≤ v₀ i) :
    let g := fun t => standardClip G (candidate t)
    let h := fun t => sharedCoordinateMap (N := N) (standardClip G (continuation t))
    (∀ t, gradientNorm (h t) ≤ G) ∧
    anchoredReplay G h (g 0) 0 = g 0 ∧
    (∀ i, universalResidual G h (g 0) 0 i = 0) ∧
    (∀ i, variableAdam η β₁ β₂ ε (θ₀ i) (m₀ i) (v₀ i) (age i) (fun t => g t i) 1 =
      variableAdam η β₁ β₂ ε (θ₀ i) (m₀ i) (v₀ i) (age i)
        (fun t => anchoredReplay G h (g 0) t i) 1) ∧
    (∀ t < K, ∀ i, |g t i - anchoredReplay G h (g 0) t i| ≤
      universalResidual G h (g 0) t i) ∧
    (∀ i, |variableAdam η β₁ β₂ ε (θ₀ i) (m₀ i) (v₀ i) (age i) (fun t => g t i) K -
      variableAdam η β₁ β₂ ε (θ₀ i) (m₀ i) (v₀ i) (age i)
        (fun t => anchoredReplay G h (g 0) t i) K| ≤
      ∑ t ∈ Finset.range K, coupledStepRadius η β₁ β₂ ε (m₀ i) (v₀ i) (age i)
        (fun s => anchoredReplay G h (g 0) s i) (fun s => universalResidual G h (g 0) s i) t) := by
  dsimp only
  let g := fun t => standardClip G (candidate t)
  let h := fun t => sharedCoordinateMap (N := N) (standardClip G (continuation t))
  have hg (t : ℕ) : gradientNorm (g t) ≤ G := standardClip_norm G hG (candidate t)
  refine ⟨?_, anchoredReplay_first G h (g 0) (hg 0), ?_, ?_, ?_, ?_⟩
  · intro t
    exact (sharedCoordinateMap_contracts (standardClip G (continuation t))).trans
      (standardClip_norm G hG (continuation t))
  · intro i
    simp [universalResidual]
  · intro i
    exact anchoredReplay_first_update G h g (hg 0) η β₁ β₂ ε (θ₀ i) (m₀ i) (v₀ i) (age i) i
  · exact anchoredReplay_universal_residual G h g K (fun t _ => hg t)
  · exact anchoredReplay_endpoint_bound hb₁ hb₁' hb₂ hb₂' hε G hG h g K
      (fun t _ => hg t) η hη θ₀ m₀ v₀ age hv

end Project.Optimizer
