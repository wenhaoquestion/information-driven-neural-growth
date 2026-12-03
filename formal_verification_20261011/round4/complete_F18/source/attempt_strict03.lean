import Project.CeDeletionIdentity
import Project.CenteredUtility

set_option autoImplicit false

namespace Project.CenteredUtilityEnvelope
open scoped BigOperators
open Project.NeuralGradients Project.DuplicationConjugacy
open Project.GaugeTranslationBasic Project.GaugeTranslationSource Project.GaugeTranslationGradient
open Project.StableIdDeletion Project.DeletionEndpoints Project.RawNormWitness
open Project.CeDeletionIdentity

noncomputable section

def maximum {C : Type*} [Fintype C] [Nonempty C] (u : C → ℝ) : ℝ :=
  Finset.univ.sup' Finset.univ_nonempty u

def minimum {C : Type*} [Fintype C] [Nonempty C] (u : C → ℝ) : ℝ :=
  Finset.univ.inf' Finset.univ_nonempty u

def spread {C : Type*} [Fintype C] [Nonempty C] (u : C → ℝ) : ℝ :=
  maximum u - minimum u

/-- The actual Euclidean L2 norm, not the sup norm on functions. -/
def l2Norm {C : Type*} [Fintype C] (u : C → ℝ) : ℝ :=
  ‖(WithLp.toLp 2 u : EuclideanSpace ℝ C)‖

def finiteMean {I : Type*} [Fintype I] (v : I → ℝ) : ℝ :=
  (∑ i, v i) / (Fintype.card I : ℝ)

theorem extrema_bounds {C : Type*} [Fintype C] [Nonempty C] (u : C → ℝ) (k : C) :
    minimum u ≤ u k ∧ u k ≤ maximum u := by
  exact ⟨Finset.inf'_le _ (Finset.mem_univ k),Finset.le_sup' _ (Finset.mem_univ k)⟩

theorem exponential_enclosure {C : Type*} [Fintype C] [Nonempty C]
    (p u : C → ℝ) (hp : ∀ k, 0 ≤ p k) (hs : ∑ k, p k = 1) :
    Real.exp (-maximum u) ≤ ∑ k, p k * Real.exp (-u k) ∧
    (∑ k, p k * Real.exp (-u k)) ≤ Real.exp (-minimum u) := by
  constructor
  · calc
      Real.exp (-maximum u) = ∑ k, p k * Real.exp (-maximum u) := by
        rw [← Finset.sum_mul,hs,one_mul]
      _ ≤ _ := Finset.sum_le_sum fun k _ => mul_le_mul_of_nonneg_left
        (Real.exp_le_exp.mpr (neg_le_neg (extrema_bounds u k).2)) (hp k)
  · calc
      _ ≤ ∑ k, p k * Real.exp (-minimum u) := Finset.sum_le_sum fun k _ =>
        mul_le_mul_of_nonneg_left
          (Real.exp_le_exp.mpr (neg_le_neg (extrema_bounds u k).1)) (hp k)
      _ = _ := by rw [← Finset.sum_mul,hs,one_mul]

theorem log_enclosure {C : Type*} [Fintype C] [Nonempty C]
    (p u : C → ℝ) (hp : ∀ k, 0 ≤ p k) (hs : ∑ k, p k = 1) :
    0 < (∑ k, p k * Real.exp (-u k)) ∧
    -maximum u ≤ Real.log (∑ k, p k * Real.exp (-u k)) ∧
    Real.log (∑ k, p k * Real.exp (-u k)) ≤ -minimum u := by
  rcases exponential_enclosure p u hp hs with ⟨hl,hu⟩
  have hpos := lt_of_lt_of_le (Real.exp_pos (-maximum u)) hl
  refine ⟨hpos,?_,?_⟩
  · simpa only [Real.log_exp] using Real.log_le_log (Real.exp_pos (-maximum u)) hl
  · simpa only [Real.log_exp] using Real.log_le_log hpos hu

theorem ce_interval {C : Type*} [Fintype C] [Nonempty C]
    (z u : C → ℝ) (y : C) :
    u y - maximum u ≤ crossEntropy (fun k => z k - u k) y - crossEntropy z y ∧
    crossEntropy (fun k => z k - u k) y - crossEntropy z y ≤ u y - minimum u := by
  have h := log_enclosure (softmax z) u
    (fun k => le_of_lt (div_pos (Real.exp_pos _) (exp_sum_pos z y))) (softmax_sum z y)
  change 0 < tiltedSum z u ∧ -maximum u ≤ Real.log (tiltedSum z u) ∧
    Real.log (tiltedSum z u) ≤ -minimum u at h
  rw [ce_deletion_identity]
  change u y - maximum u ≤ u y + Real.log (tiltedSum z u) ∧
    u y + Real.log (tiltedSum z u) ≤ u y - minimum u
  exact ⟨by linarith [h.2.1],by linarith [h.2.2]⟩

theorem ce_abs_spread {C : Type*} [Fintype C] [Nonempty C]
    (z u : C → ℝ) (y : C) :
    |crossEntropy (fun k => z k - u k) y - crossEntropy z y| ≤ spread u := by
  rcases ce_interval z u y with ⟨hl,hu⟩
  rcases extrema_bounds u y with ⟨hy1,hy2⟩
  unfold spread
  exact abs_le.mpr ⟨by linarith,by linarith⟩

theorem difference_l2 {C : Type*} [Fintype C] (u : C → ℝ) (r s : C) :
    u r - u s ≤ Real.sqrt 2 * l2Norm u := by
  classical
  have hn : 0 ≤ l2Norm u := norm_nonneg _
  have hsq : (l2Norm u)^2 = ∑ k, (u k)^2 := EuclideanSpace.real_norm_sq_eq _
  have hsqrt : (Real.sqrt 2)^2 = (2 : ℝ) := Real.sq_sqrt (by norm_num)
  have hprod : 0 ≤ Real.sqrt 2 * l2Norm u := mul_nonneg (Real.sqrt_nonneg _) hn
  by_cases hrs : r = s
  · subst s; simpa using hprod
  · have hsub : ({r,s} : Finset C) ⊆ Finset.univ := Finset.subset_univ _
    have hsum := Finset.sum_le_sum_of_subset_of_nonneg hsub
      (fun k _ _ => sq_nonneg (u k))
    have hp : (u r)^2 + (u s)^2 ≤ ∑ k, (u k)^2 := by
      simpa [Finset.sum_pair hrs] using hsum
    have hdiff : (u r - u s)^2 ≤ (Real.sqrt 2 * l2Norm u)^2 := by
      nlinarith [sq_nonneg (u r + u s)]
    nlinarith [sq_nonneg (u r - u s - Real.sqrt 2 * l2Norm u)]

theorem spread_l2 {C : Type*} [Fintype C] [Nonempty C] (u : C → ℝ) :
    spread u ≤ Real.sqrt 2 * l2Norm u := by
  classical
  obtain ⟨r,_,hr⟩ := Finset.exists_mem_eq_sup' Finset.univ_nonempty u
  obtain ⟨s,_,hs⟩ := Finset.exists_mem_eq_inf' Finset.univ_nonempty u
  exact (show maximum u - minimum u ≤ _ by rw [maximum,minimum,hr,hs]; exact difference_l2 u r s)

theorem l2_scaled {C : Type*} [Fintype C] (a : ℝ) (v : C → ℝ) :
    l2Norm (fun k => a * v k) = |a| * l2Norm v := by
  change ‖a • (WithLp.toLp 2 v : EuclideanSpace ℝ C)‖ = _
  rw [norm_smul,Real.norm_eq_abs]; rfl

theorem tanh_abs_lt_one (t : ℝ) : |Real.tanh t| < 1 :=
  abs_lt.mpr ⟨Real.neg_one_lt_tanh t,Real.tanh_lt_one t⟩

theorem centered_ce_envelope {C : Type*} [Fintype C] [Nonempty C]
    (z v : C → ℝ) (a : ℝ) (y : C) :
    |crossEntropy (fun k => z k - a * v k) y - crossEntropy z y| ≤
      Real.sqrt 2 * l2Norm (fun k => a * centeredVector v k) ∧
    Real.sqrt 2 * l2Norm (fun k => a * centeredVector v k) =
      Real.sqrt 2 * |a| * l2Norm (centeredVector v) := by
  rw [(centered_deletion_observations z v a y).2]
  exact ⟨(ce_abs_spread z _ y).trans (spread_l2 _),by rw [l2_scaled]; ring⟩

theorem mean_mono {I : Type*} [Fintype I] (v w : I → ℝ) (h : ∀ i, v i ≤ w i) :
    finiteMean v ≤ finiteMean w :=
  div_le_div_of_nonneg_right (Finset.sum_le_sum fun i _ => h i) (Nat.cast_nonneg _)

theorem mean_const {I : Type*} [Fintype I] [Nonempty I] (b : ℝ) :
    finiteMean (fun _ : I => b) = b := by
  have hn : (Fintype.card I : ℝ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  simp only [finiteMean,Finset.sum_const,Finset.card_univ,nsmul_eq_mul]
  field_simp

theorem mean_abs {I : Type*} [Fintype I] (v : I → ℝ) :
    |finiteMean v| ≤ finiteMean (fun i => |v i|) := by
  unfold finiteMean
  rw [abs_div]
  rw [abs_of_nonneg (show (0 : ℝ) ≤ Fintype.card I by positivity)]
  exact div_le_div_of_nonneg_right (Finset.abs_sum_le_sum_abs _ _) (Nat.cast_nonneg _)

theorem mean_envelope {I : Type*} [Fintype I] [Nonempty I]
    (δ a : I → ℝ) (b : ℝ) (hb : 0 ≤ b)
    (hδ : ∀ i, |δ i| ≤ b * |a i|) (ha : ∀ i, |a i| ≤ 1) :
    |finiteMean δ| ≤ finiteMean (fun i => |δ i|) ∧
    finiteMean (fun i => |δ i|) ≤ b * finiteMean (fun i => |a i|) ∧
    b * finiteMean (fun i => |a i|) ≤ b := by
  refine ⟨mean_abs δ,?_,?_⟩
  · calc
      _ ≤ finiteMean (fun i => b * |a i|) := mean_mono _ _ hδ
      _ = _ := by simp only [finiteMean,← Finset.mul_sum]; ring
  · have hm : finiteMean (fun i => |a i|) ≤ 1 := (mean_mono _ _ ha).trans_eq (mean_const 1)
    simpa using mul_le_mul_of_nonneg_left hm hb

theorem tanh_mean_envelope {C I : Type*} [Fintype C] [Nonempty C]
    [Fintype I] [Nonempty I] (z : I → C → ℝ) (v : C → ℝ)
    (t : I → ℝ) (y : I → C) :
    let δ := fun i => crossEntropy (fun k => z i k - Real.tanh (t i) * v k) (y i) -
      crossEntropy (z i) (y i)
    |finiteMean δ| ≤ finiteMean (fun i => |δ i|) ∧
    finiteMean (fun i => |δ i|) ≤ Real.sqrt 2 * l2Norm (centeredVector v) *
      finiteMean (fun i => |Real.tanh (t i)|) ∧
    Real.sqrt 2 * l2Norm (centeredVector v) * finiteMean (fun i => |Real.tanh (t i)|) ≤
      Real.sqrt 2 * l2Norm (centeredVector v) := by
  apply mean_envelope _ _ _ (mul_nonneg (Real.sqrt_nonneg _) (norm_nonneg _))
  · intro i
    have h := centered_ce_envelope (z i) v (Real.tanh (t i)) (y i)
    rw [h.2] at h
    simpa only [l2Norm,mul_assoc,mul_left_comm,mul_comm] using h.1
  · intro i; exact le_of_lt (tanh_abs_lt_one _)

/-- Full generic CU4: actual CE, unsquared Euclidean norm, arbitrary signed activation. -/
theorem cu4 {C : Type*} [Fintype C] [Nonempty C] (z v : C → ℝ) (a : ℝ) (y : C) :
    let u := fun k => a * centeredVector v k
    (Real.exp (-maximum u) ≤ tiltedSum z u ∧ tiltedSum z u ≤ Real.exp (-minimum u)) ∧
    (0 < tiltedSum z u ∧ -maximum u ≤ Real.log (tiltedSum z u) ∧
      Real.log (tiltedSum z u) ≤ -minimum u) ∧
    (u y - maximum u ≤ crossEntropy (fun k => z k - a * v k) y - crossEntropy z y ∧
      crossEntropy (fun k => z k - a * v k) y - crossEntropy z y ≤ u y - minimum u) ∧
    (|crossEntropy (fun k => z k - a * v k) y - crossEntropy z y| ≤ spread u) ∧
    (spread u ≤ Real.sqrt 2 * l2Norm u) ∧
    (Real.sqrt 2 * l2Norm u = Real.sqrt 2 * |a| * l2Norm (centeredVector v)) := by
  dsimp only
  have hp : ∀ k, 0 ≤ softmax z k := fun k => le_of_lt (div_pos (Real.exp_pos _) (exp_sum_pos z y))
  refine ⟨exponential_enclosure (softmax z) (fun k => a * centeredVector v k) hp (softmax_sum z y),log_enclosure (softmax z) (fun k => a * centeredVector v k) hp (softmax_sum z y),?_,?_,spread_l2 _,?_⟩
  · rw [(centered_deletion_observations z v a y).2]; exact ce_interval z (fun k => a * centeredVector v k) y
  · rw [(centered_deletion_observations z v a y).2]; exact ce_abs_spread z (fun k => a * centeredVector v k) y
  · rw [l2_scaled]; ring

theorem source_activation_bound {d h : ℕ} (S : SourceState d h) (x : Fin d → ℝ) (r : Fin h) :
    |activation (augment x) (incomingParameters S.core r)| < 1 := tanh_abs_lt_one _

theorem source_row_bound {d n : ℕ} (S : SourceState d (n+1)) (x : Fin d → ℝ)
    (r : Fin (n+1)) (y : Fin 6) :
    |rowCE (physicalDelete S r) x y - rowCE S x y| ≤
      Real.sqrt 2 * l2Norm (classCenteredRow S r) *
        |activation (augment x) (incomingParameters S.core r)| := by
  rw [(source_deleted_observations S x r y).2]
  have h := (ce_abs_spread (stateLogits S.core (augment x)) (centeredContribution S x r) y).trans
    (spread_l2 (centeredContribution S x r))
  change |_ - _| ≤ _ at h
  have he : centeredContribution S x r = fun k =>
      activation (augment x) (incomingParameters S.core r) * classCenteredRow S r k := rfl
  rw [he,l2_scaled] at h
  simpa only [rowCE,centeredContribution,mul_assoc,mul_left_comm,mul_comm] using h

theorem source_mean_envelope {d n : ℕ} (S : SourceState d (n+1)) (E : SourceBatch d)
    (r : Fin (n+1)) :
    |immediateMeans S E r| ≤ batchMean E (fun i => |immediateRows S E r i|) ∧
    batchMean E (fun i => |immediateRows S E r i|) ≤
      Real.sqrt 2 * l2Norm (classCenteredRow S r) * batchMean E (fun i =>
        |activation (augment (E.inputs i)) (incomingParameters S.core r)|) ∧
    Real.sqrt 2 * l2Norm (classCenteredRow S r) * batchMean E (fun i =>
      |activation (augment (E.inputs i)) (incomingParameters S.core r)|) ≤
        Real.sqrt 2 * l2Norm (classCenteredRow S r) := by
  have : Nonempty (Fin E.size) := ⟨⟨0,E.positive⟩⟩
  simpa only [finiteMean,Fintype.card_fin,immediateMeans,batchMean] using
    mean_envelope (immediateRows S E r)
      (fun i => activation (augment (E.inputs i)) (incomingParameters S.core r))
      (Real.sqrt 2 * l2Norm (classCenteredRow S r))
      (mul_nonneg (Real.sqrt_nonneg _) (norm_nonneg _))
      (fun i => source_row_bound S (E.inputs i) r (E.labels i))
      (fun i => le_of_lt (source_activation_bound S (E.inputs i) r))

theorem stable_mean_envelope {d n : ℕ} (S : SourceState d (n+1)) (E : SourceBatch d)
    (j : OriginalId S) :
    |stableImmediateMeans S E j| ≤ batchMean E (fun i => |stableImmediateRows S E j i|) ∧
    batchMean E (fun i => |stableImmediateRows S E j i|) ≤
      Real.sqrt 2 * l2Norm (classCenteredRow S (locateId S j.val j.property)) * batchMean E (fun i =>
        |activation (augment (E.inputs i)) (incomingParameters S.core (locateId S j.val j.property))|) ∧
    Real.sqrt 2 * l2Norm (classCenteredRow S (locateId S j.val j.property)) * batchMean E (fun i =>
      |activation (augment (E.inputs i)) (incomingParameters S.core (locateId S j.val j.property))|) ≤
        Real.sqrt 2 * l2Norm (classCenteredRow S (locateId S j.val j.property)) :=
  source_mean_envelope S E (locateId S j.val j.property)

end
end Project.CenteredUtilityEnvelope
