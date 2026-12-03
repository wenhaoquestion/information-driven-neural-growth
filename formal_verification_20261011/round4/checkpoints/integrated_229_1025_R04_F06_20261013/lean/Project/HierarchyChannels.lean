import Project.RareSourceStochasticConverse

set_option autoImplicit false
set_option maxRecDepth 4000

noncomputable section
namespace Project.HierarchyChannels
open scoped BigOperators
open Project.FiniteKLDistortion Project.FiniteChannels Project.FiniteNestedExtension
open Project.SourceMassHierarchy

/-- A finite partition is encoded by enumerating its actual nonempty cells. -/
def partitionLabel (Q : Partition) {k : ℕ} (hQ : Q.parts.card = k) (i : Fin 4) : Fin k :=
  Q.parts.equivFinOfCardEq hQ ⟨Q.part i,Q.part_mem.mpr (Finset.mem_univ i)⟩

lemma partitionLabel_eq_iff (Q : Partition) {k : ℕ} (hQ : Q.parts.card = k) (i j : Fin 4) :
    partitionLabel Q hQ i = partitionLabel Q hQ j ↔ Q.part i = Q.part j := by
  unfold partitionLabel
  rw [Equiv.apply_eq_iff_eq]
  exact Subtype.ext_iff

lemma partitionLabel_surjective (Q : Partition) {k : ℕ} (hQ : Q.parts.card = k) :
    Function.Surjective (partitionLabel Q hQ) := by
  intro z
  let S := (Q.parts.equivFinOfCardEq hQ).symm z
  obtain ⟨i,hi⟩ := Q.nonempty_of_mem_parts S.property
  refine ⟨i,?_⟩
  unfold partitionLabel
  have he : (⟨Q.part i,Q.part_mem.mpr (Finset.mem_univ i)⟩ : Q.parts) = S :=
    Subtype.ext (Q.part_eq_of_mem S.property hi)
  rw [he]
  exact (Q.parts.equivFinOfCardEq hQ).apply_symm_apply z

lemma label_partition_part (Q : Partition) {k : ℕ} (hQ : Q.parts.card = k) (i : Fin 4) :
    (functionPartition (partitionLabel Q hQ)).part i = Q.part i := by
  rw [functionPartition_part]
  ext j
  simp only [Finset.mem_filter,Finset.mem_univ,true_and,partitionLabel_eq_iff]
  exact (Q.mem_part_iff_part_eq_part (Finset.mem_univ j) (Finset.mem_univ i)).symm

lemma label_partition_eq (Q : Partition) {k : ℕ} (hQ : Q.parts.card = k) :
    functionPartition (partitionLabel Q hQ) = Q := by
  apply Finpartition.ext
  ext S
  constructor
  · intro hS
    obtain ⟨i,hi⟩ := (functionPartition (partitionLabel Q hQ)).nonempty_of_mem_parts hS
    have he := (functionPartition (partitionLabel Q hQ)).part_eq_of_mem hS hi
    rw [label_partition_part] at he
    rw [← he]
    exact Q.part_mem.mpr (Finset.mem_univ i)
  · intro hS
    obtain ⟨i,hi⟩ := Q.nonempty_of_mem_parts hS
    have he := Q.part_eq_of_mem hS hi
    rw [← he,← label_partition_part Q hQ i]
    exact (functionPartition (partitionLabel Q hQ)).part_mem.mpr (Finset.mem_univ i)

lemma coarse_part_constant (P Q : Partition) (href : Q ≤ P) {i j : Fin 4}
    (hij : Q.part i = Q.part j) : P.part i = P.part j := by
  obtain ⟨S,hS,hsub⟩ := href (Q.part_mem.mpr (Finset.mem_univ i))
  have hi : i ∈ S := hsub (Q.mem_part (Finset.mem_univ i))
  have hj : j ∈ S := hsub (by rw [hij]; exact Q.mem_part (Finset.mem_univ j))
  exact (P.part_eq_of_mem hS hi).trans (P.part_eq_of_mem hS hj).symm

/-- Labeling a refinement gives an actual deterministic coarsening map. -/
theorem nested_partition_channels (P Q : Partition) (href : Q ≤ P)
    {k l : ℕ} (hP : P.parts.card = k) (hQ : Q.parts.card = l) :
    ∃ f : Fin 4 → Fin l, ∃ g : Fin l → Fin k,
      functionPartition f = Q ∧ functionPartition (g ∘ f) = P := by
  classical
  let f := partitionLabel Q hQ
  let h := partitionLabel P hP
  have hf := partitionLabel_surjective Q hQ
  let s : Fin l → Fin 4 := fun z => Classical.choose (hf z)
  have hs (z : Fin l) : f (s z) = z := Classical.choose_spec (hf z)
  let g : Fin l → Fin k := h ∘ s
  have he : g ∘ f = h := by
    funext i
    apply (partitionLabel_eq_iff P hP _ _).mpr
    apply coarse_part_constant P Q href
    apply (partitionLabel_eq_iff Q hQ _ _).mp
    exact hs (f i)
  exact ⟨f,g,label_partition_eq Q hQ,by rw [he]; exact label_partition_eq P hP⟩

lemma compose_deterministic {k l : ℕ} (f : Fin 4 → Fin l) (g : Fin l → Fin k) :
    compose (deterministic f) (deterministic g) = deterministic (g ∘ f) := by
  funext i z
  unfold compose
  rw [Finset.sum_eq_single (f i)]
  · simp [deterministic]
  · intro b _ hb
    simp [deterministic,Ne.symm hb]
  · simp

/-- Every complete hierarchy is an admissible stochastic refinement with
identical actual risk at both budgets. -/
theorem hierarchy_realized_by_channels {Y : Type*} [Fintype Y]
    (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ) (hP : ∀ i,∑ y,P i y = 1)
    (H : Hierarchy) :
    ∃ K : Channel (Fin 4) (Fin 3), ∃ G : Channel (Fin 3) (Fin 2),
      channelRisk p P (compose K.val G.val) = totalRisk p P (H.val 1) ∧
      channelRisk p P K.val = totalRisk p P (H.val 2) := by
  obtain ⟨f,g,hf,hg⟩ := nested_partition_channels (H.val 1) (H.val 2)
    (H.property.2 1 2 (by decide)) (H.property.1 1) (H.property.1 2)
  let K : Channel (Fin 4) (Fin 3) := ⟨deterministic f,deterministic_isDistribution f⟩
  let G : Channel (Fin 3) (Fin 2) := ⟨deterministic g,deterministic_isDistribution g⟩
  refine ⟨K,G,?_,?_⟩
  · change channelRisk p P (compose (deterministic f) (deterministic g)) = _
    rw [compose_deterministic,
      Project.RareSourceStochasticConverse.deterministic_risk_eq_partition p P hP,hg]
  · change channelRisk p P (deterministic f) = _
    rw [Project.RareSourceStochasticConverse.deterministic_risk_eq_partition p P hP,hf]

lemma entropyMass_nonnegative {Y : Type*} [Fintype Y] (v : Y → ℝ) (hv : ∀ y,0 ≤ v y) :
    0 ≤ entropyMass v := by
  have hm := vectorMass_nonnegative v hv
  by_cases hz : vectorMass v = 0
  · simp [entropyMass,hz]
  have hd : IsDistribution (fun y => v y/vectorMass v) := by
    refine ⟨fun y => div_nonneg (hv y) hm,?_⟩
    rw [← Finset.sum_div]
    exact div_self hz
  exact mul_nonneg hm (entropy_nonnegative _ hd)

lemma channelRisk_nonnegative {Y Z : Type*} [Fintype Y] [Fintype Z]
    (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ) (K : Fin 4 → Z → ℝ)
    (hp : ∀ i,0 ≤ p i) (hP : ∀ i y,0 ≤ P i y) (hK : ∀ i z,0 ≤ K i z) :
    0 ≤ channelRisk p P K := by
  apply Finset.sum_nonneg
  intro z _
  apply entropyMass_nonnegative
  intro y
  exact Finset.sum_nonneg (fun i _ => mul_nonneg (mul_nonneg (hp i) (hP i y)) (hK i z))

end Project.HierarchyChannels
