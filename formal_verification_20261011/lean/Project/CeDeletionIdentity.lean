import Project.RawNormWitness

set_option autoImplicit false

namespace Project.CeDeletionIdentity
open scoped BigOperators
open Project.NeuralGradients Project.DuplicationConjugacy
open Project.GaugeTranslationBasic Project.GaugeTranslationAdam
open Project.GaugeTranslationGradient Project.GaugeTranslationSource
open Project.StableIdDeletion Project.DeletionEndpoints Project.RawNormWitness

noncomputable section

/-- The positive exponential expectation in CU1, using the actual softmax. -/
def tiltedSum {C : Type*} [Fintype C] (z u : C → ℝ) : ℝ :=
  ∑ k, softmax z k * Real.exp (-u k)

/-- Exact arithmetic class mean, for any finite class type. -/
def classMean {C : Type*} [Fintype C] (v : C → ℝ) : ℝ :=
  (∑ k, v k) / (Fintype.card C : ℝ)

def centeredVector {C : Type*} [Fintype C] (v : C → ℝ) (k : C) : ℝ :=
  v k - classMean v

theorem tiltedSum_ratio {C : Type*} [Fintype C] (z u : C → ℝ) :
    tiltedSum z u = (∑ k, Real.exp (z k - u k)) / (∑ k, Real.exp (z k)) := by
  unfold tiltedSum
  calc
    (∑ k, softmax z k * Real.exp (-u k)) =
        (∑ k, Real.exp (z k) * Real.exp (-u k)) / (∑ k, Real.exp (z k)) := by
      simp only [softmax,div_mul_eq_mul_div,Finset.sum_div]
    _ = _ := by
      congr 1
      apply Finset.sum_congr rfl
      intro k _
      rw [sub_eq_add_neg,Real.exp_add]

theorem positive_normalizers {C : Type*} [Fintype C] (z u : C → ℝ) (y : C) :
    0 < (∑ k, Real.exp (z k)) ∧
    0 < (∑ k, Real.exp (z k - u k)) ∧ 0 < tiltedSum z u := by
  have hz := exp_sum_pos z y
  have hu := exp_sum_pos (fun k => z k - u k) y
  exact ⟨hz,hu,by rw [tiltedSum_ratio]; exact div_pos hu hz⟩

/-- Arbitrary finite class type, true class and signed real contribution. -/
theorem ce_deletion_identity {C : Type*} [Fintype C] (z u : C → ℝ) (y : C) :
    crossEntropy (fun k => z k - u k) y - crossEntropy z y =
      u y + Real.log (tiltedSum z u) := by
  rw [tiltedSum_ratio,Real.log_div (exp_sum_pos (fun k => z k - u k) y).ne'
    (exp_sum_pos z y).ne']
  unfold crossEntropy
  ring

theorem tiltedSum_logit_translation {C : Type*} [Fintype C]
    (z u : C → ℝ) (t : ℝ) : tiltedSum (fun k => z k + t) u = tiltedSum z u := by
  simp only [tiltedSum,softmax_add]

theorem ce_delta_logit_translation {C : Type*} [Fintype C]
    (z u : C → ℝ) (y : C) (t : ℝ) :
    crossEntropy (fun k => z k + t - u k) y - crossEntropy (fun k => z k + t) y =
      crossEntropy (fun k => z k - u k) y - crossEntropy z y := by
  have h : (fun k => z k + t - u k) = (fun k => (z k - u k) + t) := by
    funext k; ring
  rw [h,crossEntropy_add,crossEntropy_add]

/-- The CU1 formula itself is invariant when the contribution is translated by a constant. -/
theorem contribution_translation {C : Type*} [Fintype C]
    (z u : C → ℝ) (y : C) (t : ℝ) :
    (u y + t) + Real.log (tiltedSum z (fun k => u k + t)) =
      u y + Real.log (tiltedSum z u) := by
  have h : (fun k => z k - (u k + t)) = (fun k => (z k - u k) + (-t)) := by
    funext k; ring
  calc
    _ = crossEntropy (fun k => z k - (u k + t)) y - crossEntropy z y :=
      (ce_deletion_identity z (fun k => u k + t) y).symm
    _ = crossEntropy (fun k => z k - u k) y - crossEntropy z y := by
      rw [h,crossEntropy_add]
    _ = _ := ce_deletion_identity z u y

theorem classMean_add_const {C : Type*} [Fintype C] [Nonempty C]
    (v : C → ℝ) (t : ℝ) : classMean (fun k => v k + t) = classMean v + t := by
  have hn : (Fintype.card C : ℝ) ≠ 0 := by exact_mod_cast (ne_of_gt (Fintype.card_pos))
  unfold classMean
  simp only [Finset.sum_add_distrib,Finset.sum_const,Finset.card_univ,nsmul_eq_mul]
  field_simp

theorem centeredVector_add_const {C : Type*} [Fintype C] [Nonempty C]
    (v : C → ℝ) (t : ℝ) : centeredVector (fun k => v k + t) = centeredVector v := by
  funext k
  simp only [centeredVector,classMean_add_const]
  ring

/-- Raw and centered physical contributions differ only by a class-common logit. -/
theorem centered_deletion_observations {C : Type*} [Fintype C]
    (z v : C → ℝ) (a : ℝ) (y : C) :
    (∀ k, softmax (fun l => z l - a * v l) k =
      softmax (fun l => z l - a * centeredVector v l) k) ∧
    crossEntropy (fun k => z k - a * v k) y =
      crossEntropy (fun k => z k - a * centeredVector v k) y := by
  have h : (fun k => z k - a * v k) =
      (fun k => (z k - a * centeredVector v k) + (-a * classMean v)) := by
    funext k; unfold centeredVector; ring
  rw [h]
  exact ⟨fun k => softmax_add _ _ k,crossEntropy_add _ y _⟩

theorem centered_deletion_identity {C : Type*} [Fintype C]
    (z v : C → ℝ) (a : ℝ) (y : C) :
    crossEntropy (fun k => z k - a * v k) y - crossEntropy z y =
      a * centeredVector v y + Real.log (tiltedSum z (fun k => a * centeredVector v k)) := by
  rw [(centered_deletion_observations z v a y).2]
  exact ce_deletion_identity z (fun k => a * centeredVector v k) y

/-- Generic finite, nonempty evaluation sets and arbitrary labels. -/
theorem finite_mean_identity {C I : Type*} [Fintype C] [Fintype I] [Nonempty I]
    (z u : I → C → ℝ) (y : I → C) :
    (∑ i, (crossEntropy (fun k => z i k - u i k) (y i) - crossEntropy (z i) (y i))) /
        (Fintype.card I : ℝ) =
      (∑ i, (u i (y i) + Real.log (tiltedSum (z i) (u i)))) / (Fintype.card I : ℝ) := by
  simp_rw [ce_deletion_identity]

/-- The removed term is derived from the actual tanh affine network's survivor sum. -/
theorem network_delete_logits {C X : Type*} [Fintype C] [Fintype X] {n : ℕ}
    (x : X → ℝ) (w : Fin (n+1) → X → ℝ) (v : Fin (n+1) → C → ℝ)
    (c : C → ℝ) (r : Fin (n+1)) :
    logits x (fun j : Fin n => w (r.succAbove j)) (fun j => v (r.succAbove j)) c =
      fun k => logits x w v c k - activation x (w r) * v r k := by
  funext k
  have h := Fin.sum_univ_succAbove (fun j => activation x (w j) * v j k) r
  unfold logits
  linarith

/-- Physical deletion preserves every survivor's parameters, moments and coordinate ages. -/
theorem physical_delete_fields {d n : ℕ} (S : SourceState d (n+1)) (r : Fin (n+1)) :
    (∀ j i, (physicalDelete S r).core.incoming j i = S.core.incoming (r.succAbove j) i) ∧
    (∀ j k, (physicalDelete S r).core.outgoing j k = S.core.outgoing (r.succAbove j) k) ∧
    (physicalDelete S r).core.bias = S.core.bias ∧
    (physicalDelete S r).core.clock = S.core.clock ∧
    (physicalDelete S r).ids = S.ids ∘ r.succAbove ∧
    (physicalDelete S r).born = S.born ∘ r.succAbove ∧
    (physicalDelete S r).nextId = S.nextId :=
  ⟨fun _ _ => rfl,fun _ _ => rfl,rfl,rfl,rfl,rfl,rfl⟩

theorem source_deleted_logits {d n : ℕ} (S : SourceState d (n+1))
    (x : Fin d → ℝ) (r : Fin (n+1)) :
    stateLogits (physicalDelete S r).core (augment x) =
      fun k => stateLogits S.core (augment x) k -
        activation (augment x) (incomingParameters S.core r) * (S.core.outgoing r k).parameter :=
  network_delete_logits (augment x) (incomingParameters S.core)
    (outgoingParameters S.core) (biasParameters S.core) r

theorem source_centered_contribution {d h : ℕ} (S : SourceState d h)
    (x : Fin d → ℝ) (r : Fin h) (k : Fin 6) :
    centeredContribution S x r k = activation (augment x) (incomingParameters S.core r) *
      centeredVector (outgoingParameters S.core r) k := by
  simp [centeredContribution,classCenteredRow,centeredVector,classMean,outgoingParameters]

theorem source_centered_translation {d h : ℕ} (S : SourceState d h)
    (t : Fin h → ℝ) (x : Fin d → ℝ) (r : Fin h) :
    centeredContribution (rowTranslate t S) x r = centeredContribution S x r := by
  funext k
  rw [source_centered_contribution,source_centered_contribution]
  change activation (augment x) (incomingParameters S.core r) *
    centeredVector (fun l => outgoingParameters S.core r l + t r) k = _
  rw [centeredVector_add_const]

theorem source_deleted_observations {d n : ℕ} (S : SourceState d (n+1))
    (x : Fin d → ℝ) (r : Fin (n+1)) (y : Fin 6) :
    (∀ k, softmax (stateLogits (physicalDelete S r).core (augment x)) k =
      softmax (fun l => stateLogits S.core (augment x) l - centeredContribution S x r l) k) ∧
    rowCE (physicalDelete S r) x y =
      crossEntropy (fun k => stateLogits S.core (augment x) k - centeredContribution S x r k) y := by
  unfold rowCE
  rw [source_deleted_logits]
  simp_rw [source_centered_contribution]
  exact centered_deletion_observations (stateLogits S.core (augment x))
    (outgoingParameters S.core r) (activation (augment x) (incomingParameters S.core r)) y

theorem source_row_identity {d n : ℕ} (S : SourceState d (n+1))
    (x : Fin d → ℝ) (r : Fin (n+1)) (y : Fin 6) :
    rowCE (physicalDelete S r) x y - rowCE S x y =
      centeredContribution S x r y +
        Real.log (tiltedSum (stateLogits S.core (augment x)) (centeredContribution S x r)) := by
  rw [(source_deleted_observations S x r y).2]
  exact ce_deletion_identity (stateLogits S.core (augment x)) (centeredContribution S x r) y

theorem source_immediate_rows {d n : ℕ} (S : SourceState d (n+1))
    (E : SourceBatch d) (r : Fin (n+1)) (i : Fin E.size) :
    immediateRows S E r i = centeredContribution S (E.inputs i) r (E.labels i) +
      Real.log (tiltedSum (stateLogits S.core (augment (E.inputs i)))
        (centeredContribution S (E.inputs i) r)) :=
  source_row_identity S (E.inputs i) r (E.labels i)

theorem source_immediate_mean {d n : ℕ} (S : SourceState d (n+1))
    (E : SourceBatch d) (r : Fin (n+1)) :
    immediateMeans S E r =
      (∑ i, (centeredContribution S (E.inputs i) r (E.labels i) +
        Real.log (tiltedSum (stateLogits S.core (augment (E.inputs i)))
          (centeredContribution S (E.inputs i) r)))) / (E.size : ℝ) := by
  unfold immediateMeans batchMean
  simp_rw [source_immediate_rows]

theorem stable_id_row_identity {d n : ℕ} (S : SourceState d (n+1))
    (E : SourceBatch d) (j : OriginalId S) (i : Fin E.size) :
    stableImmediateRows S E j i =
      centeredContribution S (E.inputs i) (locateId S j.val j.property) (E.labels i) +
        Real.log (tiltedSum (stateLogits S.core (augment (E.inputs i)))
          (centeredContribution S (E.inputs i) (locateId S j.val j.property))) :=
  source_immediate_rows S E (locateId S j.val j.property) i

theorem stable_id_mean_identity {d n : ℕ} (S : SourceState d (n+1))
    (E : SourceBatch d) (j : OriginalId S) :
    stableImmediateMeans S E j =
      (∑ i, (centeredContribution S (E.inputs i) (locateId S j.val j.property) (E.labels i) +
        Real.log (tiltedSum (stateLogits S.core (augment (E.inputs i)))
          (centeredContribution S (E.inputs i) (locateId S j.val j.property))))) / (E.size : ℝ) :=
  source_immediate_mean S E (locateId S j.val j.property)

theorem stable_id_legal {d n : ℕ} (S : SourceState d (n+1)) (hs : SourceValid S)
    (hn : 0 < n) (j : OriginalId S) :
    SourceValid (deleteById S j.val j.property) ∧
    S.ids (locateId S j.val j.property) = j.val ∧
    j.val ∉ Set.range (deleteById S j.val j.property).ids :=
  ⟨deleteById_source_valid S j.val j.property hn hs,locateId_spec S j.val j.property,
    deleteById_removed_absent S j.val j.property hs.1⟩

theorem source_activation_formula {d h : ℕ} (S : SourceState d h) (x : Fin d → ℝ)
    (j : Fin h) : activation (augment x) (incomingParameters S.core j) =
      Real.tanh ((∑ i, x i * W S i j) + hiddenBias S j) := by
  simp [activation,preAct,augment,incomingParameters,W,hiddenBias,Fintype.sum_sum_type]

theorem source_network_formula {d h : ℕ} (S : SourceState d h) (x : Fin d → ℝ) :
    stateLogits S.core (augment x) = fun k =>
      (∑ j, Real.tanh ((∑ i, x i * W S i j) + hiddenBias S j) *
        (S.core.outgoing j k).parameter) + (S.core.bias k).parameter := by
  funext k
  change (∑ j, activation (augment x) (incomingParameters S.core j) *
    (S.core.outgoing j k).parameter) + (S.core.bias k).parameter = _
  simp_rw [source_activation_formula]

/-- Full generic-C CU1 algebra, including class-common invariance and raw/centered deletion. -/
theorem cu1 {C : Type*} [Fintype C] [Nonempty C]
    (z u v : C → ℝ) (y : C) (a : ℝ) :
    (0 < (∑ k, Real.exp (z k)) ∧
      0 < (∑ k, Real.exp (z k - u k)) ∧ 0 < tiltedSum z u) ∧
    (crossEntropy (fun k => z k - u k) y - crossEntropy z y =
      u y + Real.log (tiltedSum z u)) ∧
    (∀ t : ℝ,
      crossEntropy (fun k => z k + t - u k) y - crossEntropy (fun k => z k + t) y =
        crossEntropy (fun k => z k - u k) y - crossEntropy z y) ∧
    (∀ t : ℝ, (u y + t) + Real.log (tiltedSum z (fun k => u k + t)) =
      u y + Real.log (tiltedSum z u)) ∧
    (∀ t : ℝ, centeredVector (fun k => v k + t) = centeredVector v) ∧
    ((∀ k, softmax (fun l => z l - a * v l) k =
        softmax (fun l => z l - a * centeredVector v l) k) ∧
      crossEntropy (fun k => z k - a * v k) y =
        crossEntropy (fun k => z k - a * centeredVector v k) y) ∧
    (crossEntropy (fun k => z k - a * v k) y - crossEntropy z y =
      a * centeredVector v y + Real.log (tiltedSum z (fun k => a * centeredVector v k))) :=
  ⟨positive_normalizers z u y,ce_deletion_identity z u y,ce_delta_logit_translation z u y,
    contribution_translation z u y,centeredVector_add_const v,
    centered_deletion_observations z v a y,centered_deletion_identity z v a y⟩

/-- CU1 on the actual six-class source state, with arbitrary inputs, labels, and nonempty batches.
The whole-coordinate slice equalities include parameters, first/second moments and ages. -/
theorem source_cu1 {d n : ℕ} (S : SourceState d (n+1)) (hs : SourceValid S)
    (hn : 0 < n) (E : SourceBatch d) (r : Fin (n+1)) (j : OriginalId S) :
    (0 < (E.size : ℝ)) ∧
    (SourceValid (physicalDelete S r)) ∧
    ((∀ k i, (physicalDelete S r).core.incoming k i = S.core.incoming (r.succAbove k) i) ∧
      (∀ k l, (physicalDelete S r).core.outgoing k l = S.core.outgoing (r.succAbove k) l) ∧
      (physicalDelete S r).core.bias = S.core.bias ∧
      (physicalDelete S r).core.clock = S.core.clock ∧
      (physicalDelete S r).ids = S.ids ∘ r.succAbove ∧
      (physicalDelete S r).born = S.born ∘ r.succAbove ∧
      (physicalDelete S r).nextId = S.nextId) ∧
    (∀ x : Fin d → ℝ,
      stateLogits (physicalDelete S r).core (augment x) =
        fun k => stateLogits S.core (augment x) k -
          activation (augment x) (incomingParameters S.core r) * (S.core.outgoing r k).parameter) ∧
    (∀ x : Fin d → ℝ, ∀ y : Fin 6,
      (∀ k, softmax (stateLogits (physicalDelete S r).core (augment x)) k =
        softmax (fun l => stateLogits S.core (augment x) l - centeredContribution S x r l) k) ∧
      rowCE (physicalDelete S r) x y =
        crossEntropy (fun k => stateLogits S.core (augment x) k - centeredContribution S x r k) y) ∧
    (∀ i, immediateRows S E r i = centeredContribution S (E.inputs i) r (E.labels i) +
      Real.log (tiltedSum (stateLogits S.core (augment (E.inputs i)))
        (centeredContribution S (E.inputs i) r))) ∧
    (immediateMeans S E r =
      (∑ i, (centeredContribution S (E.inputs i) r (E.labels i) +
        Real.log (tiltedSum (stateLogits S.core (augment (E.inputs i)))
          (centeredContribution S (E.inputs i) r)))) / (E.size : ℝ)) ∧
    (∀ i, stableImmediateRows S E j i =
      centeredContribution S (E.inputs i) (locateId S j.val j.property) (E.labels i) +
        Real.log (tiltedSum (stateLogits S.core (augment (E.inputs i)))
          (centeredContribution S (E.inputs i) (locateId S j.val j.property)))) ∧
    (stableImmediateMeans S E j =
      (∑ i, (centeredContribution S (E.inputs i) (locateId S j.val j.property) (E.labels i) +
        Real.log (tiltedSum (stateLogits S.core (augment (E.inputs i)))
          (centeredContribution S (E.inputs i) (locateId S j.val j.property))))) / (E.size : ℝ)) ∧
    (SourceValid (deleteById S j.val j.property) ∧
      S.ids (locateId S j.val j.property) = j.val ∧
      j.val ∉ Set.range (deleteById S j.val j.property).ids) ∧
    (∀ t x, centeredContribution (rowTranslate t S) x r = centeredContribution S x r) :=
  ⟨evaluation_size_positive E,physicalDelete_source_valid S r hn hs,physical_delete_fields S r,
    fun x => source_deleted_logits S x r,fun x y => source_deleted_observations S x r y,
    source_immediate_rows S E r,source_immediate_mean S E r,stable_id_row_identity S E j,
    stable_id_mean_identity S E j,stable_id_legal S hs hn j,
    fun t x => source_centered_translation S t x r⟩

end
end Project.CeDeletionIdentity
