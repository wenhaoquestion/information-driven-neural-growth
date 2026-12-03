import Mathlib.Analysis.Real.Sqrt
import Mathlib.Tactic

set_option autoImplicit false

namespace Project.Paired
open scoped BigOperators

/-- R3-C0: the paired gain is unchanged row by row under the common shift. -/
theorem common_shift_gain (candidateMid continuationMid continuationEnd : ℝ) :
    continuationEnd-(candidateMid+(continuationEnd-continuationMid)) =
      continuationMid-candidateMid := by ring

/-- R3-C0: adding the same continuation change preserves the entire score order. -/
theorem common_shift_order (scoreA scoreB shift : ℝ) :
    scoreA+shift≤scoreB+shift ↔ scoreA≤scoreB := by constructor <;> intro h <;> linarith

/-- Any statistic of the paired gain vector, including its SE, is exactly unchanged. -/
theorem common_shift_statistic {ι : Type*} (T : (ι → ℝ) → ℝ)
    (candidateMid continuationMid continuationEnd : ι → ℝ) :
    T (fun i => continuationEnd i-(candidateMid i+(continuationEnd i-continuationMid i))) =
      T (fun i => continuationMid i-candidateMid i) := by
  congr 1
  funext i
  exact common_shift_gain _ _ _

/-- R3-C4 scalar assembly from the independently required mean and SE error bounds. -/
theorem growth_statistic_interval {gain se estimatedSE low high κ : ℝ}
    (hl : low≤gain) (hh : gain≤high) (hse : 0≤se)
    (herror : |se-estimatedSE|≤κ) :
    low-(estimatedSE+κ)/2≤gain-se/2 ∧
      gain-se/2≤high-max 0 (estimatedSE-κ)/2 := by
  have he := abs_le.mp herror
  have hmax : max 0 (estimatedSE-κ)≤se := max_le hse (by linarith)
  constructor <;> linarith

/-- The strict acceptance and weak rejection endpoints match the implemented gate. -/
theorem growth_gate_endpoints {actual lower upper threshold : ℝ}
    (hl : lower≤actual) (hu : actual≤upper) :
    (threshold<lower → threshold<actual) ∧ (upper≤threshold → ¬threshold<actual) := by
  constructor <;> intro h <;> linarith

/-- R3-C5: one simultaneous lower-bound event yields local score regret at most ε.
The hypotheses describe exactly the completed eligible set, its score minimizer,
and the discard rule; no desired regret inequality is supplied as a premise. -/
theorem refit_or_discard_regret {ι : Type*} [DecidableEq ι]
    (menu completed : Finset ι) (eligible : ι → Prop) (score lower : ι → ℝ)
    (selected incumbent : ι) (ε : ℝ)
    (hsel : selected∈completed) (hinc : incumbent∈completed)
    (hsubset : completed⊆menu)
    (hcomplete : ∀ j∈completed, eligible j)
    (hmin : ∀ j∈completed, score selected≤score j)
    (hε : 0≤ε)
    (hlower : ∀ j∈menu, lower j≤score j)
    (hdiscard : ∀ j∈menu, j∉completed → eligible j → score incumbent-ε≤lower j) :
    selected∈menu ∧ eligible selected ∧ ∀ j∈menu, eligible j → score selected-score j≤ε := by
  refine ⟨hsubset hsel, hcomplete selected hsel, ?_⟩
  intro j hj he
  by_cases hc : j∈completed
  · have hh := hmin j hc
    linarith
  · have h₁ := hmin incumbent hinc
    have h₂ := hdiscard j hj hc he
    have h₃ := hlower j hj
    linarith

/-- Discards against an older, larger incumbent remain valid as the incumbent improves. -/
theorem improving_incumbent_preserves_discard {old new lower ε : ℝ}
    (himprove : new≤old) (hdiscard : old-ε≤lower) : new-ε≤lower := by linarith

lemma consecutive_lipschitz (u : ℕ → ℝ) (C : ℝ) (last : ℕ)
    (hstep : ∀ s<last, |u (s+1)-u s|≤C) (start length : ℕ)
    (hend : start+length≤last) :
    |u (start+length)-u start|≤(length:ℝ)*C := by
  induction length with
  | zero => simp
  | succ n ih =>
    have hprev := ih (by omega)
    have hn := hstep (start+n) (by omega)
    have hid : u (start+(n+1))-u start =
        (u (start+n+1)-u (start+n))+(u (start+n)-u start) := by ring
    rw [hid]
    calc
      |(u (start+n+1)-u (start+n))+(u (start+n)-u start)| ≤
          |u (start+n+1)-u (start+n)|+|u (start+n)-u start| := abs_add_le _ _
      _ ≤ C+(n:ℝ)*C := add_le_add hn hprev
      _ = ((n+1:ℕ):ℝ)*C := by push_cast; ring

lemma sum_real_indices (n : ℕ) :
    (∑ i ∈ Finset.range n, (i:ℝ))=(n:ℝ)*((n:ℝ)-1)/2 := by
  induction n with
  | zero => simp
  | succ n ih => rw [Finset.sum_range_succ, ih]; push_cast; ring

lemma sum_increments (d : ℕ → ℝ) (start length : ℕ) :
    (∑ i ∈ Finset.range length, (d (start+i+1)-d (start+i)))=d (start+length)-d start := by
  induction length with
  | zero => simp
  | succ n ih => rw [Finset.sum_range_succ, ih]; simp only [Nat.add_succ]; ring

/-- R3-C3, shifted so the paid prefix is [0,h] and endpoint is h+K.
The bound is uniform in all discrete trajectories satisfying every stated
second-difference bound, not only polynomial examples. -/
theorem paired_secant_remainder (d : ℕ → ℝ) (h K : ℕ) (C : ℝ)
    (hh : 0<h) (_hC : 0≤C)
    (hcurv : ∀ s<h+K-1, |d (s+2)-2*d (s+1)+d s|≤C) :
    |d (h+K)-(d h+(K:ℝ)*(d h-d 0)/(h:ℝ))|≤
      (K:ℝ)*((K:ℝ)+(h:ℝ))*C/2 := by
  let u : ℕ → ℝ := fun t => d (t+1)-d t
  have hu : ∀ s<h+K-1, |u (s+1)-u s|≤C := by
    intro s hs
    have heq : u (s+1)-u s=d (s+2)-2*d (s+1)+d s := by dsimp [u]; ring
    rw [heq]
    exact hcurv s hs
  have hpairs : ∀ k∈Finset.range K, ∀ j∈Finset.range h,
      |u (h+k)-u j|≤((h:ℝ)+(k:ℝ)-(j:ℝ))*C := by
    intro k hk j hj
    have hk' := Finset.mem_range.mp hk
    have hj' := Finset.mem_range.mp hj
    have hbound := consecutive_lipschitz u C (h+K-1) hu j (h+k-j) (by omega)
    have heq : j+(h+k-j)=h+k := by omega
    rw [heq] at hbound
    have hcast : ((h+k-j:ℕ):ℝ)=(h:ℝ)+(k:ℝ)-(j:ℝ) := by
      rw [Nat.cast_sub (by omega : j≤h+k), Nat.cast_add]
    rwa [hcast] at hbound
  have hsum : |∑ k ∈ Finset.range K, ∑ j ∈ Finset.range h, (u (h+k)-u j)|≤
      ∑ k ∈ Finset.range K, ∑ j ∈ Finset.range h, ((h:ℝ)+(k:ℝ)-(j:ℝ))*C := by
    calc
      |∑ k ∈ Finset.range K, ∑ j ∈ Finset.range h, (u (h+k)-u j)| ≤
          ∑ k ∈ Finset.range K, |∑ j ∈ Finset.range h, (u (h+k)-u j)| := Finset.abs_sum_le_sum_abs _ _
      _ ≤ ∑ k ∈ Finset.range K, ∑ j ∈ Finset.range h, ((h:ℝ)+(k:ℝ)-(j:ℝ))*C := by
        apply Finset.sum_le_sum
        intro k hk
        exact (Finset.abs_sum_le_sum_abs _ _).trans (Finset.sum_le_sum (hpairs k hk))
  have hinner (k : ℕ) : (∑ j ∈ Finset.range h, ((h:ℝ)+(k:ℝ)-(j:ℝ))*C) =
      ((h:ℝ)*((h:ℝ)+(k:ℝ))-(h:ℝ)*((h:ℝ)-1)/2)*C := by
    rw [← Finset.sum_mul, Finset.sum_sub_distrib]
    simp only [Finset.sum_const, Finset.card_range, nsmul_eq_mul, sum_real_indices]
  have hcoef : (∑ k ∈ Finset.range K, ∑ j ∈ Finset.range h,
        ((h:ℝ)+(k:ℝ)-(j:ℝ))*C)=(h:ℝ)*(K:ℝ)*((K:ℝ)+(h:ℝ))*C/2 := by
    clear hsum hpairs hu hcurv
    induction K with
    | zero => simp
    | succ K ih =>
      rw [Finset.sum_range_succ, ih, hinner]
      push_cast
      ring
  have hu1 : (∑ k ∈ Finset.range K, u (h+k))=d (h+K)-d h := sum_increments d h K
  have hu2 : (∑ j ∈ Finset.range h, u j)=d h-d 0 := by simpa [u] using sum_increments d 0 h
  have hid : (∑ k ∈ Finset.range K, ∑ j ∈ Finset.range h, (u (h+k)-u j)) =
      (h:ℝ)*(d (h+K)-(d h+(K:ℝ)*(d h-d 0)/(h:ℝ))) := by
    simp_rw [Finset.sum_sub_distrib, Finset.sum_const, Finset.card_range, nsmul_eq_mul]
    rw [← Finset.mul_sum, hu1, hu2]
    field_simp
    ring
  rw [hcoef, hid, abs_mul, abs_of_nonneg (Nat.cast_nonneg h)] at hsum
  have hhreal : 0<(h:ℝ) := by exact_mod_cast hh
  nlinarith

/-- Exact quadratic sequences attain the secant coefficient, proving sharpness. -/
theorem quadratic_secant_attains (h K : ℝ) (hh : 0<h) (hK : 0≤K) (C : ℝ) (hC : 0≤C) :
    |C/2*(h+K)^2-(C/2*h^2+K*(C/2*h^2-C/2*0^2)/h)| = K*(K+h)*C/2 := by
  have hid : C/2*(h+K)^2-(C/2*h^2+K*(C/2*h^2-C/2*0^2)/h)=K*(K+h)*C/2 := by
    field_simp
    ring
  rw [hid, abs_of_nonneg (by positivity)]

lemma quadratic_second_difference (C t : ℝ) :
    C/2*(t+2)^2-2*(C/2*(t+1)^2)+C/2*t^2=C := by ring

/-- The common shift is also the same additive mean-score correction. -/
theorem common_shift_mean_score {ι : Type*} [Fintype ι]
    (candidateMid continuationMid continuationEnd : ι → ℝ) (widthPrice : ℝ) :
    (∑ i : ι, (candidateMid i+(continuationEnd i-continuationMid i)))/(Fintype.card ι:ℝ)+widthPrice =
      (∑ i : ι, candidateMid i)/(Fintype.card ι:ℝ)+widthPrice+
        (∑ i : ι, (continuationEnd i-continuationMid i))/(Fintype.card ι:ℝ) := by
  rw [Finset.sum_add_distrib, add_div]
  ring

/-- Valid paired-loss intervals survive addition of the observed continuation;
the nonnegative CE intersection cannot make the upper endpoint negative. -/
theorem paired_interval_nonnegative {loss continuation forecast radius : ℝ}
    (hloss : 0≤loss) (herror : |(loss-continuation)-forecast|≤radius) :
    max 0 (continuation+forecast-radius)≤loss ∧
      loss≤continuation+forecast+radius ∧ 0≤continuation+forecast+radius := by
  have hh := abs_le.mp herror
  refine ⟨max_le hloss (by linarith), by linarith, by linarith⟩

/-- Prefix curvature reconstruction is exact for quadratics only; no general
future-curvature upper bound is asserted. -/
theorem quadratic_prefix_curvature (C b c T h₁ h₂ : ℝ) (h₁pos : 0<h₁) (h₂pos : 0<h₂) :
    let d := fun t : ℝ => C/2*t^2+b*t+c
    2*|((d (T+h₁+h₂)-d (T+h₁))/h₂)-((d (T+h₁)-d T)/h₁)|/(h₁+h₂)=|C| := by
  dsimp only
  have hd : ((C/2*(T+h₁+h₂)^2+b*(T+h₁+h₂)+c-(C/2*(T+h₁)^2+b*(T+h₁)+c))/h₂)-
      ((C/2*(T+h₁)^2+b*(T+h₁)+c-(C/2*T^2+b*T+c))/h₁)=C*(h₁+h₂)/2 := by
    field_simp
    ring
  rw [hd, abs_div, abs_mul, abs_of_pos (by linarith : 0<h₁+h₂)]
  norm_num
  field_simp (disch := positivity)

/-- The source's endpoint forecast using the most recent paid prefix of length h.
Applications require h>0 and h≤T; the concrete witness below has h=1,T=2. -/
noncomputable def pairedSecantForecast (d : ℕ → ℝ) (T h K : ℕ) : ℝ :=
  d T+(K:ℝ)*(d T-d (T-h))/(h:ℝ)

/-- The source's two consecutive paid-prefix curvature estimator, ending at T.
Applications require h₁,h₂>0 and h₁+h₂≤T. -/
noncomputable def prefixCurvatureEstimate (d : ℕ → ℝ) (T h₁ h₂ : ℕ) : ℝ :=
  2*|((d T-d (T-h₂))/(h₂:ℝ))-
    ((d (T-h₂)-d (T-h₂-h₁))/(h₁:ℝ))|/((h₁:ℝ)+(h₂:ℝ))

noncomputable def secantErrorRadius (K h : ℕ) (C : ℝ) : ℝ :=
  (K:ℝ)*((K:ℝ)+(h:ℝ))*C/2

/-- A flat observed prefix followed by one unit of future change. This is a
counterexample in the source's unrestricted sequence domain, not a claim of
reachability by actual neural-network training. -/
def prefixFailureSequence (t : ℕ) : ℝ := if t≤2 then 0 else 1

/-- R3-C3 warning made explicit: positive unit prefix blocks and a positive
unit forecast horizon have estimate zero, yet the next curvature and actual
secant error both equal one. The proposed zero-radius interval therefore fails. -/
theorem prefix_curvature_estimate_counterexample :
    (0<(1:ℕ) ∧ (1:ℕ)+1≤2) ∧
    prefixFailureSequence 0=0 ∧ prefixFailureSequence 1=0 ∧
    prefixFailureSequence 2=0 ∧ prefixFailureSequence 3=1 ∧
    prefixCurvatureEstimate prefixFailureSequence 2 1 1=0 ∧
    |prefixFailureSequence 3-2*prefixFailureSequence 2+prefixFailureSequence 1|=1 ∧
    secantErrorRadius 1 1 (prefixCurvatureEstimate prefixFailureSequence 2 1 1)=0 ∧
    |prefixFailureSequence 3-pairedSecantForecast prefixFailureSequence 2 1 1|=1 ∧
    ¬(|prefixFailureSequence 3-pairedSecantForecast prefixFailureSequence 2 1 1|≤
      secantErrorRadius 1 1 (prefixCurvatureEstimate prefixFailureSequence 2 1 1)) := by
  norm_num [prefixFailureSequence, prefixCurvatureEstimate, pairedSecantForecast, secantErrorRadius]

end Project.Paired
