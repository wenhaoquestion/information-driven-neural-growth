import Project.FiniteTargetRelabeling
import Project.RareSourceStochasticUpper

set_option autoImplicit false
set_option maxRecDepth 4000

noncomputable section
namespace Project.SourceMassEnvelope
open scoped BigOperators Topology Asymptotics
open Filter Project.FiniteKLDistortion Project.FiniteChannels Project.HierarchyChannels
open Project.SourceMassHierarchy

/-- All finite target sizes are allowed. Target labels are canonically enumerated
by Fin; they carry no order or geometric structure. -/
structure Source where
  targetSize : ℕ
  p : Fin 4 → ℝ
  P : Fin 4 → Fin targetSize → ℝ
  p_positive : ∀ i,0 < p i
  p_sum : ∑ i,p i = 1
  posterior_distribution : ∀ i,IsDistribution (P i)
  benchmark_positive : ∀ j : Fin 4,j = 1 ∨ j = 2 → 0 < flatTotalOptimum p P j

/-- Every finite target alphabet is represented by the canonical source class. -/
def canonicalSource {Y : Type*} [Fintype Y]
    (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ) (hp : ∀ i,0 < p i) (hsum : ∑ i,p i = 1)
    (hP : ∀ i,IsDistribution (P i))
    (hbench : ∀ j : Fin 4,j = 1 ∨ j = 2 → 0 < flatTotalOptimum p P j) : Source where
  targetSize := Fintype.card Y
  p := p
  P := fun i z => P i ((Fintype.equivFin Y).symm z)
  p_positive := hp
  p_sum := hsum
  posterior_distribution := fun i => ⟨fun z => (hP i).1 _,by
    rw [(Fintype.equivFin Y).symm.sum_comp]
    exact (hP i).2⟩
  benchmark_positive := by
    intro j hj
    rw [Project.FiniteTargetRelabeling.flatTotalOptimum_relabel]
    exact hbench j hj

theorem canonicalSource_preserves_risks {Y : Type*} [Fintype Y]
    (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ) (hp : ∀ i,0 < p i) (hsum : ∑ i,p i = 1)
    (hP : ∀ i,IsDistribution (P i))
    (hbench : ∀ j : Fin 4,j = 1 ∨ j = 2 → 0 < flatTotalOptimum p P j) :
    let S := canonicalSource p P hp hsum hP hbench
    (∀ Q : Partition,totalRisk S.p S.P Q = totalRisk p P Q) ∧
    (∀ j : Fin 4,flatTotalOptimum S.p S.P j = flatTotalOptimum p P j) ∧
    (∀ k : ℕ,∀ K : Fin 4 → Fin k → ℝ,channelRisk S.p S.P K = channelRisk p P K) := by
  refine ⟨fun Q => ?_,fun j => ?_,fun k K => ?_⟩
  · exact Project.FiniteTargetRelabeling.totalRisk_relabel (Fintype.equivFin Y).symm p P Q
  · exact Project.FiniteTargetRelabeling.flatTotalOptimum_relabel (Fintype.equivFin Y).symm p P j
  · exact Project.FiniteTargetRelabeling.channelRisk_relabel (Fintype.equivFin Y).symm p P K

def admissible (γ : ℝ) (S : Source) : Prop := ∀ i,γ ≤ S.p i

def deterministicObjective (S : Source) (H : Hierarchy) : ℝ :=
  max (totalRisk S.p S.P (H.val 1)/flatTotalOptimum S.p S.P 1)
    (totalRisk S.p S.P (H.val 2)/flatTotalOptimum S.p S.P 2)

def deterministicPrice (S : Source) : ℝ :=
  Project.PilotEnvelope.finiteMin (deterministicObjective S)

def stochasticObjective (S : Source) (K : Channel (Fin 4) (Fin 3))
    (G : Channel (Fin 3) (Fin 2)) : ℝ :=
  max (channelRisk S.p S.P (compose K.val G.val)/flatTotalOptimum S.p S.P 1)
    (channelRisk S.p S.P K.val/flatTotalOptimum S.p S.P 2)

def stochasticPrice (S : Source) : ℝ :=
  sInf {v | ∃ K : Channel (Fin 4) (Fin 3),∃ G : Channel (Fin 3) (Fin 2),
    stochasticObjective S K G = v}

def deterministicEnvelope (γ : ℝ) : ℝ :=
  sSup {v | ∃ S : Source,admissible γ S ∧ deterministicPrice S = v}

def stochasticEnvelope (γ : ℝ) : ℝ :=
  sSup {v | ∃ S : Source,admissible γ S ∧ stochasticPrice S = v}

/-- A nonempty comparison class exists on the whole stated mass interval. -/
def uniformSource : Source where
  targetSize := 2
  p := fun _ => 1/4
  P := fun _ => Project.RareSourceFamily.bernoulli (1/2)
  p_positive := fun _ => by norm_num
  p_sum := by norm_num [Fin.sum_univ_succ]
  posterior_distribution := fun _ =>
    Project.RareSourceFamily.bernoulli_isDistribution _ (by norm_num) (by norm_num)
  benchmark_positive := by
    intro j _
    rw [flatTotalOptimum_eq]
    apply add_pos_of_pos_of_nonneg
    · unfold baseline
      simp_rw [Project.RareSourceFamily.bernoulli_entropy]
      have he : Real.binEntropy (1/2) = Real.log 2 := by
        simpa only [one_div] using Real.binEntropy_two_inv
      rw [he]
      have hp : (0:ℝ) < Real.log 2 := Real.log_pos (by norm_num)
      norm_num [Fin.sum_univ_succ]
      exact hp
    · exact flatOptimum_nonnegative _ _ (fun _ => by norm_num)
        (fun _ => Project.RareSourceFamily.bernoulli_isDistribution _ (by norm_num) (by norm_num)) j

lemma admissible_nonempty {γ : ℝ} (hγ : γ ≤ 1/4) : ∃ S : Source,admissible γ S :=
  ⟨uniformSource,fun _ => hγ⟩

lemma deterministicPrice_le (S : Source) (H : Hierarchy) :
    deterministicPrice S ≤ deterministicObjective S H := by
  unfold deterministicPrice Project.PilotEnvelope.finiteMin
  exact Finset.inf'_le _ (Finset.mem_univ H)

lemma deterministicPrice_attained (S : Source) :
    ∃ H : Hierarchy,deterministicObjective S H = deterministicPrice S := by
  obtain ⟨H,_,hH⟩ := Finset.exists_mem_eq_inf'
    (Finset.univ_nonempty : (Finset.univ : Finset Hierarchy).Nonempty)
    (deterministicObjective S)
  exact ⟨H,hH.symm⟩

lemma stochasticObjective_nonnegative (S : Source) (K : Channel (Fin 4) (Fin 3))
    (G : Channel (Fin 3) (Fin 2)) : 0 ≤ stochasticObjective S K G := by
  apply le_trans _ (le_max_right _ _)
  exact div_nonneg (channelRisk_nonnegative S.p S.P K.val
    (fun i => (S.p_positive i).le) (fun i y => (S.posterior_distribution i).1 y)
    (fun i z => (K.property i).1 z)) (S.benchmark_positive 2 (Or.inr rfl)).le

lemma stochastic_values_bddBelow (S : Source) :
    BddBelow {v | ∃ K : Channel (Fin 4) (Fin 3),∃ G : Channel (Fin 3) (Fin 2),
      stochasticObjective S K G = v} := by
  refine ⟨0,?_⟩
  rintro v ⟨K,G,rfl⟩
  exact stochasticObjective_nonnegative S K G

lemma stochasticPrice_le (S : Source) (K : Channel (Fin 4) (Fin 3))
    (G : Channel (Fin 3) (Fin 2)) : stochasticPrice S ≤ stochasticObjective S K G := by
  exact csInf_le (stochastic_values_bddBelow S) ⟨K,G,rfl⟩

/-- The deterministic comparison is established by constructing channel labels
and their coarsening, not by assuming the model inclusion. -/
theorem stochastic_le_deterministic (S : Source) : stochasticPrice S ≤ deterministicPrice S := by
  obtain ⟨H,hH⟩ := deterministicPrice_attained S
  obtain ⟨K,G,hcoarse,hfine⟩ := hierarchy_realized_by_channels S.p S.P
    (fun i => (S.posterior_distribution i).2) H
  have hh := stochasticPrice_le S K G
  unfold stochasticObjective at hh
  rw [hcoarse,hfine] at hh
  exact hh.trans_eq hH

theorem deterministicPrice_mass_bound (γ : ℝ) (hγ : 0 < γ) (S : Source)
    (hS : admissible γ S) : deterministicPrice S ≤ massFactor γ := by
  obtain ⟨H,hH⟩ := source_mass_bound S.p S.P S.p_sum S.posterior_distribution hγ hS
  apply (deterministicPrice_le S H).trans
  apply max_le
  · exact (div_le_iff₀ (S.benchmark_positive 1 (Or.inl rfl))).mpr (hH 1 (Or.inl rfl)).2
  · exact (div_le_iff₀ (S.benchmark_positive 2 (Or.inr rfl))).mpr (hH 2 (Or.inr rfl)).2

theorem stochasticPrice_mass_bound (γ : ℝ) (hγ : 0 < γ) (S : Source)
    (hS : admissible γ S) : stochasticPrice S ≤ massFactor γ :=
  (stochastic_le_deterministic S).trans (deterministicPrice_mass_bound γ hγ S hS)

lemma deterministic_values_bddAbove (γ : ℝ) (hγ : 0 < γ) :
    BddAbove {v | ∃ S : Source,admissible γ S ∧ deterministicPrice S = v} := by
  refine ⟨massFactor γ,?_⟩
  rintro v ⟨S,hS,rfl⟩
  exact deterministicPrice_mass_bound γ hγ S hS

lemma stochastic_values_bddAbove (γ : ℝ) (hγ : 0 < γ) :
    BddAbove {v | ∃ S : Source,admissible γ S ∧ stochasticPrice S = v} := by
  refine ⟨massFactor γ,?_⟩
  rintro v ⟨S,hS,rfl⟩
  exact stochasticPrice_mass_bound γ hγ S hS

lemma deterministicPrice_le_envelope (γ : ℝ) (hγ : 0 < γ) (S : Source)
    (hS : admissible γ S) : deterministicPrice S ≤ deterministicEnvelope γ :=
  le_csSup (deterministic_values_bddAbove γ hγ) ⟨S,hS,rfl⟩

lemma stochasticPrice_le_envelope (γ : ℝ) (hγ : 0 < γ) (S : Source)
    (hS : admissible γ S) : stochasticPrice S ≤ stochasticEnvelope γ :=
  le_csSup (stochastic_values_bddAbove γ hγ) ⟨S,hS,rfl⟩

lemma deterministicEnvelope_mass_bound (γ : ℝ) (hγ : 0 < γ)
    (hne : ∃ S : Source,admissible γ S) : deterministicEnvelope γ ≤ massFactor γ := by
  obtain ⟨S,hS⟩ := hne
  unfold deterministicEnvelope
  have hm : deterministicPrice S ∈ {v | ∃ T : Source,admissible γ T ∧ deterministicPrice T = v} :=
    ⟨S,hS,rfl⟩
  apply csSup_le ⟨_,hm⟩
  rintro v ⟨T,hT,rfl⟩
  exact deterministicPrice_mass_bound γ hγ T hT

lemma stochasticEnvelope_mass_bound (γ : ℝ) (hγ : 0 < γ)
    (hne : ∃ S : Source,admissible γ S) : stochasticEnvelope γ ≤ massFactor γ := by
  obtain ⟨S,hS⟩ := hne
  unfold stochasticEnvelope
  have hm : stochasticPrice S ∈ {v | ∃ T : Source,admissible γ T ∧ stochasticPrice T = v} :=
    ⟨S,hS,rfl⟩
  apply csSup_le ⟨_,hm⟩
  rintro v ⟨T,hT,rfl⟩
  exact stochasticPrice_mass_bound γ hγ T hT

/-- The exact rare family inhabits the unrestricted finite-target source class. -/
def rareSource (L : ℝ) (hL : 16 ≤ L) : Source where
  targetSize := 2
  p := Project.RareSourceFamily.sourceWeights L
  P := Project.RareSourceFamily.sourcePosteriors L
  p_positive := Project.RareSourcePareto.family_weights_positive L hL
  p_sum := Project.RareSourceFamily.sourceWeights_sum L
  posterior_distribution := (Project.RareSourceFamily.family_valid_for_large_parameter L hL).2.2.2.1
  benchmark_positive := fun j _ => Project.RareSourcePareto.flat_total_positive L hL j

lemma rareSource_admissible (L : ℝ) (hL : 16 ≤ L) :
    admissible (Project.RareSourceFamily.rareWeight L) (rareSource L hL) :=
  (Project.RareSourceFamily.family_valid_for_large_parameter L hL).1

lemma rareSource_deterministicPrice (L : ℝ) (hL : 16 ≤ L) :
    deterministicPrice (rareSource L hL) = Project.RareSourcePareto.deterministicPrice L := by
  unfold deterministicPrice Project.RareSourcePareto.deterministicPrice
  congr 1
  funext H
  rw [Project.RareSourcePareto.objective_middle_levels L hL H]
  rfl

lemma rareSource_stochasticPrice (L : ℝ) (hL : 16 ≤ L) :
    stochasticPrice (rareSource L hL) = Project.RareSourceStochasticConverse.stochasticPrice L := rfl

end Project.SourceMassEnvelope
