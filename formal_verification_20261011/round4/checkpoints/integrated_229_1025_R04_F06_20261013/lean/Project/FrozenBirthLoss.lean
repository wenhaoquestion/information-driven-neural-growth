import Project.BirthStep

set_option autoImplicit false
set_option maxHeartbeats 400000

namespace Project.FrozenBirthLoss
open scoped BigOperators
open Project.NeuralGradients Project.BirthStep

/-- Old logits are an arbitrary finite array, with no network-representability
hypothesis. The actual neural old model is one instance. -/
noncomputable def loss {B A K C : Type*} [Fintype B] [Fintype A] [Fintype K]
    [Fintype C] (X : B → A → ℝ) (Y : B → C) (Z₀ : B → C → ℝ)
    (u : K → A → ℝ) (v : K → C → ℝ) : ℝ :=
  (∑ b, crossEntropy (logits (X b) u v (Z₀ b)) (Y b)) / Fintype.card B

noncomputable def moment {B A C : Type*} [Fintype B] [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (Z₀ : B → C → ℝ) (a : A) (k : C) : ℝ :=
  (∑ b, X b a * residual (Z₀ b) (Y b) k) / Fintype.card B

theorem zero_logits {A K C : Type*} [Fintype A] [Fintype K]
    (x : A → ℝ) (v : K → C → ℝ) (z : C → ℝ) :
    logits x (fun _ _ => 0) v z = z := by
  funext k
  simp [logits, activation, preAct]

theorem zero_inputGradient {A K C : Type*} [Fintype A] [Fintype K]
    [Fintype C] [DecidableEq C] (x : A → ℝ) (v : K → C → ℝ)
    (z : C → ℝ) (y : C) (j : K) (a : A) :
    inputGradient x (fun _ _ => 0) v z y j a =
      (∑ k, residual z y k * v j k) * x a := by
  unfold inputGradient
  rw [zero_logits]
  simp [activation, preAct]

theorem mean_inputGradient {B A K C : Type*} [Fintype B] [Fintype A]
    [Fintype K] [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (Z₀ : B → C → ℝ)
    (v : K → C → ℝ) (j : K) (a : A) :
    (∑ b, inputGradient (X b) (fun _ _ => 0) v (Z₀ b) (Y b) j a) / Fintype.card B =
      incoming (moment X Y Z₀) v j a := by
  simp only [zero_inputGradient, incoming, moment, Finset.sum_mul,
    div_mul_eq_mul_div, Finset.sum_div]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro k _
  apply Finset.sum_congr rfl
  intro b _
  ring

theorem fixed_logits_path_derivative {B A K C : Type*} [Fintype B] [Nonempty B]
    [Fintype A] [Fintype K] [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (Z₀ : B → C → ℝ)
    (v : K → C → ℝ) (ψ : K → A → ℝ) :
    HasDerivAt (fun η => loss X Y Z₀ (fun j a => -η * ψ j a) v)
      (-(∑ j, ∑ a, incoming (moment X Y Z₀) v j a * ψ j a)) 0 := by
  have h (b : B) := network_crossEntropy_hasDerivAt (X b)
    (fun j a η => -η * ψ j a) (fun j k _ => v j k) (fun k _ => Z₀ b k)
    (fun j a => -ψ j a) (fun _ _ => 0) (fun _ => 0) (Y b) 0
    (fun j a => by simpa using ((hasDerivAt_id (0 : ℝ)).neg.mul_const (ψ j a)))
    (fun _ _ => hasDerivAt_const _ _) (fun _ => hasDerivAt_const _ _)
  have hh := (HasDerivAt.fun_sum (u := Finset.univ) (fun b _ => h b)).div_const
    (Fintype.card B : ℝ)
  simp only [neg_zero, zero_mul, mul_zero, Finset.sum_const_zero, add_zero,
    mul_neg, Finset.sum_neg_distrib, neg_div] at hh
  rw [mean_double_sum_pairing] at hh
  simp only [mean_inputGradient] at hh
  exact hh

theorem fixed_logits_coefficient {B A K C : Type*} [Fintype B] [Nonempty B]
    [Fintype A] [Fintype K] [Fintype C] [DecidableEq C]
    (X : B → A → ℝ) (Y : B → C) (Z₀ : B → C → ℝ)
    (v : K → C → ℝ) (τ : ℝ) :
    HasDerivAt (fun η => loss X Y Z₀
      (fun j a => -η*phi τ (incoming (moment X Y Z₀) v j a)) v)
      (-(∑ j, score τ (incoming (moment X Y Z₀) v j))) 0 := by
  simpa only [mul_phi, score] using fixed_logits_path_derivative X Y Z₀ v
    (fun j a => phi τ (incoming (moment X Y Z₀) v j a))

theorem zero_gradient_fresh_adam (η β₁ β₂ ε θ : ℝ) :
    Project.Optimizer.adamCoordinate η β₁ β₂ ε θ 0 0 0 (fun _ => 0) 1 = θ := by
  simp [Project.Optimizer.adamCoordinate, Project.Optimizer.firstMoment,
    Project.Optimizer.secondMoment]

theorem zero_incoming_coordinate (τ : ℝ) : phi τ 0 = 0 := by simp [phi]

end Project.FrozenBirthLoss
