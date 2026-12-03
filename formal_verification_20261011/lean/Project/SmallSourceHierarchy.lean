import Project.RareSourceRecourse

set_option autoImplicit false

noncomputable section
namespace Project.SmallSourceHierarchy
open scoped BigOperators
open Project.GeneralLossCurvature

/-- Generic finite-cell proof: equality of cell counts rules out a strict refinement. -/
theorem eq_of_refines_card {X : Type*} [Fintype X] [DecidableEq X]
    (P Q : Partition X) (href : P ≤ Q) (hcard : P.parts.card = Q.parts.card) : P = Q := by
  classical
  have hex (s : P.parts) : ∃ t : Q.parts, s.val ⊆ t.val := by
    obtain ⟨t,ht,hst⟩ := href s.property
    exact ⟨⟨t,ht⟩,hst⟩
  let f : P.parts → Q.parts := fun s => Classical.choose (hex s)
  have hsub (s : P.parts) : s.val ⊆ (f s).val := Classical.choose_spec (hex s)
  have hsurj : Function.Surjective f := by
    intro t
    obtain ⟨x,hx⟩ := Q.nonempty_of_mem_parts t.property
    let s : P.parts := ⟨P.part x,P.part_mem.mpr (Finset.mem_univ _)⟩
    refine ⟨s,Subtype.ext ?_⟩
    exact Q.eq_of_mem_parts (f s).property t.property
      (hsub s (P.mem_part (Finset.mem_univ _))) hx
  have hc : Fintype.card P.parts = Fintype.card Q.parts := by simpa using hcard
  have hinj : Function.Injective f :=
    (Finite.injective_iff_surjective_of_equiv (Fintype.equivOfCardEq hc)).mpr hsurj
  apply le_antisymm href
  intro t ht
  obtain ⟨s,hs⟩ := hsurj ⟨t,ht⟩
  refine ⟨s.val,s.property,?_⟩
  intro x hx
  let sx : P.parts := ⟨P.part x,P.part_mem.mpr (Finset.mem_univ _)⟩
  have hfx : f sx = ⟨t,ht⟩ := Subtype.ext
    (Q.eq_of_mem_parts (f sx).property ht
      (hsub sx (P.mem_part (Finset.mem_univ _))) hx)
  have hxs : sx = s := hinj (hfx.trans hs.symm)
  have hmem : x ∈ sx.val := P.mem_part (Finset.mem_univ _)
  rwa [hxs] at hmem

lemma top_card {n : ℕ} (hn : 0 < n) : (⊤ : Partition (Fin n)).parts.card = 1 := by
  classical
  apply le_antisymm
  · exact Finset.card_le_one.mpr (Finpartition.parts_top_subsingleton _)
  · exact Nat.succ_le_iff.mpr (Finset.card_pos.mpr
      ((⊤ : Partition (Fin n)).parts_nonempty (by simpa using hn.ne')))

lemma at_zero_eq_top {n : ℕ} (hn : 0 < n) (P : Partition (Fin n)) (hP : P.parts.card=1) : P=⊤ :=
  eq_of_refines_card P ⊤ le_top (hP.trans (top_card hn).symm)

lemma at_last_eq_bot {n : ℕ} (P : Partition (Fin n)) (hP : P.parts.card=n) : P=⊥ := by
  apply (eq_of_refines_card ⊥ P bot_le _).symm
  simpa only [Finpartition.card_bot,Finset.card_univ,Fintype.card_fin] using hP.symm

lemma optimum_attained {n : ℕ} (cost : Partition (Fin n) → ℝ) (j : Fin n) :
    ∃ Q : AtLevel n j,cost Q.val=optimum cost j := by
  obtain ⟨Q,_,he⟩ := Finset.exists_mem_eq_inf' (Finset.univ_nonempty :
    (Finset.univ : Finset (AtLevel n j)).Nonempty) (fun Q => cost Q.val)
  exact ⟨Q,he.symm⟩

lemma same_cost_at_extreme {n : ℕ} (cost : Partition (Fin n) → ℝ)
    (j : Fin n) (hj : j.val=0 ∨ j.val+1=n) (Q : AtLevel n j) :
    cost Q.val=optimum cost j := by
  obtain ⟨R,hR⟩ := optimum_attained cost j
  have he : Q.val=R.val := by
    rcases hj with hj|hj
    · have hn : 0<n := Nat.zero_lt_of_lt j.isLt
      exact (at_zero_eq_top hn Q.val (by simpa only [hj,zero_add] using Q.property)).trans
        (at_zero_eq_top hn R.val (by simpa only [hj,zero_add] using R.property)).symm
    · exact (at_last_eq_bot Q.val (Q.property.trans hj)).trans
        (at_last_eq_bot R.val (R.property.trans hj)).symm
  rwa [he]

theorem three_state_hierarchy (cost : Partition (Fin 3) → ℝ) :
    ∃ H : CompleteHierarchy 3,∀ j,cost (H.val j)=optimum cost j := by
  obtain ⟨Q,hQ⟩ := optimum_attained cost (1:Fin 3)
  let H : Fin 3 → Partition (Fin 3) := ![⊤,Q.val,⊥]
  have hH : IsCompleteHierarchy H := by
    constructor
    · intro j
      fin_cases j
      · exact top_card (by decide)
      · exact Q.property
      · simp [H,Finpartition.card_bot]
    · intro i j hij
      fin_cases i <;> fin_cases j <;> simp_all [H]
  refine ⟨⟨H,hH⟩,?_⟩
  intro j
  fin_cases j
  · exact same_cost_at_extreme cost 0 (Or.inl rfl) ⟨_,hH.1 0⟩
  · exact hQ
  · exact same_cost_at_extreme cost 2 (Or.inr rfl) ⟨_,hH.1 2⟩

/-- No cost whatsoever can force incompatible flat optima below four source states. -/
theorem small_source_exact_hierarchy {n : ℕ} (hn : n ≤ 3) (cost : Partition (Fin n) → ℝ) :
    ∃ H : CompleteHierarchy n,∀ j,cost (H.val j)=optimum cost j := by
  by_cases hn3 : n=3
  · subst n
    exact three_state_hierarchy cost
  let H : CompleteHierarchy n := ⟨canonicalPartition,canonicalPartition_card,canonicalPartition_refines⟩
  refine ⟨H,?_⟩
  intro j
  apply same_cost_at_extreme cost j _ ⟨H.val j,H.property.1 j⟩
  omega

theorem small_source_factor_le_one {n : ℕ} (hn : n ≤ 3)
    (cost : Partition (Fin n) → ℝ) (levels : Finset (Fin n)) (hlevels : levels.Nonempty) :
    hierarchyFactor cost levels hlevels ≤ 1 := by
  obtain ⟨H,hH⟩ := small_source_exact_hierarchy hn cost
  apply le_trans (Finset.inf'_le _ (Finset.mem_univ H))
  apply Finset.sup'_le
  intro j _
  rw [hH]
  by_cases hz : optimum cost j=0
  · simp [hz]
  · simp [div_self hz]

/-- The actual conditional entropy cost on any finite source cardinality. -/
def conditionalRisk {n : ℕ} {Y : Type*} [Fintype Y]
    (p : Fin n → ℝ) (P : Fin n → Y → ℝ) (Q : Partition (Fin n)) : ℝ :=
  ∑ S ∈ Q.parts,Project.FiniteChannels.entropyMass (fun y => ∑ i ∈ S,p i*P i y)

theorem small_source_conditional_risk_exact {n : ℕ} {Y : Type*} [Fintype Y]
    (hn : n≤3) (p : Fin n→ℝ) (P : Fin n→Y→ℝ) :
    ∃ H : CompleteHierarchy n,∀ j,
      conditionalRisk p P (H.val j)=optimum (conditionalRisk p P) j :=
  small_source_exact_hierarchy hn (conditionalRisk p P)

lemma singleton_target_entropyMass (v : Fin 1→ℝ) : Project.FiniteChannels.entropyMass v=0 := by
  by_cases hv : v 0=0
  · simp [Project.FiniteChannels.entropyMass,Project.FiniteChannels.vectorMass,
      Project.SourceMassHierarchy.entropy,Fin.sum_univ_one,hv,Project.FiniteKLDistortion.xlog]
  · simp [Project.FiniteChannels.entropyMass,Project.FiniteChannels.vectorMass,
      Project.SourceMassHierarchy.entropy,Fin.sum_univ_one,hv,Project.FiniteKLDistortion.xlog]

theorem singleton_target_risk_zero {n : ℕ} (p : Fin n→ℝ) (P : Fin n→Fin 1→ℝ)
    (Q : Partition (Fin n)) : conditionalRisk p P Q=0 := by
  simp only [conditionalRisk,singleton_target_entropyMass,Finset.sum_const_zero]

end Project.SmallSourceHierarchy
