import Project.NeuralGradients

set_option autoImplicit false

namespace Project.DuplicationGradients
open scoped BigOperators
open Project.NeuralGradients

abbrev Copies {J : Type*} (r : J → ℕ) := Σ j, Fin (r j)

def duplicateU {A J : Type*} (r : J → ℕ) (u : J → A → ℝ) : Copies r → A → ℝ :=
  fun j => u j.1

noncomputable def duplicateV {J C : Type*} (r : J → ℕ) (V : J → C → ℝ) :
    Copies r → C → ℝ := fun j k => V j.1 k / r j.1

theorem duplicate_logits {A J C : Type*} [Fintype A] [Fintype J]
    (r : J → ℕ) (hr : ∀ j, 0 < r j)
    (x : A → ℝ) (u : J → A → ℝ) (V : J → C → ℝ) (c : C → ℝ) :
    logits x (duplicateU r u) (duplicateV r V) c = logits x u V c := by
  funext k
  unfold logits
  congr 1
  rw [Fintype.sum_sigma]
  apply Finset.sum_congr rfl
  intro j _
  simp only [duplicateU, duplicateV, Finset.sum_const, Finset.card_univ,
    Fintype.card_fin, nsmul_eq_mul]
  have hn : (r j : ℝ) ≠ 0 := by exact_mod_cast (hr j).ne'
  field_simp

theorem duplicate_inputGradient {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (r : J → ℕ) (hr : ∀ j, 0 < r j)
    (x : A → ℝ) (u : J → A → ℝ) (V : J → C → ℝ) (c : C → ℝ) (y : C)
    (j : Copies r) (a : A) :
    inputGradient x (duplicateU r u) (duplicateV r V) c y j a =
      inputGradient x u V c y j.1 a / r j.1 := by
  simp only [inputGradient, duplicate_logits r hr, duplicateU, duplicateV,
    ← mul_div_assoc, ← Finset.sum_div]
  ring

theorem duplicate_outputGradient {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (r : J → ℕ) (hr : ∀ j, 0 < r j)
    (x : A → ℝ) (u : J → A → ℝ) (V : J → C → ℝ) (c : C → ℝ) (y : C)
    (j : Copies r) (k : C) :
    outputGradient x (duplicateU r u) (duplicateV r V) c y j k =
      outputGradient x u V c y j.1 k := by
  simp only [outputGradient, duplicate_logits r hr, duplicateU]

theorem duplicate_batchInputGradient {B A J C : Type*} [Fintype B] [Fintype A]
    [Fintype J] [Fintype C] [DecidableEq C] (r : J → ℕ) (hr : ∀ j, 0 < r j)
    (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ) (V : J → C → ℝ)
    (c : C → ℝ) (j : Copies r) (a : A) :
    batchInputGradient X Y (duplicateU r u) (duplicateV r V) c j a =
      batchInputGradient X Y u V c j.1 a / r j.1 := by
  simp only [batchInputGradient, duplicate_inputGradient r hr, ← Finset.sum_div]
  ring

theorem duplicate_batchOutputGradient {B A J C : Type*} [Fintype B] [Fintype A]
    [Fintype J] [Fintype C] [DecidableEq C] (r : J → ℕ) (hr : ∀ j, 0 < r j)
    (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ) (V : J → C → ℝ)
    (c : C → ℝ) (j : Copies r) (k : C) :
    batchOutputGradient X Y (duplicateU r u) (duplicateV r V) c j k =
      batchOutputGradient X Y u V c j.1 k := by
  simp only [batchOutputGradient, duplicate_outputGradient r hr]

theorem duplicate_batchBiasGradient {B A J C : Type*} [Fintype B] [Fintype A]
    [Fintype J] [Fintype C] [DecidableEq C] (r : J → ℕ) (hr : ∀ j, 0 < r j)
    (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ) (V : J → C → ℝ)
    (c : C → ℝ) :
    batchBiasGradient X Y (duplicateU r u) (duplicateV r V) c =
      batchBiasGradient X Y u V c := by
  funext k
  simp only [batchBiasGradient, duplicate_logits r hr]

noncomputable def squaredNorm {A J C : Type*} [Fintype A] [Fintype J] [Fintype C]
    (gU : J → A → ℝ) (gV : J → C → ℝ) (gc : C → ℝ) : ℝ :=
  (∑ j, ∑ a, (gU j a)^2) + (∑ j, ∑ k, (gV j k)^2) + ∑ k, (gc k)^2

noncomputable def weightedSquaredNorm {A J C : Type*} [Fintype A] [Fintype J] [Fintype C]
    (r : J → ℕ) (gU : Copies r → A → ℝ) (gV : Copies r → C → ℝ) (gc : C → ℝ) : ℝ :=
  (∑ j, ((r j.1 : ℝ) * (∑ a, (gU j a)^2) +
    (1 / r j.1) * (∑ k, (gV j k)^2))) + ∑ k, (gc k)^2

/-- Euclidean norm of the flattened real parameter-gradient tensor. -/
noncomputable def gradientNorm {A J C : Type*} [Fintype A] [Fintype J] [Fintype C]
    (gU : J → A → ℝ) (gV : J → C → ℝ) (gc : C → ℝ) : ℝ :=
  Real.sqrt (squaredNorm gU gV gc)

noncomputable def weightedNorm {A J C : Type*} [Fintype A] [Fintype J] [Fintype C]
    (r : J → ℕ) (gU : Copies r → A → ℝ) (gV : Copies r → C → ℝ) (gc : C → ℝ) : ℝ :=
  Real.sqrt (weightedSquaredNorm r gU gV gc)

lemma repeated_weighted_squaredNorm {A J C : Type*} [Fintype A] [Fintype J] [Fintype C]
    (r : J → ℕ) (hr : ∀ j, 0 < r j)
    (gU : J → A → ℝ) (gV : J → C → ℝ) (gc : C → ℝ) :
    weightedSquaredNorm r (fun j a => gU j.1 a / r j.1) (fun j k => gV j.1 k) gc =
      squaredNorm gU gV gc := by
  unfold weightedSquaredNorm squaredNorm
  rw [Fintype.sum_sigma]
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
  rw [← Finset.sum_add_distrib]
  congr 1
  apply Finset.sum_congr rfl
  intro j _
  have hn : (r j : ℝ) ≠ 0 := by exact_mod_cast (hr j).ne'
  simp only [div_pow, ← Finset.sum_div]
  field_simp

lemma repeated_ordinary_squaredNorm {A J C : Type*} [Fintype A] [Fintype J] [Fintype C]
    (r : J → ℕ) (hr : ∀ j, 0 < r j)
    (gU : J → A → ℝ) (gV : J → C → ℝ) (gc : C → ℝ) :
    squaredNorm (fun j : Copies r => fun a => gU j.1 a / r j.1)
      (fun j k => gV j.1 k) gc =
    (∑ j, ((1 / (r j : ℝ)) * (∑ a, (gU j a)^2) +
      (r j : ℝ) * (∑ k, (gV j k)^2))) + ∑ k, (gc k)^2 := by
  unfold squaredNorm
  rw [Fintype.sum_sigma, Fintype.sum_sigma]
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
  rw [← Finset.sum_add_distrib]
  congr 1
  apply Finset.sum_congr rfl
  intro j _
  have hn : (r j : ℝ) ≠ 0 := by exact_mod_cast (hr j).ne'
  simp only [div_pow, ← Finset.sum_div]
  field_simp

/-- Full source R04-C1: actual gradients of nonempty finite mean CE, all-input
function preservation, weighted clipping norm identity and ordinary-norm formula.
The derivative interpretation is established by batchLoss_hasDerivAt. -/
theorem duplication_gradient_clipping_identities {B A J C : Type*}
    [Fintype B] [Nonempty B] [Fintype A] [Fintype J] [Fintype C] [DecidableEq C]
    (r : J → ℕ) (hr : ∀ j, 0 < r j) (X : B → A → ℝ) (Y : B → C)
    (u : J → A → ℝ) (V : J → C → ℝ) (c : C → ℝ) :
    let gU := batchInputGradient X Y u V c
    let gV := batchOutputGradient X Y u V c
    let gc := batchBiasGradient X Y u V c
    let gU' := batchInputGradient X Y (duplicateU r u) (duplicateV r V) c
    let gV' := batchOutputGradient X Y (duplicateU r u) (duplicateV r V) c
    let gc' := batchBiasGradient X Y (duplicateU r u) (duplicateV r V) c
    (∀ x, logits x (duplicateU r u) (duplicateV r V) c = logits x u V c) ∧
    (∀ j a, gU' j a = gU j.1 a / r j.1) ∧
    (∀ j k, gV' j k = gV j.1 k) ∧ gc' = gc ∧
    weightedNorm r gU' gV' gc' = gradientNorm gU gV gc ∧
    (∀ f : ℝ → ℝ, f (weightedNorm r gU' gV' gc') = f (gradientNorm gU gV gc)) ∧
    squaredNorm gU' gV' gc' =
      (∑ j, ((1 / (r j : ℝ)) * (∑ a, (gU j a)^2) +
        (r j : ℝ) * (∑ k, (gV j k)^2))) + ∑ k, (gc k)^2 := by
  dsimp only
  have hU := duplicate_batchInputGradient r hr X Y u V c
  have hV := duplicate_batchOutputGradient r hr X Y u V c
  have hc := duplicate_batchBiasGradient r hr X Y u V c
  have hUeq := funext (fun j => funext (hU j))
  have hVeq := funext (fun j => funext (hV j))
  refine ⟨fun x => duplicate_logits r hr x u V c, hU, hV, hc, ?_, ?_, ?_⟩
  · rw [hUeq, hVeq, hc]
    unfold weightedNorm gradientNorm
    rw [repeated_weighted_squaredNorm r hr]
  · intro f
    rw [hUeq, hVeq, hc]
    unfold weightedNorm gradientNorm
    rw [repeated_weighted_squaredNorm r hr]
  · rw [hUeq, hVeq, hc]
    exact repeated_ordinary_squaredNorm r hr _ _ _

end Project.DuplicationGradients
