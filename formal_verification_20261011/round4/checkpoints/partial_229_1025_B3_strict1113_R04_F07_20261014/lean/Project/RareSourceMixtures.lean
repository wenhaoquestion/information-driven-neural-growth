import Project.RareSourcePriceLimits

set_option autoImplicit false
set_option maxRecDepth 4000

noncomputable section
namespace Project.RareSourceMixtures
open scoped BigOperators Topology Asymptotics
open Filter Project.RareSourcePareto Project.RareSourcePriceLimits

/-- Every probability distribution on the finite set of actual complete hierarchies. -/
def IsHierarchyDistribution (μ : Hierarchy → ℝ) : Prop :=
  (∀ H, 0 ≤ μ H) ∧ ∑ H, μ H = 1

def mixedObjective (L : ℝ) (μ : Hierarchy → ℝ) : ℝ :=
  max (∑ H, μ H*levelRatio L H 1) (∑ H, μ H*levelRatio L H 2)

def mixedPrice (L : ℝ) : ℝ :=
  sInf {v | ∃ μ : Hierarchy → ℝ, IsHierarchyDistribution μ ∧ mixedObjective L μ = v}

def mixtureValue (L : ℝ) : ℝ :=
  1+(alpha L-1)*(beta L-1)/(alpha L+beta L-2)

lemma supporting_line (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L) (H : Hierarchy) :
    alpha L+beta L-2+(alpha L-1)*(beta L-1) ≤
      (alpha L-1)*levelRatio L H 1+(beta L-1)*levelRatio L H 2 := by
  have ha := alpha_gt_one L hL ho
  have hb := beta_gt_one L hL ho
  rcases hierarchy_pareto_dominance L hL ho H with hh | hh
  · have h1 := mul_le_mul_of_nonneg_left hh.1 (sub_nonneg.mpr ha.le)
    have h2 := mul_le_mul_of_nonneg_left hh.2 (sub_nonneg.mpr hb.le)
    nlinarith
  · have h1 := mul_le_mul_of_nonneg_left hh.1 (sub_nonneg.mpr ha.le)
    have h2 := mul_le_mul_of_nonneg_left hh.2 (sub_nonneg.mpr hb.le)
    nlinarith

/-- The lower bound quantifies over every distribution on all complete hierarchies. -/
theorem every_mixture_lower_bound (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L)
    (μ : Hierarchy → ℝ) (hμ : IsHierarchyDistribution μ) : mixtureValue L ≤ mixedObjective L μ := by
  have ha := alpha_gt_one L hL ho
  have hb := beta_gt_one L hL ho
  have hd : 0 < alpha L+beta L-2 := by linarith
  have hs := Finset.sum_le_sum (fun H (_ : H ∈ Finset.univ) =>
    mul_le_mul_of_nonneg_left (supporting_line L hL ho H) (hμ.1 H))
  have hs' : alpha L+beta L-2+(alpha L-1)*(beta L-1) ≤
      (alpha L-1)*(∑ H,μ H*levelRatio L H 1)+(beta L-1)*(∑ H,μ H*levelRatio L H 2) := by
    have hleft : (∑ H, μ H*(alpha L+beta L-2+(alpha L-1)*(beta L-1))) =
        alpha L+beta L-2+(alpha L-1)*(beta L-1) := by
      rw [← Finset.sum_mul,hμ.2,one_mul]
    have hright : (∑ H, μ H*((alpha L-1)*levelRatio L H 1+(beta L-1)*levelRatio L H 2)) =
        (alpha L-1)*(∑ H,μ H*levelRatio L H 1)+(beta L-1)*(∑ H,μ H*levelRatio L H 2) := by
      simp_rw [mul_add,Finset.sum_add_distrib,Finset.mul_sum]
      apply congrArg₂ (fun x y : ℝ => x+y)
      · apply Finset.sum_congr rfl
        intro H _
        ring
      · apply Finset.sum_congr rfl
        intro H _
        ring
    rw [hleft,hright] at hs
    exact hs
  have h1 := mul_le_mul_of_nonneg_left (le_max_left
    (∑ H,μ H*levelRatio L H 1) (∑ H,μ H*levelRatio L H 2)) (sub_nonneg.mpr ha.le)
  have h2 := mul_le_mul_of_nonneg_left (le_max_right
    (∑ H,μ H*levelRatio L H 1) (∑ H,μ H*levelRatio L H 2)) (sub_nonneg.mpr hb.le)
  calc
    mixtureValue L = (alpha L+beta L-2+(alpha L-1)*(beta L-1))/(alpha L+beta L-2) := by
      rw [add_div,div_self hd.ne']
      rfl
    _ ≤ mixedObjective L μ := by
      apply (div_le_iff₀ hd).mpr
      unfold mixedObjective
      nlinarith

/-- An actual distribution supported on two explicitly constructed hierarchies
attains both expected coordinates at the balancing value. -/
theorem mixture_attained (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L) :
    ∃ μ : Hierarchy → ℝ, IsHierarchyDistribution μ ∧ mixedObjective L μ = mixtureValue L := by
  classical
  obtain ⟨H,hH1,hH2⟩ := (pareto_vectors_attained L hL ho).1
  obtain ⟨G,hG1,hG2⟩ := (pareto_vectors_attained L hL ho).2
  have ha := alpha_gt_one L hL ho
  have hb := beta_gt_one L hL ho
  have hd : 0 < alpha L+beta L-2 := by linarith
  let mixWeight := (beta L-1)/(alpha L+beta L-2)
  have hmixWeight0 : 0 ≤ mixWeight := div_nonneg (by linarith) hd.le
  have hmixWeight1 : mixWeight ≤ 1 := (div_le_one hd).mpr (by linarith)
  let μ : Hierarchy → ℝ := fun K => (if K=H then mixWeight else 0)+(if K=G then 1-mixWeight else 0)
  have hsum (f : Hierarchy → ℝ) : ∑ K,μ K*f K = mixWeight*f H+(1-mixWeight)*f G := by
    simp [μ,add_mul,Finset.sum_add_distrib]
  have hprob : IsHierarchyDistribution μ := by
    constructor
    · intro K
      apply add_nonneg <;> split_ifs <;> linarith
    · have hh := hsum (fun _ => 1)
      simpa using hh
  refine ⟨μ,hprob,?_⟩
  have hfirst : ∑ K,μ K*levelRatio L K 1 = mixtureValue L := by
    rw [hsum,hH1,hG1]
    unfold mixtureValue mixWeight
    field_simp
    ring
  have hsecond : ∑ K,μ K*levelRatio L K 2 = mixtureValue L := by
    rw [hsum,hH2,hG2]
    unfold mixtureValue mixWeight
    field_simp
    ring
  rw [mixedObjective,hfirst,hsecond,max_self]

/-- The exact infimum over the full simplex of hierarchy distributions. -/
theorem mixed_price_eq (L : ℝ) (hL : 16 ≤ L) (ho : CostOrder L) : mixedPrice L = mixtureValue L := by
  obtain ⟨μ,hμ,he⟩ := mixture_attained L hL ho
  have hm : mixtureValue L ∈ {v | ∃ μ : Hierarchy → ℝ, IsHierarchyDistribution μ ∧ mixedObjective L μ = v} :=
    ⟨μ,hμ,he⟩
  unfold mixedPrice
  apply le_antisymm
  · apply csInf_le _ hm
    exact ⟨mixtureValue L,fun v hv => by
      obtain ⟨ν,hν,rfl⟩ := hv
      exact every_mixture_lower_bound L hL ho ν hν⟩
  · apply le_csInf ⟨_,hm⟩
    rintro v ⟨ν,hν,rfl⟩
    exact every_mixture_lower_bound L hL ho ν hν

lemma mixture_value_normalized_tendsto :
    Tendsto (fun L => mixtureValue L/Real.sqrt L) atTop (𝓝 (deterministicCoefficient/2)) := by
  have hz : Tendsto (fun L : ℝ => 1/Real.sqrt L) atTop (𝓝 0) := by
    simpa only [one_div,Function.comp_def] using tendsto_inv_atTop_zero.comp Real.tendsto_sqrt_atTop
  have hA := alpha_normalized_tendsto.sub hz
  have hB := beta_normalized_tendsto.sub hz
  have hD := hA.add hB
  have hh := hz.add ((hA.mul hB).div hD (by linarith [coefficient_positive]))
  have hc : 0+(deterministicCoefficient-0)*(deterministicCoefficient-0)/
      ((deterministicCoefficient-0)+(deterministicCoefficient-0)) = deterministicCoefficient/2 := by
    field_simp [coefficient_positive.ne']
    ring
  rw [hc] at hh
  apply hh.congr'
  filter_upwards [eventually_ge_atTop (16:ℝ),Project.RareSourcePareto.eventual_cost_order] with L hL ho
  have hs : Real.sqrt L ≠ 0 := (Real.sqrt_pos.mpr (by linarith)).ne'
  have ha := alpha_gt_one L hL ho
  have hb := beta_gt_one L hL ho
  have hd : alpha L+beta L-2 ≠ 0 := by linarith
  simp only [Pi.div_apply]
  have he : alpha L/Real.sqrt L-1/Real.sqrt L+(beta L/Real.sqrt L-1/Real.sqrt L) =
      (alpha L+beta L-2)/Real.sqrt L := by ring
  rw [he]
  unfold mixtureValue
  field_simp [hd]

/-- Full randomized-hierarchy proposition, including the source-derived asymptotic constant. -/
theorem randomized_hierarchy_value :
    (∀ᶠ L in atTop, mixedPrice L = mixtureValue L) ∧
    (mixedPrice ~[atTop] (fun L => Real.sqrt L/(4*Real.sqrt (Real.log 2)))) := by
  have he : ∀ᶠ L in atTop, mixedPrice L = mixtureValue L := by
    filter_upwards [eventually_ge_atTop (16:ℝ),eventual_cost_order] with L hL ho
    exact mixed_price_eq L hL ho
  refine ⟨he,?_⟩
  have hh := mixture_value_normalized_tendsto.div_const (deterministicCoefficient/2)
  have hc : deterministicCoefficient/2 ≠ 0 := by positivity [coefficient_positive]
  have hh' : Tendsto (fun L => mixtureValue L/Real.sqrt L/(deterministicCoefficient/2)) atTop (𝓝 1) := by
    simpa only [div_self hc] using hh
  have heq : mixedPrice ~[atTop] (fun L => Real.sqrt L/(4*Real.sqrt (Real.log 2))) := by
    apply Asymptotics.isEquivalent_of_tendsto_one
    apply hh'.congr'
    filter_upwards [he] with L hL
    simp only [Pi.div_apply]
    rw [hL]
    simp only [deterministicCoefficient,div_eq_mul_inv,mul_inv_rev,inv_inv]
    ring
  exact heq

end Project.RareSourceMixtures
