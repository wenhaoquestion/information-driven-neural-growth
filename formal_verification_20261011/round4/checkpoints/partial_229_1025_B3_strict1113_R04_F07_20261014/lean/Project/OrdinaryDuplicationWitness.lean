import Project.DuplicationConjugacy

set_option autoImplicit false

namespace Project.OrdinaryDuplicationWitness
open scoped BigOperators
open Project.NeuralGradients Project.DuplicationGradients Project.DuplicationConjugacy

noncomputable def fresh (p : ℝ) : Coordinate := ⟨p,0,0,0⟩
noncomputable def signed (a : ℝ) (k : Fin 2) : ℝ := if k = 0 then a else -a
noncomputable def input : Fin 2 → ℝ := fun _ => 1
noncomputable def initial : State (Fin 2) Unit (Fin 2) where
  incoming _ a := fresh (if a = 0 then 1 else 0)
  outgoing _ k := fresh (signed (1/10) k)
  bias _ := fresh 0
  clock := 0

def replication : Unit → ℕ := fun _ => 2
noncomputable def batch : Batch (Fin 2) (Fin 2) :=
  ⟨1, by norm_num, fun _ => input, fun _ => 0⟩
noncomputable def hidden : ℝ := Real.tanh 1
noncomputable def residualSize : ℝ := 1 / (1+Real.exp (hidden/5))
noncomputable def incomingSize : ℝ := residualSize * (1-hidden^2) / 5

theorem tanh_positive {x : ℝ} (hx : 0 < x) : 0 < Real.tanh x := by
  rw [Real.tanh_eq_sinh_div_cosh]
  exact div_pos (Real.sinh_pos_iff.mpr hx) (Real.cosh_pos x)

theorem hidden_bounds : 0 < hidden ∧ hidden < 1 ∧ 0 < 1-hidden^2 ∧ 1-hidden^2 ≤ 1 := by
  refine ⟨tanh_positive (by norm_num), Real.tanh_lt_one 1, ?_, ?_⟩
  · exact sub_pos.mpr (Real.tanh_sq_lt_one 1)
  · nlinarith [sq_nonneg hidden]

theorem residualSize_bounds : 0 < residualSize ∧ residualSize < 1 := by
  have he := Real.exp_pos (hidden/5)
  constructor
  · exact div_pos (by norm_num) (by linarith)
  · unfold residualSize
    exact (div_lt_one (by linarith)).mpr (by linarith)

theorem incomingSize_bounds : 0 < incomingSize ∧ incomingSize < 1 := by
  have hh := hidden_bounds
  have hs := residualSize_bounds
  unfold incomingSize
  constructor
  · exact div_pos (mul_pos hs.1 hh.2.2.1) (by norm_num)
  · have : residualSize * (1-hidden^2) ≤ residualSize := by nlinarith
    linarith

/-- Fresh actual coordinate-local Adam, with both bias corrections derived. -/
theorem fresh_parameter {β₁ β₂ : ℝ} (hb₁ : β₁ < 1) (hb₂ : β₂ < 1)
    (ε η q p : ℝ) :
    (coordinateStep β₁ β₂ ε η q (fresh p)).parameter = p - η*q/(|q|+ε) := by
  unfold coordinateStep denominator nextFirst nextSecond fresh
  simp only [zero_add, pow_one, mul_zero, zero_add]
  rw [mul_div_cancel_left₀ q (sub_pos.mpr hb₁).ne',
    mul_div_cancel_left₀ (q^2) (sub_pos.mpr hb₂).ne', Real.sqrt_sq_eq_abs]

theorem fresh_denominator {β : ℝ} (hb : β < 1) (ε q p : ℝ) :
    denominator β ε q (fresh p) = |q|+ε := by
  unfold denominator nextSecond fresh
  simp only [zero_add, pow_one, mul_zero, zero_add]
  rw [mul_div_cancel_left₀ (q^2) (sub_pos.mpr hb).ne', Real.sqrt_sq_eq_abs]

theorem fresh_step_negative {β₁ β₂ q : ℝ} (hb₁ : β₁ < 1) (hb₂ : β₂ < 1)
    (hq : q < 0) (η p : ℝ) :
    (coordinateStep β₁ β₂ 0 η q (fresh p)).parameter = p+η := by
  rw [fresh_parameter hb₁ hb₂, add_zero, abs_of_neg hq]
  field_simp [hq.ne]
  ring

theorem fresh_step_positive {β₁ β₂ q : ℝ} (hb₁ : β₁ < 1) (hb₂ : β₂ < 1)
    (hq : 0 < q) (η p : ℝ) :
    (coordinateStep β₁ β₂ 0 η q (fresh p)).parameter = p-η := by
  rw [fresh_parameter hb₁ hb₂, add_zero, abs_of_pos hq, mul_div_cancel_right₀ _ hq.ne']

theorem signed_exp_sum (a : ℝ) :
    ∑ k, Real.exp (signed a k) = Real.exp a + Real.exp (-a) := by
  simp [Fin.sum_univ_two, signed]

theorem signed_softmax_one (a : ℝ) :
    softmax (signed a) 1 = 1/(1+Real.exp (2*a)) := by
  rw [softmax, signed_exp_sum]
  norm_num only [signed, Fin.isValue, Fin.reduceEq, ↓reduceIte]
  have hid : Real.exp a = Real.exp (-a) * Real.exp (2*a) := by
    rw [← Real.exp_add]
    congr 1
    ring
  rw [hid]
  have hn := (Real.exp_pos (-a)).ne'
  have hs : 1+Real.exp (2*a) ≠ 0 := by positivity
  field_simp
  ring

theorem signed_residual (a : ℝ) :
    residual (signed a) 0 = signed (-(1/(1+Real.exp (2*a)))) := by
  have hs := softmax_sum (signed a) (0 : Fin 2)
  rw [Fin.sum_univ_two] at hs
  have h1 := signed_softmax_one a
  simp only [one_div] at h1
  funext k
  fin_cases k <;> simp [NeuralGradients.residual, signed]
  · linarith
  · simpa using h1

theorem initial_logits : stateLogits initial input = signed (hidden/10) := by
  funext k
  fin_cases k <;> norm_num [stateLogits, logits, activation, preAct,
    incomingParameters, outgoingParameters, biasParameters, initial, fresh,
    input, signed, hidden, Fin.sum_univ_two]
  <;> ring

theorem initial_activation (j : Unit) :
    activation input (incomingParameters initial j) = hidden := by
  norm_num [activation, preAct, input, incomingParameters, initial, fresh, hidden, Fin.sum_univ_two]

theorem initial_rawGradient :
    rawGradient batch initial =
      (⟨fun _ _ => -incomingSize, fun _ k => signed (-hidden*residualSize) k,
        signed (-residualSize)⟩ : Gradient (Fin 2) Unit (Fin 2)) := by
  have hδ : NeuralGradients.residual (stateLogits initial input) 0 = signed (-residualSize) := by
    rw [initial_logits, signed_residual]
    simp only [residualSize, show 2*(hidden/10)=hidden/5 by ring]
  apply Gradient.ext
  · funext j a
    change (∑ _ : Fin 1, inputGradient input (incomingParameters initial)
      (outgoingParameters initial) (biasParameters initial) 0 j a) / Fintype.card (Fin 1) = _
    simp only [Fin.sum_univ_one, Fintype.card_fin, Nat.cast_one, div_one]
    unfold inputGradient
    change (∑ k, NeuralGradients.residual (stateLogits initial input) 0 k * signed (1/10) k) *
      (1-(activation input (incomingParameters initial j))^2) * 1 = -incomingSize
    rw [hδ, initial_activation]
    simp [Fin.sum_univ_two, signed, incomingSize]
    ring
  · funext j k
    change (∑ _ : Fin 1, outputGradient input (incomingParameters initial)
      (outgoingParameters initial) (biasParameters initial) 0 j k) / Fintype.card (Fin 1) = _
    simp only [Fin.sum_univ_one, Fintype.card_fin, Nat.cast_one, div_one]
    unfold outputGradient
    change activation input (incomingParameters initial j) *
      NeuralGradients.residual (stateLogits initial input) 0 k = _
    rw [hδ, initial_activation]
    fin_cases k <;> simp [signed]
  · funext k
    change (∑ _ : Fin 1, NeuralGradients.residual (stateLogits initial input) 0 k) /
      Fintype.card (Fin 1) = _
    simpa using congrFun hδ k

theorem duplicate_rawGradient :
    rawGradient batch (embed replication initial) =
      (⟨fun _ _ => -incomingSize/2, fun _ k => signed (-hidden*residualSize) k,
        signed (-residualSize)⟩ : Gradient (Fin 2) (Copies replication) (Fin 2)) := by
  rw [rawGradient_embed replication (by intro j; norm_num [replication]), initial_rawGradient]
  rfl

theorem gradient_sizes_below_one :
    incomingSize^2 < 1 ∧ (hidden*residualSize)^2 < 1 ∧ residualSize^2 < 1 := by
  have hg := incomingSize_bounds
  have hh := hidden_bounds
  have hs := residualSize_bounds
  have hp : 0 < hidden*residualSize := mul_pos hh.1 hs.1
  have hprod : hidden*residualSize < 1 :=
    (mul_le_mul_of_nonneg_right hh.2.1.le hs.1.le).trans_lt (by simpa using hs.2)
  constructor
  · nlinarith
  constructor <;> nlinarith

theorem ordinary_squared_norms :
    squaredNorm (rawGradient batch initial).incoming (rawGradient batch initial).outgoing
        (rawGradient batch initial).bias =
      2*incomingSize^2+2*(hidden*residualSize)^2+2*residualSize^2 ∧
    squaredNorm (rawGradient batch (embed replication initial)).incoming
        (rawGradient batch (embed replication initial)).outgoing
        (rawGradient batch (embed replication initial)).bias =
      incomingSize^2+4*(hidden*residualSize)^2+2*residualSize^2 := by
  constructor
  · rw [initial_rawGradient]
    simp [squaredNorm, signed]
  · rw [duplicate_rawGradient]
    dsimp only [replication]
    simp [squaredNorm, signed]
    norm_num [replication]
    ring

theorem ordinary_norms_below_five :
    norm (rawGradient batch initial) < 5 ∧
      norm (rawGradient batch (embed replication initial)) < 5 := by
  have hs := ordinary_squared_norms
  have hb := gradient_sizes_below_one
  constructor
  · unfold DuplicationConjugacy.norm gradientNorm
    rw [hs.1, Real.sqrt_lt' (by norm_num : (0:ℝ)<5)]
    nlinarith
  · unfold DuplicationConjugacy.norm gradientNorm
    rw [hs.2, Real.sqrt_lt' (by norm_num : (0:ℝ)<5)]
    nlinarith

theorem clippedGradient_inactive {A J C : Type*} [Fintype A] [Fintype J] [Fintype C]
    (g : Gradient A J C) {G : ℝ} (hG : norm g ≤ G) : clippedGradient (clipFactor G) g = g := by
  have hN : 0 ≤ norm g := Real.sqrt_nonneg _
  have hf : clipFactor G (norm g) = 1 := by
    unfold clipFactor
    split_ifs with hz
    · rfl
    · apply min_eq_left
      exact (le_div_iff₀ (lt_of_le_of_ne hN (Ne.symm hz))).mpr (by simpa using hG)
  unfold clippedGradient
  rw [hf]
  apply Gradient.ext <;> simp [scaleGradient]

theorem clipping_inactive :
    clippedGradient (clipFactor 5) (rawGradient batch initial) = rawGradient batch initial ∧
    clippedGradient (clipFactor 5) (rawGradient batch (embed replication initial)) =
      rawGradient batch (embed replication initial) :=
  ⟨clippedGradient_inactive _ ordinary_norms_below_five.1.le,
    clippedGradient_inactive _ ordinary_norms_below_five.2.le⟩

def AllCoordinatesNonzero {A J C : Type*} (g : Gradient A J C) : Prop :=
  (∀ j a, g.incoming j a ≠ 0) ∧ (∀ j k, g.outgoing j k ≠ 0) ∧ (∀ k, g.bias k ≠ 0)

theorem all_gradients_nonzero :
    AllCoordinatesNonzero (rawGradient batch initial) ∧
      AllCoordinatesNonzero (rawGradient batch (embed replication initial)) := by
  have hi := incomingSize_bounds.1.ne'
  have hh := hidden_bounds.1.ne'
  have hs := residualSize_bounds.1.ne'
  rw [initial_rawGradient, duplicate_rawGradient]
  constructor
  · refine ⟨fun _ _ => neg_ne_zero.mpr hi, ?_, ?_⟩
    · intro j k
      fin_cases k <;> simp [signed, hh, hs]
    · intro k
      fin_cases k <;> simp [signed, hs]
  · refine ⟨fun _ _ => div_ne_zero (neg_ne_zero.mpr hi) (by norm_num), ?_, ?_⟩
    · intro j k
      fin_cases k <;> simp [signed, hh, hs]
    · intro k
      fin_cases k <;> simp [signed, hs]

theorem inputCopy_fresh (r p : ℝ) : inputCopy r (fresh p) = fresh p := by
  simp [inputCopy, fresh]

theorem outputCopy_fresh (r p : ℝ) : outputCopy r (fresh p) = fresh (p/r) := by
  simp [outputCopy, fresh]

/-- Both networks use the same ordinary optimizer, ordinary Euclidean clipping,
scalar zero epsilon and scalar learning rate. -/
noncomputable def originalAfter (β₁ β₂ η : ℝ) : State (Fin 2) Unit (Fin 2) :=
  update β₁ β₂ 0 η (clipFactor 5) batch initial
noncomputable def duplicateAfter (β₁ β₂ η : ℝ) : State (Fin 2) (Copies replication) (Fin 2) :=
  update β₁ β₂ 0 η (clipFactor 5) batch (embed replication initial)

theorem original_parameters {β₁ β₂ : ℝ} (hb₁ : β₁ < 1) (hb₂ : β₂ < 1) (η : ℝ) :
    (∀ j a, incomingParameters (originalAfter β₁ β₂ η) j a = (if a=0 then 1 else 0)+η) ∧
    (∀ j, outgoingParameters (originalAfter β₁ β₂ η) j = signed (1/10+η)) ∧
    biasParameters (originalAfter β₁ β₂ η) = signed η := by
  have hi : -incomingSize < 0 := neg_neg_of_pos incomingSize_bounds.1
  have ho : -hidden*residualSize < 0 := mul_neg_of_neg_of_pos (neg_neg_of_pos hidden_bounds.1) residualSize_bounds.1
  have hb : -residualSize < 0 := neg_neg_of_pos residualSize_bounds.1
  unfold originalAfter update
  rw [clipping_inactive.1, initial_rawGradient]
  constructor
  · intro j a
    exact fresh_step_negative hb₁ hb₂ hi η _
  constructor
  · intro j
    funext k
    fin_cases k
    · exact fresh_step_negative hb₁ hb₂ ho η (1/10)
    · change (coordinateStep β₁ β₂ 0 η (-(-hidden*residualSize)) (fresh (-(1/10)))).parameter = -(1/10+η)
      rw [fresh_step_positive hb₁ hb₂ (neg_pos.mpr ho)]
      ring
  · funext k
    fin_cases k
    · change (coordinateStep β₁ β₂ 0 η (-residualSize) (fresh 0)).parameter = η
      simpa using fresh_step_negative hb₁ hb₂ hb η 0
    · change (coordinateStep β₁ β₂ 0 η (-(-residualSize)) (fresh 0)).parameter = -η
      rw [fresh_step_positive hb₁ hb₂ (neg_pos.mpr hb)]
      ring

theorem duplicate_parameters {β₁ β₂ : ℝ} (hb₁ : β₁ < 1) (hb₂ : β₂ < 1) (η : ℝ) :
    (∀ j a, incomingParameters (duplicateAfter β₁ β₂ η) j a = (if a=0 then 1 else 0)+η) ∧
    (∀ j, outgoingParameters (duplicateAfter β₁ β₂ η) j = signed (1/20+η)) ∧
    biasParameters (duplicateAfter β₁ β₂ η) = signed η := by
  have hi : -incomingSize/2 < 0 := div_neg_of_neg_of_pos (neg_neg_of_pos incomingSize_bounds.1) (by norm_num)
  have ho : -hidden*residualSize < 0 := mul_neg_of_neg_of_pos (neg_neg_of_pos hidden_bounds.1) residualSize_bounds.1
  have hb : -residualSize < 0 := neg_neg_of_pos residualSize_bounds.1
  unfold duplicateAfter update
  rw [clipping_inactive.2, duplicate_rawGradient]
  constructor
  · intro j a
    change (coordinateStep β₁ β₂ 0 η (-incomingSize/2)
      (inputCopy 2 (fresh (if a=0 then 1 else 0)))).parameter = _
    rw [inputCopy_fresh]
    exact fresh_step_negative hb₁ hb₂ hi η _
  constructor
  · intro j
    funext k
    change (coordinateStep β₁ β₂ 0 η (signed (-hidden*residualSize) k)
      (outputCopy 2 (fresh (signed (1/10) k)))).parameter = _
    rw [outputCopy_fresh]
    fin_cases k
    · change (coordinateStep β₁ β₂ 0 η (-hidden*residualSize) (fresh ((1/10)/2))).parameter = 1/20+η
      rw [fresh_step_negative hb₁ hb₂ ho]
      norm_num
    · change (coordinateStep β₁ β₂ 0 η (-(-hidden*residualSize)) (fresh ((-(1/10))/2))).parameter = -(1/20+η)
      rw [fresh_step_positive hb₁ hb₂ (neg_pos.mpr ho)]
      ring
  · funext k
    fin_cases k
    · change (coordinateStep β₁ β₂ 0 η (-residualSize) (fresh 0)).parameter = η
      simpa using fresh_step_negative hb₁ hb₂ hb η 0
    · change (coordinateStep β₁ β₂ 0 η (-(-residualSize)) (fresh 0)).parameter = -η
      rw [fresh_step_positive hb₁ hb₂ (neg_pos.mpr hb)]
      ring

theorem positive_updated_denominators {β₂ : ℝ} (hb₂ : β₂ < 1) :
    PositiveDenominators β₂ 0 initial (rawGradient batch initial) ∧
    PositiveDenominators β₂ 0 (embed replication initial) (rawGradient batch (embed replication initial)) := by
  have ho := all_gradients_nonzero.1
  have hd := all_gradients_nonzero.2
  constructor
  · refine ⟨?_, ?_, ?_⟩
    · intro j a
      change 0 < denominator β₂ 0 _ (fresh _)
      rw [fresh_denominator hb₂, add_zero]
      exact abs_pos.mpr (ho.1 j a)
    · intro j k
      change 0 < denominator β₂ 0 _ (fresh _)
      rw [fresh_denominator hb₂, add_zero]
      exact abs_pos.mpr (ho.2.1 j k)
    · intro k
      change 0 < denominator β₂ 0 _ (fresh _)
      rw [fresh_denominator hb₂, add_zero]
      exact abs_pos.mpr (ho.2.2 k)
  · refine ⟨?_, ?_, ?_⟩
    · intro j a
      change 0 < denominator β₂ 0 _ (inputCopy 2 (fresh _))
      rw [inputCopy_fresh, fresh_denominator hb₂, add_zero]
      exact abs_pos.mpr (hd.1 j a)
    · intro j k
      change 0 < denominator β₂ 0 _ (outputCopy 2 (fresh _))
      rw [outputCopy_fresh, fresh_denominator hb₂, add_zero]
      exact abs_pos.mpr (hd.2.1 j k)
    · intro k
      change 0 < denominator β₂ 0 _ (fresh _)
      rw [fresh_denominator hb₂, add_zero]
      exact abs_pos.mpr (hd.2.2 k)

theorem symmetric_logits {J : Type*} [Fintype J] (η v c : ℝ) :
    logits input (fun _ : J => fun a => (if a=0 then 1 else 0)+η)
      (fun _ => signed v) (signed c) =
      signed ((Fintype.card J:ℝ)*Real.tanh (1+2*η)*v+c) := by
  have ha : activation input (fun a => (if a=0 then 1 else 0)+η) = Real.tanh (1+2*η) := by
    unfold activation preAct
    congr 1
    norm_num [input, Fin.sum_univ_two]
    ring
  funext k
  unfold logits
  dsimp only
  rw [ha]
  simp only [Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
  fin_cases k <;> simp [signed] <;> ring

theorem updated_logits {β₁ β₂ : ℝ} (hb₁ : β₁ < 1) (hb₂ : β₂ < 1) (η : ℝ) :
    stateLogits (originalAfter β₁ β₂ η) input =
      signed (Real.tanh (1+2*η)*(1/10+η)+η) ∧
    stateLogits (duplicateAfter β₁ β₂ η) input =
      signed (Real.tanh (1+2*η)*(1/10+2*η)+η) := by
  have ho := original_parameters hb₁ hb₂ η
  have hd := duplicate_parameters hb₁ hb₂ η
  constructor
  · unfold stateLogits
    rw [show incomingParameters (originalAfter β₁ β₂ η) =
      (fun j a => (if a=0 then 1 else 0)+η) from funext (fun j => funext (ho.1 j)),
      funext ho.2.1, ho.2.2, symmetric_logits]
    simp
  · unfold stateLogits
    rw [show incomingParameters (duplicateAfter β₁ β₂ η) =
      (fun j a => (if a=0 then 1 else 0)+η) from funext (fun j => funext (hd.1 j)),
      funext hd.2.1, hd.2.2, symmetric_logits]
    have hc : Fintype.card (Copies replication) = 2 := by
      change Fintype.card (Σ _ : Unit, Fin 2) = 2
      rw [Fintype.card_sigma]
      simp
    rw [hc]
    congr 1
    push_cast
    ring

theorem exact_logit_departure {β₁ β₂ η : ℝ} (hb₁ : β₁ < 1) (hb₂ : β₂ < 1) (hη : 0 < η) :
    stateLogits (duplicateAfter β₁ β₂ η) input 0 - stateLogits (originalAfter β₁ β₂ η) input 0 =
      η*Real.tanh (1+2*η) ∧
    stateLogits (duplicateAfter β₁ β₂ η) input 1 - stateLogits (originalAfter β₁ β₂ η) input 1 =
      -η*Real.tanh (1+2*η) ∧ 0 < η*Real.tanh (1+2*η) := by
  rw [(updated_logits hb₁ hb₂ η).1, (updated_logits hb₁ hb₂ η).2]
  refine ⟨?_, ?_, mul_pos hη (tanh_positive (by linarith))⟩
  · norm_num [signed]
    ring
  · norm_num [signed]
    ring

theorem signed_crossEntropy (a : ℝ) :
    crossEntropy (signed a) 0 = Real.log (1+Real.exp (-2*a)) := by
  unfold crossEntropy
  rw [signed_exp_sum]
  have he : Real.exp (-a) = Real.exp a * Real.exp (-2*a) := by
    rw [← Real.exp_add]
    congr 1
    ring
  have heq : Real.exp a + Real.exp (-a) = Real.exp a * (1+Real.exp (-2*a)) := by
    rw [he]
    ring
  rw [heq, Real.log_mul (Real.exp_pos a).ne' (by positivity), Real.log_exp]
  simp [signed]

theorem binary_observation_strict {a b : ℝ} (hab : a < b) :
    softmax (signed a) 0 < softmax (signed b) 0 ∧
      crossEntropy (signed b) 0 < crossEntropy (signed a) 0 := by
  have hsa := softmax_sum (signed a) (0 : Fin 2)
  have hsb := softmax_sum (signed b) (0 : Fin 2)
  rw [Fin.sum_univ_two] at hsa hsb
  have hp : softmax (signed b) 1 < softmax (signed a) 1 := by
    rw [signed_softmax_one, signed_softmax_one]
    exact one_div_lt_one_div_of_lt (by positivity)
      (by
        have he : Real.exp (2*a) < Real.exp (2*b) := Real.exp_lt_exp.mpr (by linarith)
        linarith)
  constructor
  · linarith
  · rw [signed_crossEntropy, signed_crossEntropy]
    exact Real.log_lt_log (by positivity)
      (by
        have he : Real.exp (-2*b) < Real.exp (-2*a) := Real.exp_lt_exp.mpr (by linarith)
        linarith)

theorem singleton_evaluation {J : Type*} [Fintype J] (S : State (Fin 2) J (Fin 2)) :
    evaluationCE S batch = crossEntropy (stateLogits S input) 0 := by
  change (∑ _ : Fin 1, crossEntropy (stateLogits S input) 0) / Fintype.card (Fin 1) = _
  simp

theorem probability_loss_departure {β₁ β₂ η : ℝ} (hb₁ : β₁ < 1) (hb₂ : β₂ < 1) (hη : 0 < η) :
    softmax (stateLogits (originalAfter β₁ β₂ η) input) 0 <
      softmax (stateLogits (duplicateAfter β₁ β₂ η) input) 0 ∧
    evaluationCE (duplicateAfter β₁ β₂ η) batch < evaluationCE (originalAfter β₁ β₂ η) batch := by
  rw [singleton_evaluation, singleton_evaluation,
    (updated_logits hb₁ hb₂ η).1, (updated_logits hb₁ hb₂ η).2]
  apply binary_observation_strict
  have hp : 0 < η*Real.tanh (1+2*η) := mul_pos hη (tanh_positive (by linarith))
  nlinarith

/-- Full source initialized-network counterexample. The ordinary updates are
actual network-gradient Adam steps; inactive clipping and positive zero-epsilon
denominators are proved, and no terminal-state formula is assumed. -/
theorem ordinary_duplication_counterexample {β₁ β₂ η : ℝ}
    (_hb₁ : 0 < β₁) (hb₁' : β₁ < 1) (_hb₂ : 0 < β₂) (hb₂' : β₂ < 1) (hη : 0 < η) :
    (∀ x, stateLogits (embed replication initial) x = stateLogits initial x) ∧
    (AllCoordinatesNonzero (rawGradient batch initial) ∧
      AllCoordinatesNonzero (rawGradient batch (embed replication initial))) ∧
    (norm (rawGradient batch initial) < 5 ∧ norm (rawGradient batch (embed replication initial)) < 5) ∧
    (PositiveDenominators β₂ 0 initial (clippedGradient (clipFactor 5) (rawGradient batch initial)) ∧
      PositiveDenominators β₂ 0 (embed replication initial)
        (clippedGradient (clipFactor 5) (rawGradient batch (embed replication initial)))) ∧
    (stateLogits (duplicateAfter β₁ β₂ η) input 0 - stateLogits (originalAfter β₁ β₂ η) input 0 =
      η*Real.tanh (1+2*η)) ∧
    (stateLogits (duplicateAfter β₁ β₂ η) input 1 - stateLogits (originalAfter β₁ β₂ η) input 1 =
      -η*Real.tanh (1+2*η)) ∧
    0 < η*Real.tanh (1+2*η) ∧
    softmax (stateLogits (originalAfter β₁ β₂ η) input) 0 <
      softmax (stateLogits (duplicateAfter β₁ β₂ η) input) 0 ∧
    evaluationCE (duplicateAfter β₁ β₂ η) batch < evaluationCE (originalAfter β₁ β₂ η) batch := by
  have hl := exact_logit_departure hb₁' hb₂' hη
  have hp := probability_loss_departure hb₁' hb₂' hη
  refine ⟨embed_logits replication (by intro j; norm_num [replication]) initial,
    all_gradients_nonzero, ordinary_norms_below_five, ?_, hl.1, hl.2.1, hl.2.2, hp.1, hp.2⟩
  rw [clipping_inactive.1, clipping_inactive.2]
  exact positive_updated_denominators hb₂'

/-- The separate source finite-epsilon supporting calculation. An unscaled
incoming epsilon changes a fresh ordinary update, even if another coordinate
block has had its learning rate corrected. -/
theorem finite_epsilon_incoming_obstruction {β₁ β₂ ε η r g : ℝ}
    (hb₁ : β₁ < 1) (hb₂ : β₂ < 1) (hε : 0 < ε) (hη : 0 < η) (hr : 1 < r)
    (hg : g ≠ 0) (p : ℝ) :
    (coordinateStep β₁ β₂ ε η g (fresh p)).parameter = p-η*g/(|g|+ε) ∧
    (coordinateStep β₁ β₂ ε η (g/r) (fresh p)).parameter = p-η*g/(|g|+r*ε) ∧
    (coordinateStep β₁ β₂ ε η g (fresh p)).parameter ≠
      (coordinateStep β₁ β₂ ε η (g/r) (fresh p)).parameter := by
  have hrp : 0 < r := by linarith
  have hd : 0 < |g|+ε := add_pos_of_nonneg_of_pos (abs_nonneg _) hε
  have hdr : 0 < |g|+r*ε := add_pos_of_nonneg_of_pos (abs_nonneg _) (mul_pos hrp hε)
  have heq : (coordinateStep β₁ β₂ ε η (g/r) (fresh p)).parameter = p-η*g/(|g|+r*ε) := by
    rw [fresh_parameter hb₁ hb₂, abs_div, abs_of_pos hrp]
    have hsmall : 0 < |g|/r+ε := add_pos_of_nonneg_of_pos (div_nonneg (abs_nonneg _) hrp.le) hε
    field_simp [hrp.ne', hdr.ne', hsmall.ne']
  refine ⟨fresh_parameter hb₁ hb₂ ε η g p, heq, ?_⟩
  rw [fresh_parameter hb₁ hb₂, heq]
  intro he
  have hc : η*g/(|g|+ε) = η*g/(|g|+r*ε) := by linarith
  have hx := (div_eq_div_iff hd.ne' hdr.ne').mp hc
  have heps : |g|+r*ε = |g|+ε := mul_left_cancel₀ (mul_ne_zero hη.ne' hg) hx
  nlinarith

end Project.OrdinaryDuplicationWitness
