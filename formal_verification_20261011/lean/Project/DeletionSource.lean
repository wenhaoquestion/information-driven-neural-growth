import Project.DeletionEndpoints

set_option autoImplicit false

namespace Project.DeletionSource
open Project.GaugeTranslationSource Project.StableIdDeletion Project.DeletionEndpoints

/-- The source creates batches at starts 0,128,... strictly below the row count. -/
def epochBatchCount (rows : ℕ) : ℕ := (rows + 127) / 128

def recoverySteps (rows : ℕ) : ℕ := 2 * epochBatchCount rows

theorem development_batch_count : epochBatchCount 3102 = 25 := by decide
theorem development_recovery_steps : recoverySteps 3102 = 50 := by decide
theorem fixture_recovery_steps : recoverySteps 2 = 2 := by decide

theorem development_batch_starts (i : ℕ) : 128 * i < 3102 ↔ i < 25 := by omega
theorem fixture_batch_starts (i : ℕ) : 128 * i < 2 ↔ i < 1 := by omega

def developmentBatchSize (i : Fin 25) : ℕ := min 128 (3102 - 128 * i.val)

theorem development_batches_nonempty (i : Fin 25) : 0 < developmentBatchSize i := by
  unfold developmentBatchSize
  have hi := i.isLt
  omega

theorem development_batches_bounded (i : Fin 25) : developmentBatchSize i ≤ 128 :=
  Nat.min_le_left _ _

theorem development_last_batch : developmentBatchSize ⟨24,by decide⟩ = 30 := by decide

/-- Every branch has its own immutable input value, always obtained from the same S. -/
theorem branch_natural_valid {d n : ℕ} (B : ℕ → SourceBatch d)
    (S : SourceState d (n+1)) (hn : 0 < n) (hs : NaturalValid S)
    (j : OriginalId S) (K : ℕ) :
    NaturalValid (deleteById S j.val j.property) ∧
    NaturalValid (fullContinuation B S K) ∧ NaturalValid (recoveredById B S j K) := by
  have hd := deleteById_natural_valid S j.val j.property hn hs
  exact ⟨hd,sourceTrain_natural_valid B S hs K,
    sourceTrain_natural_valid B (deleteById S j.val j.property) hd K⟩

theorem branch_step_domain {d n : ℕ} (B : ℕ → SourceBatch d)
    (S : SourceState d (n+1)) (hn : 0 < n) (hs : NaturalValid S)
    (j : OriginalId S) (K : ℕ) :
    StepDomain (B K) (fullContinuation B S K) ∧
    StepDomain (B K) (recoveredById B S j K) := by
  have hv := branch_natural_valid B S hn hs j K
  exact ⟨source_step_domain _ _ hv.2.1.2.2.1,source_step_domain _ _ hv.2.2.2.2.1⟩

/-- The deleted branch retains the original clock, so one headroom premise covers all IDs. -/
theorem branch_source_valid {d n : ℕ} (B : ℕ → SourceBatch d)
    (S : SourceState d (n+1)) (hn : 0 < n) (hs : SourceValid S)
    (K : ℕ) (hK : S.core.clock + K ≤ int64Max) (j : OriginalId S)
    (t : ℕ) (ht : t ≤ K) :
    SourceValid (deleteById S j.val j.property) ∧
    SourceValid (fullContinuation B S t) ∧ SourceValid (recoveredById B S j t) := by
  have hd := deleteById_source_valid S j.val j.property hn hs
  exact ⟨hd,sourceTrain_source_valid B S hs K t hK ht,
    sourceTrain_source_valid B (deleteById S j.val j.property) hd K t hK ht⟩

theorem branch_next_steps_admitted {d n : ℕ} (B : ℕ → SourceBatch d)
    (S : SourceState d (n+1)) (K : ℕ) (hK : S.core.clock + K ≤ int64Max)
    (j : OriginalId S) (t : ℕ) (ht : t < K) :
    (fullContinuation B S t).core.clock < int64Max ∧
    (recoveredById B S j t).core.clock < int64Max :=
  ⟨sourceTrain_next_step_admitted B S K t hK ht,
    sourceTrain_next_step_admitted B (deleteById S j.val j.property) K t hK ht⟩

theorem branch_metadata {d n : ℕ} (B : ℕ → SourceBatch d)
    (S : SourceState d (n+1)) (j : OriginalId S) (K : ℕ) :
    (fullContinuation B S K).ids = S.ids ∧
    (recoveredById B S j K).ids = (deleteById S j.val j.property).ids ∧
    (recoveredById B S j K).born = (deleteById S j.val j.property).born ∧
    (recoveredById B S j K).nextId = S.nextId ∧
    (fullContinuation B S K).core.clock = S.core.clock + K ∧
    (recoveredById B S j K).core.clock = S.core.clock + K := by
  have hf := sourceTrain_metadata B S K
  have hd := sourceTrain_metadata B (deleteById S j.val j.property) K
  exact ⟨hf.1,hd.1,hd.2.1,hd.2.2.1,hf.2.2.2,hd.2.2.2⟩

theorem four_endpoint_means {d n : ℕ} (a : Fin (n+1) → ℝ)
    (B : ℕ → SourceBatch d) (S : SourceState d (n+1)) (j : OriginalId S)
    (K : ℕ) (E : SourceBatch d) :
    meanCE (rowTranslate a S) E = meanCE S E ∧
    meanCE (deleteById (rowTranslate a S) j.val j.property) E =
      meanCE (deleteById S j.val j.property) E ∧
    meanCE (fullContinuation B (rowTranslate a S) K) E = meanCE (fullContinuation B S K) E ∧
    meanCE (recoveredById B (rowTranslate a S) j K) E = meanCE (recoveredById B S j K) E := by
  refine ⟨meanCE_translate a S E,?_,?_,?_⟩
  · rw [deleteById_rowTranslate,meanCE_translate]
  · rw [fullContinuation_translate,meanCE_translate]
  · rw [recoveredById_translate,meanCE_translate]

def EndpointInvariance {d n : ℕ} (a : Fin (n+1) → ℝ) (B : ℕ → SourceBatch d)
    (S : SourceState d (n+1)) (K : ℕ) (E : SourceBatch d) : Prop :=
  stableImmediateRows (rowTranslate a S) E = stableImmediateRows S E ∧
  stableRecoveredRows B (rowTranslate a S) K E = stableRecoveredRows B S K E ∧
  stableImmediateMeans (rowTranslate a S) E = stableImmediateMeans S E ∧
  stableRecoveredMeans B (rowTranslate a S) K E = stableRecoveredMeans B S K E

theorem all_id_effects {d n : ℕ} (a : Fin (n+1) → ℝ) (B : ℕ → SourceBatch d)
    (S : SourceState d (n+1)) (K : ℕ) (E : SourceBatch d) : EndpointInvariance a B S K E :=
  ⟨stableImmediateRows_translate a S E,stableRecoveredRows_translate a B S K E,
    stableImmediateMeans_translate a S E,stableRecoveredMeans_translate a B S K E⟩

/-- Simultaneous original-ID row vectors and means, with both independently iterated
families valid and every positive-epsilon update defined at all finite natural horizons. -/
theorem dg2_finite_natural {d n : ℕ} (a : Fin (n+1) → ℝ) (B : ℕ → SourceBatch d)
    (S : SourceState d (n+1)) (hn : 0 < n) (hs : NaturalValid S)
    (K : ℕ) (E : SourceBatch d) :
    EndpointInvariance a B S K E ∧
    (∀ j : OriginalId S,
      NaturalValid (deleteById S j.val j.property) ∧
      NaturalValid (fullContinuation B S K) ∧ NaturalValid (recoveredById B S j K)) ∧
    (∀ j : OriginalId S,
      NaturalValid (deleteById (rowTranslate a S) j.val j.property) ∧
      NaturalValid (fullContinuation B (rowTranslate a S) K) ∧
      NaturalValid (recoveredById B (rowTranslate a S) j K)) ∧
    (∀ j : OriginalId S,
      StepDomain (B K) (fullContinuation B S K) ∧ StepDomain (B K) (recoveredById B S j K)) ∧
    (∀ j : OriginalId S,
      StepDomain (B K) (fullContinuation B (rowTranslate a S) K) ∧
      StepDomain (B K) (recoveredById B (rowTranslate a S) j K)) :=
  ⟨all_id_effects a B S K E,fun j => branch_natural_valid B S hn hs j K,
    fun j => branch_natural_valid B (rowTranslate a S) hn hs j K,
    fun j => branch_step_domain B S hn hs j K,
    fun j => branch_step_domain B (rowTranslate a S) hn hs j K⟩

/-- Source counters remain valid at every prefix for the common full reference and
every independently recovered deletion, in both paired families. -/
theorem dg2_finite_source {d n : ℕ} (a : Fin (n+1) → ℝ) (B : ℕ → SourceBatch d)
    (S : SourceState d (n+1)) (hn : 0 < n) (hs : SourceValid S)
    (K : ℕ) (hK : S.core.clock + K ≤ int64Max) (E : SourceBatch d) :
    ∀ t ≤ K, EndpointInvariance a B S t E ∧
      (∀ j : OriginalId S,
        SourceValid (deleteById S j.val j.property) ∧
        SourceValid (fullContinuation B S t) ∧ SourceValid (recoveredById B S j t)) ∧
      (∀ j : OriginalId S,
        SourceValid (deleteById (rowTranslate a S) j.val j.property) ∧
        SourceValid (fullContinuation B (rowTranslate a S) t) ∧
        SourceValid (recoveredById B (rowTranslate a S) j t)) := by
  intro t ht
  exact ⟨all_id_effects a B S t E,fun j => branch_source_valid B S hn hs K hK j t ht,
    fun j => branch_source_valid B (rowTranslate a S) hn hs K hK j t ht⟩

theorem dg2_two_epoch_endpoint {d n : ℕ} (a : Fin (n+1) → ℝ) (B : ℕ → SourceBatch d)
    (S : SourceState d (n+1)) (hn : 0 < n) (hs : SourceValid S)
    (hK : S.core.clock + 50 ≤ int64Max) (E : SourceBatch d) :
    EndpointInvariance a B S (recoverySteps 3102) E ∧
    (∀ j : OriginalId S,
      SourceValid (fullContinuation B S 50) ∧ SourceValid (recoveredById B S j 50)) := by
  have h := dg2_finite_source a B S hn hs 50 hK E 50 (le_refl _)
  exact ⟨by simpa only [development_recovery_steps] using h.1,fun j => (h.2.1 j).2⟩

end Project.DeletionSource
