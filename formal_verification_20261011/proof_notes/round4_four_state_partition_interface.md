# Four-state combinatorics requested from root

Own `lean/Project/FourStatePartitions.lean`, importing `Project.GeneralLossCurvature` (and `Mathlib.Order.Partition.Finpartition` already transitive). Do not import `FiniteKLDistortion` or `SourceMassHierarchy`: keep the helper independent of active analytic files.

Namespace suggested `Project.FourStatePartitions`. Define `abbrev Partition := Project.GeneralLossCurvature.Partition (Fin 4)`. Existing hierarchy type is `Project.GeneralLossCurvature.CompleteHierarchy 4`, whose level j has j.val+1 cells and refinement is the usual `Finpartition` order (fine <= coarse).

Desired interfaces (names flexible, statements substantive):

1. `pairPartition (i j : Fin 4) (hij : i ≠ j) : Partition` is the actual partition merging exactly i,j. Prove its parts are `insert {i,j} ((Finset.univ \ {i,j}).image (fun k => {k}))`, its parts.card is 3, and every other part is a singleton. The displayed parts formula alone is sufficient for later distortion evaluation.
2. `pair_refines_iff (Q : Partition) (i j) (hij)`:
   `pairPartition i j hij ≤ Q ↔ Q.part i = Q.part j`.
3. `three_cells_are_pair (Q : Partition) (hQ : Q.parts.card = 3)`:
   `∃ (i j : Fin 4) (hij : i ≠ j), Q = pairPartition i j hij`.
4. `two_has_three_refinement (Q : Partition) (hQ : Q.parts.card = 2)`:
   `∃ R : Partition, R.parts.card = 3 ∧ R ≤ Q`.
5. `complete_from_middle (Q R : Partition) (hQ : Q.parts.card = 2) (hR : R.parts.card = 3) (href : R ≤ Q)`:
   `∃ H : Project.GeneralLossCurvature.CompleteHierarchy 4, H.val (1 : Fin 4) = Q ∧ H.val (2 : Fin 4) = R`.
6. `two_parts_eq (Q : Partition) (hQ : Q.parts.card = 2) (i j : Fin 4) (hcross : Q.part i ≠ Q.part j)`:
   `Q.parts = {Q.part i, Q.part j}` (standard disjointness/nonempty/member facts available from Finpartition).
7. `regroup_exists (Q : Partition) (hQ : Q.parts.card = 2) (i j : Fin 4) (hij : i ≠ j) (hcross : Q.part i ≠ Q.part j)`:
   with `S := Q.part i`, `T := Q.part j`, prove
   `∃ R : Partition, R.parts.card = 2 ∧ pairPartition i j hij ≤ R ∧
       (((S.erase i).Nonempty ∧ R.parts = {S.erase i, insert i T}) ∨
        (S.erase i = ∅ ∧ insert i T = Finset.univ))`.
   For the empty-remnant case choose any two-cell coarsening of the pair partition (e.g. pair versus its two-point complement). Analytic cost <= D(univ) will follow independently from KL aggregation, so no cost hypothesis belongs here.

No posterior or source-weight assumptions are needed in these statements. Orientation i,j by smaller source mass is done in SourceMassHierarchy. The helper must construct actual partitions, not assume existence/refinement/cell identities. Direct finite kernel checking is acceptable when it proves these universal finite statements, but existing Finpartition Fintype enumerates 2^16 potential parts sets, so a structural proof or the 256-function encoding is likely cheaper.

Current consumer definitions: `SourceMassHierarchy.distortion p P Q := sum S in Q.parts, FiniteKLDistortion.cellDistortion p P S`; `flatOptimum p P j` is the actual attained finite minimum over `GeneralLossCurvature.AtLevel 4 j`. Analytic module will prove singleton/empty zero and monotonicity under partition refinement.
