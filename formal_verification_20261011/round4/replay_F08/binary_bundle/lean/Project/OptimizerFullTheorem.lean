import Project.OptimizerReachability
import Project.OptimizerLossBoxes
import Mathlib.Data.Finset.Sort

set_option autoImplicit false

namespace Project.Optimizer
open scoped BigOperators

/-- The four trainable tensors have disjoint coordinate addresses. -/
abbrev TensorCoordinate (I J C : Type*) := (I × J) ⊕ (J ⊕ ((J × C) ⊕ C))

def tensorW {I J C : Type*} (θ : TensorCoordinate I J C → ℝ) (i : I) (j : J) : ℝ :=
  θ (.inl (i, j))
def tensorB {I J C : Type*} (θ : TensorCoordinate I J C → ℝ) (j : J) : ℝ :=
  θ (.inr (.inl j))
def tensorV {I J C : Type*} (θ : TensorCoordinate I J C → ℝ) (j : J) (k : C) : ℝ :=
  θ (.inr (.inr (.inl (j, k))))
def tensorC {I J C : Type*} (θ : TensorCoordinate I J C → ℝ) (k : C) : ℝ :=
  θ (.inr (.inr (.inr k)))

structure AdamInitial (ι : Type*) where
  parameter : ι → ℝ
  first : ι → ℝ
  second : ι → ℝ
  age : ι → ℕ

def AdamInitial.Valid {ι : Type*} (s : AdamInitial ι) : Prop :=
  ∀ i, 0 ≤ s.second i ∧ (s.second i = 0 → s.first i = 0)

structure AdamParameters where
  η : ℝ
  β₁ : ℝ
  β₂ : ℝ
  ε : ℝ
  G : ℝ
  η_pos : 0 < η
  β₁_nonneg : 0 ≤ β₁
  β₁_lt_one : β₁ < 1
  β₂_pos : 0 < β₂
  β₂_lt_one : β₂ < 1
  ε_pos : 0 < ε
  G_nonneg : 0 ≤ G

/-- The paper's numerical hyperparameters satisfy every source-domain condition. -/
noncomputable def paperAdamParameters (η : ℝ) (hη : 0 < η) : AdamParameters where
  η := η
  β₁ := 9 / 10
  β₂ := 999 / 1000
  ε := 1 / 100000000
  G := 5
  η_pos := hη
  β₁_nonneg := by norm_num
  β₁_lt_one := by norm_num
  β₂_pos := by norm_num
  β₂_lt_one := by norm_num
  ε_pos := by norm_num
  G_nonneg := by norm_num

/-- Every coordinate follows the actual local-age, bias-corrected Adam recurrence. -/
noncomputable def adamEndpoint {ι : Type*} (p : AdamParameters) (s : AdamInitial ι)
    (g : ℕ → ι → ℝ) (K : ℕ) (i : ι) : ℝ :=
  adamCoordinate p.η p.β₁ p.β₂ p.ε (s.parameter i) (s.first i) (s.second i)
    (s.age i) (fun t => g t i) K

/-- The source's recursive Q and its sum over t=1,...,K (index shifted by one). -/
noncomputable def canonicalRadius {ι : Type*} (p : AdamParameters) (s : AdamInitial ι)
    (K : ℕ) (i : ι) : ℝ :=
  ∑ t ∈ Finset.range K,
    min (radiusA p.η p.β₁ p.β₂
      (if 0 < s.second i then (s.first i)^2 / s.second i else 0) (s.age i) t)
      (radiusB p.η p.β₁ p.β₂ p.ε (s.first i) (s.second i) p.G (s.age i) t)

noncomputable def gradientNorm {ι : Type*} [Fintype ι] (g : ι → ℝ) : ℝ :=
  Real.sqrt (∑ i, (g i)^2)

def NormClipped {ι : Type*} [Fintype ι] (p : AdamParameters) (g : ℕ → ι → ℝ) : Prop :=
  ∀ t, gradientNorm (g t) ≤ p.G

theorem norm_bound_implies_coordinate {ι : Type*} [Fintype ι]
    (g : ι → ℝ) (i : ι) : |g i| ≤ gradientNorm g := by
  apply Real.le_sqrt_of_sq_le
  rw [sq_abs]
  exact Finset.single_le_sum (fun j (_ : j ∈ (Finset.univ : Finset ι)) => sq_nonneg (g j))
    (Finset.mem_univ i)

theorem endpoint_radius_of_coordinate_clip {ι : Type*} (p : AdamParameters)
    (s : AdamInitial ι) (hs : s.Valid) (g : ℕ → ι → ℝ)
    (hg : ∀ t i, |g t i| ≤ p.G) (K : ℕ) (i : ι) :
    |adamEndpoint p s g K i - s.parameter i| ≤ canonicalRadius p s K i := by
  exact finite_adam_canonical_radius (s.age i) (fun t => g t i)
    p.η_pos.le p.β₁_nonneg p.β₁_lt_one p.β₂_pos p.β₂_lt_one p.ε_pos
    (hs i).1 (hs i).2 (fun t => hg t i) K

/-- Source norm clipping suffices; final parameter boxes are a conclusion. -/
theorem endpoint_radius {ι : Type*} [Fintype ι] (p : AdamParameters)
    (s : AdamInitial ι) (hs : s.Valid) (g : ℕ → ι → ℝ)
    (hg : NormClipped p g) (K : ℕ) (i : ι) :
    |adamEndpoint p s g K i - s.parameter i| ≤ canonicalRadius p s K i :=
  endpoint_radius_of_coordinate_clip p s hs g
    (fun t j => (norm_bound_implies_coordinate (g t) j).trans (hg t)) K i

/-- The code's guarded global clip also meets the only coordinate condition used. -/
noncomputable def globallyClipped {ι : Type*} [Fintype ι]
    (p : AdamParameters) (δ : ℝ) (raw : ℕ → ι → ℝ) (t : ℕ) (i : ι) : ℝ :=
  min 1 (p.G / max (gradientNorm (raw t)) δ) * raw t i

/-- The guarded implementation clip satisfies the source global norm assumption. -/
theorem globallyClipped_norm {ι : Type*} [Fintype ι] (p : AdamParameters)
    (δ : ℝ) (hδ : 0 < δ) (raw : ℕ → ι → ℝ) : NormClipped p (globallyClipped p δ raw) := by
  intro t
  let D := max (gradientNorm (raw t)) δ
  let a := min 1 (p.G / D)
  have hD : 0 < D := lt_of_lt_of_le hδ (le_max_right _ _)
  have ha : 0 ≤ a := le_min (by norm_num) (div_nonneg p.G_nonneg hD.le)
  have hscale : a * gradientNorm (raw t) ≤ p.G := calc
    a * gradientNorm (raw t) ≤ a * D := mul_le_mul_of_nonneg_left (le_max_left _ _) ha
    _ ≤ (p.G / D) * D := mul_le_mul_of_nonneg_right (min_le_right _ _) hD.le
    _ = p.G := div_mul_cancel₀ _ hD.ne'
  have hnorm : gradientNorm (globallyClipped p δ raw t) = a * gradientNorm (raw t) := by
    change Real.sqrt (∑ i, (a * raw t i)^2) = a * Real.sqrt (∑ i, (raw t i)^2)
    simp_rw [mul_pow]
    rw [← Finset.mul_sum, Real.sqrt_mul (sq_nonneg a), Real.sqrt_sq_eq_abs, abs_of_nonneg ha]
  rw [hnorm]
  exact hscale

theorem endpoint_radius_of_global_clip {ι : Type*} [Fintype ι] (p : AdamParameters)
    (s : AdamInitial ι) (hs : s.Valid) (δ : ℝ) (hδ : 0 < δ)
    (raw : ℕ → ι → ℝ) (K : ℕ) (i : ι) :
    |adamEndpoint p s (globallyClipped p δ raw) K i - s.parameter i| ≤
      canonicalRadius p s K i := by
  apply endpoint_radius_of_coordinate_clip p s hs
  intro t j
  exact global_clipping_coordinate_bound (raw t) j p.G δ p.G_nonneg hδ

theorem endpoint_zero {ι : Type*} (p : AdamParameters) (s : AdamInitial ι)
    (g : ℕ → ι → ℝ) : adamEndpoint p s g 0 = s.parameter := by
  rfl

theorem canonicalRadius_zero {ι : Type*} (p : AdamParameters) (s : AdamInitial ι) :
    canonicalRadius p s 0 = fun _ => 0 := by
  funext i
  simp [canonicalRadius]

/-- Deletion reindexes all four tensors; no kept state coordinate is reset. -/
def keptCoordinate {I J J' C : Type*} (keep : J ↪ J') :
    TensorCoordinate I J C → TensorCoordinate I J' C
  | .inl (i, j) => .inl (i, keep j)
  | .inr (.inl j) => .inr (.inl (keep j))
  | .inr (.inr (.inl (j, k))) => .inr (.inr (.inl (keep j, k)))
  | .inr (.inr (.inr k)) => .inr (.inr (.inr k))

def deletionSlice {I J J' C : Type*} (keep : J ↪ J')
    (s : AdamInitial (TensorCoordinate I J' C)) : AdamInitial (TensorCoordinate I J C) where
  parameter := s.parameter ∘ keptCoordinate keep
  first := s.first ∘ keptCoordinate keep
  second := s.second ∘ keptCoordinate keep
  age := s.age ∘ keptCoordinate keep

theorem deletionSlice_valid {I J J' C : Type*} (keep : J ↪ J')
    (s : AdamInitial (TensorCoordinate I J' C)) (hs : s.Valid) :
    (deletionSlice keep s).Valid := fun i => hs (keptCoordinate keep i)

/-- An injective kept-unit enumeration removes exactly q resident units. -/
theorem deletionSlice_removed_count (h q : ℕ) (keep : Fin h ↪ Fin (h + q)) :
    (Finset.univ \ Finset.univ.image keep).card = q := by
  rw [Finset.card_sdiff_of_subset (Finset.subset_univ _)]
  rw [Finset.card_image_of_injective _ keep.injective]
  simp

theorem deletedComplement_card (h q : ℕ) (deleted : Finset (Fin (h + q)))
    (hdeleted : deleted.card = q) : (Finset.univ \ deleted).card = h := by
  rw [Finset.card_sdiff_of_subset (Finset.subset_univ _), hdeleted]
  simp

/-- Every source deletion set has the order-preserving tensor slice used above. -/
noncomputable def keepFromDeleted (h q : ℕ) (deleted : Finset (Fin (h + q)))
    (hdeleted : deleted.card = q) : Fin h ↪ Fin (h + q) :=
  ((Finset.univ \ deleted).orderEmbOfFin (deletedComplement_card h q deleted hdeleted)).toEmbedding

theorem keepFromDeleted_image (h q : ℕ) (deleted : Finset (Fin (h + q)))
    (hdeleted : deleted.card = q) :
    Finset.univ.image (keepFromDeleted h q deleted hdeleted) = Finset.univ \ deleted := by
  exact Finset.image_orderEmbOfFin_univ _ (deletedComplement_card h q deleted hdeleted)

/-- The explicit slice is simultaneous in parameters, moments and local ages. -/
theorem deletionSlice_tensor_state {I J J' C : Type*} (keep : J ↪ J')
    (s : AdamInitial (TensorCoordinate I J' C)) (i : I) (j : J) (k : C) :
    tensorW (deletionSlice keep s).parameter i j = tensorW s.parameter i (keep j) ∧
    tensorB (deletionSlice keep s).parameter j = tensorB s.parameter (keep j) ∧
    tensorV (deletionSlice keep s).parameter j k = tensorV s.parameter (keep j) k ∧
    tensorC (deletionSlice keep s).parameter k = tensorC s.parameter k ∧
    (∀ a, (deletionSlice keep s).first a = s.first (keptCoordinate keep a)) ∧
    (∀ a, (deletionSlice keep s).second a = s.second (keptCoordinate keep a)) ∧
    (∀ a, (deletionSlice keep s).age a = s.age (keptCoordinate keep a)) := by
  exact ⟨rfl, rfl, rfl, rfl, fun _ => rfl, fun _ => rfl, fun _ => rfl⟩

noncomputable def tensorLoss {I J C : Type*} [Fintype I] [Fintype J] [Fintype C]
    (θ : TensorCoordinate I J C → ℝ) (x : I → ℝ) (y : C) : ℝ :=
  let z := networkLogits x (tensorW θ) (tensorB θ) (tensorV θ) (tensorC θ)
  Real.log (∑ k, Real.exp (z k)) - z y

/-- Standard CE agrees exactly with the source's log of relative-logit exponentials. -/
theorem tensorLoss_eq_source {I J C : Type*} [Fintype I] [Fintype J] [Fintype C]
    (θ : TensorCoordinate I J C → ℝ) (x : I → ℝ) (y : C) :
    tensorLoss θ x y = Real.log (∑ k, Real.exp
      (networkLogits x (tensorW θ) (tensorB θ) (tensorV θ) (tensorC θ) k -
       networkLogits x (tensorW θ) (tensorB θ) (tensorV θ) (tensorC θ) y)) := by
  have : Nonempty C := ⟨y⟩
  simpa [tensorLoss] using (Project.Network.cross_entropy_shift
    (networkLogits x (tensorW θ) (tensorB θ) (tensorV θ) (tensorC θ)) y
    (networkLogits x (tensorW θ) (tensorB θ) (tensorV θ) (tensorC θ) y)).symm

noncomputable def lowerEndpointLogits {I J C : Type*} [Fintype I] [Fintype J]
    (p : AdamParameters) (s : AdamInitial (TensorCoordinate I J C))
    (K : ℕ) (x : I → ℝ) : C → ℝ :=
  let ρ := canonicalRadius p s K
  logitsLower (hiddenLower x (tensorW s.parameter) (tensorW ρ) (tensorB s.parameter) (tensorB ρ))
    (hiddenUpper x (tensorW s.parameter) (tensorW ρ) (tensorB s.parameter) (tensorB ρ))
    (tensorV s.parameter) (tensorV ρ) (tensorC s.parameter) (tensorC ρ)

noncomputable def upperEndpointLogits {I J C : Type*} [Fintype I] [Fintype J]
    (p : AdamParameters) (s : AdamInitial (TensorCoordinate I J C))
    (K : ℕ) (x : I → ℝ) : C → ℝ :=
  let ρ := canonicalRadius p s K
  logitsUpper (hiddenLower x (tensorW s.parameter) (tensorW ρ) (tensorB s.parameter) (tensorB ρ))
    (hiddenUpper x (tensorW s.parameter) (tensorW ρ) (tensorB s.parameter) (tensorB ρ))
    (tensorV s.parameter) (tensorV ρ) (tensorC s.parameter) (tensorC ρ)

noncomputable def lowerEndpointLoss {I J C : Type*} [Fintype I] [Fintype J]
    [Fintype C] [DecidableEq C] (p : AdamParameters)
    (s : AdamInitial (TensorCoordinate I J C)) (K : ℕ) (x : I → ℝ) (y : C) : ℝ :=
  Real.log (1 + ∑ k ∈ Finset.univ.erase y,
    Real.exp (lowerEndpointLogits p s K x k - upperEndpointLogits p s K x y))

noncomputable def upperEndpointLoss {I J C : Type*} [Fintype I] [Fintype J]
    [Fintype C] [DecidableEq C] (p : AdamParameters)
    (s : AdamInitial (TensorCoordinate I J C)) (K : ℕ) (x : I → ℝ) (y : C) : ℝ :=
  Real.log (1 + ∑ k ∈ Finset.univ.erase y,
    Real.exp (upperEndpointLogits p s K x k - lowerEndpointLogits p s K x y))

/-- All W,b,V,c updates are enclosed before propagating through tanh and CE. -/
theorem actual_adam_loss_enclosure {I J C : Type*} [Fintype I] [Fintype J]
    [Fintype C] [DecidableEq C] (p : AdamParameters)
    (s : AdamInitial (TensorCoordinate I J C)) (hs : s.Valid)
    (g : ℕ → TensorCoordinate I J C → ℝ) (hg : NormClipped p g)
    (K : ℕ) (x : I → ℝ) (y : C) :
    lowerEndpointLoss p s K x y ≤ tensorLoss (adamEndpoint p s g K) x y ∧
    tensorLoss (adamEndpoint p s g K) x y ≤ upperEndpointLoss p s K x y := by
  have hr := endpoint_radius p s hs g hg K
  exact nonlinear_loss_enclosure x
    (tensorW (adamEndpoint p s g K)) (tensorW s.parameter) (tensorW (canonicalRadius p s K))
    (tensorB (adamEndpoint p s g K)) (tensorB s.parameter) (tensorB (canonicalRadius p s K))
    (tensorV (adamEndpoint p s g K)) (tensorV s.parameter) (tensorV (canonicalRadius p s K))
    (tensorC (adamEndpoint p s g K)) (tensorC s.parameter) (tensorC (canonicalRadius p s K)) y
    (fun i j => hr (.inl (i, j))) (fun j => hr (.inr (.inl j)))
    (fun j k => hr (.inr (.inr (.inl (j, k))))) (fun k => hr (.inr (.inr (.inr k))))

noncomputable def empiricalMean {N : ℕ} (f : Fin N → ℝ) : ℝ := (∑ n, f n) / N

theorem empiricalMean_mono {N : ℕ} (hN : 0 < N) (f g : Fin N → ℝ)
    (h : ∀ n, f n ≤ g n) : empiricalMean f ≤ empiricalMean g := by
  apply div_le_div_of_nonneg_right (Finset.sum_le_sum (fun n _ => h n))
  exact (Nat.cast_pos.mpr hN).le

noncomputable def empiricalRisk {I J C : Type*} [Fintype I] [Fintype J] [Fintype C]
    {N : ℕ} (θ : TensorCoordinate I J C → ℝ) (x : Fin N → I → ℝ) (y : Fin N → C) : ℝ :=
  empiricalMean (fun n => tensorLoss θ (x n) (y n))

/-- Continuation is eligible; a deletion wins a score equality only if narrower. -/
def deletionCompetitive (candidate continuation : ℝ) (h q : ℕ) : Prop :=
  candidate - continuation ≤ (2 : ℝ) / 1000 ∧
    (candidate + (h : ℝ) / 1000 < continuation + ((h + q : ℕ) : ℝ) / 1000 ∨
      (candidate + (h : ℝ) / 1000 = continuation + ((h + q : ℕ) : ℝ) / 1000 ∧ h < h + q))

/-- The necessary threshold holds even for q=0, without a favorable width tie. -/
theorem deletion_competitive_implies_threshold (candidate continuation : ℝ) (h q : ℕ)
    (hcomp : deletionCompetitive candidate continuation h q) :
    candidate - continuation ≤ min ((2 : ℝ) / 1000) ((q : ℝ) / 1000) := by
  rcases hcomp with ⟨hgate, hscore | ⟨hscore, _⟩⟩
  · apply le_min hgate
    push_cast at hscore
    linarith
  · apply le_min hgate
    push_cast at hscore
    linarith

/-- Exact source eligibility-plus-score iff, including its narrower-width tie. -/
theorem deletion_threshold_iff (candidate continuation : ℝ) (h q : ℕ) (hq : 0 < q) :
    deletionCompetitive candidate continuation h q ↔
      candidate - continuation ≤ min ((2 : ℝ) / 1000) ((q : ℝ) / 1000) := by
  unfold deletionCompetitive
  rw [le_min_iff]
  have hwidth : h < h + q := by omega
  push_cast
  constructor
  · rintro ⟨hgate, hscore | ⟨hscore, _⟩⟩
    · exact ⟨hgate, by linarith⟩
    · exact ⟨hgate, by linarith⟩
  · rintro ⟨hgate, hscore⟩
    refine ⟨hgate, ?_⟩
    rcases lt_or_eq_of_le (show candidate + (h : ℝ) / 1000 ≤
      continuation + ((h : ℝ) + (q : ℝ)) / 1000 by linarith) with hlt | heq
    · exact Or.inl hlt
    · exact Or.inr ⟨heq, hwidth⟩

/-- A zero-width change has no narrower-model tie; the q>0 domain is necessary. -/
theorem zero_deletion_threshold (candidate continuation : ℝ) (h : ℕ) :
    deletionCompetitive candidate continuation h 0 ↔ candidate < continuation := by
  unfold deletionCompetitive
  simp only [Nat.add_zero, lt_self_iff_false, and_false, or_false]
  constructor
  · rintro ⟨_, hh⟩
    linarith
  · intro hh
    constructor <;> linarith

/-- The complete source theorem: sliced optimizer state, actual Adam in every tensor,
nonlinear per-example and empirical bounds, and rejection against the realized
continuation. K is unrestricted, so K=0 is included. No final box or rejection
condition is assumed: rejection is an implication from the computable lower test. -/
theorem finite_adam_deletion_full {I C : Type*} [Fintype I] [Fintype C] [DecidableEq C]
    (p : AdamParameters) (h q N K : ℕ) (hN : 0 < N)
    (keep : Fin h ↪ Fin (h + q))
    (original : AdamInitial (TensorCoordinate I (Fin (h + q)) C))
    (hs : (deletionSlice keep original).Valid)
    (candidateGradient : ℕ → TensorCoordinate I (Fin h) C → ℝ)
    (continuationGradient : ℕ → TensorCoordinate I (Fin (h + q)) C → ℝ)
    (hg : NormClipped p candidateGradient)
    (x : Fin N → I → ℝ) (y : Fin N → C) :
    let s := deletionSlice keep original
    let candidate := adamEndpoint p s candidateGradient K
    let continuation := adamEndpoint p original continuationGradient K
    let lower := fun n => lowerEndpointLoss p s K (x n) (y n)
    let upper := fun n => upperEndpointLoss p s K (x n) (y n)
    (∀ i, |candidate i - s.parameter i| ≤ canonicalRadius p s K i) ∧
    (∀ n, lower n ≤ tensorLoss candidate (x n) (y n) ∧
      tensorLoss candidate (x n) (y n) ≤ upper n) ∧
    (empiricalMean lower ≤ empiricalRisk candidate x y ∧
      empiricalRisk candidate x y ≤ empiricalMean upper) ∧
    (min ((2 : ℝ) / 1000) ((q : ℝ) / 1000) <
        empiricalMean lower - empiricalRisk continuation x y →
      ¬ deletionCompetitive (empiricalRisk candidate x y) (empiricalRisk continuation x y) h q) := by
  dsimp only
  let s := deletionSlice keep original
  have hvalid := hs
  have hpoint := fun n => actual_adam_loss_enclosure p s hvalid candidateGradient hg K (x n) (y n)
  have hl := empiricalMean_mono hN _ _ (fun n => (hpoint n).1)
  have hu := empiricalMean_mono hN _ _ (fun n => (hpoint n).2)
  refine ⟨endpoint_radius p s hvalid candidateGradient hg K, hpoint, ⟨hl, hu⟩, ?_⟩
  intro hreject hcompetitive
  have ht := deletion_competitive_implies_threshold _ _ h q hcompetitive
  change empiricalMean (fun n => lowerEndpointLoss p s K (x n) (y n)) ≤
    empiricalRisk (adamEndpoint p s candidateGradient K) x y at hl
  linarith

end Project.Optimizer
