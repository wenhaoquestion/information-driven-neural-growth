import Project.GaugeTranslationBasic
import Project.StructuralNetwork

set_option autoImplicit false

namespace Project.GaugeTranslationGradient
open scoped BigOperators
open Project.NeuralGradients Project.DuplicationConjugacy Project.GaugeTranslationBasic

/-- The class-common scalar produced by translating the outgoing rows. -/
noncomputable def logitShift {A J : Type*} [Fintype A] [Fintype J]
    (x : A → ℝ) (u : J → A → ℝ) (a : J → ℝ) : ℝ :=
  ∑ j, activation x (u j) * a j

theorem logits_translate {A J C : Type*} [Fintype A] [Fintype J]
    (x : A → ℝ) (u : J → A → ℝ) (V : J → C → ℝ) (c : C → ℝ)
    (a : J → ℝ) :
    logits x u (fun j k => V j k + a j) c =
      fun k => logits x u V c k + logitShift x u a := by
  funext k
  simp only [logits, logitShift, mul_add, Finset.sum_add_distrib]
  ring

theorem softmax_add {C : Type*} [Fintype C] (z : C → ℝ) (t : ℝ) (k : C) :
    softmax (fun l => z l + t) k = softmax z k := by
  simp only [softmax, Real.exp_add, ← Finset.sum_mul]
  exact mul_div_mul_right _ _ (Real.exp_ne_zero t)

theorem crossEntropy_add {C : Type*} [Fintype C] (z : C → ℝ) (y : C) (t : ℝ) :
    crossEntropy (fun k => z k + t) y = crossEntropy z y := by
  let : Nonempty C := ⟨y⟩
  simpa only [crossEntropy, sub_neg_eq_add] using Project.Network.cross_entropy_shift z y (-t)

theorem residual_add {C : Type*} [Fintype C] [DecidableEq C]
    (z : C → ℝ) (y k : C) (t : ℝ) :
    residual (fun l => z l + t) y k = residual z y k := by
  simp only [Project.NeuralGradients.residual, softmax_add]

theorem residual_sum_zero {C : Type*} [Fintype C] [DecidableEq C]
    (z : C → ℝ) (y : C) : ∑ k, residual z y k = 0 := by
  simp only [Project.NeuralGradients.residual, Finset.sum_sub_distrib, softmax_sum z y]
  simp

/-- Exact source stabilization at the largest logit. -/
noncomputable def maxLogit {C : Type*} [Fintype C] [Nonempty C] (z : C → ℝ) : ℝ :=
  Finset.univ.sup' Finset.univ_nonempty z

noncomputable def centeredLogits {C : Type*} [Fintype C] [Nonempty C]
    (z : C → ℝ) (k : C) : ℝ := z k - maxLogit z

theorem maxLogit_add {C : Type*} [Fintype C] [Nonempty C]
    (z : C → ℝ) (t : ℝ) : maxLogit (fun k => z k + t) = maxLogit z + t := by
  unfold maxLogit
  symm
  exact Finset.apply_sup'_eq_sup'_comp _ (fun x => x + t) (fun x y => (max_add_add_right x y t).symm)

theorem centeredLogits_add {C : Type*} [Fintype C] [Nonempty C]
    (z : C → ℝ) (t : ℝ) : centeredLogits (fun k => z k + t) = centeredLogits z := by
  funext k
  simp only [centeredLogits, maxLogit_add]
  ring

theorem stable_softmax_eq {C : Type*} [Fintype C] [Nonempty C]
    (z : C → ℝ) (k : C) : softmax (centeredLogits z) k = softmax z k := by
  change softmax (fun l => z l - maxLogit z) k = _
  simpa only [sub_eq_add_neg] using softmax_add z (-maxLogit z) k

theorem stable_crossEntropy_eq {C : Type*} [Fintype C] [Nonempty C]
    (z : C → ℝ) (y : C) : crossEntropy (centeredLogits z) y = crossEntropy z y := by
  change crossEntropy (fun k => z k - maxLogit z) y = _
  simpa only [sub_eq_add_neg] using crossEntropy_add z y (-maxLogit z)

/-- All maximizers, including every tie, are preserved. -/
def maximizers {C : Type*} (z : C → ℝ) : Set C := {k | ∀ l, z l ≤ z k}

theorem maximizers_add {C : Type*} (z : C → ℝ) (t : ℝ) :
    maximizers (fun k => z k + t) = maximizers z := by
  ext k
  simp only [maximizers, Set.mem_ofPred_eq, add_le_add_iff_right]

/-- A fixed selector depending on the set of ties gives identical predictions. -/
theorem tie_selection_add {C : Type*} (pick : Set C → C) (z : C → ℝ) (t : ℝ) :
    pick (maximizers (fun k => z k + t)) = pick (maximizers z) := by
  rw [maximizers_add]

theorem inputGradient_translate {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (x : A → ℝ) (u : J → A → ℝ)
    (V : J → C → ℝ) (c : C → ℝ) (a : J → ℝ) (y : C) (j : J) (b : A) :
    inputGradient x u (fun j k => V j k + a j) c y j b =
      inputGradient x u V c y j b := by
  unfold inputGradient
  rw [logits_translate]
  simp only [residual_add, mul_add, Finset.sum_add_distrib, ← Finset.sum_mul,
    residual_sum_zero, zero_mul, add_zero]

theorem outputGradient_translate {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (x : A → ℝ) (u : J → A → ℝ)
    (V : J → C → ℝ) (c : C → ℝ) (a : J → ℝ) (y : C) (j : J) (k : C) :
    outputGradient x u (fun j k => V j k + a j) c y j k =
      outputGradient x u V c y j k := by
  simp only [outputGradient, logits_translate, residual_add]

theorem biasGradient_translate {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (x : A → ℝ) (u : J → A → ℝ)
    (V : J → C → ℝ) (c : C → ℝ) (a : J → ℝ) (y k : C) :
    residual (logits x u (fun j k => V j k + a j) c) y k =
      residual (logits x u V c) y k := by
  rw [logits_translate, residual_add]

theorem batchLoss_translate {B A J C : Type*} [Fintype B] [Fintype A]
    [Fintype J] [Fintype C] (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ)
    (V : J → C → ℝ) (c : C → ℝ) (a : J → ℝ) :
    batchLoss X Y u (fun j k => V j k + a j) c = batchLoss X Y u V c := by
  simp only [batchLoss, logits_translate, crossEntropy_add]

theorem batchInputGradient_translate {B A J C : Type*} [Fintype B] [Fintype A]
    [Fintype J] [Fintype C] [DecidableEq C] (X : B → A → ℝ) (Y : B → C)
    (u : J → A → ℝ) (V : J → C → ℝ) (c : C → ℝ) (a : J → ℝ) (j : J) (b : A) :
    batchInputGradient X Y u (fun j k => V j k + a j) c j b =
      batchInputGradient X Y u V c j b := by
  simp only [batchInputGradient, inputGradient_translate]

theorem batchOutputGradient_translate {B A J C : Type*} [Fintype B] [Fintype A]
    [Fintype J] [Fintype C] [DecidableEq C] (X : B → A → ℝ) (Y : B → C)
    (u : J → A → ℝ) (V : J → C → ℝ) (c : C → ℝ) (a : J → ℝ) (j : J) (k : C) :
    batchOutputGradient X Y u (fun j k => V j k + a j) c j k =
      batchOutputGradient X Y u V c j k := by
  simp only [batchOutputGradient, outputGradient_translate]

theorem batchBiasGradient_translate {B A J C : Type*} [Fintype B] [Fintype A]
    [Fintype J] [Fintype C] [DecidableEq C] (X : B → A → ℝ) (Y : B → C)
    (u : J → A → ℝ) (V : J → C → ℝ) (c : C → ℝ) (a : J → ℝ) (k : C) :
    batchBiasGradient X Y u (fun j k => V j k + a j) c k =
      batchBiasGradient X Y u V c k := by
  simp only [batchBiasGradient, biasGradient_translate]

theorem stateLogits_translate {A J C : Type*} [Fintype A] [Fintype J]
    (a : J → ℝ) (s : State A J C) (x : A → ℝ) :
    stateLogits (translate a s) x =
      fun k => stateLogits s x k + logitShift x (incomingParameters s) a :=
  logits_translate x (incomingParameters s) (outgoingParameters s) (biasParameters s) a

theorem evaluationCE_translate {A J C : Type*} [Fintype A] [Fintype J] [Fintype C]
    (a : J → ℝ) (s : State A J C) (B : Batch A C) :
    evaluationCE (translate a s) B = evaluationCE s B :=
  batchLoss_translate B.inputs B.labels (incomingParameters s) (outgoingParameters s)
    (biasParameters s) a

/-- Equality holds for every coordinate in every gradient block. -/
theorem rawGradient_translate {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (a : J → ℝ) (B : Batch A C) (s : State A J C) :
    rawGradient B (translate a s) = rawGradient B s := by
  apply Gradient.ext
  · funext j b
    exact batchInputGradient_translate B.inputs B.labels (incomingParameters s)
      (outgoingParameters s) (biasParameters s) a j b
  · funext j k
    exact batchOutputGradient_translate B.inputs B.labels (incomingParameters s)
      (outgoingParameters s) (biasParameters s) a j k
  · funext k
    exact batchBiasGradient_translate B.inputs B.labels (incomingParameters s)
      (outgoingParameters s) (biasParameters s) a k

theorem rawGradient_norm_translate {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (a : J → ℝ) (B : Batch A C) (s : State A J C) :
    norm (rawGradient B (translate a s)) = norm (rawGradient B s) := by
  rw [rawGradient_translate]

theorem clippedGradient_translate {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (factor : ℝ → ℝ)
    (a : J → ℝ) (B : Batch A C) (s : State A J C) :
    clippedGradient factor (rawGradient B (translate a s)) =
      clippedGradient factor (rawGradient B s) := by
  rw [rawGradient_translate]

/-- Explicit bridge to the accepted analytic derivative theorem. -/
theorem rawGradient_is_meanCE_derivative {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (B : Batch A C) (s : State A J C)
    (du : J → A → ℝ) (dV : J → C → ℝ) (dc : C → ℝ) :
    HasDerivAt (fun t => batchLoss B.inputs B.labels
      (fun j b => (s.incoming j b).parameter + t * du j b)
      (fun j k => (s.outgoing j k).parameter + t * dV j k)
      (fun k => (s.bias k).parameter + t * dc k))
      ((∑ j, ∑ b, (rawGradient B s).incoming j b * du j b) +
       (∑ j, ∑ k, (rawGradient B s).outgoing j k * dV j k) +
       ∑ k, (rawGradient B s).bias k * dc k) 0 := by
  let : NeZero B.size := ⟨Nat.ne_of_gt B.positive⟩
  have hh := batchLoss_hasDerivAt B.inputs B.labels
      (fun j b t => (s.incoming j b).parameter + t * du j b)
      (fun j k t => (s.outgoing j k).parameter + t * dV j k)
      (fun k t => (s.bias k).parameter + t * dc k) du dV dc 0
      (fun j b => by simpa using ((hasDerivAt_id (0 : ℝ)).mul_const (du j b)).const_add ((s.incoming j b).parameter))
      (fun j k => by simpa using ((hasDerivAt_id (0 : ℝ)).mul_const (dV j k)).const_add ((s.outgoing j k).parameter))
      (fun k => by simpa using ((hasDerivAt_id (0 : ℝ)).mul_const (dc k)).const_add ((s.bias k).parameter))
  convert hh using 1
  simp only [rawGradient, zero_mul, add_zero]
  unfold incomingParameters outgoingParameters biasParameters
  rfl

end Project.GaugeTranslationGradient
