import Project.GeneralLossCurvature

set_option autoImplicit false

namespace Project.FourStatePartitions
open scoped BigOperators
open Finset

abbrev Partition := Project.GeneralLossCurvature.Partition (Fin 4)

/-- The actual three-cell partition with one specified two-point cell. -/
noncomputable def pairPartition (i j : Fin 4) (_hij : i ≠ j) : Partition := by
  classical
  let ps : Finset (Finset (Fin 4)) :=
    insert {i, j} ((Finset.univ \ {i, j}).image fun k => {k})
  refine Finpartition.ofExistsUnique ps (fun _ _ => Finset.subset_univ _) ?_ ?_
  · intro x _
    by_cases hx : x ∈ ({i, j} : Finset (Fin 4))
    · refine ⟨{i, j}, ⟨by simp [ps], hx⟩, ?_⟩
      intro s hs
      have hxs := hs.2
      rcases Finset.mem_insert.mp hs.1 with rfl | hs
      · rfl
      · obtain ⟨k, hk, rfl⟩ := Finset.mem_image.mp hs
        have hxk : x = k := Finset.mem_singleton.mp hxs
        subst x
        exact False.elim ((Finset.mem_sdiff.mp hk).2 hx)
    · refine ⟨{x}, ⟨?_, by simp⟩, ?_⟩
      · simp only [ps, Finset.mem_insert, Finset.mem_image]
        exact Or.inr ⟨x, Finset.mem_sdiff.mpr ⟨Finset.mem_univ _, hx⟩, rfl⟩
      · intro s hs
        have hxs := hs.2
        rcases Finset.mem_insert.mp hs.1 with rfl | hs
        · exact False.elim (hx hxs)
        · obtain ⟨k, _, rfl⟩ := Finset.mem_image.mp hs
          simpa using congrArg (fun a : Fin 4 => ({a} : Finset (Fin 4)))
            (Finset.mem_singleton.mp hxs).symm
  · simp only [ps, Finset.mem_insert, Finset.mem_image]
    rintro (h | ⟨k, _, hk⟩)
    · have : i ∈ (∅ : Finset (Fin 4)) := by rw [h]; simp
      simp at this
    · have := congrArg Finset.card hk
      simp at this

theorem pairPartition_parts (i j : Fin 4) (hij : i ≠ j) :
    (pairPartition i j hij).parts =
      insert {i,j} ((Finset.univ \ {i,j}).image fun k => {k}) := rfl

theorem pairPartition_card (i j : Fin 4) (hij : i ≠ j) :
    (pairPartition i j hij).parts.card = 3 := by
  classical
  rw [pairPartition_parts]
  have hp : ({i,j} : Finset (Fin 4)).card = 2 := by simp [hij]
  have hn : ({i,j} : Finset (Fin 4)) ∉
      ((Finset.univ \ {i,j}).image fun k => {k}) := by
    intro hm
    obtain ⟨k, _, hk⟩ := Finset.mem_image.mp hm
    have := congrArg Finset.card hk
    simp [hp] at this
  rw [Finset.card_insert_of_notMem hn, Finset.card_image_of_injective]
  · rw [Finset.card_sdiff_of_subset (Finset.subset_univ _)]
    simp [hp]
  · exact Finset.singleton_injective

theorem pair_refines_iff (Q : Partition) (i j : Fin 4) (hij : i ≠ j) :
    pairPartition i j hij ≤ Q ↔ Q.part i = Q.part j := by
  classical
  constructor
  · intro h
    obtain ⟨s, hs, hsub⟩ := h (b := ({i,j} : Finset (Fin 4))) (by rw [pairPartition_parts]; simp)
    exact (Q.part_eq_of_mem hs (hsub (by simp))).trans
      (Q.part_eq_of_mem hs (hsub (by simp))).symm
  · intro heq s hs
    rw [pairPartition_parts] at hs
    rcases Finset.mem_insert.mp hs with rfl | hs
    · refine ⟨Q.part i, Q.part_mem.mpr (Finset.mem_univ _), ?_⟩
      intro k hk
      simp only [Finset.mem_insert, Finset.mem_singleton] at hk
      rcases hk with rfl | rfl
      · exact Q.mem_part (Finset.mem_univ _)
      · rw [heq]; exact Q.mem_part (Finset.mem_univ _)
    · obtain ⟨k, _, rfl⟩ := Finset.mem_image.mp hs
      exact ⟨Q.part k, Q.part_mem.mpr (Finset.mem_univ _),
        Finset.singleton_subset_iff.mpr (Q.mem_part (Finset.mem_univ _))⟩

/-- A strict refinement strictly increases cell count. This proof constructs
its map of cells and uses finiteness, not an enumeration of all partitions. -/
theorem eq_of_refines_card (P Q : Partition) (href : P ≤ Q)
    (hcard : P.parts.card = Q.parts.card) : P = Q := by
  classical
  have hex (s : P.parts) : ∃ t : Q.parts, s.val ⊆ t.val := by
    obtain ⟨t, ht, hst⟩ := href s.property
    exact ⟨⟨t, ht⟩, hst⟩
  let f : P.parts → Q.parts := fun s => Classical.choose (hex s)
  have hsub (s : P.parts) : s.val ⊆ (f s).val := Classical.choose_spec (hex s)
  have hsurj : Function.Surjective f := by
    intro t
    obtain ⟨x, hx⟩ := Q.nonempty_of_mem_parts t.property
    let s : P.parts := ⟨P.part x, P.part_mem.mpr (Finset.mem_univ _)⟩
    refine ⟨s, Subtype.ext ?_⟩
    exact Q.eq_of_mem_parts (f s).property t.property
      (hsub s (P.mem_part (Finset.mem_univ _))) hx
  have hc : Fintype.card P.parts = Fintype.card Q.parts := by simpa using hcard
  have hinj : Function.Injective f :=
    (Finite.injective_iff_surjective_of_equiv (Fintype.equivOfCardEq hc)).mpr hsurj
  apply le_antisymm href
  intro t ht
  obtain ⟨s, hs⟩ := hsurj ⟨t, ht⟩
  refine ⟨s.val, s.property, ?_⟩
  intro x hx
  let sx : P.parts := ⟨P.part x, P.part_mem.mpr (Finset.mem_univ _)⟩
  have hfx : f sx = ⟨t, ht⟩ := Subtype.ext
    (Q.eq_of_mem_parts (f sx).property ht
      (hsub sx (P.mem_part (Finset.mem_univ _))) hx)
  have hxs : sx = s := hinj (hfx.trans hs.symm)
  have hmem : x ∈ sx.val := P.mem_part (Finset.mem_univ _)
  rwa [hxs] at hmem

theorem exists_same_part (Q : Partition) (hQ : Q.parts.card < 4) :
    ∃ i j : Fin 4, i ≠ j ∧ Q.part i = Q.part j := by
  classical
  have hlarge : ∃ s ∈ Q.parts, 1 < s.card := by
    by_contra! hn
    have hh := Finset.sum_le_sum hn
    have hsum := Q.sum_card_parts
    simp only [Finset.card_univ, Fintype.card_fin] at hsum
    have hsum' : (∑ s ∈ Q.parts, s.card) ≤ Q.parts.card := by simpa using hh
    omega
  obtain ⟨s, hs, hsize⟩ := hlarge
  obtain ⟨i, hi, j, hj, hij⟩ := Finset.one_lt_card.mp hsize
  exact ⟨i, j, hij, (Q.part_eq_of_mem hs hi).trans (Q.part_eq_of_mem hs hj).symm⟩

theorem three_cells_are_pair (Q : Partition) (hQ : Q.parts.card = 3) :
    ∃ (i j : Fin 4) (hij : i ≠ j), Q = pairPartition i j hij := by
  obtain ⟨i, j, hij, hs⟩ := exists_same_part Q (by omega)
  exact ⟨i, j, hij, (eq_of_refines_card (pairPartition i j hij) Q
    ((pair_refines_iff Q i j hij).mpr hs) ((pairPartition_card i j hij).trans hQ.symm)).symm⟩

theorem two_has_three_refinement (Q : Partition) (hQ : Q.parts.card = 2) :
    ∃ R : Partition, R.parts.card = 3 ∧ R ≤ Q := by
  obtain ⟨i, j, hij, hs⟩ := exists_same_part Q (by omega)
  exact ⟨pairPartition i j hij, pairPartition_card i j hij,
    (pair_refines_iff Q i j hij).mpr hs⟩

theorem top_card : (⊤ : Partition).parts.card = 1 := by
  classical
  apply le_antisymm
  · exact Finset.card_le_one.mpr (Finpartition.parts_top_subsingleton _)
  · exact Nat.succ_le_iff.mpr (Finset.card_pos.mpr
      ((⊤ : Partition).parts_nonempty (by decide)))

theorem complete_from_middle (Q R : Partition)
    (hQ : Q.parts.card = 2) (hR : R.parts.card = 3) (href : R ≤ Q) :
    ∃ H : Project.GeneralLossCurvature.CompleteHierarchy 4,
      H.val (1 : Fin 4) = Q ∧ H.val (2 : Fin 4) = R := by
  classical
  let H : Fin 4 → Partition := ![⊤, Q, R, ⊥]
  have hH : Project.GeneralLossCurvature.IsCompleteHierarchy H := by
    constructor
    · intro j
      fin_cases j <;> simp [H, top_card, hQ, hR]
    · intro i j hij
      fin_cases i <;> fin_cases j <;> simp_all [H]
  exact ⟨⟨H, hH⟩, rfl, rfl⟩

theorem two_parts_eq (Q : Partition) (hQ : Q.parts.card = 2)
    (i j : Fin 4) (hcross : Q.part i ≠ Q.part j) :
    Q.parts = {Q.part i, Q.part j} := by
  classical
  symm
  apply Finset.eq_of_subset_of_card_le
  · simp only [Finset.insert_subset_iff, Finset.singleton_subset_iff]
    exact ⟨Q.part_mem.mpr (Finset.mem_univ _), Q.part_mem.mpr (Finset.mem_univ _)⟩
  · simp [hQ, hcross]

/-- A nontrivial bipartition given by one cell and its complement. -/
noncomputable def cutPartition (S : Finset (Fin 4)) (hS : S.Nonempty)
    (hSc : (Finset.univ \ S).Nonempty) : Partition := by
  classical
  refine Finpartition.ofExistsUnique {S, Finset.univ \ S}
    (fun _ _ => Finset.subset_univ _) ?_ ?_
  · intro x _
    by_cases hx : x ∈ S
    · refine ⟨S, ⟨by simp, hx⟩, ?_⟩
      intro t ht
      have hcases : t = S ∨ t = Finset.univ \ S := by simpa using ht.1
      rcases hcases with rfl | rfl
      · rfl
      · exact False.elim ((Finset.mem_sdiff.mp ht.2).2 hx)
    · refine ⟨Finset.univ \ S, ⟨by simp, by simp [hx]⟩, ?_⟩
      intro t ht
      have hcases : t = S ∨ t = Finset.univ \ S := by simpa using ht.1
      rcases hcases with rfl | rfl
      · exact False.elim (hx ht.2)
      · rfl
  · simp only [Finset.mem_insert, Finset.mem_singleton]
    rintro (h | h)
    · exact (Finset.nonempty_iff_ne_empty.mp hS) h.symm
    · exact (Finset.nonempty_iff_ne_empty.mp hSc) h.symm

theorem cutPartition_parts (S : Finset (Fin 4)) (hS : S.Nonempty)
    (hSc : (Finset.univ \ S).Nonempty) :
    (cutPartition S hS hSc).parts = {S, Finset.univ \ S} := rfl

theorem cutPartition_card (S : Finset (Fin 4)) (hS : S.Nonempty)
    (hSc : (Finset.univ \ S).Nonempty) :
    (cutPartition S hS hSc).parts.card = 2 := by
  classical
  have hne : S ≠ Finset.univ \ S := by
    intro heq
    obtain ⟨x, hx⟩ := hS
    have hx' := hx
    rw [heq] at hx'
    exact (Finset.mem_sdiff.mp hx').2 hx
  simp [cutPartition_parts, hne]

theorem regroup_exists (Q : Partition) (hQ : Q.parts.card = 2)
    (i j : Fin 4) (hij : i ≠ j) (hcross : Q.part i ≠ Q.part j) :
    let S := Q.part i
    let T := Q.part j
    ∃ R : Partition, R.parts.card = 2 ∧ pairPartition i j hij ≤ R ∧
      (((S.erase i).Nonempty ∧ R.parts = {S.erase i, insert i T}) ∨
       (S.erase i = ∅ ∧ insert i T = Finset.univ)) := by
  classical
  let S := Q.part i
  let T := Q.part j
  have hi : i ∈ S := Q.mem_part (Finset.mem_univ _)
  have hj : j ∈ T := Q.mem_part (Finset.mem_univ _)
  have hparts := two_parts_eq Q hQ i j hcross
  have hcover : S ∪ T = Finset.univ := by
    have hh := Q.biUnion_parts
    rw [hparts] at hh
    simpa [S, T] using hh
  have hdis : Disjoint S T := Q.disjoint
    (Q.part_mem.mpr (Finset.mem_univ _)) (Q.part_mem.mpr (Finset.mem_univ _)) hcross
  have hinT : i ∉ T := fun hit => Finset.disjoint_left.mp hdis hi hit
  have hcomp : Finset.univ \ S.erase i = insert i T := by
    ext x
    have hxin : x ∈ S ∨ x ∈ T := by
      have : x ∈ S ∪ T := by rw [hcover]; simp
      exact Finset.mem_union.mp this
    have hn : ¬(x ∈ S ∧ x ∈ T) := fun h => Finset.disjoint_left.mp hdis h.1 h.2
    simp only [Finset.mem_sdiff, Finset.mem_univ, Finset.mem_erase,
      Finset.mem_insert, true_and]
    aesop
  by_cases hempty : S.erase i = ∅
  · have hfull : insert i T = Finset.univ := by rw [← hcomp, hempty]; simp
    have hp : ({i,j} : Finset (Fin 4)).Nonempty := by simp
    have hpc : (Finset.univ \ ({i,j} : Finset (Fin 4))).Nonempty := by
      apply Finset.card_pos.mp
      rw [Finset.card_sdiff_of_subset (Finset.subset_univ _)]
      simp [hij]
    let R := cutPartition {i,j} hp hpc
    have hir : R.part i = {i,j} := R.part_eq_of_mem
      (by simp [R, cutPartition_parts]) (by simp)
    have hjr : R.part j = {i,j} := R.part_eq_of_mem
      (by simp [R, cutPartition_parts]) (by simp)
    exact ⟨R, cutPartition_card _ _ _, (pair_refines_iff R i j hij).mpr
      (hir.trans hjr.symm), Or.inr ⟨hempty, hfull⟩⟩
  · have hs : (S.erase i).Nonempty := Finset.nonempty_iff_ne_empty.mpr hempty
    have hsc : (Finset.univ \ S.erase i).Nonempty := by rw [hcomp]; simp
    let R := cutPartition (S.erase i) hs hsc
    have hRparts : R.parts = {S.erase i, insert i T} := by
      rw [cutPartition_parts, hcomp]
    have hir : R.part i = insert i T := R.part_eq_of_mem
      (by rw [hRparts]; simp) (by simp)
    have hjr : R.part j = insert i T := R.part_eq_of_mem
      (by rw [hRparts]; simp) (by simp [hj])
    exact ⟨R, cutPartition_card _ _ _, (pair_refines_iff R i j hij).mpr
      (hir.trans hjr.symm), Or.inl ⟨hs, hRparts⟩⟩

end Project.FourStatePartitions
