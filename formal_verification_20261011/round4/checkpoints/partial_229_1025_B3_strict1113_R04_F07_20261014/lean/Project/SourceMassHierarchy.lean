import Project.FiniteKLDistortion
import Project.PartitionEnumeration
import Project.FourStatePartitions

set_option autoImplicit false
set_option maxRecDepth 4000

/-!
Actual four-state partitions and complete deterministic hierarchies for the
source-mass bound. The finite optimum is taken over all legal partitions of
the stated cardinality; zero optimum values are never divided by in definitions.
-/
noncomputable section
namespace Project.SourceMassHierarchy
open scoped BigOperators
open Project.FiniteKLDistortion

abbrev Partition := Project.GeneralLossCurvature.Partition (Fin 4)
abbrev Hierarchy := Project.GeneralLossCurvature.CompleteHierarchy 4
abbrev AtLevel (j : Fin 4) := Project.GeneralLossCurvature.AtLevel 4 j

variable {Y : Type*} [Fintype Y]

def distortion (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ) (Q : Partition) : ℝ :=
  ∑ S ∈ Q.parts, cellDistortion p P S

def flatOptimum (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ) (j : Fin 4) : ℝ :=
  Project.PilotEnvelope.finiteMin (fun Q : AtLevel j => distortion p P Q.val)

def entropy (P : Y → ℝ) : ℝ := -∑ y, xlog (P y)

def baseline (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ) : ℝ :=
  ∑ i, p i * entropy (P i)

def totalRisk (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ) (Q : Partition) : ℝ :=
  ∑ S ∈ Q.parts, mass p S * entropy (centroid p P S)

def massFactor (γ : ℝ) : ℝ := 2 + 2 * Real.sqrt (3 + Real.log (1/γ))

lemma partition_sum (Q : Partition) (f : Fin 4 → ℝ) :
    (∑ S ∈ Q.parts, ∑ i ∈ S, f i) = ∑ i, f i := by
  simpa only [id_eq, Q.biUnion_parts] using (Finset.sum_biUnion Q.disjoint (f:=f)).symm

lemma distribution_le_one (P : Y → ℝ) (hP : IsDistribution P) (y : Y) : P y ≤ 1 := by
  have h := Finset.single_le_sum (fun z _ => hP.1 z) (Finset.mem_univ y)
  rwa [hP.2] at h

lemma entropy_nonnegative (P : Y → ℝ) (hP : IsDistribution P) : 0 ≤ entropy P := by
  apply neg_nonneg.mpr
  apply Finset.sum_nonpos
  intro y _
  exact mul_nonpos_of_nonneg_of_nonpos (hP.1 y)
    (Real.log_nonpos (hP.1 y) (distribution_le_one P hP y))

lemma baseline_nonnegative (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ)
    (hp : ∀ i, 0 < p i) (hP : ∀ i, IsDistribution (P i)) : 0 ≤ baseline p P :=
  Finset.sum_nonneg (fun i _ => mul_nonneg (hp i).le (entropy_nonnegative (P i) (hP i)))

lemma distortion_nonnegative (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ)
    (hp : ∀ i, 0 < p i) (hP : ∀ i, IsDistribution (P i)) (Q : Partition) :
    0 ≤ distortion p P Q :=
  Finset.sum_nonneg (fun S _ => cellDistortion_nonnegative p P S hp hP)

/-- The common irreducible baseline plus KL distortion equals the actual
centroid conditional entropy risk, on every finite partition. -/
theorem totalRisk_eq_baseline_add_distortion
    (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ) (Q : Partition) :
    totalRisk p P Q = baseline p P + distortion p P Q := by
  have h := partition_sum Q (fun i => p i * entropy (P i))
  rw [totalRisk, baseline, ← h, distortion, ← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro S _
  unfold cellDistortion labelDistortion entropy
  simp_rw [Finset.sum_sub_distrib, mul_neg, Finset.mul_sum]
  rw [Finset.sum_comm]
  simp_rw [Finset.sum_neg_distrib]
  ring

lemma flatOptimum_le (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ) (j : Fin 4) (Q : AtLevel j) :
    flatOptimum p P j ≤ distortion p P Q.val :=
by
  unfold flatOptimum Project.PilotEnvelope.finiteMin
  exact Finset.inf'_le _ (Finset.mem_univ Q)

lemma flatOptimum_attained (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ) (j : Fin 4) :
    ∃ Q : AtLevel j, distortion p P Q.val = flatOptimum p P j := by
  obtain ⟨Q, _, hQ⟩ := Finset.exists_mem_eq_inf' (Finset.univ_nonempty :
    (Finset.univ : Finset (AtLevel j)).Nonempty) (fun Q => distortion p P Q.val)
  exact ⟨Q, hQ.symm⟩

lemma flatOptimum_nonnegative (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ)
    (hp : ∀ i, 0 < p i) (hP : ∀ i, IsDistribution (P i)) (j : Fin 4) :
    0 ≤ flatOptimum p P j := by
  obtain ⟨Q, hQ⟩ := flatOptimum_attained p P j
  rw [← hQ]
  exact distortion_nonnegative p P hp hP Q.val

def flatTotalOptimum (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ) (j : Fin 4) : ℝ :=
  Project.PilotEnvelope.finiteMin (fun Q : AtLevel j => totalRisk p P Q.val)

theorem flatTotalOptimum_eq (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ) (j : Fin 4) :
    flatTotalOptimum p P j = baseline p P + flatOptimum p P j := by
  unfold flatTotalOptimum flatOptimum
  simp_rw [totalRisk_eq_baseline_add_distortion, add_comm (baseline p P)]
  exact Project.PilotEnvelope.finiteMin_translate _ _

lemma distortion_eq_pointwise (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ)
    (hp : ∀ i, 0 < p i) (hP : ∀ i, IsDistribution (P i)) (Q : Partition) :
    distortion p P Q = ∑ i, p i * kl (P i) (centroid p P (Q.part i)) := by
  calc
    distortion p P Q = ∑ S ∈ Q.parts, ∑ i ∈ S, p i * kl (P i) (centroid p P S) := by
      apply Finset.sum_congr rfl
      intro S _
      exact cellDistortion_eq_kl p P S hp hP
    _ = ∑ S ∈ Q.parts, ∑ i ∈ S, p i * kl (P i) (centroid p P (Q.part i)) := by
      apply Finset.sum_congr rfl
      intro S hS
      apply Finset.sum_congr rfl
      intro i hi
      rw [Q.part_eq_of_mem hS hi]
    _ = _ := partition_sum Q _

/-- Refinement monotonicity for the actual finite KL distortion. -/
theorem distortion_refinement_mono (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ)
    (hp : ∀ i, 0 < p i) (hP : ∀ i, IsDistribution (P i))
    (R Q : Partition) (href : R ≤ Q) : distortion p P R ≤ distortion p P Q := by
  rw [distortion_eq_pointwise p P hp hP Q, ← partition_sum R]
  unfold distortion
  apply Finset.sum_le_sum
  intro S hS
  obtain ⟨T, hT, hST⟩ := href hS
  have he : (∑ i ∈ S, p i * kl (P i) (centroid p P (Q.part i))) =
      ∑ i ∈ S, p i * kl (P i) (centroid p P T) := by
    apply Finset.sum_congr rfl
    intro i hi
    rw [Q.part_eq_of_mem hT (hST hi)]
  rw [he]
  exact centroid_minimizes p P S _ hp hP
    (centroid_isDistribution p P T hp hP (Q.nonempty_of_mem_parts hT))
    (fun i hi => centroid_dominates_member p P T hp hP (hST hi))

lemma massFactor_ge_two (γ : ℝ) : 2 ≤ massFactor γ := by
  unfold massFactor
  have := Real.sqrt_nonneg (3+Real.log (1/γ))
  linarith

lemma source_gamma_le_one (p : Fin 4 → ℝ) (hp : ∀ i, 0 < p i)
    (hsum : ∑ i, p i = 1) {γ : ℝ} (hpg : ∀ i, γ ≤ p i) : γ ≤ 1 := by
  have h := Finset.single_le_sum (fun i _ => (hp i).le) (Finset.mem_univ (0 : Fin 4))
  rw [hsum] at h
  exact (hpg 0).trans h

lemma distortion_le_whole_cell (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ)
    (hp : ∀ i, 0 < p i) (hP : ∀ i, IsDistribution (P i)) (Q : Partition) :
    distortion p P Q ≤ cellDistortion p P Finset.univ := by
  have hU : (Finset.univ : Finset (Fin 4)).Nonempty := Finset.univ_nonempty
  have hcent := centroid_isDistribution p P Finset.univ hp hP hU
  calc
    distortion p P Q ≤ ∑ S ∈ Q.parts, ∑ i ∈ S,
        p i * kl (P i) (centroid p P Finset.univ) := by
      apply Finset.sum_le_sum
      intro S _
      exact centroid_minimizes p P S _ hp hP hcent
        (fun i _ => centroid_dominates_member p P Finset.univ hp hP (Finset.mem_univ i))
    _ = ∑ i, p i * kl (P i) (centroid p P Finset.univ) := partition_sum Q _
    _ = cellDistortion p P Finset.univ := (cellDistortion_eq_kl p P Finset.univ hp hP).symm

/-- Scalar selection includes the r=0 and A=0 cases before any quotient is formed. -/
theorem choose_two_candidates {A r t C : ℝ} (hA : 0 ≤ A) (hr : 0 ≤ r)
    (hrA : r ≤ A) (hC : 0 ≤ C) (ht : t ≤ 4*A+4*C*r) (hzero : r = 0 → t ≤ 2*A) :
    (A ≤ (2+2*Real.sqrt (1+C))*A ∧ A ≤ (2+2*Real.sqrt (1+C))*r) ∨
    (t ≤ (2+2*Real.sqrt (1+C))*A ∧ r ≤ (2+2*Real.sqrt (1+C))*r) := by
  let K := 2+2*Real.sqrt (1+C)
  change (A ≤ K*A ∧ A ≤ K*r) ∨ (t ≤ K*A ∧ r ≤ K*r)
  have hK : 2 ≤ K := by
    have := Real.sqrt_nonneg (1+C)
    dsimp [K]
    linarith
  have hKA : A ≤ K*A := by nlinarith [mul_nonneg hA (show 0 ≤ K-1 by linarith)]
  have hKr : r ≤ K*r := by nlinarith [mul_nonneg hr (show 0 ≤ K-1 by linarith)]
  by_cases hr0 : r = 0
  · right
    refine ⟨(hzero hr0).trans ?_, hKr⟩
    nlinarith [mul_nonneg hA (show 0 ≤ K-2 by linarith)]
  · have hrpos : 0 < r := lt_of_le_of_ne hr (Ne.symm hr0)
    have hApos : 0 < A := hrpos.trans_le hrA
    by_cases hchoice : A ≤ K*r
    · exact Or.inl ⟨hKA, hchoice⟩
    · right
      refine ⟨?_, hKr⟩
      have hu : 0 < A/r := div_pos hApos hrpos
      have hbal := Project.FiniteHierarchy.source_mass_balance (A/r) C hu hC
      have hlarge : K < A/r := (lt_div_iff₀ hrpos).mpr (by linarith)
      have hother : 4+4*C/(A/r) ≤ K := by
        rcases min_le_iff.mp hbal with h | h
        · exact False.elim (not_le_of_gt hlarge h)
        · exact h
      have hm := mul_le_mul_of_nonneg_right hother hA
      have he : (4+4*C/(A/r))*A = 4*A+4*C*r := by
        field_simp
      rw [he] at hm
      exact ht.trans hm

lemma totalRisk_bound_of_distortion (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ)
    (hp : ∀ i, 0 < p i) (hP : ∀ i, IsDistribution (P i)) (Q : Partition) (j : Fin 4)
    {K : ℝ} (hK : 1 ≤ K) (hD : distortion p P Q ≤ K * flatOptimum p P j) :
    totalRisk p P Q ≤ K * flatTotalOptimum p P j := by
  rw [totalRisk_eq_baseline_add_distortion, flatTotalOptimum_eq]
  exact Project.FiniteHierarchy.baseline_transfer _ _ _ _ hD (baseline_nonnegative p P hp hP) hK


lemma distortion_two_parts (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ)
    (Q : Partition) (hQ : Q.parts.card = 2) (S T : Finset (Fin 4))
    (hparts : Q.parts = {S,T}) :
    distortion p P Q = cellDistortion p P S + cellDistortion p P T := by
  have hne : S ≠ T := by
    intro he
    rw [hparts, he] at hQ
    simp at hQ
  simp [distortion, hparts, hne]

lemma distortion_pair_parts (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ)
    (hp : ∀ i, 0 < p i) (Q : Partition) (i j : Fin 4) (hij : i ≠ j)
    (hparts : Q.parts = insert {i,j}
      ((Finset.univ \ {i,j}).image (fun k => {k}))) :
    distortion p P Q = cellDistortion p P {i,j} := by
  have hnot : ({i,j} : Finset (Fin 4)) ∉
      (Finset.univ \ {i,j}).image (fun k => {k}) := by
    intro h
    obtain ⟨k, _, he⟩ := Finset.mem_image.mp h
    have hi : i = k := by simpa [← he] using (Finset.mem_insert_self i {j})
    have hj : j = k := by simpa [← he] using (show j ∈ ({i,j} : Finset (Fin 4)) by simp)
    exact hij (hi.trans hj.symm)
  have hz : (∑ S ∈ (Finset.univ \ {i,j}).image (fun k => {k}),
      cellDistortion p P S) = 0 := by
    apply Finset.sum_eq_zero
    intro S hS
    obtain ⟨k, _, rfl⟩ := Finset.mem_image.mp hS
    exact cellDistortion_singleton p P k hp
  rw [distortion, hparts, Finset.sum_insert hnot, hz, add_zero]

lemma regrouping_scalar_bound {s t r C v : ℝ} (hs : 0 ≤ s) (ht : 0 ≤ t)
    (hr : 0 ≤ r) (hC : 0 ≤ C)
    (hv : v ≤ s+(Real.sqrt (2*t)+Real.sqrt (2*C*r))^2) :
    v ≤ 4*(s+t)+4*C*r ∧ (r = 0 → v ≤ 2*(s+t)) := by
  have hsq1 := Real.sq_sqrt (show 0 ≤ 2*t by positivity)
  have hsq2 := Real.sq_sqrt (show 0 ≤ 2*C*r by positivity)
  constructor
  · nlinarith [sq_nonneg (Real.sqrt (2*t)-Real.sqrt (2*C*r))]
  · intro hr0
    rw [hr0, mul_zero, Real.sqrt_zero, add_zero, hsq1] at hv
    linarith

/-- The two possible outcomes of moving a source state are both controlled:
a surviving source cell, or a subsequent refinement of the whole source. -/
theorem regrouping_distortion_bound
    (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ)
    (hp : ∀ i, 0 < p i) (hsum : ∑ i, p i = 1)
    (hP : ∀ i, IsDistribution (P i)) {γ : ℝ} (hγ : 0 < γ)
    (hpg : ∀ i, γ ≤ p i) (Q R : Partition) (hQ : Q.parts.card = 2)
    (hR : R.parts.card = 2) (i j : Fin 4) (hijmass : p i ≤ p j)
    (hcross : Q.part i ≠ Q.part j) (hparts : Q.parts = {Q.part i,Q.part j})
    (hshape : (((Q.part i).erase i).Nonempty ∧
        R.parts = {(Q.part i).erase i, insert i (Q.part j)}) ∨
      ((Q.part i).erase i = ∅ ∧ insert i (Q.part j) = Finset.univ)) :
    distortion p P R ≤ 4*distortion p P Q+
        4*(2+Real.log (1/γ))*cellDistortion p P {i,j} ∧
    (cellDistortion p P {i,j} = 0 → distortion p P R ≤ 2*distortion p P Q) := by
  have hγ1 := source_gamma_le_one p hp hsum hpg
  have hC : 0 ≤ 2+Real.log (1/γ) := by
    have h := Real.log_nonneg ((le_div_iff₀ hγ).mpr (by simpa using hγ1) : 1 ≤ 1/γ)
    linarith
  have hsumD := distortion_two_parts p P Q hQ (Q.part i) (Q.part j) hparts
  have hi : i ∉ Q.part j := by
    intro h
    exact hcross (Q.part_eq_of_mem (Q.part_mem.mpr (Finset.mem_univ j)) h)
  have hj : j ∈ Q.part j := Q.mem_part (Finset.mem_univ j)
  have henlarge := enlarged_cell_bound p P (Q.part j) i j hi hj hp hsum hP hijmass hγ hγ1 hpg
  have hbound : distortion p P R ≤ cellDistortion p P (Q.part i)+
      (Real.sqrt (2*cellDistortion p P (Q.part j))+
        Real.sqrt (2*(2+Real.log (1/γ))*cellDistortion p P {i,j}))^2 := by
    rcases hshape with ⟨_, hshape⟩ | ⟨_, hwhole⟩
    · rw [distortion_two_parts p P R hR _ _ hshape]
      exact add_le_add (cellDistortion_mono hp hP (Finset.erase_subset i (Q.part i))) henlarge
    · have h := distortion_le_whole_cell p P hp hP R
      rw [← hwhole] at h
      exact (h.trans henlarge).trans (le_add_of_nonneg_left (cellDistortion_nonnegative p P (Q.part i) hp hP))
  have h := regrouping_scalar_bound
    (cellDistortion_nonnegative p P (Q.part i) hp hP)
    (cellDistortion_nonnegative p P (Q.part j) hp hP)
    (cellDistortion_nonnegative p P {i,j} hp hP) hC hbound
  simpa only [← hsumD] using h


lemma minimum_pair_exists (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ)
    (hp : ∀ i, 0 < p i) :
    ∃ (i j : Fin 4) (_hij : i ≠ j), p i ≤ p j ∧
      cellDistortion p P {i,j} = flatOptimum p P 2 := by
  obtain ⟨Q, hQ⟩ := flatOptimum_attained p P 2
  obtain ⟨i,j,hij,he⟩ := Project.FourStatePartitions.three_cells_are_pair Q.val Q.property
  have hpair : cellDistortion p P {i,j} = flatOptimum p P 2 := by
    rw [he, distortion_pair_parts p P hp _ i j hij
      (Project.FourStatePartitions.pairPartition_parts i j hij)] at hQ
    exact hQ
  by_cases hm : p i ≤ p j
  · exact ⟨i,j,hij,hm,hpair⟩
  · exact ⟨j,i,Ne.symm hij,(le_of_not_ge hm),by simpa only [Finset.pair_comm] using hpair⟩

/-- The actual complete hierarchy simultaneously controls the two intermediate
KL distortion levels, including zero optimum values. No comparison hierarchy,
regrouping existence, centroid formula, or pair optimum is assumed. -/
theorem source_mass_distortion_hierarchy
    (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ)
    (hsum : ∑ i, p i = 1) (hP : ∀ i, IsDistribution (P i))
    {γ : ℝ} (hγ : 0 < γ) (hpg : ∀ i, γ ≤ p i) :
    ∃ H : Hierarchy,
      distortion p P (H.val 1) ≤ massFactor γ * flatOptimum p P 1 ∧
      distortion p P (H.val 2) ≤ massFactor γ * flatOptimum p P 2 := by
  have hp : ∀ i, 0 < p i := fun i => hγ.trans_le (hpg i)
  have hK : 1 ≤ massFactor γ := (by linarith [massFactor_ge_two γ])
  have hA := flatOptimum_nonnegative p P hp hP 1
  have hr := flatOptimum_nonnegative p P hp hP 2
  have hKA : flatOptimum p P 1 ≤ massFactor γ * flatOptimum p P 1 :=
    le_mul_of_one_le_left hA hK
  have hKr : flatOptimum p P 2 ≤ massFactor γ * flatOptimum p P 2 :=
    le_mul_of_one_le_left hr hK
  obtain ⟨Q,hQopt⟩ := flatOptimum_attained p P 1
  obtain ⟨i,j,hij,hijmass,hpair⟩ := minimum_pair_exists p P hp
  let F := Project.FourStatePartitions.pairPartition i j hij
  have hFcard : F.parts.card = 3 := Project.FourStatePartitions.pairPartition_card i j hij
  have hFdist : distortion p P F = flatOptimum p P 2 :=
    (distortion_pair_parts p P hp F i j hij
      (Project.FourStatePartitions.pairPartition_parts i j hij)).trans hpair
  by_cases hsame : Q.val.part i = Q.val.part j
  · have href : F ≤ Q.val := (Project.FourStatePartitions.pair_refines_iff Q.val i j hij).mpr hsame
    obtain ⟨H,hH1,hH2⟩ := Project.FourStatePartitions.complete_from_middle Q.val F Q.property hFcard href
    exact ⟨H, by rw [hH1,hQopt]; exact hKA, by rw [hH2,hFdist]; exact hKr⟩
  · obtain ⟨R,hRcard,hFR,hshape⟩ := Project.FourStatePartitions.regroup_exists Q.val Q.property i j hij hsame
    have hreg := regrouping_distortion_bound p P hp hsum hP hγ hpg Q.val R Q.property
      hRcard i j hijmass hsame (Project.FourStatePartitions.two_parts_eq Q.val Q.property i j hsame) hshape
    rw [hQopt,hpair] at hreg
    obtain ⟨U,hUcard,hUQ⟩ := Project.FourStatePartitions.two_has_three_refinement Q.val Q.property
    have hUdist : distortion p P U ≤ flatOptimum p P 1 := by
      rw [← hQopt]
      exact distortion_refinement_mono p P hp hP U Q.val hUQ
    have hrA : flatOptimum p P 2 ≤ flatOptimum p P 1 :=
      (flatOptimum_le p P 2 ⟨U,hUcard⟩).trans hUdist
    have hγ1 := source_gamma_le_one p hp hsum hpg
    have hC : 0 ≤ 2+Real.log (1/γ) := by
      have h := Real.log_nonneg ((le_div_iff₀ hγ).mpr (by simpa using hγ1) : 1 ≤ 1/γ)
      linarith
    have hKeq : 2+2*Real.sqrt (1+(2+Real.log (1/γ))) = massFactor γ := by
      unfold massFactor
      rw [show (1+(2+Real.log (1/γ))) = (3+Real.log (1/γ)) by ring]
    have hchoice := choose_two_candidates hA hr hrA hC hreg.1 hreg.2
    rw [hKeq] at hchoice
    rcases hchoice with hleft | hright
    · obtain ⟨H,hH1,hH2⟩ := Project.FourStatePartitions.complete_from_middle Q.val U Q.property hUcard hUQ
      refine ⟨H,?_,?_⟩
      · rw [hH1,hQopt]; exact hleft.1
      · rw [hH2]; exact hUdist.trans hleft.2
    · obtain ⟨H,hH1,hH2⟩ := Project.FourStatePartitions.complete_from_middle R F hRcard hFcard hFR
      refine ⟨H,?_,?_⟩
      · rw [hH1]; exact hright.1
      · rw [hH2,hFdist]; exact hright.2

/-- Four-state source-mass bound for both actual KL distortion and actual
conditional entropy risk at k=2,3. Labels may have zero posterior probability;
flat optimum values may vanish. Index j corresponds to exactly j+1 cells. -/
theorem source_mass_bound
    (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ)
    (hsum : ∑ i, p i = 1) (hP : ∀ i, IsDistribution (P i))
    {γ : ℝ} (hγ : 0 < γ) (hpg : ∀ i, γ ≤ p i) :
    ∃ H : Hierarchy, ∀ j : Fin 4, j = 1 ∨ j = 2 →
      distortion p P (H.val j) ≤ massFactor γ * flatOptimum p P j ∧
      totalRisk p P (H.val j) ≤ massFactor γ * flatTotalOptimum p P j := by
  obtain ⟨H,hH1,hH2⟩ := source_mass_distortion_hierarchy p P hsum hP hγ hpg
  refine ⟨H,?_⟩
  intro j hj
  have hd : distortion p P (H.val j) ≤ massFactor γ * flatOptimum p P j := by
    rcases hj with rfl | rfl
    · exact hH1
    · exact hH2
  exact ⟨hd,totalRisk_bound_of_distortion p P (fun i => hγ.trans_le (hpg i)) hP (H.val j) j
    (by linarith [massFactor_ge_two γ]) hd⟩

end Project.SourceMassHierarchy
