import Project.StructuralPairedDecisions
import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Order.ConditionallyCompleteLattice.Finset
set_option autoImplicit false

noncomputable section
namespace Project.EndpointSelection
open Finset
variable {N : ℕ}

def average (x : Fin N → ℝ) : ℝ := (∑ i, x i) / (N : ℝ)

def centered (x : Fin N → ℝ) : EuclideanSpace ℝ (Fin N) :=
  WithLp.toLp 2 (fun i => x i - average x)

def standardError (x : Fin N → ℝ) : ℝ :=
  ‖centered x‖ / Real.sqrt ((N : ℝ) * ((N : ℝ) - 1))

theorem average_sub (x y : Fin N → ℝ) :
    average (fun i => x i - y i) = average x - average y := by
  simp [average, Finset.sum_sub_distrib, sub_div]

theorem average_mono (x y : Fin N → ℝ) (h : ∀ i, x i ≤ y i) :
    average x ≤ average y := by
  exact div_le_div_of_nonneg_right (Finset.sum_le_sum (fun i _ => h i)) (Nat.cast_nonneg N)

theorem centered_sub (x y : Fin N → ℝ) :
    centered (fun i => x i - y i) = centered x - centered y := by
  ext i
  simp [centered, average_sub]
  ring

theorem centered_norm_sq (x : Fin N → ℝ) (hN : 0 < N) :
    ‖centered x‖^2 = (∑ i, (x i)^2) - (N : ℝ) * (average x)^2 := by
  have hn : (N : ℝ) ≠ 0 := by exact_mod_cast (ne_of_gt hN)
  have hsum : (∑ i, x i) = (N : ℝ) * average x := by
    unfold average
    field_simp
  rw [EuclideanSpace.real_norm_sq_eq]
  simp only [centered, PiLp.toLp_apply, sub_sq, Finset.sum_add_distrib,
    Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin,
    nsmul_eq_mul]
  rw [← Finset.sum_mul]
  have ht : ∑ i, 2 * x i = 2 * ∑ i, x i := by rw [Finset.mul_sum]
  rw [ht, hsum]
  ring

theorem centered_contraction (x : Fin N → ℝ) (hN : 0 < N) :
    ‖centered x‖ ≤ ‖(WithLp.toLp 2 x : EuclideanSpace ℝ (Fin N))‖ := by
  have hid := centered_norm_sq x hN
  have he := EuclideanSpace.real_norm_sq_eq (WithLp.toLp 2 x : EuclideanSpace ℝ (Fin N))
  have hn := norm_nonneg (centered x)
  have hm := norm_nonneg (WithLp.toLp 2 x : EuclideanSpace ℝ (Fin N))
  have hp := mul_nonneg (Nat.cast_nonneg (α := ℝ) N) (sq_nonneg (average x))
  nlinarith

/-- The actual sample standard error, with the usual N(N-1) normalization. -/
theorem standardError_source_formula (x : Fin N → ℝ) :
    standardError x = Real.sqrt (∑ i, (x i - average x)^2) /
      Real.sqrt ((N : ℝ) * ((N : ℝ) - 1)) := by
  simp [standardError, centered, EuclideanSpace.norm_eq, Real.norm_eq_abs]

theorem standardError_nonneg (x : Fin N → ℝ) : 0 ≤ standardError x := by
  exact div_nonneg (norm_nonneg _) (Real.sqrt_nonneg _)

/-- Reverse triangle plus the proved centering contraction; no SE bound is assumed. -/
theorem standardError_lipschitz (x y : Fin N → ℝ) (hN : 2 ≤ N) :
    |standardError x - standardError y| ≤
      ‖(WithLp.toLp 2 (fun i => x i - y i) : EuclideanSpace ℝ (Fin N))‖ /
        Real.sqrt ((N : ℝ) * ((N : ℝ) - 1)) := by
  have h := abs_norm_sub_norm_le (centered x) (centered y)
  rw [← centered_sub] at h
  have hc := centered_contraction (fun i => x i-y i) (by omega : 0 < N)
  unfold standardError
  rw [← sub_div, abs_div, abs_of_nonneg (Real.sqrt_nonneg _)]
  exact div_le_div_of_nonneg_right (h.trans hc) (Real.sqrt_nonneg _)

def intervalRadius (L forecast U : Fin N → ℝ) (i : Fin N) : ℝ :=
  max (forecast i - L i) (U i - forecast i)

def standardErrorRadius (L forecast U : Fin N → ℝ) : ℝ :=
  ‖(WithLp.toLp 2 (intervalRadius L forecast U) : EuclideanSpace ℝ (Fin N))‖ /
    Real.sqrt ((N : ℝ) * ((N : ℝ) - 1))

theorem interval_coordinate_error (L loss forecast U : Fin N → ℝ)
    (hl : ∀ i, L i ≤ loss i) (hu : ∀ i, loss i ≤ U i) :
    ∀ i, |loss i-forecast i| ≤ intervalRadius L forecast U i := by
  intro i
  apply abs_le.mpr
  have ha := le_max_left (forecast i-L i) (U i-forecast i)
  have hb := le_max_right (forecast i-L i) (U i-forecast i)
  dsimp [intervalRadius]
  constructor <;> linarith [hl i, hu i]

theorem interval_standardError_error (L loss forecast U baseline : Fin N → ℝ)
    (hN : 2 ≤ N) (hl : ∀ i, L i ≤ loss i) (hu : ∀ i, loss i ≤ U i) :
    |standardError (fun i => baseline i-loss i) -
      standardError (fun i => baseline i-forecast i)| ≤ standardErrorRadius L forecast U := by
  have he := interval_coordinate_error L loss forecast U hl hu
  have hn : ‖(WithLp.toLp 2 (fun i => (baseline i-loss i)-(baseline i-forecast i)) :
      EuclideanSpace ℝ (Fin N))‖ ≤
      ‖(WithLp.toLp 2 (intervalRadius L forecast U) : EuclideanSpace ℝ (Fin N))‖ := by
    rw [EuclideanSpace.norm_eq, EuclideanSpace.norm_eq]
    apply Real.sqrt_le_sqrt
    apply Finset.sum_le_sum
    intro i _
    simp only [Real.norm_eq_abs, sq_abs]
    have hp : 0 ≤ intervalRadius L forecast U i := (abs_nonneg _).trans (he i)
    have hh := (sq_le_sq₀ (abs_nonneg _) hp).mpr (he i)
    rw [sq_abs] at hh
    nlinarith
  exact (standardError_lipschitz _ _ hN).trans
    (div_le_div_of_nonneg_right hn (Real.sqrt_nonneg _))

def growthStatistic (loss baseline : Fin N → ℝ) : ℝ :=
  average (fun i => baseline i-loss i) - standardError (fun i => baseline i-loss i)/2

def growthLower (L forecast U baseline : Fin N → ℝ) : ℝ :=
  average (fun i => baseline i-U i) -
    (standardError (fun i => baseline i-forecast i) + standardErrorRadius L forecast U)/2

def growthUpper (L forecast U baseline : Fin N → ℝ) : ℝ :=
  average (fun i => baseline i-L i) -
    max 0 (standardError (fun i => baseline i-forecast i) - standardErrorRadius L forecast U)/2

/-- Complete R3-C4, including the strict growth and weak deletion comparisons. -/
theorem endpoint_eligibility_intervals (L loss forecast U baseline : Fin N → ℝ)
    (hN : 2 ≤ N) (hl : ∀ i, L i ≤ loss i) (hu : ∀ i, loss i ≤ U i)
    (_hfl : ∀ i, L i ≤ forecast i) (_hfu : ∀ i, forecast i ≤ U i) :
    (growthLower L forecast U baseline ≤ growthStatistic loss baseline ∧
      growthStatistic loss baseline ≤ growthUpper L forecast U baseline) ∧
    (2/1000 < growthLower L forecast U baseline → 2/1000 < growthStatistic loss baseline) ∧
    (growthUpper L forecast U baseline ≤ 2/1000 → ¬2/1000 < growthStatistic loss baseline) ∧
    (2/1000 < average (fun i => L i-baseline i) →
      ¬average (fun i => loss i-baseline i) ≤ 2/1000) ∧
    (average (fun i => U i-baseline i) ≤ 2/1000 →
      average (fun i => loss i-baseline i) ≤ 2/1000) := by
  have hlo := average_mono (fun i => baseline i-U i) (fun i => baseline i-loss i)
    (fun i => by linarith [hu i])
  have hhi := average_mono (fun i => baseline i-loss i) (fun i => baseline i-L i)
    (fun i => by linarith [hl i])
  have hb := Project.Paired.growth_statistic_interval hlo hhi
    (standardError_nonneg (fun i => baseline i-loss i))
    (interval_standardError_error L loss forecast U baseline hN hl hu)
  change growthLower L forecast U baseline ≤ growthStatistic loss baseline ∧
    growthStatistic loss baseline ≤ growthUpper L forecast U baseline at hb
  refine ⟨hb, (fun h => h.trans_le hb.1), (fun h hh => not_lt_of_ge (hb.2.trans h) hh), ?_, ?_⟩
  · intro h hh
    have hm := average_mono (fun i => L i-baseline i) (fun i => loss i-baseline i)
      (fun i => by linarith [hl i])
    linarith
  · intro h
    exact (average_mono (fun i => loss i-baseline i) (fun i => U i-baseline i)
      (fun i => by linarith [hu i])).trans h

def endpointScore {A : Type*} (loss : A → Fin N → ℝ) (width : A → ℕ) (a : A) : ℝ :=
  average (loss a) + (width a : ℝ)/1000

/-- Complete R3-C5: construct an actual minimum among the completed eligible
branches. Historical incumbents may vary by discarded branch and remain in
the completed set; one simultaneous lower-bound condition suffices. -/
theorem refit_or_discard_full {A : Type*} [DecidableEq A]
    (menu completed : Finset A) (eligible : A → Prop) [DecidablePred eligible]
    (loss lower : A → Fin N → ℝ) (width : A → ℕ) (ε : ℝ)
    (continuation : A) (hcont : continuation ∈ completed) (hecont : eligible continuation)
    (hc : completed ⊆ menu) (hε : 0 ≤ ε)
    (hl : ∀ a ∈ menu, ∀ i, lower a i ≤ loss a i)
    (discard : ∀ a ∈ menu, a ∉ completed → ¬eligible a ∨
      ∃ old ∈ completed, eligible old ∧
        endpointScore loss width old-ε ≤ endpointScore lower width a) :
    ∃ selected ∈ completed, selected ∈ menu ∧ eligible selected ∧
      (∀ a ∈ completed, eligible a → endpointScore loss width selected ≤ endpointScore loss width a) ∧
      (∀ a ∈ menu, eligible a → endpointScore loss width selected-endpointScore loss width a ≤ ε) := by
  let candidates := completed.filter eligible
  have hn : candidates.Nonempty := ⟨continuation, by simp [candidates, hcont, hecont]⟩
  obtain ⟨selected, hs, hmin⟩ := candidates.exists_min_image (endpointScore loss width) hn
  have hsc : selected ∈ completed := (Finset.mem_filter.mp hs).1
  have hse : eligible selected := (Finset.mem_filter.mp hs).2
  have hm : ∀ a ∈ completed, eligible a → endpointScore loss width selected ≤ endpointScore loss width a := by
    intro a ha he
    exact hmin a (by simp [candidates, ha, he])
  refine ⟨selected, hsc, hc hsc, hse, hm, ?_⟩
  intro a ha he
  by_cases hac : a ∈ completed
  · have ht := hm a hac he
    linarith
  · rcases discard a ha hac with hnot | ⟨old, ho, heo, hb⟩
    · exact (hnot he).elim
    · have hso := hm old ho heo
      have hal : endpointScore lower width a ≤ endpointScore loss width a := by
        unfold endpointScore
        exact add_le_add (average_mono _ _ (hl a ha)) le_rfl
      linarith

inductive BranchKind where
  | continuation
  | growth
  | deletion
  deriving DecidableEq

/-- The source controller's three exact eligibility rules. -/
def sourceEligible (kind : BranchKind) (loss baseline : Fin N → ℝ) : Prop :=
  match kind with
  | .continuation => True
  | .growth => 2/1000 < growthStatistic loss baseline
  | .deletion => average (fun i => loss i-baseline i) ≤ 2/1000

def eligibleMenu {A : Type*} (menu : Finset A) (kind : A → BranchKind)
    (loss : A → Fin N → ℝ) (baseline : Fin N → ℝ) : Finset A := by
  classical
  exact menu.filter (fun a => sourceEligible (kind a) (loss a) baseline)

/-- Source R3-C5 with the exact controller predicates and the actual finite
minimum over the entire original eligible menu in the regret expression. -/
theorem source_controller_regret {A : Type*} [DecidableEq A]
    (menu completed : Finset A) (kind : A → BranchKind)
    (loss lower : A → Fin N → ℝ) (baseline : Fin N → ℝ) (width : A → ℕ) (ε : ℝ)
    (continuation : A) (hcont : continuation ∈ completed)
    (hkind : kind continuation = .continuation) (hc : completed ⊆ menu) (hε : 0 ≤ ε)
    (hl : ∀ a ∈ menu, ∀ i, lower a i ≤ loss a i)
    (discard : ∀ a ∈ menu, a ∉ completed →
      ¬sourceEligible (kind a) (loss a) baseline ∨
      ∃ old ∈ completed, sourceEligible (kind old) (loss old) baseline ∧
        endpointScore loss width old-ε ≤ endpointScore lower width a) :
    ∃ selected ∈ completed, selected ∈ menu ∧ sourceEligible (kind selected) (loss selected) baseline ∧
      (∀ a ∈ completed, sourceEligible (kind a) (loss a) baseline →
        endpointScore loss width selected ≤ endpointScore loss width a) ∧
      ∃ he : (eligibleMenu menu kind loss baseline).Nonempty,
        endpointScore loss width selected -
          (eligibleMenu menu kind loss baseline).inf' he (endpointScore loss width) ≤ ε := by
  classical
  have hecont : sourceEligible (kind continuation) (loss continuation) baseline := by
    simp [sourceEligible, hkind]
  obtain ⟨selected, hs, hsm, hse, hmin, hregret⟩ :=
    refit_or_discard_full menu completed (fun a => sourceEligible (kind a) (loss a) baseline)
      loss lower width ε continuation hcont hecont hc hε hl discard
  have he : (eligibleMenu menu kind loss baseline).Nonempty :=
    ⟨continuation, by simp [eligibleMenu, hc hcont, hecont]⟩
  refine ⟨selected, hs, hsm, hse, hmin, he, ?_⟩
  have bound : endpointScore loss width selected-ε ≤
      (eligibleMenu menu kind loss baseline).inf' he (endpointScore loss width) := by
    apply Finset.le_inf'
    intro a ha
    have hm : a ∈ menu ∧ sourceEligible (kind a) (loss a) baseline := by
      simpa [eligibleMenu] using ha
    have h := hregret a hm.1 hm.2
    linarith
  linarith

end Project.EndpointSelection
