import Project.StableIdDeletion

set_option autoImplicit false

namespace Project.DeletionEndpoints
open scoped BigOperators
open Project.DuplicationConjugacy Project.NeuralGradients
open Project.GaugeTranslationSource Project.StableIdDeletion

/-- Exact per-row tanh-network softmax cross entropy. -/
noncomputable def rowCE {d h : ℕ} (S : SourceState d h) (x : Fin d → ℝ)
    (y : Fin 6) : ℝ := crossEntropy (stateLogits S.core (augment x)) y

noncomputable def meanCE {d h : ℕ} (S : SourceState d h) (E : SourceBatch d) : ℝ :=
  evaluationCE S.core (liftBatch E)

noncomputable def batchMean {d : ℕ} (E : SourceBatch d) (v : Fin E.size → ℝ) : ℝ :=
  (∑ i, v i) / E.size

/-- The full reference is common to every candidate deletion. -/
noncomputable def fullContinuation {d h : ℕ} (B : ℕ → SourceBatch d)
    (S : SourceState d h) (K : ℕ) : SourceState d h := sourceTrain B S K

/-- Each branch deletes afresh from S, then independently executes the same stream. -/
noncomputable def recoveredBranch {d n : ℕ} (B : ℕ → SourceBatch d)
    (S : SourceState d (n+1)) (r : Fin (n+1)) (K : ℕ) : SourceState d n :=
  sourceTrain B (physicalDelete S r) K

noncomputable def immediateRows {d n : ℕ} (S : SourceState d (n+1))
    (E : SourceBatch d) : Fin (n+1) → Fin E.size → ℝ :=
  fun r i => rowCE (physicalDelete S r) (E.inputs i) (E.labels i) -
    rowCE S (E.inputs i) (E.labels i)

noncomputable def recoveredRows {d n : ℕ} (B : ℕ → SourceBatch d)
    (S : SourceState d (n+1)) (K : ℕ) (E : SourceBatch d) : Fin (n+1) → Fin E.size → ℝ :=
  fun r i => rowCE (recoveredBranch B S r K) (E.inputs i) (E.labels i) -
    rowCE (fullContinuation B S K) (E.inputs i) (E.labels i)

noncomputable def immediateMeans {d n : ℕ} (S : SourceState d (n+1))
    (E : SourceBatch d) : Fin (n+1) → ℝ := fun r => batchMean E (immediateRows S E r)

noncomputable def recoveredMeans {d n : ℕ} (B : ℕ → SourceBatch d)
    (S : SourceState d (n+1)) (K : ℕ) (E : SourceBatch d) : Fin (n+1) → ℝ :=
  fun r => batchMean E (recoveredRows B S K E r)

theorem evaluation_size_positive {d : ℕ} (E : SourceBatch d) : 0 < (E.size : ℝ) := by
  exact_mod_cast E.positive

theorem rowCE_translate {d h : ℕ} (a : Fin h → ℝ) (S : SourceState d h)
    (x : Fin d → ℝ) (y : Fin 6) : rowCE (rowTranslate a S) x y = rowCE S x y :=
  (source_forward_observations a S x y).2.2.1

theorem meanCE_eq_rowMean {d h : ℕ} (S : SourceState d h) (E : SourceBatch d) :
    meanCE S E = batchMean E (fun i => rowCE S (E.inputs i) (E.labels i)) := by
  change (∑ i, rowCE S (E.inputs i) (E.labels i)) / (Fintype.card (Fin E.size) : ℝ) =
    (∑ i, rowCE S (E.inputs i) (E.labels i)) / (E.size : ℝ)
  rw [Fintype.card_fin]

theorem meanCE_translate {d h : ℕ} (a : Fin h → ℝ) (S : SourceState d h)
    (E : SourceBatch d) : meanCE (rowTranslate a S) E = meanCE S E :=
  source_mean_CE a S E

theorem fullContinuation_translate {d h : ℕ} (a : Fin h → ℝ)
    (B : ℕ → SourceBatch d) (S : SourceState d h) (K : ℕ) :
    fullContinuation B (rowTranslate a S) K = rowTranslate a (fullContinuation B S K) :=
  sourceTrain_rowTranslate a B S K

theorem recoveredBranch_translate {d n : ℕ} (a : Fin (n+1) → ℝ)
    (B : ℕ → SourceBatch d) (S : SourceState d (n+1)) (r : Fin (n+1)) (K : ℕ) :
    recoveredBranch B (rowTranslate a S) r K =
      rowTranslate (fun k => a (r.succAbove k)) (recoveredBranch B S r K) := by
  unfold recoveredBranch
  rw [physicalDelete_rowTranslate, sourceTrain_rowTranslate]

theorem deleted_rowCE_translate {d n : ℕ} (a : Fin (n+1) → ℝ)
    (S : SourceState d (n+1)) (r : Fin (n+1)) (x : Fin d → ℝ) (y : Fin 6) :
    rowCE (physicalDelete (rowTranslate a S) r) x y = rowCE (physicalDelete S r) x y := by
  rw [physicalDelete_rowTranslate, rowCE_translate]

theorem continued_rowCE_translate {d h : ℕ} (a : Fin h → ℝ)
    (B : ℕ → SourceBatch d) (S : SourceState d h) (K : ℕ)
    (x : Fin d → ℝ) (y : Fin 6) :
    rowCE (fullContinuation B (rowTranslate a S) K) x y =
      rowCE (fullContinuation B S K) x y := by
  rw [fullContinuation_translate, rowCE_translate]

theorem recovered_rowCE_translate {d n : ℕ} (a : Fin (n+1) → ℝ)
    (B : ℕ → SourceBatch d) (S : SourceState d (n+1)) (r : Fin (n+1)) (K : ℕ)
    (x : Fin d → ℝ) (y : Fin 6) :
    rowCE (recoveredBranch B (rowTranslate a S) r K) x y =
      rowCE (recoveredBranch B S r K) x y := by
  rw [recoveredBranch_translate, rowCE_translate]

/-- Four distinct endpoint comparisons, always between translated and original states. -/
theorem four_row_endpoints {d n : ℕ} (a : Fin (n+1) → ℝ)
    (B : ℕ → SourceBatch d) (S : SourceState d (n+1)) (r : Fin (n+1)) (K : ℕ)
    (x : Fin d → ℝ) (y : Fin 6) :
    rowCE (rowTranslate a S) x y = rowCE S x y ∧
    rowCE (physicalDelete (rowTranslate a S) r) x y = rowCE (physicalDelete S r) x y ∧
    rowCE (fullContinuation B (rowTranslate a S) K) x y =
      rowCE (fullContinuation B S K) x y ∧
    rowCE (recoveredBranch B (rowTranslate a S) r K) x y =
      rowCE (recoveredBranch B S r K) x y :=
  ⟨rowCE_translate a S x y, deleted_rowCE_translate a S r x y,
    continued_rowCE_translate a B S K x y, recovered_rowCE_translate a B S r K x y⟩

/-- Equality of the complete physical-index-by-evaluation-row immediate vector. -/
theorem immediateRows_translate {d n : ℕ} (a : Fin (n+1) → ℝ)
    (S : SourceState d (n+1)) (E : SourceBatch d) :
    immediateRows (rowTranslate a S) E = immediateRows S E := by
  funext r i
  unfold immediateRows
  rw [deleted_rowCE_translate, rowCE_translate]

/-- The second term is the one common continued full reference for every index. -/
theorem recoveredRows_translate {d n : ℕ} (a : Fin (n+1) → ℝ)
    (B : ℕ → SourceBatch d) (S : SourceState d (n+1)) (K : ℕ) (E : SourceBatch d) :
    recoveredRows B (rowTranslate a S) K E = recoveredRows B S K E := by
  funext r i
  unfold recoveredRows
  rw [recovered_rowCE_translate, continued_rowCE_translate]

theorem immediateMeans_translate {d n : ℕ} (a : Fin (n+1) → ℝ)
    (S : SourceState d (n+1)) (E : SourceBatch d) :
    immediateMeans (rowTranslate a S) E = immediateMeans S E := by
  unfold immediateMeans
  rw [immediateRows_translate]

theorem recoveredMeans_translate {d n : ℕ} (a : Fin (n+1) → ℝ)
    (B : ℕ → SourceBatch d) (S : SourceState d (n+1)) (K : ℕ) (E : SourceBatch d) :
    recoveredMeans B (rowTranslate a S) K E = recoveredMeans B S K E := by
  unfold recoveredMeans
  rw [recoveredRows_translate]

theorem immediateMean_correct_reference {d n : ℕ} (S : SourceState d (n+1))
    (r : Fin (n+1)) (E : SourceBatch d) :
    immediateMeans S E r = meanCE (physicalDelete S r) E - meanCE S E := by
  rw [meanCE_eq_rowMean, meanCE_eq_rowMean]
  simp only [immediateMeans, immediateRows, batchMean, Finset.sum_sub_distrib, sub_div]

theorem recoveredMean_correct_reference {d n : ℕ} (B : ℕ → SourceBatch d)
    (S : SourceState d (n+1)) (r : Fin (n+1)) (K : ℕ) (E : SourceBatch d) :
    recoveredMeans B S K E r =
      meanCE (recoveredBranch B S r K) E - meanCE (fullContinuation B S K) E := by
  rw [meanCE_eq_rowMean, meanCE_eq_rowMean]
  simp only [recoveredMeans, recoveredRows, batchMean, Finset.sum_sub_distrib, sub_div]

/-- Original stable IDs are the indices; translation preserves this very same domain. -/
abbrev OriginalId {d h : ℕ} (S : SourceState d h) := {j : ℕ // j ∈ Set.range S.ids}

noncomputable def recoveredById {d n : ℕ} (B : ℕ → SourceBatch d)
    (S : SourceState d (n+1)) (j : OriginalId S) (K : ℕ) : SourceState d n :=
  sourceTrain B (deleteById S j.val j.property) K

noncomputable def stableImmediateRows {d n : ℕ} (S : SourceState d (n+1))
    (E : SourceBatch d) : OriginalId S → Fin E.size → ℝ :=
  fun j i => rowCE (deleteById S j.val j.property) (E.inputs i) (E.labels i) -
    rowCE S (E.inputs i) (E.labels i)

noncomputable def stableRecoveredRows {d n : ℕ} (B : ℕ → SourceBatch d)
    (S : SourceState d (n+1)) (K : ℕ) (E : SourceBatch d) : OriginalId S → Fin E.size → ℝ :=
  fun j i => rowCE (recoveredById B S j K) (E.inputs i) (E.labels i) -
    rowCE (fullContinuation B S K) (E.inputs i) (E.labels i)

noncomputable def stableImmediateMeans {d n : ℕ} (S : SourceState d (n+1))
    (E : SourceBatch d) : OriginalId S → ℝ := fun j => batchMean E (stableImmediateRows S E j)

noncomputable def stableRecoveredMeans {d n : ℕ} (B : ℕ → SourceBatch d)
    (S : SourceState d (n+1)) (K : ℕ) (E : SourceBatch d) : OriginalId S → ℝ :=
  fun j => batchMean E (stableRecoveredRows B S K E j)

theorem recoveredById_translate {d n : ℕ} (a : Fin (n+1) → ℝ)
    (B : ℕ → SourceBatch d) (S : SourceState d (n+1)) (j : OriginalId S) (K : ℕ) :
    recoveredById B (rowTranslate a S) j K =
      rowTranslate (survivorTranslation S j.val j.property a) (recoveredById B S j K) := by
  unfold recoveredById
  erw [deleteById_rowTranslate, sourceTrain_rowTranslate]

theorem deletedById_rowCE_translate {d n : ℕ} (a : Fin (n+1) → ℝ)
    (S : SourceState d (n+1)) (j : OriginalId S) (x : Fin d → ℝ) (y : Fin 6) :
    rowCE (deleteById (rowTranslate a S) j.val j.property) x y =
      rowCE (deleteById S j.val j.property) x y := by
  rw [deleteById_rowTranslate, rowCE_translate]

theorem recoveredById_rowCE_translate {d n : ℕ} (a : Fin (n+1) → ℝ)
    (B : ℕ → SourceBatch d) (S : SourceState d (n+1)) (j : OriginalId S) (K : ℕ)
    (x : Fin d → ℝ) (y : Fin 6) :
    rowCE (recoveredById B (rowTranslate a S) j K) x y =
      rowCE (recoveredById B S j K) x y := by
  rw [recoveredById_translate, rowCE_translate]

theorem four_stableId_row_endpoints {d n : ℕ} (a : Fin (n+1) → ℝ)
    (B : ℕ → SourceBatch d) (S : SourceState d (n+1)) (j : OriginalId S) (K : ℕ)
    (x : Fin d → ℝ) (y : Fin 6) :
    rowCE (rowTranslate a S) x y = rowCE S x y ∧
    rowCE (deleteById (rowTranslate a S) j.val j.property) x y =
      rowCE (deleteById S j.val j.property) x y ∧
    rowCE (fullContinuation B (rowTranslate a S) K) x y =
      rowCE (fullContinuation B S K) x y ∧
    rowCE (recoveredById B (rowTranslate a S) j K) x y =
      rowCE (recoveredById B S j K) x y :=
  ⟨rowCE_translate a S x y, deletedById_rowCE_translate a S j x y,
    continued_rowCE_translate a B S K x y, recoveredById_rowCE_translate a B S j K x y⟩

/-- Simultaneous same-ID equality; different IDs are never identified. -/
theorem stableImmediateRows_translate {d n : ℕ} (a : Fin (n+1) → ℝ)
    (S : SourceState d (n+1)) (E : SourceBatch d) :
    stableImmediateRows (rowTranslate a S) E = stableImmediateRows S E := by
  funext j i
  exact congrArg₂ (fun x y : ℝ => x - y)
    (deletedById_rowCE_translate a S ⟨j.val, j.property⟩ (E.inputs i) (E.labels i))
    (rowCE_translate a S (E.inputs i) (E.labels i))

theorem stableRecoveredRows_translate {d n : ℕ} (a : Fin (n+1) → ℝ)
    (B : ℕ → SourceBatch d) (S : SourceState d (n+1)) (K : ℕ) (E : SourceBatch d) :
    stableRecoveredRows B (rowTranslate a S) K E = stableRecoveredRows B S K E := by
  funext j i
  exact congrArg₂ (fun x y : ℝ => x - y)
    (recoveredById_rowCE_translate a B S ⟨j.val, j.property⟩ K (E.inputs i) (E.labels i))
    (continued_rowCE_translate a B S K (E.inputs i) (E.labels i))

theorem stableImmediateMeans_translate {d n : ℕ} (a : Fin (n+1) → ℝ)
    (S : SourceState d (n+1)) (E : SourceBatch d) :
    stableImmediateMeans (rowTranslate a S) E = stableImmediateMeans S E := by
  exact congrArg (fun f : OriginalId S → Fin E.size → ℝ => fun j => batchMean E (f j))
    (stableImmediateRows_translate a S E)

theorem stableRecoveredMeans_translate {d n : ℕ} (a : Fin (n+1) → ℝ)
    (B : ℕ → SourceBatch d) (S : SourceState d (n+1)) (K : ℕ) (E : SourceBatch d) :
    stableRecoveredMeans B (rowTranslate a S) K E = stableRecoveredMeans B S K E := by
  exact congrArg (fun f : OriginalId S → Fin E.size → ℝ => fun j => batchMean E (f j))
    (stableRecoveredRows_translate a B S K E)

theorem stableImmediateMean_correct_reference {d n : ℕ} (S : SourceState d (n+1))
    (j : OriginalId S) (E : SourceBatch d) :
    stableImmediateMeans S E j = meanCE (deleteById S j.val j.property) E - meanCE S E := by
  rw [meanCE_eq_rowMean, meanCE_eq_rowMean]
  simp only [stableImmediateMeans, stableImmediateRows, batchMean, Finset.sum_sub_distrib, sub_div]

theorem stableRecoveredMean_correct_reference {d n : ℕ} (B : ℕ → SourceBatch d)
    (S : SourceState d (n+1)) (j : OriginalId S) (K : ℕ) (E : SourceBatch d) :
    stableRecoveredMeans B S K E j =
      meanCE (recoveredById B S j K) E - meanCE (fullContinuation B S K) E := by
  rw [meanCE_eq_rowMean, meanCE_eq_rowMean]
  simp only [stableRecoveredMeans, stableRecoveredRows, batchMean, Finset.sum_sub_distrib, sub_div]

end Project.DeletionEndpoints
