import Project.RareSourceFamily

set_option autoImplicit false

noncomputable section
namespace Project.RareSourcePartitions
open scoped BigOperators
open Project.FiniteKLDistortion Project.RareSourceFamily

abbrev Partition := Project.SourceMassHierarchy.Partition

def twoRepresentatives : Fin 7 → Finset (Fin 4) :=
  ![{0},{0,1},{0,2},{0,3},{0,1,2},{0,1,3},{0,2,3}]

lemma twoRepresentative_nonempty (k : Fin 7) : (twoRepresentatives k).Nonempty := by
  fin_cases k <;> decide +kernel

lemma twoRepresentative_complement_nonempty (k : Fin 7) :
    (Finset.univ \ twoRepresentatives k).Nonempty := by
  fin_cases k <;> decide +kernel

def twoPartition (k : Fin 7) : Partition :=
  Project.FourStatePartitions.cutPartition (twoRepresentatives k)
    (twoRepresentative_nonempty k) (twoRepresentative_complement_nonempty k)

lemma twoPartition_parts (k : Fin 7) :
    (twoPartition k).parts = {twoRepresentatives k,Finset.univ \ twoRepresentatives k} := rfl

lemma twoPartition_card (k : Fin 7) : (twoPartition k).parts.card = 2 :=
  Project.FourStatePartitions.cutPartition_card _ _ _

lemma twoPartition_complete (Q : Partition) (hQ : Q.parts.card = 2) :
    ∃ k, Q = twoPartition k := by
  obtain ⟨S,hS,hparts⟩ := two_cells_are_canonical_cuts Q hQ
  have hc : ∀ S : Finset (Fin 4), S ∈ twoCellRepresentatives → ∃ k, S = twoRepresentatives k := by
    decide +kernel
  obtain ⟨k,rfl⟩ := hc S hS
  exact ⟨k,Finpartition.ext (hparts.trans (twoPartition_parts k).symm)⟩

lemma twoPartition_injective : Function.Injective twoPartition := by
  have hinj : Function.Injective (fun k : Fin 7 =>
      ({twoRepresentatives k,Finset.univ \ twoRepresentatives k} : Finset (Finset (Fin 4)))) := by
    decide +kernel
  intro i j hij
  apply hinj
  exact congrArg Finpartition.parts hij

lemma two_level_card : Fintype.card (Project.SourceMassHierarchy.AtLevel 1) = 7 := by
  let f : Fin 7 → Project.SourceMassHierarchy.AtLevel 1 := fun k => ⟨twoPartition k,twoPartition_card k⟩
  have hf : Function.Bijective f := by
    constructor
    · intro i j hij
      exact twoPartition_injective (congrArg Subtype.val hij)
    · intro Q
      obtain ⟨k,hk⟩ := twoPartition_complete Q.val Q.property
      exact ⟨k,Subtype.ext hk.symm⟩
  simpa using (Fintype.card_congr (Equiv.ofBijective f hf)).symm

def threePairs : Fin 6 → Fin 4 × Fin 4 := ![(0,1),(2,3),(0,2),(1,3),(1,2),(0,3)]

lemma threePairs_distinct (k : Fin 6) : (threePairs k).1 ≠ (threePairs k).2 := by
  fin_cases k <;> decide +kernel

def threePartition (k : Fin 6) : Partition :=
  Project.FourStatePartitions.pairPartition (threePairs k).1 (threePairs k).2 (threePairs_distinct k)

lemma threePartition_card (k : Fin 6) : (threePartition k).parts.card = 3 :=
  Project.FourStatePartitions.pairPartition_card _ _ _

lemma threePartition_complete (Q : Partition) (hQ : Q.parts.card = 3) :
    ∃ k, Q = threePartition k := by
  obtain ⟨i,j,hij,he⟩ := Project.FourStatePartitions.three_cells_are_pair Q hQ
  have hc : ∀ i j : Fin 4, i ≠ j → ∃ k : Fin 6,
      ({i,j} : Finset (Fin 4)) = {(threePairs k).1,(threePairs k).2} := by decide +kernel
  obtain ⟨k,hk⟩ := hc i j hij
  refine ⟨k,?_⟩
  rw [he]
  apply Finpartition.ext
  simp only [threePartition,Project.FourStatePartitions.pairPartition_parts,hk]

lemma threePartition_injective : Function.Injective threePartition := by
  have hinj : Function.Injective (fun k : Fin 6 =>
      insert {(threePairs k).1,(threePairs k).2}
        ((Finset.univ \ {(threePairs k).1,(threePairs k).2}).image (fun i => ({i} : Finset (Fin 4))))) := by
    decide +kernel
  intro i j hij
  apply hinj
  exact congrArg Finpartition.parts hij

lemma three_level_card : Fintype.card (Project.SourceMassHierarchy.AtLevel 2) = 6 := by
  let f : Fin 6 → Project.SourceMassHierarchy.AtLevel 2 := fun k => ⟨threePartition k,threePartition_card k⟩
  have hf : Function.Bijective f := by
    constructor
    · intro i j hij
      exact threePartition_injective (congrArg Subtype.val hij)
    · intro Q
      obtain ⟨k,hk⟩ := threePartition_complete Q.val Q.property
      exact ⟨k,Subtype.ext hk.symm⟩
  simpa using (Fintype.card_congr (Equiv.ofBijective f hf)).symm

def twoCostTable (c w ε δ : ℝ) : Fin 7 → ℝ :=
  ![oneAnchorCost c w ε δ,2*nearCost c w ε δ,2*farCost c w ε δ,
    anchorCost c ε+rareCost w δ,oneAnchorCost c w ε δ,
    twoAnchorCost c w ε δ,twoAnchorCost c w ε δ]

def threeCostTable (c w ε δ : ℝ) : Fin 6 → ℝ :=
  ![nearCost c w ε δ,nearCost c w ε δ,farCost c w ε δ,farCost c w ε δ,
    rareCost w δ,anchorCost c ε]

lemma threePartition_cost (c w ε δ : ℝ) (hc : 0 < c) (hw : 0 < w) (k : Fin 6) :
    Project.SourceMassHierarchy.distortion (weights c w) (posteriors ε δ) (threePartition k) =
      threeCostTable c w ε δ k := by
  unfold threePartition
  rw [Project.SourceMassHierarchy.distortion_pair_parts _ _ (weights_positive c w hc hw)
    _ (threePairs k).1 (threePairs k).2 (threePairs_distinct k)
    (Project.FourStatePartitions.pairPartition_parts _ _ _)]
  fin_cases k
  · exact pair_near_left c w ε δ hc hw
  · exact pair_near_right c w ε δ hc hw
  · exact pair_far_left c w ε δ hc hw
  · exact pair_far_right c w ε δ hc hw
  · exact pair_rare c w ε δ hc hw
  · exact pair_anchors c w ε δ hc hw

lemma twoPartition_cost (c w ε δ : ℝ) (hc : 0 < c) (hw : 0 < w) (k : Fin 7) :
    Project.SourceMassHierarchy.distortion (weights c w) (posteriors ε δ) (twoPartition k) =
      twoCostTable c w ε δ k := by
  rw [Project.SourceMassHierarchy.distortion_two_parts _ _ _ (twoPartition_card k)
    _ _ (twoPartition_parts k)]
  fin_cases k
  · change cellDistortion (weights c w) (posteriors ε δ) {0}+
      cellDistortion (weights c w) (posteriors ε δ) (Finset.univ \ {0}) = oneAnchorCost c w ε δ
    rw [show (Finset.univ \ {0} : Finset (Fin 4)) = {1,2,3} by decide,
      cellDistortion_singleton _ _ 0 (weights_positive c w hc hw),
      triple_one_anchor_right c w ε δ hc hw]
    ring
  · change cellDistortion (weights c w) (posteriors ε δ) {0,1}+
      cellDistortion (weights c w) (posteriors ε δ) (Finset.univ \ {0,1}) = 2*nearCost c w ε δ
    rw [show (Finset.univ \ {0,1} : Finset (Fin 4)) = {2,3} by decide,
      pair_near_left c w ε δ hc hw,
      pair_near_right c w ε δ hc hw]
    ring
  · change cellDistortion (weights c w) (posteriors ε δ) {0,2}+
      cellDistortion (weights c w) (posteriors ε δ) (Finset.univ \ {0,2}) = 2*farCost c w ε δ
    rw [show (Finset.univ \ {0,2} : Finset (Fin 4)) = {1,3} by decide,
      pair_far_left c w ε δ hc hw,
      pair_far_right c w ε δ hc hw]
    ring
  · change cellDistortion (weights c w) (posteriors ε δ) {0,3}+
      cellDistortion (weights c w) (posteriors ε δ) (Finset.univ \ {0,3}) = anchorCost c ε+rareCost w δ
    rw [show (Finset.univ \ {0,3} : Finset (Fin 4)) = {1,2} by decide,
      pair_anchors c w ε δ hc hw,
      pair_rare c w ε δ hc hw]
  · change cellDistortion (weights c w) (posteriors ε δ) {0,1,2}+
      cellDistortion (weights c w) (posteriors ε δ) (Finset.univ \ {0,1,2}) = oneAnchorCost c w ε δ
    rw [show (Finset.univ \ {0,1,2} : Finset (Fin 4)) = {3} by decide,
      triple_one_anchor_left c w ε δ hc hw,
      cellDistortion_singleton _ _ 3 (weights_positive c w hc hw)]
    ring
  · change cellDistortion (weights c w) (posteriors ε δ) {0,1,3}+
      cellDistortion (weights c w) (posteriors ε δ) (Finset.univ \ {0,1,3}) = twoAnchorCost c w ε δ
    rw [show (Finset.univ \ {0,1,3} : Finset (Fin 4)) = {2} by decide,
      triple_two_anchors_left c w ε δ hc hw,
      cellDistortion_singleton _ _ 2 (weights_positive c w hc hw)]
    ring
  · change cellDistortion (weights c w) (posteriors ε δ) {0,2,3}+
      cellDistortion (weights c w) (posteriors ε δ) (Finset.univ \ {0,2,3}) = twoAnchorCost c w ε δ
    rw [show (Finset.univ \ {0,2,3} : Finset (Fin 4)) = {1} by decide,
      triple_two_anchors_right c w ε δ hc hw,
      cellDistortion_singleton _ _ 1 (weights_positive c w hc hw)]
    ring

/-- Exact complete enumeration: seven distinct two-cell partitions and six
 distinct three-cell partitions, each with its explicit genuine KL cost. -/
theorem complete_partition_enumeration (c w ε δ : ℝ) (hc : 0 < c) (hw : 0 < w) :
    Fintype.card (Project.SourceMassHierarchy.AtLevel 1) = 7 ∧
    Fintype.card (Project.SourceMassHierarchy.AtLevel 2) = 6 ∧
    (∀ k : Fin 7, Project.SourceMassHierarchy.distortion (weights c w) (posteriors ε δ)
      (twoPartition k) = twoCostTable c w ε δ k) ∧
    (∀ Q : Partition, Q.parts.card = 2 → ∃! k, Q = twoPartition k) ∧
    (∀ k : Fin 6, Project.SourceMassHierarchy.distortion (weights c w) (posteriors ε δ)
      (threePartition k) = threeCostTable c w ε δ k) ∧
    (∀ Q : Partition, Q.parts.card = 3 → ∃! k, Q = threePartition k) := by
  refine ⟨two_level_card,three_level_card,twoPartition_cost c w ε δ hc hw,?_,
    threePartition_cost c w ε δ hc hw,?_⟩
  · intro Q hQ
    obtain ⟨k,hk⟩ := twoPartition_complete Q hQ
    exact ⟨k,hk,fun j hj => twoPartition_injective (hj.symm.trans hk)⟩
  · intro Q hQ
    obtain ⟨k,hk⟩ := threePartition_complete Q hQ
    exact ⟨k,hk,fun j hj => threePartition_injective (hj.symm.trans hk)⟩

end Project.RareSourcePartitions
