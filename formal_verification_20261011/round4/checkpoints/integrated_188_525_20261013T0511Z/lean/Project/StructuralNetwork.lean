import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Tactic

set_option autoImplicit false

namespace Project.Network
open scoped BigOperators

/-- A single logit in a fixed finite feature family. -/
noncomputable def logit {ι : Type*} (s : Finset ι) (activation outgoing : ι → ℝ) (bias : ℝ) : ℝ :=
  (∑ j ∈ s, activation j*outgoing j)+bias

/-- Exact cached deletion identity for any activation and any outgoing coordinate. -/
theorem cached_deletion {ι : Type*} [DecidableEq ι] (s : Finset ι)
    (activation outgoing : ι → ℝ) (bias : ℝ) {j : ι} (hj : j∈s) :
    logit (s.erase j) activation outgoing bias =
      logit s activation outgoing bias-activation j*outgoing j := by
  have hh := Finset.sum_erase_add s (fun k => activation k*outgoing k) hj
  unfold logit
  linarith

/-- Zero-activation births preserve logits for arbitrary outgoing rows. -/
theorem zero_activation_birth {ι : Type*} [DecidableEq ι]
    (s t : Finset ι) (hdis : Disjoint s t) (activation outgoing : ι → ℝ)
    (bias : ℝ) (hzero : ∀ j∈t, activation j=0) :
    logit (s∪t) activation outgoing bias = logit s activation outgoing bias := by
  unfold logit
  rw [Finset.sum_union hdis]
  have hh : ∑ j ∈ t, activation j*outgoing j = 0 :=
    Finset.sum_eq_zero (fun j hj => by rw [hzero j hj, zero_mul])
  rw [hh, add_zero]

/-- General split identity; this includes any linear readout with duplicated features. -/
theorem duplicated_activation_split (h v v₁ v₂ : ℝ) (hv : v₁+v₂=v) :
    h*v₁+h*v₂=h*v := by rw [← mul_add, hv]

/-- Exact allocated parameter count of the implemented one-hidden-layer network. -/
def parameterCount (d h classes : ℕ) : ℕ := d*h+h+h*classes+classes

theorem parameter_count (d h classes : ℕ) :
    parameterCount d h classes=(d+classes+1)*h+classes := by
  unfold parameterCount
  ring

/-- Shape deletion removes the prescribed number of allocated coordinates. -/
theorem deletion_count (d h q classes : ℕ) (hq : q≤h) :
    parameterCount d h classes = parameterCount d (h-q) classes+q*(d+classes+1) := by
  rw [parameter_count, parameter_count]
  have : h-q+q=h := Nat.sub_add_cancel hq
  nlinarith

/-- The resident array byte accounting policy, excluding all other process memory. -/
def stateBytes (d h classes : ℕ) : ℕ := 32*parameterCount d h classes+16*h

theorem deletion_bytes (d h q classes : ℕ) (hq : q≤h) :
    stateBytes d h classes=stateBytes d (h-q) classes+q*(32*(d+classes+1)+16) := by
  unfold stateBytes
  rw [deletion_count d h q classes hq]
  have : h-q+q=h := Nat.sub_add_cancel hq
  nlinarith

/-- Real log-sum-exp cross-entropy is invariant to a common logit shift. -/
theorem cross_entropy_shift {ι : Type*} [Fintype ι] [Nonempty ι]
    (z : ι → ℝ) (y : ι) (shift : ℝ) :
    Real.log (∑ k, Real.exp (z k-shift))-(z y-shift) =
      Real.log (∑ k, Real.exp (z k))-z y := by
  have hfactor : (∑ k, Real.exp (z k-shift)) =
      (∑ k, Real.exp (z k))*Real.exp (-shift) := by
    simp_rw [sub_eq_add_neg, Real.exp_add]
    rw [Finset.sum_mul]
  rw [hfactor, Real.log_mul]
  · rw [Real.log_exp]
    ring
  · have : 0 < ∑ k, Real.exp (z k) :=
      Finset.sum_pos (fun i _ => Real.exp_pos (z i)) Finset.univ_nonempty
    exact ne_of_gt this
  · exact ne_of_gt (Real.exp_pos _)

/-- The exact deletion-vs-continuation competitiveness threshold. -/
theorem deletion_competitiveness (delta q oldLoss oldWidth : ℝ)
    (hdelta : delta≤min ((2:ℝ)/1000) (q/1000)) :
    delta≤(2:ℝ)/1000 ∧
      oldLoss+delta+(oldWidth-q)/1000≤oldLoss+oldWidth/1000 := by
  have h₁ := (le_min_iff.mp hdelta).1
  have h₂ := (le_min_iff.mp hdelta).2
  constructor
  · exact h₁
  · linarith

/-- A certified lower loss difference above the same threshold safely rejects. -/
theorem lower_bound_rejection {actual lower q : ℝ}
    (hlower : lower≤actual) (hreject : min ((2:ℝ)/1000) (q/1000)<lower) :
    ¬ (actual≤(2:ℝ)/1000 ∧ actual≤q/1000) := by
  intro h
  have hmin := le_min h.1 h.2
  linarith

end Project.Network
