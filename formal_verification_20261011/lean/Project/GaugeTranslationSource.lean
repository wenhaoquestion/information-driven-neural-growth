import Project.GaugeTranslationAdam

set_option autoImplicit false

namespace Project.GaugeTranslationSource
open scoped BigOperators
open Project.DuplicationConjugacy Project.NeuralGradients
open Project.GaugeTranslationBasic Project.GaugeTranslationAdam
open Project.GaugeTranslationGradient

/-- The incoming sum type contains every W coordinate and the independent hidden bias. -/
@[ext] structure SourceState (d h : ℕ) where
  core : State (Fin d ⊕ Unit) (Fin h) (Fin 6)
  ids : Fin h → ℕ
  born : Fin h → ℕ
  nextId : ℕ

abbrev SourceBatch (d : ℕ) := Batch (Fin d) (Fin 6)

def liftBatch {d : ℕ} (B : SourceBatch d) : Batch (Fin d ⊕ Unit) (Fin 6) :=
  ⟨B.size, B.positive, fun i => augment (B.inputs i), B.labels⟩

def rowTranslate {d h : ℕ} (a : Fin h → ℝ) (S : SourceState d h) : SourceState d h :=
  { S with core := translate a S.core }

def W {d h : ℕ} (S : SourceState d h) (i : Fin d) (j : Fin h) : ℝ :=
  (S.core.incoming j (.inl i)).parameter
def hiddenBias {d h : ℕ} (S : SourceState d h) (j : Fin h) : ℝ :=
  (S.core.incoming j (.inr ())).parameter

theorem incoming_parameter_bridge {d h : ℕ} (S : SourceState d h) :
    incomingParameters S.core = augmentWeights (W S) (hiddenBias S) := by
  funext j a
  cases a with
  | inl i => rfl
  | inr u => cases u; rfl

theorem explicit_tanh_logits {d h : ℕ} (S : SourceState d h) (x : Fin d → ℝ) :
    stateLogits S.core (augment x) =
      Project.Optimizer.networkLogits x (W S) (hiddenBias S)
        (outgoingParameters S.core) (biasParameters S.core) := by
  unfold stateLogits
  rw [incoming_parameter_bridge]
  exact augmented_logits_eq x (W S) (hiddenBias S) _ _

/-- W, b, V and c are independent source blocks, all included in this norm. -/
theorem four_block_squared_norm {d h : ℕ}
    (g : Gradient (Fin d ⊕ Unit) (Fin h) (Fin 6)) :
    Project.DuplicationGradients.squaredNorm g.incoming g.outgoing g.bias =
      (∑ i, ∑ j, (g.incoming j (.inl i)) ^ 2) +
      (∑ j, (g.incoming j (.inr ())) ^ 2) +
      (∑ j, ∑ k, (g.outgoing j k) ^ 2) + ∑ k, (g.bias k) ^ 2 := by
  simp only [Project.DuplicationGradients.squaredNorm, Fintype.sum_sum_type,
    Fintype.sum_unique, Finset.sum_add_distrib]
  rw [Finset.sum_comm (f := fun j i => g.incoming j (.inl i) ^ 2)]

def NaturalValid {d h : ℕ} (S : SourceState d h) : Prop :=
  0 < d ∧ 0 < h ∧ NonnegativeVariance S.core ∧ ValidAges S.core ∧
  Function.Injective S.ids ∧ (∀ j, S.ids j < S.nextId)

def int64Max : ℕ := 2 ^ 63 - 1

def SourceValid {d h : ℕ} (S : SourceState d h) : Prop :=
  NaturalValid S ∧ S.core.clock ≤ int64Max ∧ S.nextId ≤ int64Max ∧
  (∀ j, S.born j ≤ int64Max)

noncomputable def sourceFactor (N : ℝ) : ℝ := floorClipFactor 5 (1 / (10 : ℝ)^300) N

theorem source_floor_positive : 0 < (1 / (10 : ℝ)^300) := by positivity

theorem source_clipping_denominator_positive (N : ℝ) :
    0 < max N (1 / (10 : ℝ)^300) :=
  lt_of_lt_of_le source_floor_positive (le_max_right _ _)

noncomputable def sourceStep {d h : ℕ} (B : SourceBatch d) (S : SourceState d h) :
    SourceState d h :=
  { S with core := (update (9/10) (999/1000) (1/100000000) (3/1000)
      sourceFactor (liftBatch B) S.core) }

/-- Each trajectory is independently iterated from its own full initial state. -/
noncomputable def sourceTrain {d h : ℕ} (B : ℕ → SourceBatch d)
    (S : SourceState d h) : ℕ → SourceState d h
  | 0 => S
  | t+1 => sourceStep (B t) (sourceTrain B S t)

theorem sourceTrain_core {d h : ℕ} (B : ℕ → SourceBatch d) (S : SourceState d h) (t : ℕ) :
    (sourceTrain B S t).core = train (9/10) (999/1000) (1/100000000)
      (fun _ => 3/1000) sourceFactor (fun n => liftBatch (B n)) S.core t := by
  induction t with
  | zero => rfl
  | succ t ih => simp only [sourceTrain, sourceStep, train, ih]

theorem sourceTrain_metadata {d h : ℕ} (B : ℕ → SourceBatch d)
    (S : SourceState d h) (t : ℕ) :
    (sourceTrain B S t).ids = S.ids ∧ (sourceTrain B S t).born = S.born ∧
    (sourceTrain B S t).nextId = S.nextId ∧ (sourceTrain B S t).core.clock = S.core.clock + t := by
  have hmeta : (sourceTrain B S t).ids = S.ids ∧ (sourceTrain B S t).born = S.born ∧
      (sourceTrain B S t).nextId = S.nextId := by
    induction t with
    | zero => exact ⟨rfl,rfl,rfl⟩
    | succ t ih => exact ih
  exact ⟨hmeta.1,hmeta.2.1,hmeta.2.2,by rw [sourceTrain_core]; exact train_clock _ _ _ _ _ _ _ _⟩

theorem rowTranslate_natural_valid {d h : ℕ} (a : Fin h → ℝ) (S : SourceState d h) :
    NaturalValid (rowTranslate a S) ↔ NaturalValid S := Iff.rfl

theorem rowTranslate_source_valid {d h : ℕ} (a : Fin h → ℝ) (S : SourceState d h) :
    SourceValid (rowTranslate a S) ↔ SourceValid S := Iff.rfl

theorem sourceTrain_natural_valid {d h : ℕ} (B : ℕ → SourceBatch d)
    (S : SourceState d h) (hs : NaturalValid S) (t : ℕ) : NaturalValid (sourceTrain B S t) := by
  rcases hs with ⟨hd,hh,hv,ha,hids,hnext⟩
  have hmeta := sourceTrain_metadata B S t
  refine ⟨hd,hh,?_,?_,?_,?_⟩
  · rw [sourceTrain_core]
    exact train_variance (β₂ := (999/1000 : ℝ)) (by norm_num) (by norm_num)
      (9/10) (1/100000000) (fun _ => 3/1000) sourceFactor (fun n => liftBatch (B n)) S.core hv t
  · rw [sourceTrain_core]
    exact train_valid_ages _ _ _ _ _ _ _ ha _
  · simpa only [hmeta.1] using hids
  · simpa only [hmeta.1,hmeta.2.2.1] using hnext

/-- Every prefix respects source int64 counters under the original horizon premise. -/
theorem sourceTrain_source_valid {d h : ℕ} (B : ℕ → SourceBatch d)
    (S : SourceState d h) (hs : SourceValid S) (K t : ℕ)
    (hK : S.core.clock + K ≤ int64Max) (ht : t ≤ K) : SourceValid (sourceTrain B S t) := by
  have hmeta := sourceTrain_metadata B S t
  refine ⟨sourceTrain_natural_valid B S hs.1 t,?_,?_,?_⟩
  · rw [hmeta.2.2.2]
    exact le_trans (Nat.add_le_add_left ht _) hK
  · simpa only [hmeta.2.2.1] using hs.2.2.1
  · simpa only [hmeta.2.1] using hs.2.2.2

theorem sourceTrain_next_step_admitted {d h : ℕ} (B : ℕ → SourceBatch d)
    (S : SourceState d h) (K t : ℕ) (hK : S.core.clock + K ≤ int64Max) (ht : t < K) :
    (sourceTrain B S t).core.clock < int64Max := by
  rw [(sourceTrain_metadata B S t).2.2.2]
  omega

noncomputable def maximalIndices (z : Fin 6 → ℝ) : Finset (Fin 6) := by
  classical
  exact Finset.univ.filter (fun k => ∀ l, z l ≤ z k)

theorem maximalIndices_nonempty (z : Fin 6 → ℝ) : (maximalIndices z).Nonempty := by
  classical
  obtain ⟨k,_,hk⟩ := Finset.exists_max_image Finset.univ z Finset.univ_nonempty
  refine ⟨k, Finset.mem_filter.mpr ⟨Finset.mem_univ k, ?_⟩⟩
  intro l
  exact hk l (Finset.mem_univ l)

/-- The first class index among tied maxima, matching the source tie convention over reals. -/
noncomputable def firstArgmax (z : Fin 6 → ℝ) : Fin 6 :=
  (maximalIndices z).min' (maximalIndices_nonempty z)

theorem firstArgmax_spec (z : Fin 6 → ℝ) :
    (∀ k, z k ≤ z (firstArgmax z)) ∧
    (∀ k, (∀ l, z l ≤ z k) → firstArgmax z ≤ k) := by
  classical
  constructor
  · exact (Finset.mem_filter.mp (Finset.min'_mem _ (maximalIndices_nonempty z))).2
  · intro k hk
    exact Finset.min'_le _ k (Finset.mem_filter.mpr ⟨Finset.mem_univ k,hk⟩)

theorem maximalIndices_add (z : Fin 6 → ℝ) (a : ℝ) :
    maximalIndices (fun k => z k + a) = maximalIndices z := by
  classical
  simp only [maximalIndices, add_le_add_iff_right]

theorem firstArgmax_add (z : Fin 6 → ℝ) (a : ℝ) :
    firstArgmax (fun k => z k + a) = firstArgmax z := by
  simp only [firstArgmax, maximalIndices_add]

theorem source_forward_observations {d h : ℕ} (a : Fin h → ℝ)
    (S : SourceState d h) (x : Fin d → ℝ) (y : Fin 6) :
    centeredLogits (stateLogits (rowTranslate a S).core (augment x)) =
      centeredLogits (stateLogits S.core (augment x)) ∧
    (∀ k, softmax (stateLogits (rowTranslate a S).core (augment x)) k =
      softmax (stateLogits S.core (augment x)) k) ∧
    crossEntropy (stateLogits (rowTranslate a S).core (augment x)) y =
      crossEntropy (stateLogits S.core (augment x)) y ∧
    firstArgmax (stateLogits (rowTranslate a S).core (augment x)) =
      firstArgmax (stateLogits S.core (augment x)) := by
  have hz := stateLogits_translate a S.core (augment x)
  change stateLogits (rowTranslate a S).core (augment x) = _ at hz
  refine ⟨?_,?_,?_,?_⟩
  · rw [hz]
    exact centeredLogits_add _ _
  · intro k
    rw [hz]
    exact softmax_add _ _ k
  · rw [hz]
    exact crossEntropy_add _ y _
  · rw [hz]
    exact firstArgmax_add _ _

theorem source_mean_CE {d h : ℕ} (a : Fin h → ℝ) (S : SourceState d h) (B : SourceBatch d) :
    evaluationCE (rowTranslate a S).core (liftBatch B) = evaluationCE S.core (liftBatch B) :=
  evaluationCE_translate a S.core (liftBatch B)

theorem source_all_gradients {d h : ℕ} (a : Fin h → ℝ) (B : SourceBatch d) (S : SourceState d h) :
    rawGradient (liftBatch B) (rowTranslate a S).core = rawGradient (liftBatch B) S.core :=
  rawGradient_translate a (liftBatch B) S.core

theorem source_norm_and_clipping {d h : ℕ} (a : Fin h → ℝ)
    (B : SourceBatch d) (S : SourceState d h) :
    norm (rawGradient (liftBatch B) (rowTranslate a S).core) = norm (rawGradient (liftBatch B) S.core) ∧
    sourceFactor (norm (rawGradient (liftBatch B) (rowTranslate a S).core)) =
      sourceFactor (norm (rawGradient (liftBatch B) S.core)) ∧
    clippedGradient sourceFactor (rawGradient (liftBatch B) (rowTranslate a S).core) =
      clippedGradient sourceFactor (rawGradient (liftBatch B) S.core) := by
  rw [source_all_gradients]
  exact ⟨rfl,rfl,rfl⟩

theorem sourceStep_rowTranslate {d h : ℕ} (a : Fin h → ℝ)
    (B : SourceBatch d) (S : SourceState d h) :
    sourceStep B (rowTranslate a S) = rowTranslate a (sourceStep B S) := by
  apply SourceState.ext
  · exact update_translate _ _ _ _ _ a (liftBatch B) S.core
  · rfl
  · rfl
  · rfl

theorem sourceTrain_rowTranslate {d h : ℕ} (a : Fin h → ℝ)
    (B : ℕ → SourceBatch d) (S : SourceState d h) (t : ℕ) :
    sourceTrain B (rowTranslate a S) t = rowTranslate a (sourceTrain B S t) := by
  induction t with
  | zero => rfl
  | succ t ih => rw [sourceTrain,ih,sourceTrain,sourceStep_rowTranslate]

def coordinateMemory (s : Coordinate) : ℝ × ℝ × ℕ := (s.first,s.second,s.age)

def SameMemory {d h : ℕ} (S T : SourceState d h) : Prop :=
  (∀ j i, coordinateMemory (S.core.incoming j i) = coordinateMemory (T.core.incoming j i)) ∧
  (∀ j k, coordinateMemory (S.core.outgoing j k) = coordinateMemory (T.core.outgoing j k)) ∧
  (∀ k, coordinateMemory (S.core.bias k) = coordinateMemory (T.core.bias k))

def SameMetadata {d h : ℕ} (S T : SourceState d h) : Prop :=
  S.core.clock = T.core.clock ∧ S.ids = T.ids ∧ S.born = T.born ∧ S.nextId = T.nextId

theorem rowTranslate_memory_metadata {d h : ℕ} (a : Fin h → ℝ) (S : SourceState d h) :
    SameMemory (rowTranslate a S) S ∧ SameMetadata (rowTranslate a S) S :=
  ⟨⟨fun _ _ => rfl,fun _ _ => rfl,fun _ => rfl⟩,⟨rfl,rfl,rfl,rfl⟩⟩

def CoordinateDomain (q : ℝ) (s : Coordinate) : Prop :=
  0 < 1 - (9/10 : ℝ) ^ (s.age+1) ∧
  0 < 1 - (999/1000 : ℝ) ^ (s.age+1) ∧
  0 ≤ nextSecond (999/1000) q s / (1-(999/1000 : ℝ)^(s.age+1)) ∧
  0 < denominator (999/1000) (1/100000000) q s

theorem source_coordinate_domain (q : ℝ) (s : Coordinate) (hv : 0 ≤ s.second) :
    CoordinateDomain q s :=
  coordinate_real_domain (by norm_num) (by norm_num) (by norm_num) (by norm_num)
    (by norm_num) q s hv

def StepDomain {d h : ℕ} (B : SourceBatch d) (S : SourceState d h) : Prop :=
  let q := clippedGradient sourceFactor (rawGradient (liftBatch B) S.core)
  (∀ i, 0 < ∑ k, Real.exp (stateLogits S.core (augment (B.inputs i)) k)) ∧
  0 < max (norm (rawGradient (liftBatch B) S.core)) (1/(10 : ℝ)^300) ∧
  (∀ j i, CoordinateDomain (q.incoming j i) (S.core.incoming j i)) ∧
  (∀ j k, CoordinateDomain (q.outgoing j k) (S.core.outgoing j k)) ∧
  (∀ k, CoordinateDomain (q.bias k) (S.core.bias k))

theorem source_step_domain {d h : ℕ} (B : SourceBatch d) (S : SourceState d h)
    (hv : NonnegativeVariance S.core) : StepDomain B S := by
  refine ⟨fun i => exp_sum_pos _ (B.labels i),source_clipping_denominator_positive _,?_,?_,?_⟩
  · exact fun j i => source_coordinate_domain _ _ (hv.1 j i)
  · exact fun j k => source_coordinate_domain _ _ (hv.2.1 j k)
  · exact fun k => source_coordinate_domain _ _ (hv.2.2 k)

/-- Full natural-counter training commutation, including all optimizer and identity fields. -/
theorem dg1_finite_natural {d h : ℕ} (a : Fin h → ℝ) (B : ℕ → SourceBatch d)
    (S : SourceState d h) (hs : NaturalValid S) (t : ℕ) :
    sourceTrain B (rowTranslate a S) t = rowTranslate a (sourceTrain B S t) ∧
    NaturalValid (sourceTrain B S t) ∧ NaturalValid (sourceTrain B (rowTranslate a S) t) ∧
    SameMemory (sourceTrain B (rowTranslate a S) t) (sourceTrain B S t) ∧
    SameMetadata (sourceTrain B (rowTranslate a S) t) (sourceTrain B S t) ∧
    StepDomain (B t) (sourceTrain B S t) ∧ StepDomain (B t) (sourceTrain B (rowTranslate a S) t) := by
  have hv := sourceTrain_natural_valid B S hs t
  have hv' := sourceTrain_natural_valid B (rowTranslate a S) hs t
  refine ⟨sourceTrain_rowTranslate a B S t,hv,hv',?_,?_,?_,?_⟩
  · rw [sourceTrain_rowTranslate]; exact (rowTranslate_memory_metadata a _).1
  · rw [sourceTrain_rowTranslate]; exact (rowTranslate_memory_metadata a _).2
  · exact source_step_domain _ _ hv.2.2.1
  · exact source_step_domain _ _ hv'.2.2.1

/-- Literal source-counter contract: every prescribed prefix stays admissible. -/
theorem dg1_finite_source {d h : ℕ} (a : Fin h → ℝ) (B : ℕ → SourceBatch d)
    (S : SourceState d h) (hs : SourceValid S) (K : ℕ) (hK : S.core.clock+K ≤ int64Max) :
    ∀ t ≤ K, sourceTrain B (rowTranslate a S) t = rowTranslate a (sourceTrain B S t) ∧
      SourceValid (sourceTrain B S t) ∧ SourceValid (sourceTrain B (rowTranslate a S) t) ∧
      SameMemory (sourceTrain B (rowTranslate a S) t) (sourceTrain B S t) ∧
      SameMetadata (sourceTrain B (rowTranslate a S) t) (sourceTrain B S t) := by
  intro t ht
  have hc := dg1_finite_natural a B S hs.1 t
  exact ⟨hc.1,sourceTrain_source_valid B S hs K t hK ht,
    sourceTrain_source_valid B (rowTranslate a S) hs K t hK ht,hc.2.2.2.1,hc.2.2.2.2.1⟩

end Project.GaugeTranslationSource
