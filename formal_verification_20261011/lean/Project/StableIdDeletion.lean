import Project.GaugeTranslationSource
import Mathlib.Order.Fin.Basic

set_option autoImplicit false

namespace Project.StableIdDeletion
open Project.DuplicationConjugacy Project.GaugeTranslationBasic
open Project.GaugeTranslationAdam Project.GaugeTranslationSource

/-- Delete one physical position, pulling every unit-associated coordinate and
metadata field through the increasing survivor injection. Coordinates retain
parameters, both moments and age together. -/
def physicalDelete {d n : ℕ} (S : SourceState d (n+1)) (r : Fin (n+1)) :
    SourceState d n where
  core := {
    incoming := fun j i => S.core.incoming (r.succAbove j) i
    outgoing := fun j k => S.core.outgoing (r.succAbove j) k
    bias := S.core.bias
    clock := S.core.clock }
  ids := fun j => S.ids (r.succAbove j)
  born := fun j => S.born (r.succAbove j)
  nextId := S.nextId

theorem physicalDelete_incoming {d n : ℕ} (S : SourceState d (n+1))
    (r : Fin (n+1)) (j : Fin n) (i : Fin d ⊕ Unit) :
    (physicalDelete S r).core.incoming j i = S.core.incoming (r.succAbove j) i := rfl

theorem physicalDelete_outgoing {d n : ℕ} (S : SourceState d (n+1))
    (r : Fin (n+1)) (j : Fin n) (k : Fin 6) :
    (physicalDelete S r).core.outgoing j k = S.core.outgoing (r.succAbove j) k := rfl

theorem physicalDelete_bias {d n : ℕ} (S : SourceState d (n+1)) (r : Fin (n+1)) :
    (physicalDelete S r).core.bias = S.core.bias := rfl

theorem physicalDelete_clock {d n : ℕ} (S : SourceState d (n+1)) (r : Fin (n+1)) :
    (physicalDelete S r).core.clock = S.core.clock := rfl

theorem physicalDelete_metadata {d n : ℕ} (S : SourceState d (n+1)) (r : Fin (n+1)) :
    (physicalDelete S r).ids = S.ids ∘ r.succAbove ∧
    (physicalDelete S r).born = S.born ∘ r.succAbove ∧
    (physicalDelete S r).nextId = S.nextId := ⟨rfl, rfl, rfl⟩

/-- Survivor positions retain their original strict physical order. -/
theorem survivor_strict_order {n : ℕ} (r : Fin (n+1)) : StrictMono r.succAbove :=
  Fin.strictMono_succAbove r

theorem survivor_ne_removed {n : ℕ} (r : Fin (n+1)) (j : Fin n) :
    r.succAbove j ≠ r := Fin.succAbove_ne r j

theorem every_other_position_survives {n : ℕ} (r q : Fin (n+1)) (hq : q ≠ r) :
    ∃ j : Fin n, r.succAbove j = q := Fin.exists_succAbove_eq hq

theorem survivor_ids_injective {d n : ℕ} (S : SourceState d (n+1))
    (r : Fin (n+1)) (hs : Function.Injective S.ids) :
    Function.Injective (physicalDelete S r).ids :=
  hs.comp (Fin.strictMono_succAbove r).injective

theorem removed_id_absent {d n : ℕ} (S : SourceState d (n+1))
    (r : Fin (n+1)) (hs : Function.Injective S.ids) :
    S.ids r ∉ Set.range (physicalDelete S r).ids := by
  rintro ⟨j, hj⟩
  exact Fin.succAbove_ne r j (hs hj)

/-- The surviving ID set removes exactly the requested original stable ID. -/
theorem survivor_ids_exact {d n : ℕ} (S : SourceState d (n+1))
    (r : Fin (n+1)) (hs : Function.Injective S.ids) (id : ℕ) :
    id ∈ Set.range (physicalDelete S r).ids ↔ id ∈ Set.range S.ids ∧ id ≠ S.ids r := by
  constructor
  · rintro ⟨j, rfl⟩
    exact ⟨⟨r.succAbove j, rfl⟩, fun h => Fin.succAbove_ne r j (hs h)⟩
  · rintro ⟨⟨q, hq⟩, hne⟩
    have hqr : q ≠ r := by intro e; subst q; exact hne hq.symm
    obtain ⟨j, hj⟩ := every_other_position_survives r q hqr
    exact ⟨j, by change S.ids (r.succAbove j) = id; rw [hj, hq]⟩

theorem physicalDelete_variance {d n : ℕ} (S : SourceState d (n+1))
    (r : Fin (n+1)) (hs : NonnegativeVariance S.core) :
    NonnegativeVariance (physicalDelete S r).core :=
  ⟨fun j i => hs.1 (r.succAbove j) i,
   fun j k => hs.2.1 (r.succAbove j) k, hs.2.2⟩

theorem physicalDelete_ages {d n : ℕ} (S : SourceState d (n+1))
    (r : Fin (n+1)) (hs : ValidAges S.core) : ValidAges (physicalDelete S r).core :=
  ⟨fun j i => hs.1 (r.succAbove j) i,
   fun j k => hs.2.1 (r.succAbove j) k, hs.2.2⟩

theorem physicalDelete_natural_valid {d n : ℕ} (S : SourceState d (n+1))
    (r : Fin (n+1)) (hn : 0 < n) (hs : NaturalValid S) :
    NaturalValid (physicalDelete S r) := by
  rcases hs with ⟨hd, _, hv, ha, hids, hnext⟩
  exact ⟨hd, hn, physicalDelete_variance S r hv, physicalDelete_ages S r ha,
    survivor_ids_injective S r hids, fun j => hnext (r.succAbove j)⟩

theorem physicalDelete_source_valid {d n : ℕ} (S : SourceState d (n+1))
    (r : Fin (n+1)) (hn : 0 < n) (hs : SourceValid S) :
    SourceValid (physicalDelete S r) :=
  ⟨physicalDelete_natural_valid S r hn hs.1, hs.2.1, hs.2.2.1,
    fun j => hs.2.2.2 (r.succAbove j)⟩

/-- Full-state commutation follows from actual matching slices. -/
theorem physicalDelete_rowTranslate {d n : ℕ} (a : Fin (n+1) → ℝ)
    (S : SourceState d (n+1)) (r : Fin (n+1)) :
    physicalDelete (rowTranslate a S) r =
      rowTranslate (fun j => a (r.succAbove j)) (physicalDelete S r) := rfl

/-- The original stable ID determines a physical position. Validity supplies
uniqueness; membership supplies existence and does not renumber any ID. -/
noncomputable def locateId {d h : ℕ} (S : SourceState d h) (id : ℕ)
    (hid : id ∈ Set.range S.ids) : Fin h := Classical.choose hid

theorem locateId_spec {d h : ℕ} (S : SourceState d h) (id : ℕ)
    (hid : id ∈ Set.range S.ids) : S.ids (locateId S id hid) = id :=
  Classical.choose_spec hid

theorem locateId_unique {d h : ℕ} (S : SourceState d h) (id : ℕ)
    (hid : id ∈ Set.range S.ids) (hs : NaturalValid S)
    (r : Fin h) (hr : S.ids r = id) : locateId S id hid = r :=
  hs.2.2.2.2.1 ((locateId_spec S id hid).trans hr.symm)

theorem locateId_of_position {d h : ℕ} (S : SourceState d h)
    (hs : NaturalValid S) (r : Fin h) :
    locateId S (S.ids r) ⟨r, rfl⟩ = r := locateId_unique S (S.ids r) ⟨r,rfl⟩ hs r rfl

theorem locateId_rowTranslate {d h : ℕ} (a : Fin h → ℝ) (S : SourceState d h)
    (id : ℕ) (hid : id ∈ Set.range S.ids) :
    locateId (rowTranslate a S) id hid = locateId S id hid := rfl

noncomputable def deleteById {d n : ℕ} (S : SourceState d (n+1)) (id : ℕ)
    (hid : id ∈ Set.range S.ids) : SourceState d n :=
  physicalDelete S (locateId S id hid)

noncomputable def survivorTranslation {d n : ℕ} (S : SourceState d (n+1))
    (id : ℕ) (hid : id ∈ Set.range S.ids) (a : Fin (n+1) → ℝ) : Fin n → ℝ :=
  fun j => a ((locateId S id hid).succAbove j)

theorem deleteById_of_position {d n : ℕ} (S : SourceState d (n+1))
    (hs : NaturalValid S) (r : Fin (n+1)) :
    deleteById S (S.ids r) ⟨r, rfl⟩ = physicalDelete S r := by
  unfold deleteById
  rw [locateId_of_position S hs r]

theorem deleteById_natural_valid {d n : ℕ} (S : SourceState d (n+1))
    (id : ℕ) (hid : id ∈ Set.range S.ids) (hn : 0 < n) (hs : NaturalValid S) :
    NaturalValid (deleteById S id hid) :=
  physicalDelete_natural_valid S (locateId S id hid) hn hs

theorem deleteById_source_valid {d n : ℕ} (S : SourceState d (n+1))
    (id : ℕ) (hid : id ∈ Set.range S.ids) (hn : 0 < n) (hs : SourceValid S) :
    SourceValid (deleteById S id hid) :=
  physicalDelete_source_valid S (locateId S id hid) hn hs

theorem deleteById_removed_absent {d n : ℕ} (S : SourceState d (n+1))
    (id : ℕ) (hid : id ∈ Set.range S.ids) (hs : NaturalValid S) :
    id ∉ Set.range (deleteById S id hid).ids := by
  rintro ⟨j, hj⟩
  exact Fin.succAbove_ne (locateId S id hid) j
    (hs.2.2.2.2.1 (hj.trans (locateId_spec S id hid).symm))

theorem deleteById_rowTranslate {d n : ℕ} (a : Fin (n+1) → ℝ)
    (S : SourceState d (n+1)) (id : ℕ) (hid : id ∈ Set.range S.ids) :
    deleteById (rowTranslate a S) id hid =
      rowTranslate (survivorTranslation S id hid a) (deleteById S id hid) := rfl

theorem deleteById_survivor_alignment {d n : ℕ} (a : Fin (n+1) → ℝ)
    (S : SourceState d (n+1)) (id : ℕ) (hid : id ∈ Set.range S.ids) :
    (deleteById (rowTranslate a S) id hid).ids = (deleteById S id hid).ids ∧
    (deleteById (rowTranslate a S) id hid).born = (deleteById S id hid).born ∧
    StrictMono (locateId S id hid).succAbove :=
  ⟨rfl, rfl, survivor_strict_order (locateId S id hid)⟩

end Project.StableIdDeletion
