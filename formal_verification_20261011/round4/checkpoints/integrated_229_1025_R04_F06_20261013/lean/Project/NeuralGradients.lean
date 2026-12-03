import Project.OptimizerCoupledLoss
import Mathlib.Analysis.SpecialFunctions.Log.Deriv

set_option autoImplicit false

namespace Project.NeuralGradients
open scoped BigOperators

noncomputable def softmax {C : Type*} [Fintype C] (z : C → ℝ) (k : C) : ℝ :=
  Real.exp (z k) / ∑ l, Real.exp (z l)

noncomputable def crossEntropy {C : Type*} [Fintype C] (z : C → ℝ) (y : C) : ℝ :=
  Real.log (∑ k, Real.exp (z k)) - z y

noncomputable def residual {C : Type*} [Fintype C] [DecidableEq C]
    (z : C → ℝ) (y k : C) : ℝ := softmax z k - if k = y then 1 else 0

theorem exp_sum_pos {C : Type*} [Fintype C] (z : C → ℝ) (y : C) :
    0 < ∑ k, Real.exp (z k) := by
  exact Finset.sum_pos (fun k _ => Real.exp_pos (z k)) ⟨y, Finset.mem_univ _⟩

theorem softmax_sum {C : Type*} [Fintype C] (z : C → ℝ) (y : C) :
    ∑ k, softmax z k = 1 := by
  simp only [softmax, ← Finset.sum_div]
  exact div_self (exp_sum_pos z y).ne'

/-- Actual derivative of log-sum-exp minus the correct-class logit. -/
theorem crossEntropy_hasDerivAt {C : Type*} [Fintype C] [DecidableEq C]
    (z : C → ℝ → ℝ) (dz : C → ℝ) (y : C) (t : ℝ)
    (hz : ∀ k, HasDerivAt (z k) (dz k) t) :
    HasDerivAt (fun s => crossEntropy (fun k => z k s) y)
      (∑ k, residual (fun l => z l t) y k * dz k) t := by
  have hexp := HasDerivAt.fun_sum (u := Finset.univ) (fun k _ => (hz k).exp)
  have hlog := hexp.log (exp_sum_pos (fun k => z k t) y).ne'
  have hh := hlog.sub (hz y)
  apply hh.congr_deriv
  simp only [residual, softmax, sub_mul, Finset.sum_sub_distrib, div_mul_eq_mul_div,
    ← Finset.sum_div]
  simp

/-- The source derivative form, obtained from the actual tanh derivative. -/
theorem tanh_hasDerivAt (a : ℝ) : HasDerivAt Real.tanh (1 - (Real.tanh a)^2) a := by
  convert Project.Optimizer.tanh_hasDerivAt a using 1
  rw [Real.tanh_eq_sinh_div_cosh]
  have hc : Real.cosh a ≠ 0 := (Real.cosh_pos a).ne'
  field_simp
  nlinarith [Real.cosh_sq_sub_sinh_sq a]

noncomputable def preAct {A : Type*} [Fintype A] (x u : A → ℝ) : ℝ := ∑ a, x a * u a

noncomputable def activation {A : Type*} [Fintype A] (x u : A → ℝ) : ℝ :=
  Real.tanh (preAct x u)

noncomputable def logits {A J C : Type*} [Fintype A] [Fintype J]
    (x : A → ℝ) (u : J → A → ℝ) (V : J → C → ℝ) (c : C → ℝ) (k : C) : ℝ :=
  (∑ j, activation x (u j) * V j k) + c k

noncomputable def inputGradient {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (x : A → ℝ) (u : J → A → ℝ)
    (V : J → C → ℝ) (c : C → ℝ) (y : C) (j : J) (a : A) : ℝ :=
  (∑ k, residual (logits x u V c) y k * V j k) *
    (1 - (activation x (u j))^2) * x a

noncomputable def outputGradient {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (x : A → ℝ) (u : J → A → ℝ)
    (V : J → C → ℝ) (c : C → ℝ) (y : C) (j : J) (k : C) : ℝ :=
  activation x (u j) * residual (logits x u V c) y k

/-- Directional derivative along arbitrary differentiable parameter paths;
no formula for the network gradient is assumed. -/
theorem logits_hasDerivAt {A J C : Type*} [Fintype A] [Fintype J]
    (x : A → ℝ) (u : J → A → ℝ → ℝ) (V : J → C → ℝ → ℝ) (c : C → ℝ → ℝ)
    (du : J → A → ℝ) (dV : J → C → ℝ) (dc : C → ℝ) (k : C) (t : ℝ)
    (hu : ∀ j a, HasDerivAt (u j a) (du j a) t)
    (hV : ∀ j k, HasDerivAt (V j k) (dV j k) t)
    (hc : ∀ k, HasDerivAt (c k) (dc k) t) :
    HasDerivAt (fun s => logits x (fun j a => u j a s) (fun j k => V j k s)
      (fun k => c k s) k)
      ((∑ j, (((1 - (activation x (fun a => u j a t))^2) *
        preAct x (du j)) * V j k t + activation x (fun a => u j a t) * dV j k)) + dc k) t := by
  have hact (j : J) : HasDerivAt (fun s => activation x (fun a => u j a s))
      ((1 - (activation x (fun a => u j a t))^2) * preAct x (du j)) t := by
    exact (tanh_hasDerivAt _).comp t
      (HasDerivAt.fun_sum (u := Finset.univ) (fun a _ => (hu j a).const_mul (x a)))
  exact (HasDerivAt.fun_sum (u := Finset.univ) (fun j _ => (hact j).mul (hV j k))).add (hc k)

/-- The complete gradient pairing for incoming weights (including a bias
coordinate), outgoing weights and the output bias is derived by the chain rule. -/
theorem network_crossEntropy_hasDerivAt {A J C : Type*} [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C]
    (x : A → ℝ) (u : J → A → ℝ → ℝ) (V : J → C → ℝ → ℝ) (c : C → ℝ → ℝ)
    (du : J → A → ℝ) (dV : J → C → ℝ) (dc : C → ℝ) (y : C) (t : ℝ)
    (hu : ∀ j a, HasDerivAt (u j a) (du j a) t)
    (hV : ∀ j k, HasDerivAt (V j k) (dV j k) t)
    (hc : ∀ k, HasDerivAt (c k) (dc k) t) :
    let u₀ := fun j a => u j a t
    let V₀ := fun j k => V j k t
    let c₀ := fun k => c k t
    HasDerivAt (fun s => crossEntropy (logits x (fun j a => u j a s)
      (fun j k => V j k s) (fun k => c k s)) y)
      ((∑ j, ∑ a, inputGradient x u₀ V₀ c₀ y j a * du j a) +
       (∑ j, ∑ k, outputGradient x u₀ V₀ c₀ y j k * dV j k) +
       ∑ k, residual (logits x u₀ V₀ c₀) y k * dc k) t := by
  dsimp only
  have hh := crossEntropy_hasDerivAt _ _ y t
    (fun k => logits_hasDerivAt x u V c du dV dc k t hu hV hc)
  apply hh.congr_deriv
  simp only [inputGradient, outputGradient, preAct, mul_add, Finset.mul_sum,
    Finset.sum_mul, Finset.sum_add_distrib]
  congr 2
  · rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro j _
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro a _
    apply Finset.sum_congr rfl
    intro k _
    ring
  · rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro j _
    apply Finset.sum_congr rfl
    intro k _
    ring

/-- An explicit augmented-input bridge recovers W, hidden bias, V and c of
the earlier tensor model. -/
def augment {I : Type*} (x : I → ℝ) : I ⊕ Unit → ℝ := Sum.elim x (fun _ => 1)
def augmentWeights {I J : Type*} (W : I → J → ℝ) (b : J → ℝ) (j : J) : I ⊕ Unit → ℝ :=
  Sum.elim (fun i => W i j) (fun _ => b j)

theorem augmented_logits_eq {I J C : Type*} [Fintype I] [Fintype J]
    (x : I → ℝ) (W : I → J → ℝ) (b : J → ℝ) (V : J → C → ℝ) (c : C → ℝ) :
    logits (augment x) (augmentWeights W b) V c =
      Project.Optimizer.networkLogits x W b V c := by
  funext k
  simp [logits, activation, preAct, augment, augmentWeights,
    Project.Optimizer.networkLogits, Project.Optimizer.preAct, Fintype.sum_sum_type]


noncomputable def batchLoss {B A J C : Type*} [Fintype B] [Fintype A] [Fintype J]
    [Fintype C] (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ)
    (V : J → C → ℝ) (c : C → ℝ) : ℝ :=
  (∑ b, crossEntropy (logits (X b) u V c) (Y b)) / Fintype.card B

noncomputable def batchInputGradient {B A J C : Type*} [Fintype B] [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ)
    (V : J → C → ℝ) (c : C → ℝ) (j : J) (a : A) : ℝ :=
  (∑ b, inputGradient (X b) u V c (Y b) j a) / Fintype.card B

noncomputable def batchOutputGradient {B A J C : Type*} [Fintype B] [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ)
    (V : J → C → ℝ) (c : C → ℝ) (j : J) (k : C) : ℝ :=
  (∑ b, outputGradient (X b) u V c (Y b) j k) / Fintype.card B

noncomputable def batchBiasGradient {B A J C : Type*} [Fintype B] [Fintype A] [Fintype J]
    [Fintype C] [DecidableEq C] (X : B → A → ℝ) (Y : B → C) (u : J → A → ℝ)
    (V : J → C → ℝ) (c : C → ℝ) (k : C) : ℝ :=
  (∑ b, residual (logits (X b) u V c) (Y b) k) / Fintype.card B

lemma mean_sum_pairing {B I : Type*} [Fintype B] [Fintype I]
    (g : B → I → ℝ) (v : I → ℝ) (n : ℝ) :
    (∑ b, ∑ i, g b i * v i) / n = ∑ i, ((∑ b, g b i) / n) * v i := by
  rw [Finset.sum_comm]
  simp only [Finset.sum_div, Finset.sum_mul, div_mul_eq_mul_div]

lemma mean_double_sum_pairing {B I J : Type*} [Fintype B] [Fintype I] [Fintype J]
    (g : B → I → J → ℝ) (v : I → J → ℝ) (n : ℝ) :
    (∑ b, ∑ i, ∑ j, g b i j * v i j) / n =
      ∑ i, ∑ j, ((∑ b, g b i j) / n) * v i j := by
  rw [Finset.sum_comm, Finset.sum_div]
  apply Finset.sum_congr rfl
  intro i _
  exact mean_sum_pairing (fun b j => g b i j) (v i) n

/-- The arrays used in the duplication and birth analysis are derivatives of
actual nonempty minibatch mean CE, including all trainable bias coordinates. -/
theorem batchLoss_hasDerivAt {B A J C : Type*} [Fintype B] [Nonempty B]
    [Fintype A] [Fintype J] [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C)
    (u : J → A → ℝ → ℝ) (V : J → C → ℝ → ℝ) (c : C → ℝ → ℝ)
    (du : J → A → ℝ) (dV : J → C → ℝ) (dc : C → ℝ) (t : ℝ)
    (hu : ∀ j a, HasDerivAt (u j a) (du j a) t)
    (hV : ∀ j k, HasDerivAt (V j k) (dV j k) t)
    (hc : ∀ k, HasDerivAt (c k) (dc k) t) :
    let u₀ := fun j a => u j a t
    let V₀ := fun j k => V j k t
    let c₀ := fun k => c k t
    HasDerivAt (fun s => batchLoss X Y (fun j a => u j a s)
      (fun j k => V j k s) (fun k => c k s))
      ((∑ j, ∑ a, batchInputGradient X Y u₀ V₀ c₀ j a * du j a) +
       (∑ j, ∑ k, batchOutputGradient X Y u₀ V₀ c₀ j k * dV j k) +
       ∑ k, batchBiasGradient X Y u₀ V₀ c₀ k * dc k) t := by
  dsimp only
  have hh := (HasDerivAt.fun_sum (u := Finset.univ) (fun b _ =>
    network_crossEntropy_hasDerivAt (X b) u V c du dV dc (Y b) t hu hV hc)).div_const
      (Fintype.card B : ℝ)
  apply hh.congr_deriv
  simp only [Finset.sum_add_distrib, add_div, batchInputGradient, batchOutputGradient,
    batchBiasGradient]
  rw [mean_double_sum_pairing, mean_double_sum_pairing, mean_sum_pairing]

end Project.NeuralGradients
