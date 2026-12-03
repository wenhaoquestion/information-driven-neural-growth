import Project.GaugeWitnessBasic

set_option autoImplicit false

namespace Project.SixClassWitnessCE
open scoped BigOperators
open Project.NeuralGradients Project.DuplicationConjugacy
open Project.GaugeTranslationSource Project.StableIdDeletion
open Project.DeletionEndpoints Project.GaugeWitnessBasic

noncomputable section

/-- Exact six-class label-zero loss along the centered witness direction. -/
def f (u : ℝ) : ℝ := Real.log (1 + Real.exp (-2 * u) + 4 * Real.exp (-u))

theorem f_strictAnti : StrictAnti f := by
  intro a b hab
  unfold f
  apply Real.log_lt_log
  · positivity
  · have h₂ : Real.exp (-2 * b) < Real.exp (-2 * a) :=
      Real.exp_lt_exp.mpr (by linarith)
    have h₁ : Real.exp (-b) < Real.exp (-a) :=
      Real.exp_lt_exp.mpr (by linarith)
    linarith

theorem crossEntropy_q (u : ℝ) : crossEntropy (fun k : Fin 6 => u * q k) 0 = f u := by
  have hz : (fun k : Fin 6 => u * q k + -u) =
      (fun k => if k = 0 then 0 else if k = 1 then -2 * u else -u) := by
    funext k
    fin_cases k <;> norm_num [q]
    ring
  rw [← Project.GaugeTranslationGradient.crossEntropy_add
    (fun k : Fin 6 => u * q k) 0 (-u), hz]
  simp only [crossEntropy, f]
  norm_num [Fin.sum_univ_succ]
  congr 1
  ring

theorem coefficient_sum : (∑ j : Fin 8, coefficient j) = 21 := by
  norm_num [coefficient, Fin.sum_univ_succ]

theorem surviving_coefficient_sum (r : Fin 8) :
    (∑ j : Fin 7, coefficient (r.succAbove j)) = 21 - coefficient r := by
  have h := Fin.sum_univ_succAbove coefficient r
  rw [coefficient_sum] at h
  linarith

theorem coefficient_positive (r : Fin 8) : 0 < coefficient r := by
  fin_cases r <;> norm_num [coefficient]

theorem initial_activation (x : Fin 5 → ℝ) (j : Fin 8) :
    activation (augment x) (incomingParameters initial.core j) = tau := by
  simp [activation, preAct, augment, incomingParameters, initial,
    initialCoordinate, Fintype.sum_sum_type, tau]

theorem deleted_activation (x : Fin 5 → ℝ) (r : Fin 8) (j : Fin 7) :
    activation (augment x) (incomingParameters (physicalDelete initial r).core j) = tau := by
  exact initial_activation x (r.succAbove j)

theorem initial_logits (x : Fin 5 → ℝ) :
    stateLogits initial.core (augment x) = fun k => (21 * tau) * q k := by
  funext k
  change (∑ j : Fin 8, activation (augment x) (incomingParameters initial.core j) *
    (coefficient j * q k)) + 0 = (21 * tau) * q k
  simp_rw [initial_activation]
  simp only [add_zero, ← mul_assoc, ← Finset.sum_mul, ← Finset.mul_sum, coefficient_sum]
  ring

theorem deleted_logits (x : Fin 5 → ℝ) (r : Fin 8) :
    stateLogits (physicalDelete initial r).core (augment x) =
      fun k => ((21 - coefficient r) * tau) * q k := by
  funext k
  change (∑ j : Fin 7, activation (augment x)
    (incomingParameters (physicalDelete initial r).core j) *
    (coefficient (r.succAbove j) * q k)) + 0 = ((21 - coefficient r) * tau) * q k
  simp_rw [deleted_activation]
  simp only [add_zero, ← mul_assoc, ← Finset.sum_mul, ← Finset.mul_sum,
    surviving_coefficient_sum]
  ring

theorem initial_rowCE (x : Fin 5 → ℝ) : rowCE initial x 0 = f (21 * tau) := by
  unfold rowCE
  rw [initial_logits, crossEntropy_q]

theorem deleted_rowCE (x : Fin 5 → ℝ) (r : Fin 8) :
    rowCE (physicalDelete initial r) x 0 = f ((21 - coefficient r) * tau) := by
  unfold rowCE
  rw [deleted_logits, crossEntropy_q]

theorem deleted_zero_rowCE (x : Fin 5 → ℝ) :
    rowCE (physicalDelete initial 0) x 0 = f (20 * tau) := by
  rw [deleted_rowCE]
  norm_num [coefficient]

theorem deleted_one_rowCE (x : Fin 5 → ℝ) :
    rowCE (physicalDelete initial 1) x 0 = f (19 * tau) := by
  rw [deleted_rowCE]
  norm_num [coefficient]

theorem deleted_other_rowCE (x : Fin 5 → ℝ) (r : Fin 8) (h₀ : r ≠ 0) (h₁ : r ≠ 1) :
    rowCE (physicalDelete initial r) x 0 = f (18 * tau) := by
  rw [deleted_rowCE]
  norm_num [coefficient, h₀, h₁]

theorem repeated_batchMean_constant (n : ℕ) (hn : 0 < n) (v : ℝ) :
    batchMean (repeatedEvaluation n hn) (fun _ => v) = v := by
  have hne : (n : ℝ) ≠ 0 := by exact_mod_cast (Nat.ne_of_gt hn)
  change (∑ _ : Fin n, v) / (n : ℝ) = v
  rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
  field_simp

theorem initial_meanCE (n : ℕ) (hn : 0 < n) :
    meanCE initial (repeatedEvaluation n hn) = f (21 * tau) := by
  rw [meanCE_eq_rowMean]
  change batchMean (repeatedEvaluation n hn) (fun _ => rowCE initial zeroInput 0) = _
  simp_rw [initial_rowCE]
  exact repeated_batchMean_constant n hn _

theorem deleted_meanCE (n : ℕ) (hn : 0 < n) (r : Fin 8) :
    meanCE (physicalDelete initial r) (repeatedEvaluation n hn) =
      f ((21 - coefficient r) * tau) := by
  rw [meanCE_eq_rowMean]
  change batchMean (repeatedEvaluation n hn)
    (fun _ => rowCE (physicalDelete initial r) zeroInput 0) = _
  simp_rw [deleted_rowCE]
  exact repeated_batchMean_constant n hn _

theorem immediate_rows_formula (n : ℕ) (hn : 0 < n) (r : Fin 8)
    (i : Fin (repeatedEvaluation n hn).size) :
    immediateRows initial (repeatedEvaluation n hn) r i =
      f ((21 - coefficient r) * tau) - f (21 * tau) := by
  change rowCE (physicalDelete initial r) zeroInput 0 - rowCE initial zeroInput 0 = _
  rw [deleted_rowCE, initial_rowCE]

theorem immediate_means_formula (n : ℕ) (hn : 0 < n) (r : Fin 8) :
    immediateMeans initial (repeatedEvaluation n hn) r =
      f ((21 - coefficient r) * tau) - f (21 * tau) := by
  rw [immediateMean_correct_reference, deleted_meanCE, initial_meanCE]

theorem immediate_means_positive (n : ℕ) (hn : 0 < n) (r : Fin 8) :
    0 < immediateMeans initial (repeatedEvaluation n hn) r := by
  rw [immediate_means_formula]
  apply sub_pos.mpr
  apply f_strictAnti
  apply mul_lt_mul_of_pos_right _ tau_positive
  have h := coefficient_positive r
  linarith

theorem immediate_means_strict (n : ℕ) (hn : 0 < n) :
    immediateMeans initial (repeatedEvaluation n hn) 0 <
      immediateMeans initial (repeatedEvaluation n hn) 1 := by
  simp only [immediate_means_formula]
  norm_num [coefficient]
  apply f_strictAnti
  exact mul_lt_mul_of_pos_right (by norm_num) tau_positive

theorem immediate_other_formula (n : ℕ) (hn : 0 < n) (r : Fin 8)
    (h₀ : r ≠ 0) (h₁ : r ≠ 1) :
    immediateMeans initial (repeatedEvaluation n hn) r = f (18 * tau) - f (21 * tau) := by
  rw [immediate_means_formula]
  norm_num [coefficient, h₀, h₁]

/-- The stated two-row evaluation has strictly ordered positive immediate effects. -/
theorem evaluation_immediate_strict :
    0 < immediateMeans initial evaluation 0 ∧
    immediateMeans initial evaluation 0 < immediateMeans initial evaluation 1 :=
  ⟨immediate_means_positive 2 (by decide) 0, immediate_means_strict 2 (by decide)⟩

theorem evaluation_all_immediate_positive (r : Fin 8) :
    0 < immediateMeans initial evaluation r := immediate_means_positive 2 (by decide) r

end
end Project.SixClassWitnessCE
