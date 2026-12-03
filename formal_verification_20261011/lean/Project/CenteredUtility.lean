import Project.RawNormWitness
import Project.SixClassWitnessCE
import Mathlib.Analysis.SpecialFunctions.Artanh
import Mathlib.Analysis.InnerProductSpace.PiL2

set_option autoImplicit false

namespace Project.CenteredUtility
open scoped BigOperators
open Project.DuplicationConjugacy Project.NeuralGradients
open Project.GaugeTranslationBasic Project.GaugeTranslationAdam
open Project.GaugeTranslationSource Project.GaugeTranslationGradient
open Project.StableIdDeletion Project.DeletionEndpoints Project.GaugeWitnessBasic
open Project.RawNormWitness

noncomputable section

/-- false is source state A; true is source state B. -/
def a (side : Bool) (j : Fin 8) : ℝ :=
  if side then (if j = 0 ∨ j = 1 then 1/4 else 1/24)
  else (if j = 0 then 1/2 else if j = 1 then 1/8 else 1/24)

/-- The source's real atanh bias is Mathlib's real artanh. -/
def supplied (side : Bool) : SourceState 5 8 where
  core := {
    incoming := fun j i => initialCoordinate
      (Sum.elim (fun _ : Fin 5 => 0) (fun _ : Unit => Real.artanh (a side j)) i)
    outgoing := fun j k => initialCoordinate (coefficient j * q k)
    bias := fun _ => initialCoordinate 0
    clock := 0 }
  ids := Fin.val
  born := fun _ => 0
  nextId := 8

def A : SourceState 5 8 := supplied false
def B : SourceState 5 8 := supplied true

theorem activation_bounds (side : Bool) (j : Fin 8) : 0 < a side j ∧ a side j < 1 := by
  cases side <;> unfold a <;> split_ifs <;> norm_num

theorem bias_literal (side : Bool) (j : Fin 8) :
    hiddenBias (supplied side) j = Real.artanh (a side j) ∧
    hiddenBias (supplied side) j = (1/2 : ℝ) * Real.log ((1 + a side j)/(1 - a side j)) := by
  refine ⟨rfl,?_⟩
  exact Real.artanh_eq_half_log ⟨by linarith [(activation_bounds side j).1],
    le_of_lt (activation_bounds side j).2⟩

theorem source_blocks (side : Bool) (i : Fin 5) (j : Fin 8) (k : Fin 6) :
    (supplied side).core.incoming j (.inl i) = ⟨0,0,0,0⟩ ∧
    (supplied side).core.incoming j (.inr ()) = ⟨Real.artanh (a side j),0,0,0⟩ ∧
    (supplied side).core.outgoing j k = ⟨coefficient j * q k,0,0,0⟩ ∧
    (supplied side).core.bias k = ⟨0,0,0,0⟩ := ⟨rfl,rfl,rfl,rfl⟩

theorem metadata (side : Bool) : (supplied side).core.clock = 0 ∧
    (supplied side).ids = Fin.val ∧ (supplied side).born = (fun _ => 0) ∧
    (supplied side).nextId = 8 := ⟨rfl,rfl,rfl,rfl⟩

theorem source_valid (side : Bool) : SourceValid (supplied side) := by
  refine ⟨⟨by norm_num,by norm_num,?_,?_,?_,?_⟩,?_,?_,?_⟩
  · exact ⟨fun _ _ => le_rfl,fun _ _ => le_rfl,fun _ => le_rfl⟩
  · exact ⟨fun _ _ => le_rfl,fun _ _ => le_rfl,fun _ => le_rfl⟩
  · exact Fin.val_injective
  · exact fun j => j.isLt
  · norm_num [supplied,int64Max]
  · norm_num [supplied,int64Max]
  · intro j; norm_num [supplied,int64Max]

theorem metadata_int64 (side : Bool) :
    (∀ j, (supplied side).ids j ≤ int64Max ∧ (supplied side).born j ≤ int64Max) ∧
    (supplied side).nextId ≤ int64Max ∧ (supplied side).core.clock ≤ int64Max ∧
    (∀ j i, ((supplied side).core.incoming j i).age ≤ int64Max) ∧
    (∀ j k, ((supplied side).core.outgoing j k).age ≤ int64Max) ∧
    (∀ k, ((supplied side).core.bias k).age ≤ int64Max) := by
  refine ⟨?_,by norm_num [supplied,int64Max],by norm_num [supplied,int64Max],?_,?_,?_⟩
  · intro j; constructor
    · have hj := j.isLt; change j.val ≤ int64Max; norm_num [int64Max]; omega
    · norm_num [supplied,int64Max]
  · intro j i; norm_num [supplied,initialCoordinate,int64Max]
  · intro j k; norm_num [supplied,initialCoordinate,int64Max]
  · intro k; norm_num [supplied,initialCoordinate,int64Max]

theorem activation_exact (side : Bool) (x : Fin 5 → ℝ) (j : Fin 8) :
    activation (augment x) (incomingParameters (supplied side).core j) = a side j := by
  simp only [activation,preAct,augment,incomingParameters,supplied,initialCoordinate,
    Fintype.sum_sum_type]
  simpa using Real.tanh_artanh ⟨by linarith [(activation_bounds side j).1],
    (activation_bounds side j).2⟩

theorem centered_row (side : Bool) (j : Fin 8) (k : Fin 6) :
    classCenteredRow (supplied side) j k = coefficient j * q k := by
  simp only [classCenteredRow,supplied,initialCoordinate,← Finset.mul_sum,q_sum_zero,
    mul_zero,zero_div,sub_zero]

theorem contribution_exact (side : Bool) (x : Fin 5 → ℝ) (j : Fin 8) (k : Fin 6) :
    centeredContribution (supplied side) x j k = a side j * coefficient j * q k := by
  rw [centeredContribution,activation_exact,centered_row]; ring

theorem all_units_active (side : Bool) (x : Fin 5 → ℝ) (j : Fin 8) :
    (fun k => centeredContribution (supplied side) x j k) ≠ 0 := by
  intro h
  have hz := congrFun h 0
  rw [contribution_exact] at hz
  simp only [q,ite_true,mul_one] at hz
  exact (ne_of_gt (mul_pos (activation_bounds side j).1
    (Project.RawNormWitness.coefficient_positive j))) hz

def centeredSquaredNorm (side : Bool) (j : Fin 8) : ℝ :=
  ∑ k, (classCenteredRow (supplied side) j k)^2

theorem norms_exact (side : Bool) (j : Fin 8) :
    centeredSquaredNorm side j = if j = 0 then 2 else if j = 1 then 8 else 18 := by
  unfold centeredSquaredNorm
  simp_rw [centered_row]
  exact raw_norm_initial j

theorem unique_norm_minimum (side : Bool) (j : Fin 8) (hj : j ≠ 0) :
    centeredSquaredNorm side 0 < centeredSquaredNorm side j := by
  rw [norms_exact,norms_exact]
  simp only [ite_true,hj,ite_false]
  split_ifs <;> norm_num

theorem weighted_sum (side : Bool) : (∑ j : Fin 8, a side j * coefficient j) = 3/2 := by
  cases side <;> norm_num [a,coefficient,Fin.sum_univ_succ]

theorem full_logits (side : Bool) (x : Fin 5 → ℝ) :
    stateLogits (supplied side).core (augment x) = fun k => (3/2 : ℝ) * q k := by
  funext k
  change (∑ j : Fin 8, activation (augment x) (incomingParameters (supplied side).core j) *
    (coefficient j * q k)) + 0 = _
  simp_rw [activation_exact]
  simp only [add_zero,← mul_assoc,← Finset.sum_mul,weighted_sum]

theorem same_observations (x : Fin 5 → ℝ) (y : Fin 6) :
    stateLogits A.core (augment x) = stateLogits B.core (augment x) ∧
    (∀ k, softmax (stateLogits A.core (augment x)) k =
      softmax (stateLogits B.core (augment x)) k) ∧
    rowCE A x y = rowCE B x y ∧
    firstArgmax (stateLogits A.core (augment x)) = firstArgmax (stateLogits B.core (augment x)) := by
  have h : stateLogits A.core (augment x) = stateLogits B.core (augment x) :=
    (full_logits false x).trans (full_logits true x).symm
  exact ⟨h,fun _ => congrArg (fun z => softmax z _) h,congrArg (fun z => crossEntropy z y) h,
    congrArg firstArgmax h⟩

theorem unique_maximum_zero (side : Bool) (x : Fin 5 → ℝ) (k : Fin 6) (hk : k ≠ 0) :
    stateLogits (supplied side).core (augment x) k <
      stateLogits (supplied side).core (augment x) 0 := by
  rw [full_logits]; norm_num [q,hk]; split_ifs <;> norm_num

theorem same_meanCE (E : SourceBatch 5) : meanCE A E = meanCE B E := by
  rw [meanCE_eq_rowMean,meanCE_eq_rowMean]
  exact congrArg (batchMean E) (funext (fun i =>
    (same_observations (E.inputs i) (E.labels i)).2.2.1))

theorem all_eligible (side : Bool) : eligible (supplied side) 8 = Finset.univ := by
  ext j; simp [eligible,supplied]

theorem deletion_geometry (side : Bool) (r : Fin 8) :
    SourceValid (physicalDelete (supplied side) r) ∧
    (physicalDelete (supplied side) r).ids = (supplied side).ids ∘ r.succAbove ∧
    (physicalDelete (supplied side) r).born = (supplied side).born ∘ r.succAbove ∧
    (physicalDelete (supplied side) r).nextId = 8 ∧
    (physicalDelete (supplied side) r).core.clock = 0 ∧
    (4 < (7 : ℕ) ∧ 7 < (48 : ℕ)) := by
  exact ⟨physicalDelete_source_valid _ r (by decide) (source_valid side),rfl,rfl,rfl,rfl,
    by norm_num,by norm_num⟩

theorem stable_id_deletion (side : Bool) (r : Fin 8) :
    deleteById (supplied side) r.val ⟨r,rfl⟩ = physicalDelete (supplied side) r :=
  deleteById_of_position _ (source_valid side).1 r

theorem deleted_logits (side : Bool) (x : Fin 5 → ℝ) (r : Fin 8) :
    stateLogits (physicalDelete (supplied side) r).core (augment x) =
      fun k => ((3/2 : ℝ) - a side r * coefficient r) * q k := by
  have hs := Fin.sum_univ_succAbove (fun j => a side j * coefficient j) r
  rw [weighted_sum] at hs
  funext k
  change (∑ j : Fin 7, activation (augment x)
    (incomingParameters (supplied side).core (r.succAbove j)) *
    (coefficient (r.succAbove j) * q k)) + 0 = _
  simp_rw [activation_exact]
  simp only [add_zero,← mul_assoc,← Finset.sum_mul]
  congr 1
  linarith

theorem full_rowCE (side : Bool) (x : Fin 5 → ℝ) :
    rowCE (supplied side) x 0 = Project.SixClassWitnessCE.f (3/2) := by
  unfold rowCE; rw [full_logits,Project.SixClassWitnessCE.crossEntropy_q]

theorem deleted_rowCE (side : Bool) (x : Fin 5 → ℝ) (r : Fin 8) :
    rowCE (physicalDelete (supplied side) r) x 0 =
      Project.SixClassWitnessCE.f (3/2 - a side r * coefficient r) := by
  unfold rowCE; rw [deleted_logits,Project.SixClassWitnessCE.crossEntropy_q]

theorem batchMean_constant (E : SourceBatch 5) (v : ℝ) : batchMean E (fun _ => v) = v := by
  have hn : (E.size : ℝ) ≠ 0 := ne_of_gt (evaluation_size_positive E)
  unfold batchMean
  rw [Finset.sum_const,Finset.card_univ,Fintype.card_fin,nsmul_eq_mul]
  field_simp

theorem immediate_rows (side : Bool) (E : SourceBatch 5) (hy : ∀ i, E.labels i = 0)
    (r : Fin 8) (i : Fin E.size) : immediateRows (supplied side) E r i =
      Project.SixClassWitnessCE.f (3/2 - a side r * coefficient r) -
        Project.SixClassWitnessCE.f (3/2) := by
  unfold immediateRows
  rw [hy,deleted_rowCE,full_rowCE]

theorem immediate_means (side : Bool) (E : SourceBatch 5) (hy : ∀ i, E.labels i = 0)
    (r : Fin 8) : immediateMeans (supplied side) E r =
      Project.SixClassWitnessCE.f (3/2 - a side r * coefficient r) -
        Project.SixClassWitnessCE.f (3/2) := by
  change batchMean E (immediateRows (supplied side) E r) = _
  rw [funext (immediate_rows side E hy r)]
  exact batchMean_constant E _

theorem pair_formulas (E : SourceBatch 5) (hy : ∀ i, E.labels i = 0) :
    immediateMeans A E 0 = Project.SixClassWitnessCE.f 1 - Project.SixClassWitnessCE.f (3/2) ∧
    immediateMeans A E 1 = Project.SixClassWitnessCE.f (5/4) - Project.SixClassWitnessCE.f (3/2) ∧
    immediateMeans B E 0 = Project.SixClassWitnessCE.f (5/4) - Project.SixClassWitnessCE.f (3/2) ∧
    immediateMeans B E 1 = Project.SixClassWitnessCE.f 1 - Project.SixClassWitnessCE.f (3/2) := by
  simp only [A,B,immediate_means _ E hy]
  norm_num [a,coefficient]

theorem strict_pair_reversal (E : SourceBatch 5) (hy : ∀ i, E.labels i = 0) :
    immediateMeans A E 1 < immediateMeans A E 0 ∧ 0 < immediateMeans A E 1 ∧
    immediateMeans B E 0 < immediateMeans B E 1 ∧ 0 < immediateMeans B E 0 := by
  rcases pair_formulas E hy with ⟨hA0,hA1,hB0,hB1⟩
  rw [hA0,hA1,hB0,hB1]
  have h1 := Project.SixClassWitnessCE.f_strictAnti (show (1 : ℝ) < 5/4 by norm_num)
  have h2 := Project.SixClassWitnessCE.f_strictAnti (show (5/4 : ℝ) < 3/2 by norm_num)
  exact ⟨by linarith,by linarith,by linarith,by linarith⟩

theorem other_effects (E : SourceBatch 5) (hy : ∀ i, E.labels i = 0)
    (r : Fin 8) (h0 : r ≠ 0) (h1 : r ≠ 1) :
    (∀ side, immediateMeans (supplied side) E r =
      Project.SixClassWitnessCE.f (11/8) - Project.SixClassWitnessCE.f (3/2)) ∧
    (∀ side, 0 < immediateMeans (supplied side) E r ∧
      immediateMeans (supplied side) E r < immediateMeans (supplied side) E 0 ∧
      immediateMeans (supplied side) E r < immediateMeans (supplied side) E 1) := by
  have hr : ∀ side, immediateMeans (supplied side) E r =
      Project.SixClassWitnessCE.f (11/8) - Project.SixClassWitnessCE.f (3/2) := by
    intro side
    rw [immediate_means side E hy]
    cases side <;> norm_num [a,coefficient,h0,h1]
  refine ⟨hr,?_⟩
  intro side
  rw [hr,immediate_means side E hy 0,immediate_means side E hy 1]
  have hp := Project.SixClassWitnessCE.f_strictAnti (show (11/8 : ℝ) < 3/2 by norm_num)
  have hq := Project.SixClassWitnessCE.f_strictAnti (show (5/4 : ℝ) < 11/8 by norm_num)
  have hs := Project.SixClassWitnessCE.f_strictAnti (show (1 : ℝ) < 11/8 by norm_num)
  cases side <;> norm_num [a,coefficient] <;> exact ⟨by linarith,by linarith,by linarith⟩

theorem predicted_zero (side : Bool) (x : Fin 5 → ℝ) :
    firstArgmax (stateLogits (supplied side).core (augment x)) = 0 := by
  by_contra h
  exact (not_lt_of_ge ((firstArgmax_spec _).1 0)) (unique_maximum_zero side x _ h)

theorem euclidean_norms_exact (side : Bool) (j : Fin 8) :
    ‖(WithLp.toLp 2 (classCenteredRow (supplied side) j) : EuclideanSpace ℝ (Fin 6))‖^2 =
      if j = 0 then 2 else if j = 1 then 8 else 18 := by
  rw [EuclideanSpace.real_norm_sq_eq]
  exact norms_exact side j

theorem activation_table :
    a false 0 = 1/2 ∧ a false 1 = 1/8 ∧ a true 0 = 1/4 ∧ a true 1 = 1/4 ∧
    (∀ j, j ≠ 0 → j ≠ 1 → a false j = 1/24 ∧ a true j = 1/24) := by
  refine ⟨by norm_num [a],by norm_num [a],by norm_num [a],by norm_num [a],?_⟩
  intro j h0 h1; simp [a,h0,h1]

/-- Complete source-state CU2, with arbitrary common input batches and exact mean endpoints.
No initialization, training reachability, binary64 refinement or recovered endpoint is asserted. -/
theorem cu2 :
    (∀ side i j k,
      (supplied side).core.incoming j (.inl i) = ⟨0,0,0,0⟩ ∧
      (supplied side).core.incoming j (.inr ()) = ⟨Real.artanh (a side j),0,0,0⟩ ∧
      (supplied side).core.outgoing j k = ⟨coefficient j * q k,0,0,0⟩ ∧
      (supplied side).core.bias k = ⟨0,0,0,0⟩) ∧
    (∀ side, SourceValid (supplied side) ∧
      (supplied side).core.clock = 0 ∧ (supplied side).ids = Fin.val ∧
      (supplied side).born = (fun _ => 0) ∧ (supplied side).nextId = 8) ∧
    (∀ side j, 0 < a side j ∧ a side j < 1) ∧
    (∀ side x j, activation (augment x) (incomingParameters (supplied side).core j) = a side j) ∧
    (∀ side x, stateLogits (supplied side).core (augment x) = fun k => (3/2 : ℝ) * q k) ∧
    (∀ x y,
      (∀ k, softmax (stateLogits A.core (augment x)) k =
        softmax (stateLogits B.core (augment x)) k) ∧ rowCE A x y = rowCE B x y) ∧
    (∀ E : SourceBatch 5, meanCE A E = meanCE B E) ∧
    (∀ side x, firstArgmax (stateLogits (supplied side).core (augment x)) = 0 ∧
      ∀ k, k ≠ 0 → stateLogits (supplied side).core (augment x) k <
        stateLogits (supplied side).core (augment x) 0) ∧
    (∀ side x j, (fun k => centeredContribution (supplied side) x j k) ≠ 0) ∧
    (∀ side j, centeredSquaredNorm side j = if j = 0 then 2 else if j = 1 then 8 else 18) ∧
    (∀ side j, j ≠ 0 → centeredSquaredNorm side 0 < centeredSquaredNorm side j) ∧
    (∀ side, eligible (supplied side) 8 = Finset.univ) ∧
    (∀ side r, SourceValid (physicalDelete (supplied side) r) ∧
      deleteById (supplied side) r.val ⟨r,rfl⟩ = physicalDelete (supplied side) r) ∧
    (4 < (7 : ℕ) ∧ 7 < (8 : ℕ) ∧ 8 < (48 : ℕ)) ∧
    (∀ E : SourceBatch 5, (∀ i, E.labels i = 0) →
      (immediateMeans A E 0 = Project.SixClassWitnessCE.f 1 - Project.SixClassWitnessCE.f (3/2) ∧
       immediateMeans A E 1 = Project.SixClassWitnessCE.f (5/4) - Project.SixClassWitnessCE.f (3/2) ∧
       immediateMeans B E 0 = Project.SixClassWitnessCE.f (5/4) - Project.SixClassWitnessCE.f (3/2) ∧
       immediateMeans B E 1 = Project.SixClassWitnessCE.f 1 - Project.SixClassWitnessCE.f (3/2)) ∧
      (immediateMeans A E 1 < immediateMeans A E 0 ∧ 0 < immediateMeans A E 1 ∧
       immediateMeans B E 0 < immediateMeans B E 1 ∧ 0 < immediateMeans B E 0) ∧
      ∀ r, r ≠ 0 → r ≠ 1 →
        (∀ side, immediateMeans (supplied side) E r =
          Project.SixClassWitnessCE.f (11/8) - Project.SixClassWitnessCE.f (3/2)) ∧
        (∀ side, 0 < immediateMeans (supplied side) E r ∧
          immediateMeans (supplied side) E r < immediateMeans (supplied side) E 0 ∧
          immediateMeans (supplied side) E r < immediateMeans (supplied side) E 1)) := by
  refine ⟨source_blocks,?_,activation_bounds,activation_exact,full_logits,?_,same_meanCE,
    ?_,all_units_active,norms_exact,unique_norm_minimum,all_eligible,?_,by norm_num,?_⟩
  · intro side
    exact ⟨source_valid side,metadata side⟩
  · intro x y
    exact ⟨(same_observations x y).2.1,(same_observations x y).2.2.1⟩
  · intro side x
    exact ⟨predicted_zero side x,unique_maximum_zero side x⟩
  · intro side r
    exact ⟨(deletion_geometry side r).1,stable_id_deletion side r⟩
  · intro E hy
    exact ⟨pair_formulas E hy,strict_pair_reversal E hy,other_effects E hy⟩

end
end Project.CenteredUtility
