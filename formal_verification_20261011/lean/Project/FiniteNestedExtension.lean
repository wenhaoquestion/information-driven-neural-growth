import Project.FourStatePartitions

set_option autoImplicit false

namespace Project.FiniteNestedExtension
open scoped BigOperators
open Finset Project.FourStatePartitions

/-- The actual nonempty fibers of a function, including unused output labels. -/
noncomputable def functionPartition {k : ℕ} (f : Fin 4 → Fin k) : Partition := by
  classical
  let fiber : Fin k → Finset (Fin 4) := fun z => Finset.univ.filter (fun i => f i = z)
  let ps := (Finset.univ.image fiber).erase ∅
  refine Finpartition.ofExistsUnique ps (fun _ _ => Finset.subset_univ _) ?_ ?_
  · intro x _
    have hx : x ∈ fiber (f x) := by simp [fiber]
    have hn : fiber (f x) ≠ ∅ := Finset.nonempty_iff_ne_empty.mp ⟨x,hx⟩
    refine ⟨fiber (f x), ⟨?_,hx⟩, ?_⟩
    · exact Finset.mem_erase.mpr ⟨hn, Finset.mem_image.mpr ⟨f x, Finset.mem_univ _, rfl⟩⟩
    · intro s hs
      obtain ⟨z, _, rfl⟩ := Finset.mem_image.mp (Finset.mem_erase.mp hs.1).2
      have hz : f x = z := by simpa [fiber] using hs.2
      rw [← hz]
  · exact Finset.notMem_erase _ _

theorem functionPartition_parts {k : ℕ} (f : Fin 4 → Fin k) :
    (functionPartition f).parts =
      (Finset.univ.image (fun z => Finset.univ.filter (fun i => f i=z))).erase ∅ := rfl

theorem functionPartition_card_le {k : ℕ} (f : Fin 4 → Fin k) :
    (functionPartition f).parts.card ≤ k := by
  classical
  rw [functionPartition_parts]
  calc
    _ ≤ (Finset.univ.image (fun z => Finset.univ.filter (fun i => f i=z))).card :=
      Finset.card_erase_le
    _ ≤ (Finset.univ : Finset (Fin k)).card := Finset.card_image_le
    _ = k := by simp

theorem functionPartition_part {k : ℕ} (f : Fin 4 → Fin k) (i : Fin 4) :
    (functionPartition f).part i = Finset.univ.filter (fun j => f j=f i) := by
  classical
  apply Finpartition.part_eq_of_mem
  · rw [functionPartition_parts]
    apply Finset.mem_erase.mpr
    refine ⟨?_, Finset.mem_image.mpr ⟨f i, Finset.mem_univ _, rfl⟩⟩
    exact Finset.nonempty_iff_ne_empty.mp ⟨i, by simp⟩
  · simp

theorem functionPartition_comp_refines {k l : ℕ} (f : Fin 4 → Fin k) (g : Fin k → Fin l) :
    functionPartition f ≤ functionPartition (g ∘ f) := by
  classical
  intro s hs
  have hnonempty := (functionPartition f).nonempty_of_mem_parts hs
  obtain ⟨i, hi⟩ := hnonempty
  have hs' : s = (functionPartition f).part i :=
    ((functionPartition f).part_eq_of_mem hs hi).symm
  refine ⟨(functionPartition (g ∘ f)).part i,
    (functionPartition (g ∘ f)).part_mem.mpr (Finset.mem_univ _), ?_⟩
  rw [hs', functionPartition_part, functionPartition_part]
  intro j hj
  have hji : f j=f i := by simpa using hj
  simp [hji]

/-- Every three-cell pair partition coarsens to an actual two-cell partition. -/
theorem pair_has_two_coarsening (i j : Fin 4) (hij : i ≠ j) :
    ∃ P : Partition, P.parts.card = 2 ∧ pairPartition i j hij ≤ P := by
  classical
  have hp : ({i,j} : Finset (Fin 4)).Nonempty := by simp
  have hpc : (Finset.univ \ ({i,j} : Finset (Fin 4))).Nonempty := by
    apply Finset.card_pos.mp
    rw [Finset.card_sdiff_of_subset (Finset.subset_univ _)]
    simp [hij]
  let P := cutPartition {i,j} hp hpc
  have hi : P.part i = {i,j} := P.part_eq_of_mem
    (by simp [P, cutPartition_parts]) (by simp)
  have hj : P.part j = {i,j} := P.part_eq_of_mem
    (by simp [P, cutPartition_parts]) (by simp)
  exact ⟨P, cutPartition_card _ _ _, (pair_refines_iff P i j hij).mpr (hi.trans hj.symm)⟩

/-- Actual at-most-two/at-most-three nested partitions extend to one legal
complete four-level hierarchy. No surjectivity or exact cardinality is assumed. -/
theorem extend_nested_budgets (P Q : Partition) (href : Q ≤ P)
    (hP : P.parts.card ≤ 2) (hQ : Q.parts.card ≤ 3) :
    ∃ H : Project.GeneralLossCurvature.CompleteHierarchy 4,
      H.val 1 ≤ P ∧ H.val 2 ≤ Q := by
  classical
  obtain ⟨i,j,hij,hsame⟩ := exists_same_part Q (by omega)
  let R := pairPartition i j hij
  have hR : R.parts.card = 3 := pairPartition_card i j hij
  have hRQ : R ≤ Q := (pair_refines_iff Q i j hij).mpr hsame
  by_cases htwo : P.parts.card = 2
  · obtain ⟨H,hH1,hH2⟩ := complete_from_middle P R htwo hR (hRQ.trans href)
    exact ⟨H, hH1.le, hH2 ▸ hRQ⟩
  · have hpos : 0 < P.parts.card := Finset.card_pos.mpr (P.parts_nonempty (by decide))
    have htop : P = ⊤ := eq_of_refines_card P ⊤ le_top (by rw [top_card]; omega)
    obtain ⟨S,hS,hRS⟩ := pair_has_two_coarsening i j hij
    obtain ⟨H,_hH1,hH2⟩ := complete_from_middle S R hS hR hRS
    refine ⟨H, ?_, ?_⟩
    · rw [htop]
      exact le_top
    · rw [hH2]
      exact hRQ

/-- Instantiation for every finite function table, including empty output fibers. -/
theorem function_table_extension (f : Fin 4 → Fin 3) (g : Fin 3 → Fin 2) :
    ∃ H : Project.GeneralLossCurvature.CompleteHierarchy 4,
      H.val 1 ≤ functionPartition (g ∘ f) ∧ H.val 2 ≤ functionPartition f :=
  extend_nested_budgets _ _ (functionPartition_comp_refines f g)
    (functionPartition_card_le (g ∘ f)) (functionPartition_card_le f)

end Project.FiniteNestedExtension
