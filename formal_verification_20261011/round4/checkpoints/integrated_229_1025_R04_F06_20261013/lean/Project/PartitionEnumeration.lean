import Mathlib.Tactic
set_option autoImplicit false

/-! A partition of four labeled states is represented uniquely by mapping every
state to the least member of its cell. Idempotence and regressiveness encode this
normal form. Enumeration counts concern at-most capacities, exactly as in the pilot.
Completeness and uniqueness relative to arbitrary equivalence relations are proved
separately below before the arithmetic checks. -/
namespace Project.PartitionEnumeration
abbrev Encoding := Fin 4 → Fin 4

def valid (f : Encoding) : Bool := decide (∀ i, f i ≤ i ∧ f (f i) = f i)
def partitions : Finset Encoding := Finset.univ.filter fun f => valid f

def capacity (f : Encoding) : ℕ := (Finset.univ.image f).card

def refines (fine coarse : Encoding) : Bool :=
  decide (∀ i j, fine i = fine j → coarse i = coarse j)

def coarse : Finset Encoding := partitions.filter fun f => capacity f ≤ 2
def fine : Finset Encoding := partitions.filter fun f => capacity f ≤ 3
def hierarchies : Finset (Encoding × Encoding) :=
  (coarse ×ˢ fine).filter fun pair => refines pair.2 pair.1

noncomputable def canonicalRep (s : Setoid (Fin 4)) (i : Fin 4) : Fin 4 := by
  classical
  exact (Finset.univ.filter fun j => s.r i j).min'
    ⟨i, by simp⟩

theorem canonicalRep_related (s : Setoid (Fin 4)) (i : Fin 4) : s.r i (canonicalRep s i) := by
  classical
  exact (Finset.mem_filter.mp (Finset.min'_mem _ _)).2

theorem canonicalRep_le (s : Setoid (Fin 4)) (i : Fin 4) : canonicalRep s i ≤ i := by
  classical
  exact Finset.min'_le _ _ (by simp)

theorem canonicalRep_eq_of_related (s : Setoid (Fin 4)) (i j : Fin 4) (h : s.r i j) :
    canonicalRep s i = canonicalRep s j := by
  classical
  have he : (Finset.univ.filter fun k => s.r i k) = (Finset.univ.filter fun k => s.r j k) := by
    ext k
    simp only [Finset.mem_filter, Finset.mem_univ, true_and]
    exact ⟨fun hk => s.trans (s.symm h) hk, fun hk => s.trans h hk⟩
  unfold canonicalRep
  simp only [he]

theorem canonicalRep_fibers (s : Setoid (Fin 4)) (i j : Fin 4) :
    canonicalRep s i = canonicalRep s j ↔ s.r i j := by
  constructor
  · intro h
    have hi := canonicalRep_related s i
    have hj := canonicalRep_related s j
    rw [h] at hi
    exact s.trans hi (s.symm hj)
  · exact canonicalRep_eq_of_related s i j

/-- Every partition (equivalence relation) occurs in the enumerated normal forms.
This is a semantic completeness argument, separate from the computed counts. -/
theorem encoding_complete (s : Setoid (Fin 4)) :
    ∃ f ∈ partitions, ∀ i j, f i = f j ↔ s.r i j := by
  classical
  refine ⟨canonicalRep s, ?_, canonicalRep_fibers s⟩
  have hf : ∀ i, canonicalRep s i ≤ i ∧ canonicalRep s (canonicalRep s i) = canonicalRep s i := by
    intro i
    exact ⟨canonicalRep_le s i, (canonicalRep_eq_of_related s i (canonicalRep s i)
      (canonicalRep_related s i)).symm⟩
  simp [partitions, valid, hf]

/-- Two valid normal forms representing the same partition are identical. -/
theorem encoding_unique (f g : Encoding) (hf : ∀ i, f i ≤ i ∧ f (f i) = f i)
    (hg : ∀ i, g i ≤ i ∧ g (g i) = g i)
    (h : ∀ i j, f i = f j ↔ g i = g j) : f = g := by
  funext i
  have hgf : g (f i) = g i := (h (f i) i).mp (hf i).2
  have hfg : f (g i) = f i := (h (g i) i).mpr (hg i).2
  have h1 := (hf (g i)).1
  have h2 := (hg (f i)).1
  rw [hfg] at h1
  rw [hgf] at h2
  exact le_antisymm h1 h2

set_option maxRecDepth 100000 in
set_option maxHeartbeats 2000000 in
theorem partition_count : partitions.card = 15 := by decide +kernel
set_option maxRecDepth 100000 in
set_option maxHeartbeats 2000000 in
theorem coarse_count : coarse.card = 8 := by decide +kernel
set_option maxRecDepth 100000 in
set_option maxHeartbeats 2000000 in
theorem fine_count : fine.card = 14 := by decide +kernel
set_option maxRecDepth 100000 in
set_option maxHeartbeats 4000000 in
theorem hierarchy_count : hierarchies.card = 39 := by decide +kernel

end Project.PartitionEnumeration
