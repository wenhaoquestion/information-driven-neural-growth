import Project.RareSourceMainRemainder

set_option autoImplicit false
set_option maxRecDepth 4000

noncomputable section
namespace Project.RareSourceRecourse
open scoped BigOperators Topology
open Filter Project.FiniteChannels Project.FiniteNestedExtension
open Project.RareSourceFamily Project.RareSourcePartitions Project.RareSourcePareto
open Project.RareSourceStochasticEncoder Project.RareSourceMainRemainder

def oldLabel : Fin 4 → Fin 2 := ![0,0,1,1]
def fineLabel : Fin 4 → Fin 3 := ![0,1,1,2]
def splitLabel : Fin 4 → Fin 3 := ![0,1,2,2]
def recoverLeft : Fin 3 → Fin 2 := ![0,0,1]

def recoveryError (L : ℝ) (g : Fin 3 → Fin 2) : ℝ :=
  ∑ i,sourceWeights L i*(if g (fineLabel i)=oldLabel i then 0 else 1)

def recourse (L : ℝ) : ℝ := Project.PilotEnvelope.finiteMin (recoveryError L)

def conditionalLabelEntropy (L : ℝ) : ℝ :=
  channelRisk (sourceWeights L) (deterministic oldLabel) (deterministic fineLabel)

lemma recoveryError_lower (L : ℝ) (hL : 16 ≤ L) (g : Fin 3 → Fin 2) :
    rareWeight L ≤ recoveryError L g := by
  have hp := family_weights_positive L hL
  have hn (i : Fin 4) : 0 ≤ sourceWeights L i*(if g (fineLabel i)=oldLabel i then 0 else 1) :=
    mul_nonneg (hp i).le (by split_ifs <;> norm_num)
  by_cases hg : g 1=0
  · have he : sourceWeights L 2*(if g (fineLabel 2)=oldLabel 2 then 0 else 1) = rareWeight L := by
      simp [sourceWeights,weights,fineLabel,oldLabel,hg]
    rw [← he]
    exact Finset.single_le_sum (fun i _ => hn i) (Finset.mem_univ 2)
  · have he : sourceWeights L 1*(if g (fineLabel 1)=oldLabel 1 then 0 else 1) = rareWeight L := by
      simp [sourceWeights,weights,fineLabel,oldLabel,hg]
    rw [← he]
    exact Finset.single_le_sum (fun i _ => hn i) (Finset.mem_univ 1)

lemma recoveryError_attained (L : ℝ) : recoveryError L recoverLeft = rareWeight L := by
  simp [recoveryError,recoverLeft,fineLabel,oldLabel,sourceWeights,weights,Fin.sum_univ_succ]

/-- The minimum is over every recovery map; one of the two rare states must be wrong. -/
theorem recourse_eq (L : ℝ) (hL : 16 ≤ L) : recourse L = rareWeight L := by
  apply le_antisymm
  · have hh : recourse L ≤ recoveryError L recoverLeft := by
      unfold recourse Project.PilotEnvelope.finiteMin
      exact Finset.inf'_le _ (Finset.mem_univ recoverLeft)
    rwa [recoveryError_attained] at hh
  · unfold recourse Project.PilotEnvelope.finiteMin
    apply Finset.le_inf'
    intro g _
    exact recoveryError_lower L hL g

lemma label_joint (L : ℝ) (z : Fin 3) :
    outputJoint (sourceWeights L) (deterministic oldLabel) (deterministic fineLabel) z =
      ![![anchorWeight L,0],![rareWeight L,rareWeight L],![0,anchorWeight L]] z := by
  funext y
  fin_cases z <;> fin_cases y <;>
    simp [outputJoint,sourceWeights,weights,deterministic,oldLabel,fineLabel,Fin.sum_univ_succ]

lemma entropyMass_pure_left (c : ℝ) : entropyMass ![c,0] = 0 := by
  have he : ![c,0] = fun y => c*bernoulli 1 y := by
    funext y
    fin_cases y <;> simp [bernoulli]
  rw [he,entropyMass_scale,entropyMass_bernoulli]
  simp

lemma entropyMass_pure_right (c : ℝ) : entropyMass ![0,c] = 0 := by
  have he : ![0,c] = fun y => c*bernoulli 0 y := by
    funext y
    fin_cases y <;> simp [bernoulli]
  rw [he,entropyMass_scale,entropyMass_bernoulli]
  simp

lemma entropyMass_equal_pair (w : ℝ) : entropyMass ![w,w] = 2*w*Real.log 2 := by
  have he : ![w,w] = fun y => (2*w)*bernoulli (1/2) y := by
    funext y
    fin_cases y <;> norm_num [bernoulli] <;> ring
  have hh : Real.binEntropy (1/2) = Real.log 2 := by
    simpa only [one_div] using Real.binEntropy_two_inv
  rw [he,entropyMass_scale,entropyMass_bernoulli,hh]

/-- Conditional entropy concerns the old coarse label given the new fine label. -/
theorem conditionalLabelEntropy_eq (L : ℝ) :
    conditionalLabelEntropy L = 2*rareWeight L*Real.log 2 := by
  unfold conditionalLabelEntropy channelRisk
  rw [Fin.sum_univ_three]
  simp_rw [label_joint]
  change entropyMass ![anchorWeight L,0]+entropyMass ![rareWeight L,rareWeight L]+
    entropyMass ![0,anchorWeight L] = _
  rw [entropyMass_pure_left,entropyMass_pure_right,entropyMass_equal_pair]
  ring

lemma old_partition_eq : functionPartition oldLabel = twoPartition 1 := by
  apply Finpartition.ext
  rw [functionPartition_parts,twoPartition_parts]
  decide +kernel

lemma fine_partition_eq : functionPartition fineLabel = threePartition 4 := by
  apply Finpartition.ext
  rw [functionPartition_parts]
  unfold threePartition
  rw [Project.FourStatePartitions.pairPartition_parts]
  decide +kernel

lemma split_partition_eq : functionPartition splitLabel = threePartition 1 := by
  apply Finpartition.ext
  rw [functionPartition_parts]
  unfold threePartition
  rw [Project.FourStatePartitions.pairPartition_parts]
  decide +kernel

lemma split_refines_old : functionPartition splitLabel ≤ functionPartition oldLabel := by
  have he : recoverLeft ∘ splitLabel = oldLabel := by
    funext i
    fin_cases i <;> rfl
  rw [← he]
  exact functionPartition_comp_refines splitLabel recoverLeft

lemma fine_is_one_reassignment : Function.update splitLabel 2 1 = fineLabel := by
  funext i
  fin_cases i <;> rfl

lemma reassigned_mass (L : ℝ) :
    (∑ i,sourceWeights L i*(if splitLabel i=fineLabel i then 0 else 1)) = rareWeight L := by
  simp [sourceWeights,weights,splitLabel,fineLabel,Fin.sum_univ_succ]

/-- The original reassignment statement, including actual flat optimality,
the minimum recovery error, conditional entropy, and the explicit one-state move. -/
theorem eventual_exact_recourse : ∀ᶠ L in atTop,
    Project.SourceMassHierarchy.totalRisk (sourceWeights L) (sourcePosteriors L)
      (functionPartition oldLabel) =
      Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 1 ∧
    Project.SourceMassHierarchy.totalRisk (sourceWeights L) (sourcePosteriors L)
      (functionPartition fineLabel) =
      Project.SourceMassHierarchy.flatTotalOptimum (sourceWeights L) (sourcePosteriors L) 2 ∧
    recourse L = rareWeight L ∧ conditionalLabelEntropy L = 2*rareWeight L*Real.log 2 ∧
    (functionPartition oldLabel).parts.card = 2 ∧ (functionPartition splitLabel).parts.card = 3 ∧
    functionPartition splitLabel ≤ functionPartition oldLabel ∧
    Function.update splitLabel 2 1 = fineLabel ∧
    (∑ i,sourceWeights L i*(if splitLabel i=fineLabel i then 0 else 1)) = rareWeight L := by
  filter_upwards [eventually_ge_atTop (16:ℝ),eventual_cost_order] with L hL ho
  refine ⟨?_,?_,recourse_eq L hL,conditionalLabelEntropy_eq L,?_,?_,
    split_refines_old,fine_is_one_reassignment,reassigned_mass L⟩
  · rw [old_partition_eq]
    exact (two_total_minimizer_iff L hL ho _ (twoPartition_card 1)).mpr rfl
  · rw [fine_partition_eq]
    exact (three_total_minimizer_iff L hL ho _ (threePartition_card 4)).mpr rfl
  · rw [old_partition_eq]
    exact twoPartition_card 1
  · rw [split_partition_eq]
    exact threePartition_card 1

end Project.RareSourceRecourse
