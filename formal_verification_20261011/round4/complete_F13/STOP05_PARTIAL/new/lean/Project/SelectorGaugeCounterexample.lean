import Project.RawNormWitness
import Project.SixClassWitnessCE

set_option autoImplicit false

namespace Project.SelectorGaugeCounterexample
open Project.DuplicationConjugacy Project.GaugeTranslationSource
open Project.StableIdDeletion Project.DeletionEndpoints Project.DeletionSource
open Project.GaugeWitnessBasic Project.RawNormWitness

noncomputable section

/-- Original stable IDs coincide with the explicit row labels, without renumbering. -/
def witnessId (r : Fin 8) : OriginalId initial := ⟨initial.ids r, ⟨r, rfl⟩⟩

theorem witnessId_value (r : Fin 8) : (witnessId r).val = r.val := rfl

theorem stable_delete_at (r : Fin 8) :
    deleteById initial (witnessId r).val (witnessId r).property = physicalDelete initial r :=
  deleteById_of_position initial initial_sourceValid.1 r

theorem stable_immediate_rows (E : SourceBatch 5) (r : Fin 8) :
    stableImmediateRows initial E (witnessId r) = immediateRows initial E r := by
  funext i
  unfold stableImmediateRows immediateRows
  rw [stable_delete_at]

theorem stable_immediate_means (E : SourceBatch 5) (r : Fin 8) :
    stableImmediateMeans initial E (witnessId r) = immediateMeans initial E r := by
  unfold stableImmediateMeans immediateMeans
  rw [stable_immediate_rows]

theorem stable_immediate_formula (n : ℕ) (hn : 0 < n) (r : Fin 8) :
    stableImmediateMeans initial (repeatedEvaluation n hn) (witnessId r) =
      SixClassWitnessCE.f ((21 - coefficient r) * tau) - SixClassWitnessCE.f (21 * tau) := by
  rw [stable_immediate_means]
  exact SixClassWitnessCE.immediate_means_formula n hn r

theorem stable_immediate_strict (n : ℕ) (hn : 0 < n) :
    0 < stableImmediateMeans initial (repeatedEvaluation n hn) (witnessId 0) ∧
    stableImmediateMeans initial (repeatedEvaluation n hn) (witnessId 0) <
      stableImmediateMeans initial (repeatedEvaluation n hn) (witnessId 1) := by
  simp only [stable_immediate_means]
  exact ⟨SixClassWitnessCE.immediate_means_positive n hn 0,
    SixClassWitnessCE.immediate_means_strict n hn⟩

theorem stable_all_immediate_positive (n : ℕ) (hn : 0 < n) (r : Fin 8) :
    0 < stableImmediateMeans initial (repeatedEvaluation n hn) (witnessId r) := by
  rw [stable_immediate_means]
  exact SixClassWitnessCE.immediate_means_positive n hn r

/-- Every fixed original ID retains its complete row vectors and means under translation. -/
theorem fixed_id_endpoints (B : ℕ → SourceBatch 5) (K : ℕ) (E : SourceBatch 5) :
    EndpointInvariance shift B initial K E :=
  (dg2_finite_natural shift B initial (by decide) initial_sourceValid.1 K E).1

/-- All source counters are valid throughout every admitted finite horizon, for every ID. -/
theorem fixed_id_source_prefix (B : ℕ → SourceBatch 5) (K : ℕ) (hK : K ≤ int64Max)
    (E : SourceBatch 5) : ∀ t ≤ K,
    EndpointInvariance shift B initial t E ∧
    (∀ j : OriginalId initial,
      SourceValid (deleteById initial j.val j.property) ∧
      SourceValid (fullContinuation B initial t) ∧ SourceValid (recoveredById B initial j t)) ∧
    (∀ j : OriginalId initial,
      SourceValid (deleteById shifted j.val j.property) ∧
      SourceValid (fullContinuation B shifted t) ∧ SourceValid (recoveredById B shifted j t)) := by
  exact dg2_finite_source shift B initial (by decide) initial_sourceValid K (by simpa [initial] using hK) E

/-- Selection changes which unequal immediate effect is selected, although each ID's effect
is unchanged. The statement deliberately makes no recovered-effect ordering assertion. -/
theorem selected_immediate_strict :
    stableImmediateMeans initial evaluation
        (witnessId (selector initial 8 eligible_initial_nonempty)) <
      stableImmediateMeans shifted evaluation
        (witnessId (selector shifted 8 eligible_shifted_nonempty)) := by
  rw [selected_initial, selected_shifted]
  change stableImmediateMeans initial evaluation (witnessId 0) <
    stableImmediateMeans (rowTranslate shift initial) evaluation (witnessId 1)
  rw [stableImmediateMeans_translate]
  exact (stable_immediate_strict 2 (by decide)).2

/-- Complete supplied-state DG3 conclusion; admission is separate from state reachability. -/
theorem dg3_supplied_state (admitted : Prop) (_ha : admitted)
    (B : ℕ → SourceBatch 5) (K : ℕ) (hK : K ≤ int64Max) :
    SourceValid initial ∧ SourceValid shifted ∧
    sourceDeletionSlot 40 ∧ 40 / 5 = (8 : ℕ) ∧
    (∀ j, 2 ≤ 8 - initial.born j) ∧ 4 < (8 : ℕ) ∧
    (∀ j, rawSquaredNorm initial j = if j = 0 then 2 else if j = 1 then 8 else 18) ∧
    (∀ j, rawSquaredNorm shifted j = if j = 0 then 26 else if j = 1 then 8 else 18) ∧
    initial.ids (selector initial 8 eligible_initial_nonempty) = 0 ∧
    shifted.ids (selector shifted 8 eligible_shifted_nonempty) = 1 ∧
    (∀ x j, (fun k => centeredContribution initial x j k) ≠ 0 ∧
      (fun k => centeredContribution shifted x j k) ≠ 0) ∧
    (0 < stableImmediateMeans initial evaluation (witnessId 0) ∧
      stableImmediateMeans initial evaluation (witnessId 0) <
        stableImmediateMeans initial evaluation (witnessId 1)) ∧
    EndpointInvariance shift B initial K evaluation := by
  exact ⟨initial_sourceValid, shifted_sourceValid, end40_deletion_slot.2.1,
    end40_deletion_slot.2.2, supplied_opportunity.1, supplied_opportunity.2.1,
    raw_norm_initial, raw_norm_shifted, selected_stableIDs.1, selected_stableIDs.2,
    all_units_active_centered, stable_immediate_strict 2 (by decide),
    (fixed_id_source_prefix B K hK evaluation K (le_refl K)).1⟩

end
end Project.SelectorGaugeCounterexample
