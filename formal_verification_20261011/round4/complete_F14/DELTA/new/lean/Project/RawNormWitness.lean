import Project.GaugeWitnessBasic

set_option autoImplicit false

namespace Project.RawNormWitness
open scoped BigOperators
open Project.DuplicationConjugacy Project.NeuralGradients
open Project.GaugeTranslationBasic Project.GaugeTranslationAdam
open Project.GaugeTranslationSource Project.GaugeWitnessBasic

noncomputable section

/-- The four parameter blocks, with every moment and coordinate age explicit. -/
theorem initial_blocks (i : Fin 5) (j : Fin 8) (k : Fin 6) :
    initial.core.incoming j (.inl i) = ⟨0,0,0,0⟩ ∧
    initial.core.incoming j (.inr ()) = ⟨1,0,0,0⟩ ∧
    initial.core.outgoing j k = ⟨coefficient j * q k,0,0,0⟩ ∧
    initial.core.bias k = ⟨0,0,0,0⟩ := ⟨rfl,rfl,rfl,rfl⟩

theorem shifted_blocks (i : Fin 5) (j : Fin 8) (k : Fin 6) :
    shifted.core.incoming j (.inl i) = ⟨0,0,0,0⟩ ∧
    shifted.core.incoming j (.inr ()) = ⟨1,0,0,0⟩ ∧
    shifted.core.outgoing j k = ⟨coefficient j * q k + shift j,0,0,0⟩ ∧
    shifted.core.bias k = ⟨0,0,0,0⟩ := ⟨rfl,rfl,rfl,rfl⟩

theorem initial_metadata : initial.core.clock = 0 ∧ initial.ids = Fin.val ∧
    initial.born = (fun _ => 0) ∧ initial.nextId = 8 := ⟨rfl,rfl,rfl,rfl⟩

theorem shifted_metadata : shifted.core.clock = 0 ∧ shifted.ids = initial.ids ∧
    shifted.born = initial.born ∧ shifted.nextId = initial.nextId := ⟨rfl,rfl,rfl,rfl⟩

theorem initial_sourceValid : SourceValid initial := by
  refine ⟨⟨by norm_num,by norm_num,?_,?_,?_,?_⟩,?_,?_,?_⟩
  · exact ⟨fun _ _ => le_rfl,fun _ _ => le_rfl,fun _ => le_rfl⟩
  · exact ⟨fun _ _ => le_rfl,fun _ _ => le_rfl,fun _ => le_rfl⟩
  · exact Fin.val_injective
  · exact fun j => j.isLt
  · norm_num [initial,int64Max]
  · norm_num [initial,int64Max]
  · intro j; norm_num [initial,int64Max]

theorem shifted_sourceValid : SourceValid shifted :=
  (rowTranslate_source_valid shift initial).mpr initial_sourceValid

/-- A finite normal binary64 format encoding, plus zero; no evaluation/refinement claim. -/
def Binary64Exact (x : ℝ) : Prop := x = 0 ∨ ∃ m e : ℤ,
  2^52 ≤ |m| ∧ |m| < 2^53 ∧ -1074 ≤ e ∧ e ≤ 971 ∧ x = (m : ℝ) * (2 : ℝ)^e

theorem binary64_small_integer (z : ℤ) (hz : -3 ≤ z ∧ z ≤ 3) : Binary64Exact (z : ℝ) := by
  rcases hz with ⟨hl,hu⟩
  interval_cases z
  · right; exact ⟨-6755399441055744,-51,by norm_num,by norm_num,by norm_num,by norm_num,by norm_num⟩
  · right; exact ⟨-4503599627370496,-51,by norm_num,by norm_num,by norm_num,by norm_num,by norm_num⟩
  · right; exact ⟨-4503599627370496,-52,by norm_num,by norm_num,by norm_num,by norm_num,by norm_num⟩
  · left; norm_num
  · right; exact ⟨4503599627370496,-52,by norm_num,by norm_num,by norm_num,by norm_num,by norm_num⟩
  · right; exact ⟨4503599627370496,-51,by norm_num,by norm_num,by norm_num,by norm_num,by norm_num⟩
  · right; exact ⟨6755399441055744,-51,by norm_num,by norm_num,by norm_num,by norm_num,by norm_num⟩

def CoordinateBinary64 (s : Coordinate) : Prop :=
  Binary64Exact s.parameter ∧ Binary64Exact s.first ∧ Binary64Exact s.second

theorem initial_binary64 :
    (∀ j a, CoordinateBinary64 (initial.core.incoming j a)) ∧
    (∀ j k, CoordinateBinary64 (initial.core.outgoing j k)) ∧
    (∀ k, CoordinateBinary64 (initial.core.bias k)) := by
  have hz : Binary64Exact (0 : ℝ) := Or.inl rfl
  have h1 : Binary64Exact (1 : ℝ) := by simpa using binary64_small_integer 1 (by norm_num)
  have hn1 : Binary64Exact (-1 : ℝ) := by simpa using binary64_small_integer (-1) (by norm_num)
  have h2 : Binary64Exact (2 : ℝ) := by simpa using binary64_small_integer 2 (by norm_num)
  have hn2 : Binary64Exact (-2 : ℝ) := by simpa using binary64_small_integer (-2) (by norm_num)
  have h3 : Binary64Exact (3 : ℝ) := by simpa using binary64_small_integer 3 (by norm_num)
  have hn3 : Binary64Exact (-3 : ℝ) := by simpa using binary64_small_integer (-3) (by norm_num)
  refine ⟨?_,?_,fun _ => ⟨hz,hz,hz⟩⟩
  · intro j a; cases a with
    | inl i => exact ⟨hz,hz,hz⟩
    | inr u => exact ⟨h1,hz,hz⟩
  · intro j k
    refine ⟨?_,hz,hz⟩
    fin_cases j <;> fin_cases k <;>
      norm_num [initial,initialCoordinate,coefficient,q] <;>
      assumption

theorem initial_int64_metadata :
    (∀ j, initial.ids j ≤ int64Max ∧ initial.born j ≤ int64Max) ∧
    initial.nextId ≤ int64Max ∧ initial.core.clock ≤ int64Max ∧
    (∀ j a, (initial.core.incoming j a).age ≤ int64Max) ∧
    (∀ j k, (initial.core.outgoing j k).age ≤ int64Max) ∧
    (∀ k, (initial.core.bias k).age ≤ int64Max) := by
  refine ⟨?_,by norm_num [initial,int64Max],by norm_num [initial,int64Max],?_,?_,?_⟩
  · intro j; constructor
    · have hj := j.isLt; change j.val ≤ int64Max; norm_num [int64Max]; omega
    · norm_num [initial,int64Max]
  · intro j a; norm_num [initial,initialCoordinate,int64Max]
  · intro j k; norm_num [initial,initialCoordinate,int64Max]
  · intro k; norm_num [initial,initialCoordinate,int64Max]

/-- Raw outgoing parameter norm, the source selector's score. -/
def rawSquaredNorm {d h : ℕ} (S : SourceState d h) (j : Fin h) : ℝ :=
  ∑ k, (S.core.outgoing j k).parameter^2

def eligible {d h : ℕ} (S : SourceState d h) (event : ℕ) : Finset (Fin h) :=
  Finset.univ.filter (fun j => 2 ≤ event - S.born j)

def normMinima {d h : ℕ} (S : SourceState d h) (event : ℕ) : Finset (Fin h) := by
  classical
  exact (eligible S event).filter (fun j => ∀ k ∈ eligible S event,
    rawSquaredNorm S j ≤ rawSquaredNorm S k)

theorem normMinima_nonempty {d h : ℕ} (S : SourceState d h) (event : ℕ)
    (he : (eligible S event).Nonempty) : (normMinima S event).Nonempty := by
  classical
  obtain ⟨j,hj,hm⟩ := Finset.exists_min_image (eligible S event) (rawSquaredNorm S) he
  exact ⟨j,Finset.mem_filter.mpr ⟨hj,hm⟩⟩

/-- First minimize the norm, then the stable ID among exactly tied minima. -/
def selector {d h : ℕ} (S : SourceState d h) (event : ℕ)
    (he : (eligible S event).Nonempty) : Fin h :=
  Classical.choose (Finset.exists_min_image (normMinima S event) S.ids
    (normMinima_nonempty S event he))

def LexSelected {d h : ℕ} (S : SourceState d h) (event : ℕ) (j : Fin h) : Prop :=
  j ∈ eligible S event ∧ ∀ k ∈ eligible S event,
    rawSquaredNorm S j < rawSquaredNorm S k ∨
      (rawSquaredNorm S j = rawSquaredNorm S k ∧ S.ids j ≤ S.ids k)

theorem selector_spec {d h : ℕ} (S : SourceState d h) (event : ℕ)
    (he : (eligible S event).Nonempty) : LexSelected S event (selector S event he) := by
  classical
  have hs := Classical.choose_spec (Finset.exists_min_image (normMinima S event) S.ids
    (normMinima_nonempty S event he))
  change selector S event he ∈ normMinima S event ∧
    (∀ k ∈ normMinima S event, S.ids (selector S event he) ≤ S.ids k) at hs
  have hm := Finset.mem_filter.mp hs.1
  refine ⟨hm.1,?_⟩
  intro k hk
  rcases (hm.2 k hk).lt_or_eq with hlt | heq
  · exact Or.inl hlt
  · refine Or.inr ⟨heq,hs.2 k ?_⟩
    exact Finset.mem_filter.mpr ⟨hk,fun l hl => heq ▸ hm.2 l hl⟩

theorem selector_of_strict_min {d h : ℕ} (S : SourceState d h) (event : ℕ)
    (he : (eligible S event).Nonempty) (j : Fin h) (hj : j ∈ eligible S event)
    (hm : ∀ k ∈ eligible S event, k ≠ j → rawSquaredNorm S j < rawSquaredNorm S k) :
    selector S event he = j := by
  have hs := selector_spec S event he
  by_contra hn
  have hlt := hm _ hs.1 hn
  rcases hs.2 j hj with h | h
  · exact (lt_asymm h hlt)
  · exact (ne_of_lt hlt) h.1.symm

theorem raw_norm_initial (j : Fin 8) : rawSquaredNorm initial j =
    if j = 0 then 2 else if j = 1 then 8 else 18 := by
  fin_cases j <;> simp only [rawSquaredNorm,Fin.sum_univ_succ] <;>
    norm_num [initial,initialCoordinate,coefficient,q]

theorem raw_norm_shifted (j : Fin 8) : rawSquaredNorm shifted j =
    if j = 0 then 26 else if j = 1 then 8 else 18 := by
  fin_cases j <;> norm_num [rawSquaredNorm,shifted,rowTranslate,translate,shiftCoordinate,
    initial,initialCoordinate,coefficient,q,shift,Fin.sum_univ_succ]

theorem eligible_initial : eligible initial 8 = Finset.univ := by
  ext j; simp [eligible,initial]

theorem eligible_shifted : eligible shifted 8 = Finset.univ := by
  ext j; simp [eligible,shifted,rowTranslate,initial]

theorem eligible_initial_nonempty : (eligible initial 8).Nonempty := by
  rw [eligible_initial]; exact Finset.univ_nonempty

theorem eligible_shifted_nonempty : (eligible shifted 8).Nonempty := by
  rw [eligible_shifted]; exact Finset.univ_nonempty

theorem selected_initial : selector initial 8 eligible_initial_nonempty = 0 := by
  apply selector_of_strict_min
  · rw [eligible_initial]; exact Finset.mem_univ _
  · intro k _ hk
    rw [raw_norm_initial,raw_norm_initial]
    simp only [ite_true, hk, ite_false]
    split_ifs <;> norm_num

theorem selected_shifted : selector shifted 8 eligible_shifted_nonempty = 1 := by
  apply selector_of_strict_min
  · rw [eligible_shifted]; exact Finset.mem_univ _
  · intro k _ hk
    rw [raw_norm_shifted,raw_norm_shifted]
    norm_num only
    by_cases h0 : k = 0
    · norm_num [h0]
    · norm_num [h0,hk]

theorem selected_stableIDs :
    initial.ids (selector initial 8 eligible_initial_nonempty) = 0 ∧
    shifted.ids (selector shifted 8 eligible_shifted_nonempty) = 1 := by
  rw [selected_initial,selected_shifted]; exact ⟨rfl,rfl⟩

/-- Exact frozen source END list; odd zero-based slot is a deletion opportunity. -/
def sourceEnds : List ℕ := [20,40,60,80,100,120]

def sourceDeletionSlot (epoch : ℕ) : Prop :=
  epoch ∈ sourceEnds ∧ sourceEnds.idxOf epoch % 2 = 1

theorem end40_deletion_slot : sourceEnds.idxOf 40 = 1 ∧ sourceDeletionSlot 40 ∧
    40 / 5 = (8 : ℕ) := by
  unfold sourceDeletionSlot sourceEnds
  decide

/-- Supplied event/epoch arithmetic is separate from the optimizer's zero clock. -/
theorem supplied_opportunity :
    (∀ j, 2 ≤ 8 - initial.born j) ∧ 4 < (8 : ℕ) ∧
    40 = 5 * (8 : ℕ) ∧ 40 % 5 = (0 : ℕ) ∧ 8 % 2 = (0 : ℕ) ∧
    initial.core.clock = 0 := by
  norm_num [initial]

theorem conditional_selector_change (admitted : Prop) (_h : admitted) :
    initial.ids (selector initial 8 eligible_initial_nonempty) = 0 ∧
    shifted.ids (selector shifted 8 eligible_shifted_nonempty) = 1 := selected_stableIDs

def classCenteredRow {d h : ℕ} (S : SourceState d h) (j : Fin h) (k : Fin 6) : ℝ :=
  (S.core.outgoing j k).parameter - (∑ l, (S.core.outgoing j l).parameter) / 6

def centeredContribution {d h : ℕ} (S : SourceState d h) (x : Fin d → ℝ)
    (j : Fin h) (k : Fin 6) : ℝ :=
  activation (augment x) (incomingParameters S.core j) * classCenteredRow S j k

theorem q_sum_zero : ∑ k, q k = 0 := by norm_num [q,Fin.sum_univ_succ]

theorem coefficient_positive (j : Fin 8) : 0 < coefficient j := by
  unfold coefficient; split_ifs <;> norm_num

theorem initial_activation (x : Fin 5 → ℝ) (j : Fin 8) :
    activation (augment x) (incomingParameters initial.core j) = tau := by
  simp [activation,preAct,augment,incomingParameters,initial,initialCoordinate,
    Fintype.sum_sum_type,tau]

theorem initial_centeredRow (j : Fin 8) (k : Fin 6) :
    classCenteredRow initial j k = coefficient j * q k := by
  simp only [classCenteredRow,initial,initialCoordinate,← Finset.mul_sum,q_sum_zero,
    mul_zero,zero_div,sub_zero]

theorem shifted_centeredRow (j : Fin 8) (k : Fin 6) :
    classCenteredRow shifted j k = coefficient j * q k := by
  simp only [classCenteredRow,shifted,rowTranslate,translate,shiftCoordinate,initial,
    initialCoordinate,Finset.sum_add_distrib,← Finset.mul_sum,q_sum_zero,mul_zero]
  simp

theorem initial_centeredContribution (x : Fin 5 → ℝ) (j : Fin 8) (k : Fin 6) :
    centeredContribution initial x j k = tau * coefficient j * q k := by
  rw [centeredContribution,initial_activation,initial_centeredRow]; ring

theorem shifted_centeredContribution (x : Fin 5 → ℝ) (j : Fin 8) (k : Fin 6) :
    centeredContribution shifted x j k = tau * coefficient j * q k := by
  unfold centeredContribution
  change activation (augment x) (incomingParameters initial.core j) * _ = _
  rw [initial_activation,shifted_centeredRow]; ring

theorem all_units_active_centered (x : Fin 5 → ℝ) (j : Fin 8) :
    (fun k => centeredContribution initial x j k) ≠ 0 ∧
    (fun k => centeredContribution shifted x j k) ≠ 0 := by
  have hp : 0 < tau * coefficient j := mul_pos tau_positive (coefficient_positive j)
  constructor <;> intro h
  · have hz := congrFun h 0
    rw [initial_centeredContribution] at hz
    simp only [q,ite_true,mul_one] at hz
    exact (ne_of_gt hp) hz
  · have hz := congrFun h 0
    rw [shifted_centeredContribution] at hz
    simp only [q,ite_true,mul_one] at hz
    exact (ne_of_gt hp) hz

end
end Project.RawNormWitness
