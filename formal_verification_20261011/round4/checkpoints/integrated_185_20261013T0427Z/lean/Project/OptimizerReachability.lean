import Project.OptimizerMoments

set_option autoImplicit false

namespace Project.Optimizer
open scoped BigOperators

lemma abs_adam_step {η c₁ c₂ ε m v : ℝ} (hη : 0≤η) (hc₁ : 0<c₁) (hε : 0<ε) :
    |η*(m/c₁)/(Real.sqrt (v/c₂)+ε)| =
      (η/c₁)*(|m|/(Real.sqrt (v/c₂)+ε)) := by
  have hd : 0<Real.sqrt (v/c₂)+ε := add_pos_of_nonneg_of_pos (Real.sqrt_nonneg _) hε
  rw [abs_div, abs_mul, abs_div, abs_of_nonneg hη, abs_of_pos hc₁, abs_of_pos hd]
  ring

/-- The square-ratio envelope implies the epsilon-relaxed Adam displacement bound. -/
theorem adam_step_ratio_bound {η c₁ c₂ ε m v Q : ℝ}
    (hη : 0≤η) (hc₁ : 0<c₁) (hc₂ : 0<c₂) (hε : 0<ε)
    (_hv : 0≤v) (hQ : 0≤Q) (hbound : m^2≤Q*v) :
    |η*(m/c₁)/(Real.sqrt (v/c₂)+ε)| ≤ η*Real.sqrt (c₂*Q)/c₁ := by
  have hd : 0<Real.sqrt (v/c₂)+ε := add_pos_of_nonneg_of_pos (Real.sqrt_nonneg _) hε
  have habs : |m|≤Real.sqrt (Q*v) := Real.le_sqrt_of_sq_le (by simpa using hbound)
  have hid : Real.sqrt (Q*v)=Real.sqrt (c₂*Q)*Real.sqrt (v/c₂) := by
    rw [← Real.sqrt_mul (mul_nonneg (le_of_lt hc₂) hQ)]
    congr 1
    field_simp
  rw [hid] at habs
  have hden : |m|/(Real.sqrt (v/c₂)+ε)≤Real.sqrt (c₂*Q) := by
    apply (div_le_iff₀ hd).2
    have hextra : 0≤Real.sqrt (c₂*Q)*ε := mul_nonneg (Real.sqrt_nonneg _) (le_of_lt hε)
    nlinarith
  rw [abs_adam_step hη hc₁ hε]
  calc
    (η/c₁)*(|m|/(Real.sqrt (v/c₂)+ε)) ≤ (η/c₁)*Real.sqrt (c₂*Q) :=
      mul_le_mul_of_nonneg_left hden (div_nonneg hη (le_of_lt hc₁))
    _ = η*Real.sqrt (c₂*Q)/c₁ := by ring

/-- Independent moment and variance-floor bounds give the second displacement bound. -/
theorem adam_step_floor_bound {η c₁ c₂ ε m v M V : ℝ}
    (hη : 0≤η) (hc₁ : 0<c₁) (hc₂ : 0<c₂) (hε : 0<ε)
    (hm : |m|≤M) (hv : V≤v) :
    |η*(m/c₁)/(Real.sqrt (v/c₂)+ε)| ≤
      η*M/(c₁*(Real.sqrt (V/c₂)+ε)) := by
  have hd : 0<Real.sqrt (V/c₂)+ε := add_pos_of_nonneg_of_pos (Real.sqrt_nonneg _) hε
  have hsqrt := Real.sqrt_le_sqrt (div_le_div_of_nonneg_right hv (le_of_lt hc₂))
  have hden : Real.sqrt (V/c₂)+ε≤Real.sqrt (v/c₂)+ε := add_le_add hsqrt le_rfl
  have hfrac := (div_le_div_of_nonneg_left (abs_nonneg m) hd hden).trans
    (div_le_div_of_nonneg_right hm (le_of_lt hd))
  rw [abs_adam_step hη hc₁ hε]
  calc
    (η/c₁)*(|m|/(Real.sqrt (v/c₂)+ε)) ≤ (η/c₁)*(M/(Real.sqrt (V/c₂)+ε)) :=
      mul_le_mul_of_nonneg_left hfrac (div_nonneg hη (le_of_lt hc₁))
    _ = η*M/(c₁*(Real.sqrt (V/c₂)+ε)) := by
      field_simp (disch := positivity)

noncomputable def adamCoordinate (η β₁ β₂ ε θ₀ m₀ v₀ : ℝ) (age : ℕ)
    (g : ℕ → ℝ) : ℕ → ℝ
  | 0 => θ₀
  | t+1 => adamCoordinate η β₁ β₂ ε θ₀ m₀ v₀ age g t -
      η*(firstMoment β₁ m₀ g (t+1)/(1-β₁^(age+t+1)))/
        (Real.sqrt (secondMoment β₂ v₀ g (t+1)/(1-β₂^(age+t+1)))+ε)

noncomputable def radiusA (η β₁ β₂ Q₀ : ℝ) (age t : ℕ) : ℝ :=
  η*Real.sqrt ((1-β₂^(age+t+1))*
    ratioEnvelope (β₁^2/β₂) ((1-β₁)^2/(1-β₂)) Q₀ (t+1))/(1-β₁^(age+t+1))
noncomputable def radiusB (η β₁ β₂ ε m₀ v₀ G : ℝ) (age t : ℕ) : ℝ :=
  η*(β₁^(t+1)*|m₀|+G*(1-β₁^(t+1)))/
    ((1-β₁^(age+t+1))*(Real.sqrt (β₂^(t+1)*v₀/(1-β₂^(age+t+1)))+ε))

/-- The complete finite-step real-arithmetic coordinate radius for local-age Adam.
`Q₀` is any valid initial ratio upper bound; `initial_ratio_bound` supplies the
paper's canonical value, including zero second moments. The gradient is arbitrary
apart from the coordinate clipping bound, so no frozen-feature premise enters. -/
theorem finite_adam_coordinate_radius {η β₁ β₂ ε θ₀ m₀ v₀ Q₀ G : ℝ}
    (age : ℕ) (g : ℕ → ℝ)
    (hη : 0≤η) (hb₁ : 0≤β₁) (hb₁' : β₁<1) (hb₂ : 0<β₂) (hb₂' : β₂<1)
    (hε : 0<ε) (hv : 0≤v₀) (hQ : 0≤Q₀) (hinit : m₀^2≤Q₀*v₀)
    (hg : ∀ t, |g t|≤G) (K : ℕ) :
    |adamCoordinate η β₁ β₂ ε θ₀ m₀ v₀ age g K-θ₀| ≤
      ∑ t ∈ Finset.range K, min (radiusA η β₁ β₂ Q₀ age t)
        (radiusB η β₁ β₂ ε m₀ v₀ G age t) := by
  have hstep : ∀ t, |adamCoordinate η β₁ β₂ ε θ₀ m₀ v₀ age g (t+1)-
      adamCoordinate η β₁ β₂ ε θ₀ m₀ v₀ age g t| ≤
      min (radiusA η β₁ β₂ Q₀ age t) (radiusB η β₁ β₂ ε m₀ v₀ G age t) := by
    intro t
    have hc₁ : 0<1-β₁^(age+t+1) := sub_pos.mpr (pow_lt_one₀ hb₁ hb₁' (by omega))
    have hc₂ : 0<1-β₂^(age+t+1) := sub_pos.mpr (pow_lt_one₀ (le_of_lt hb₂) hb₂' (by omega))
    have hvt := secondMoment_nonneg g (le_of_lt hb₂) (le_of_lt hb₂') hv (t+1)
    have hQt := ratioEnvelope_nonneg (show 0≤β₁^2/β₂ by positivity)
      (show 0≤(1-β₁)^2/(1-β₂) by positivity) hQ (t+1)
    have hratio := finite_moment_ratio (β₁ := β₁) g hb₂ hb₂' hv hQ hinit (t+1)
    have hA := adam_step_ratio_bound hη hc₁ hc₂ hε hvt hQt hratio
    have hB := adam_step_floor_bound hη hc₁ hc₂ hε
      (firstMoment_bound (m₀ := m₀) g hb₁ (le_of_lt hb₁') hg (t+1))
      (secondMoment_floor (v₀ := v₀) g (le_of_lt hb₂) (le_of_lt hb₂') (t+1))
    have hid : adamCoordinate η β₁ β₂ ε θ₀ m₀ v₀ age g (t+1)-
        adamCoordinate η β₁ β₂ ε θ₀ m₀ v₀ age g t =
        -(η*(firstMoment β₁ m₀ g (t+1)/(1-β₁^(age+t+1)))/
          (Real.sqrt (secondMoment β₂ v₀ g (t+1)/(1-β₂^(age+t+1)))+ε)) := by
      rw [adamCoordinate]
      ring
    rw [hid, abs_neg]
    exact le_min hA hB
  have hfinal := finite_displacement hstep K
  simpa only [adamCoordinate] using hfinal

/-- The paper's canonical initial ratio, with its zero-variance branch derived. -/
theorem finite_adam_canonical_radius {η β₁ β₂ ε θ₀ m₀ v₀ G : ℝ}
    (age : ℕ) (g : ℕ → ℝ)
    (hη : 0≤η) (hb₁ : 0≤β₁) (hb₁' : β₁<1) (hb₂ : 0<β₂) (hb₂' : β₂<1)
    (hε : 0<ε) (hv : 0≤v₀) (hzero : v₀=0 → m₀=0)
    (hg : ∀ t, |g t|≤G) (K : ℕ) :
    |adamCoordinate η β₁ β₂ ε θ₀ m₀ v₀ age g K-θ₀| ≤
      ∑ t ∈ Finset.range K,
        min (radiusA η β₁ β₂ (if 0<v₀ then m₀^2/v₀ else 0) age t)
          (radiusB η β₁ β₂ ε m₀ v₀ G age t) := by
  have hQ : 0≤(if 0<v₀ then m₀^2/v₀ else 0) := by split_ifs <;> positivity
  exact finite_adam_coordinate_radius age g hη hb₁ hb₁' hb₂ hb₂' hε hv hQ
    (initial_ratio_bound hv hzero) hg K

end Project.Optimizer
