import Project.StructuralGeometry
import Project.StructuralAtomic
import Mathlib.Data.Finset.Fin

set_option autoImplicit false

namespace Project.Structural.AtomicFrontier
open scoped BigOperators
open Project.Structural Project.Structural.Geometry

/-- A literal one-feature resident-set insertion or deletion. -/
def OneChange {m n : ℕ} (S T : Finset (Fin m ⊕ Fin n)) : Prop :=
  (∃ i, i ∉ S ∧ T = insert i S) ∨ (∃ i, i ∉ T ∧ S = insert i T)

structure SupportPath (m n w : ℕ) where
  length : ℕ
  state : ℕ → Finset (Fin m ⊕ Fin n)
  start : state 0 = resident Finset.univ ∅
  finish : state length = resident ∅ Finset.univ
  step : ∀ t < length, OneChange (state t) (state (t + 1))
  cap : ∀ t ≤ length, (state t).card ≤ w

noncomputable def supportRisk {m n : ℕ} (S : Finset (Fin m ⊕ Fin n)) : ℝ :=
  refitRisk S.toLeft S.toRight

noncomputable def peak {m n w : ℕ} (P : SupportPath m n w) : ℝ :=
  (Finset.range (P.length + 1)).sup' (by simp) (fun t => supportRisk (P.state t))

noncomputable def barrier (m n w : ℕ) : ℝ :=
  sInf (Set.range (fun P : SupportPath m n w => peak P))

theorem oneChange_counts {m n : ℕ} {S T : Finset (Fin m ⊕ Fin n)} (h : OneChange S T) :
    (T.toLeft.card + 1 = S.toLeft.card ∧ T.toRight.card = S.toRight.card) ∨
    (T.toLeft.card = S.toLeft.card + 1 ∧ T.toRight.card = S.toRight.card) ∨
    (T.toLeft.card = S.toLeft.card ∧ T.toRight.card + 1 = S.toRight.card) ∨
    (T.toLeft.card = S.toLeft.card ∧ T.toRight.card = S.toRight.card + 1) := by
  rcases h with ⟨i, hi, rfl⟩ | ⟨i, hi, rfl⟩
  · cases i with
    | inl i =>
      have hh : i ∉ S.toLeft := by simpa using hi
      exact Or.inr (Or.inl (by simp [hh]))
    | inr i =>
      have hh : i ∉ S.toRight := by simpa using hi
      exact Or.inr (Or.inr (Or.inr (by simp [hh])))
  · cases i with
    | inl i =>
      have hh : i ∉ T.toLeft := by simpa using hi
      exact Or.inl (by simp [hh])
    | inr i =>
      have hh : i ∉ T.toRight := by simpa using hi
      exact Or.inr (Or.inr (Or.inl (by simp [hh])))

theorem path_counts {m n w : ℕ} (P : SupportPath m n w) :
    (P.state 0).toLeft.card = m ∧ (P.state P.length).toLeft.card = 0 ∧
    (∀ t < P.length, AtomicCounts (fun s => (P.state s).toLeft.card)
      (fun s => (P.state s).toRight.card) t) ∧
    (∀ t ≤ P.length, (P.state t).toLeft.card + (P.state t).toRight.card ≤ w) := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · rw [P.start]
    simp only [resident, Finset.toLeft_disjSum, Finset.card_univ, Fintype.card_fin]
  · rw [P.finish]
    simp only [resident, Finset.toLeft_disjSum, Finset.card_empty]
  · intro t ht
    exact oneChange_counts (P.step t ht)
  · intro t ht
    rw [Finset.card_toLeft_add_card_toRight]
    exact P.cap t ht

theorem supportRisk_formula {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (S : Finset (Fin m ⊕ Fin n)) :
    supportRisk S = mixedRisk m n S.toLeft.card S.toRight.card :=
  refitRisk_eq_mixedRisk hm hn _ _

theorem count_risk_nonneg {m n a p : ℕ} (hm : 0 < m) (_hn : 0 < n)
    (ha : a ≤ m) (hp : p ≤ n) : 0 ≤ mixedRisk m n a p := by
  by_cases hpn : p = n
  · subst p
    rw [compact_risk_zero]
  · rw [mixed_equals_deletion]
    exact risk_nonneg (by exact_mod_cast hm) (by exact_mod_cast (show p < n by omega))
      (by positivity) (sub_nonneg.mpr (by exact_mod_cast ha))

theorem supportRisk_nonneg {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (S : Finset (Fin m ⊕ Fin n)) : 0 ≤ supportRisk S := by
  rw [supportRisk_formula hm hn]
  exact count_risk_nonneg hm hn (by simpa using S.toLeft.card_le_univ)
    (by simpa using S.toRight.card_le_univ)

theorem count_risk_antitone_new {m n a p p' : ℕ} (hm : 0 < m) (hn : 0 < n)
    (ha : a ≤ m) (hpp : p ≤ p') (hpn : p' ≤ n) :
    mixedRisk m n a p' ≤ mixedRisk m n a p := by
  by_cases hpn' : p' = n
  · subst p'
    rw [compact_risk_zero]
    exact count_risk_nonneg hm hn ha hpp
  · have hmR : (0:ℝ) < m := by exact_mod_cast hm
    have hnp : (p:ℝ) < n := by exact_mod_cast (show p < n by omega)
    have hnp' : (p':ℝ) < n := by exact_mod_cast (show p' < n by omega)
    have hq : 0 ≤ (m:ℝ) - a := sub_nonneg.mpr (by exact_mod_cast ha)
    have hp : (0:ℝ) ≤ p := by positivity
    have hp' : (0:ℝ) ≤ p' := by positivity
    have hppR : (p:ℝ) ≤ p' := by exact_mod_cast hpp
    rw [mixed_equals_deletion, mixed_equals_deletion]
    unfold deletionRisk
    apply (div_le_div_iff₀ (risk_den_pos hmR hnp' hp' hq) (risk_den_pos hmR hnp hp hq)).mpr
    have hh : 0 ≤ (m:ℝ) * n * ((m:ℝ) - a)^2 * ((p':ℝ) - p) := by positivity
    nlinarith only [hh]

def cuts (m n w : ℕ) : Finset ℕ := Finset.Icc (w - n) (m - 1)

theorem cuts_nonempty {m n w : ℕ} (hm : 0 < m) (hw : w < m + n) : (cuts m n w).Nonempty := by
  exact Finset.nonempty_Icc.mpr (by omega)

noncomputable def frontier (m n w : ℕ) (hm : 0 < m) (hw : w < m + n) : ℝ :=
  (cuts m n w).sup' (cuts_nonempty hm hw) (fun a : ℕ => mixedRisk m n a ((w - 1 - a : ℕ):ℝ))

/-- Every actual resident path crosses every cut, including paths with arbitrary
backtracking; the predecessor's width constrains the post-deletion new count. -/
theorem path_lower_bound {m n w : ℕ} (hn : 2 ≤ n) (hmn : n < m)
    (hmw : m ≤ w) (hw : w < m + n) (P : SupportPath m n w) :
    frontier m n w (by omega) hw ≤ peak P := by
  apply Finset.sup'_le
  intro a ha
  have ha' := Finset.mem_Icc.mp ha
  have hp := path_counts P
  obtain ⟨t, ht, hat, han, hpn⟩ := crosses_old_count
    (fun s => (P.state s).toLeft.card) (fun s => (P.state s).toRight.card)
    m P.length a hp.1 hp.2.1 (by omega) hp.2.2.1
  have hcap := hp.2.2.2 t (by omega)
  have hple : (P.state (t+1)).toRight.card ≤ w - 1 - a := by omega
  have hpn' : w - 1 - a ≤ n := by omega
  have hmon := count_risk_antitone_new (by omega : 0 < m) (by omega : 0 < n)
    (by omega : a ≤ m) hple hpn'
  have hpeak := Finset.le_sup' (fun s => supportRisk (P.state s))
    (show t+1 ∈ Finset.range (P.length+1) by simp; omega)
  rw [supportRisk_formula (by omega) (by omega), han] at hpeak
  exact hmon.trans hpeak

/-- Canonical supports realize counts with actual persistent feature IDs. -/
def initialFeatures (n a : ℕ) : Finset (Fin n) :=
  (Finset.range (min a n)).attachFin (fun i hi => by have := Finset.mem_range.mp hi; omega)

theorem initialFeatures_mem {n a : ℕ} (i : Fin n) : i ∈ initialFeatures n a ↔ i.val < a := by
  simp only [initialFeatures, Finset.mem_attachFin, Finset.mem_range]
  omega

theorem initialFeatures_card {n a : ℕ} (ha : a ≤ n) : (initialFeatures n a).card = a := by
  simp [initialFeatures, min_eq_left ha]

theorem initialFeatures_full (n : ℕ) : initialFeatures n n = Finset.univ := by
  ext i
  simp [initialFeatures_mem, i.isLt]

theorem initialFeatures_zero (n : ℕ) : initialFeatures n 0 = ∅ := by
  ext i
  simp [initialFeatures_mem]

theorem initialFeatures_succ {n a : ℕ} (ha : a < n) :
    initialFeatures n (a + 1) = insert ⟨a, ha⟩ (initialFeatures n a) := by
  ext i
  simp only [initialFeatures_mem, Finset.mem_insert, Fin.ext_iff]
  omega

def countSupport (m n a p : ℕ) : Finset (Fin m ⊕ Fin n) := resident (initialFeatures m a) (initialFeatures n p)

theorem countSupport_card {m n a p : ℕ} (ha : a ≤ m) (hp : p ≤ n) :
    (countSupport m n a p).card = a + p := by
  simp [countSupport, resident_card, initialFeatures_card ha, initialFeatures_card hp]

theorem countSupport_risk {m n a p : ℕ} (hm : 0 < m) (hn : 0 < n)
    (ha : a ≤ m) (hp : p ≤ n) :
    supportRisk (countSupport m n a p) = mixedRisk m n a p := by
  rw [supportRisk_formula hm hn]
  simp [countSupport, resident, initialFeatures_card ha, initialFeatures_card hp]

theorem countSupport_add_old {m n a p : ℕ} (ha : a < m) :
    OneChange (countSupport m n a p) (countSupport m n (a+1) p) := by
  left
  refine ⟨Sum.inl ⟨a,ha⟩, ?_, ?_⟩
  · simp [countSupport, resident, initialFeatures_mem]
  · unfold countSupport resident
    rw [initialFeatures_succ ha]
    ext i
    cases i <;> simp

theorem countSupport_add_new {m n a p : ℕ} (hp : p < n) :
    OneChange (countSupport m n a p) (countSupport m n a (p+1)) := by
  left
  refine ⟨Sum.inr ⟨p,hp⟩, ?_, ?_⟩
  · simp [countSupport, resident, initialFeatures_mem]
  · unfold countSupport resident
    rw [initialFeatures_succ hp]
    ext i
    cases i <;> simp

theorem oneChange_symm {m n : ℕ} {S T : Finset (Fin m ⊕ Fin n)}
    (h : OneChange S T) : OneChange T S := h.symm

theorem countSupport_step {m n : ℕ} (a p : ℕ → ℕ) (t : ℕ)
    (ha : a t ≤ m) (ha' : a (t+1) ≤ m) (hp : p t ≤ n) (hp' : p (t+1) ≤ n)
    (hs : AtomicCounts a p t) :
    OneChange (countSupport m n (a t) (p t)) (countSupport m n (a (t+1)) (p (t+1))) := by
  rcases hs with h | h | h | h
  · have hh := oneChange_symm (countSupport_add_old (n := n) (p := p t)
      (show a (t+1) < m by omega))
    simpa only [h.1, h.2] using hh
  · have hh := countSupport_add_old (n := n) (p := p t) (show a t < m by omega)
    simpa only [h.1, h.2] using hh
  · have hh := oneChange_symm (countSupport_add_new (m := m) (a := a t)
      (show p (t+1) < n by omega))
    simpa only [h.1, h.2] using hh
  · have hh := countSupport_add_new (m := m) (a := a t) (show p t < n by omega)
    simpa only [h.1, h.2] using hh

/-- Initial additions, alternating old deletion/new addition, then remaining
old deletions. All m+n actions are literal resident actions. -/
def stairOld (m n b t : ℕ) : ℕ :=
  if t ≤ b then m else if t ≤ b + 2*(n-b) then m - (t-b+1)/2 else m+n-t
def stairNew (n b t : ℕ) : ℕ :=
  if t ≤ b then t else if t ≤ b + 2*(n-b) then b + (t-b)/2 else n

theorem staircase_counts {m n b : ℕ} (hmn : n < m) (hbn : b < n) :
    stairOld m n b 0 = m ∧ stairNew n b 0 = 0 ∧
    stairOld m n b (m+n) = 0 ∧ stairNew n b (m+n) = n ∧
    (∀ t ≤ m+n, stairOld m n b t ≤ m ∧ stairNew n b t ≤ n ∧
      stairOld m n b t + stairNew n b t ≤ m+b) ∧
    (∀ t < m+n, AtomicCounts (stairOld m n b) (stairNew n b) t) ∧
    (∀ t ≤ m+n, stairOld m n b t = m ∨ stairNew n b t = n ∨
      (m+b-n ≤ stairOld m n b t ∧ stairOld m n b t < m ∧
        m+b-1-stairOld m n b t ≤ stairNew n b t)) := by
  refine ⟨by simp [stairOld], by simp [stairNew], ?_, ?_, ?_, ?_, ?_⟩
  · unfold stairOld
    split_ifs <;> omega
  · unfold stairNew
    split_ifs <;> omega
  · intro t ht
    unfold stairOld stairNew
    split_ifs <;> omega
  · intro t ht
    unfold AtomicCounts stairOld stairNew
    split_ifs <;> omega
  · intro t ht
    unfold stairOld stairNew
    split_ifs <;> omega

def staircasePath {m n b : ℕ} (hmn : n < m) (hbn : b < n) : SupportPath m n (m+b) where
  length := m+n
  state t := countSupport m n (stairOld m n b t) (stairNew n b t)
  start := by simp [countSupport, stairOld, stairNew, initialFeatures_full, initialFeatures_zero]
  finish := by
    have hh := staircase_counts hmn hbn
    simp [countSupport, hh.2.2.1, hh.2.2.2.1, initialFeatures_full, initialFeatures_zero]
  step t ht := by
    have hh := staircase_counts hmn hbn
    exact countSupport_step _ _ t (hh.2.2.2.2.1 t (by omega)).1
      (hh.2.2.2.2.1 (t+1) (by omega)).1 (hh.2.2.2.2.1 t (by omega)).2.1
      (hh.2.2.2.2.1 (t+1) (by omega)).2.1 (hh.2.2.2.2.2.1 t ht)
  cap t ht := by
    have hh := (staircase_counts hmn hbn).2.2.2.2.1 t ht
    rw [countSupport_card hh.1 hh.2.1]
    exact hh.2.2

theorem frontier_nonneg {m n w : ℕ} (hn : 2 ≤ n) (hmn : n < m)
    (hmw : m ≤ w) (hw : w < m+n) : 0 ≤ frontier m n w (by omega) hw := by
  obtain ⟨a, ha⟩ := cuts_nonempty (by omega : 0 < m) hw
  have hh := Finset.mem_Icc.mp ha
  have hnon := count_risk_nonneg (by omega : 0 < m) (by omega : 0 < n)
    (by omega : a ≤ m) (by omega : w-1-a ≤ n)
  exact hnon.trans (Finset.le_sup' (fun a : ℕ => mixedRisk m n a ((w-1-a : ℕ):ℝ)) ha)

theorem staircase_peak_le {m n b : ℕ} (hn : 2 ≤ n) (hmn : n < m) (hbn : b < n) :
    peak (staircasePath hmn hbn) ≤ frontier m n (m+b) (by omega) (by omega) := by
  apply Finset.sup'_le
  intro t ht
  have ht' : t ≤ m+n := by simpa [staircasePath, Nat.lt_succ_iff] using ht
  have hh := staircase_counts hmn hbn
  have hb := hh.2.2.2.2.1 t ht'
  change supportRisk (countSupport m n (stairOld m n b t) (stairNew n b t)) ≤ _
  rw [countSupport_risk (by omega) (by omega) hb.1 hb.2.1]
  rcases hh.2.2.2.2.2.2 t ht' with h | h | h
  · rw [h, old_risk_zero]
    exact frontier_nonneg hn hmn (by omega) (by omega)
  · rw [h, compact_risk_zero]
    exact frontier_nonneg hn hmn (by omega) (by omega)
  · have hmon := count_risk_antitone_new (by omega : 0 < m) (by omega : 0 < n)
      hb.1 h.2.2 hb.2.1
    exact hmon.trans (Finset.le_sup' (fun a : ℕ => mixedRisk m n a ((m+b-1-a : ℕ):ℝ))
      (show stairOld m n b t ∈ cuts m n (m+b) by exact Finset.mem_Icc.mpr ⟨h.1, by omega⟩))

/-- Exact refitting risk peaks over every finite actual support path have an
attained minimum, given by the source finite maximum over deletion states. -/
theorem atomic_frontier_isLeast {m n w : ℕ} (hn : 2 ≤ n) (hmn : n < m)
    (hmw : m ≤ w) (hw : w < m+n) :
    IsLeast (Set.range (fun P : SupportPath m n w => peak P))
      (frontier m n w (by omega) hw) := by
  obtain ⟨b, rfl⟩ := Nat.exists_eq_add_of_le hmw
  have hb : b < n := by omega
  refine ⟨⟨staircasePath hmn hb, ?_⟩, ?_⟩
  · exact le_antisymm (staircase_peak_le hn hmn hb)
      (path_lower_bound hn hmn (by omega) hw (staircasePath hmn hb))
  · rintro r ⟨P, rfl⟩
    exact path_lower_bound hn hmn (by omega) hw P

theorem atomic_barrier_eq_frontier {m n w : ℕ} (hn : 2 ≤ n) (hmn : n < m)
    (hmw : m ≤ w) (hw : w < m+n) :
    barrier m n w = frontier m n w (by omega) hw :=
  (atomic_frontier_isLeast hn hmn hmw hw).csInf_eq

def unionSupportPath {m n w : ℕ} (hw : m+n ≤ w) : SupportPath m n w where
  length := m+n
  state t := countSupport m n (unionPathOld m n t) (unionPathNew n t)
  start := by simp [countSupport, unionPathOld, unionPathNew, initialFeatures_full, initialFeatures_zero]
  finish := by simp [countSupport, unionPathOld, unionPathNew, initialFeatures_full, initialFeatures_zero]
  step t ht := by
    apply countSupport_step
    · simp [unionPathOld]
    · simp [unionPathOld]
    · exact min_le_right _ _
    · exact min_le_right _ _
    · exact (union_path_attains m n).2.2.2.2.1 t ht
  cap t ht := by
    rw [countSupport_card (show unionPathOld m n t ≤ m by simp [unionPathOld])
      (show unionPathNew n t ≤ n by exact min_le_right _ _)]
    exact ((union_path_attains m n).2.2.2.2.2.2 t ht).trans hw

theorem unionSupportPath_zero {m n w : ℕ} (hm : 0 < m) (hn : 0 < n) (hw : m+n ≤ w) :
    ∀ t ≤ m+n, supportRisk ((unionSupportPath hw).state t) = 0 := by
  intro t ht
  change supportRisk (countSupport m n (unionPathOld m n t) (unionPathNew n t)) = 0
  rw [countSupport_risk hm hn (show unionPathOld m n t ≤ m by simp [unionPathOld])
    (show unionPathNew n t ≤ n by exact min_le_right _ _)]
  rcases (union_path_attains m n).2.2.2.2.2.1 t ht with h | h
  · rw [h, old_risk_zero]
  · rw [h, compact_risk_zero]

theorem unionSupportPath_peak {m n w : ℕ} (hm : 0 < m) (hn : 0 < n) (hw : m+n ≤ w) :
    peak (unionSupportPath hw) = 0 := by
  apply le_antisymm
  · apply Finset.sup'_le
    intro t ht
    exact (unionSupportPath_zero hm hn hw t (by simpa [unionSupportPath, Nat.lt_succ_iff] using ht)).le
  · have hh := Finset.le_sup' (fun t => supportRisk ((unionSupportPath hw).state t))
      (show 0 ∈ Finset.range ((unionSupportPath hw).length+1) by simp)
    rw [unionSupportPath_zero hm hn hw 0 (by omega)] at hh
    exact hh

theorem atomic_barrier_zero {m n w : ℕ} (hm : 0 < m) (hn : 0 < n) (hw : m+n ≤ w) :
    barrier m n w = 0 := by
  apply IsLeast.csInf_eq
  refine ⟨⟨unionSupportPath hw, unionSupportPath_peak hm hn hw⟩, ?_⟩
  rintro r ⟨P, rfl⟩
  exact (supportRisk_nonneg hm hn (P.state 0)).trans
    (Finset.le_sup' (fun t => supportRisk (P.state t)) (by simp))

/-- The all-zero condition is derived from actual optimal squared residuals;
it is not an assumed combinatorial characterization of legal supports. -/
theorem zero_risk_path_iff_width {m n w : ℕ} (hn : 2 ≤ n) (hmn : n < m) :
    (∃ P : SupportPath m n w, ∀ t ≤ P.length, supportRisk (P.state t) = 0) ↔ m+n ≤ w := by
  constructor
  · rintro ⟨P, hzero⟩
    have hh := path_counts P
    apply zero_risk_width_lower (fun t => (P.state t).toLeft.card)
      (fun t => (P.state t).toRight.card) m n P.length w (by omega) hh.1 hh.2.1 hh.2.2.1
      _ hh.2.2.2
    intro t ht
    have hz := hzero t ht
    rw [supportRisk_formula (by omega) (by omega)] at hz
    have ha : (P.state t).toLeft.card ≤ m := by simpa using (P.state t).toLeft.card_le_univ
    have hp : (P.state t).toRight.card ≤ n := by simpa using (P.state t).toRight.card_le_univ
    have hcase := (mixed_zero_iff (by exact_mod_cast (show 0 < n by omega))
      (by exact_mod_cast hmn) (by positivity) (by positivity)
      (by exact_mod_cast ha) (by exact_mod_cast hp)).mp hz
    exact_mod_cast hcase
  · intro hw
    exact ⟨unionSupportPath hw, unionSupportPath_zero (by omega) (by omega) hw⟩

/-- Real reciprocal identity and strictly positive denominator, on precisely
the nonzero-risk mixed-support domain. -/
theorem reciprocal_risk {m n a p : ℝ} (hm : 0 < m) (_hn : 0 < n)
    (_ha : 0 ≤ a) (hp : 0 ≤ p) (ham : a < m) (hpn : p < n) :
    0 < m / (m-a) + n / (n-p) - 1 ∧
    mixedRisk m n a p = m / (m / (m-a) + n / (n-p) - 1) := by
  have hq : 0 < m-a := by linarith
  have hr : 0 < n-p := by linarith
  have hd : 0 < m*n-a*p := by
    have hh := risk_den_pos hm hpn hp hq.le
    nlinarith only [hh]
  have he : m / (m-a) + n / (n-p) - 1 = (m*n-a*p)/((m-a)*(n-p)) := by
    field_simp
    ring
  refine ⟨by rw [he]; positivity, ?_⟩
  rw [he]
  unfold mixedRisk
  field_simp

noncomputable def reciprocalDenominator (m n d q : ℕ) : ℝ :=
  (m:ℝ)/(q:ℝ) + (n:ℝ)/((d+1-q : ℕ):ℝ) - 1

theorem cut_reciprocal {m n w a : ℕ} (hn : 2 ≤ n) (hmn : n < m)
    (hmw : m ≤ w) (hw : w < m+n) (ha : a ∈ cuts m n w) :
    0 < reciprocalDenominator m n (m+n-w) (m-a) ∧
    mixedRisk m n a ((w-1-a : ℕ):ℝ) = (m:ℝ)/reciprocalDenominator m n (m+n-w) (m-a) := by
  have hh := Finset.mem_Icc.mp ha
  have ham : a < m := by omega
  have hpn : w-1-a < n := by omega
  have hqa : (m:ℝ) - a = ((m-a : ℕ):ℝ) := (Nat.cast_sub ham.le).symm
  have hpa : (n:ℝ) - ((w-1-a : ℕ):ℝ) = ((m+n-w+1-(m-a) : ℕ):ℝ) := by
    rw [← Nat.cast_sub hpn.le]
    congr 1
    omega
  have hr := reciprocal_risk (m := (m:ℝ)) (n := (n:ℝ)) (by exact_mod_cast (show 0 < m by omega))
    (by exact_mod_cast (show 0 < n by omega)) (by positivity : (0:ℝ) ≤ a)
    (by positivity : (0:ℝ) ≤ ((w-1-a : ℕ):ℝ))
    (by exact_mod_cast ham) (by exact_mod_cast hpn)
  simpa only [hqa, hpa, reciprocalDenominator] using hr

theorem q_cut_bijection {m n w : ℕ} (hmn : n < m) (hmw : m ≤ w) (hw : w < m+n) :
    (∀ a ∈ cuts m n w, m-a ∈ Finset.Icc 1 (m+n-w)) ∧
    (∀ q ∈ Finset.Icc 1 (m+n-w), m-q ∈ cuts m n w ∧ m-(m-q)=q) := by
  constructor
  · intro a ha
    have hh := Finset.mem_Icc.mp ha
    exact Finset.mem_Icc.mpr (by omega)
  · intro q hq
    have hh := Finset.mem_Icc.mp hq
    constructor
    · exact Finset.mem_Icc.mpr (by omega)
    · omega

noncomputable def denominatorMin (m n d : ℕ) (hd : 0 < d) : ℝ :=
  (Finset.Icc 1 d).inf' (Finset.nonempty_Icc.mpr (by omega)) (reciprocalDenominator m n d)

theorem frontier_closed_form {m n w : ℕ} (hn : 2 ≤ n) (hmn : n < m)
    (hmw : m ≤ w) (hw : w < m+n) :
    frontier m n w (by omega) hw = (m:ℝ) / denominatorMin m n (m+n-w) (by omega) := by
  have hqpos (q : ℕ) (hq : q ∈ Finset.Icc 1 (m+n-w)) :
      0 < reciprocalDenominator m n (m+n-w) q := by
    have hh := (q_cut_bijection hmn hmw hw).2 q hq
    simpa only [hh.2] using (cut_reciprocal hn hmn hmw hw hh.1).1
  obtain ⟨q, hq, heq⟩ := Finset.exists_mem_eq_inf'
    (Finset.nonempty_Icc.mpr (show 1 ≤ m+n-w by omega)) (reciprocalDenominator m n (m+n-w))
  have hmin : 0 < denominatorMin m n (m+n-w) (by omega) := by
    change 0 < (Finset.Icc 1 (m+n-w)).inf' _ _
    rw [heq]
    exact hqpos q hq
  apply le_antisymm
  · apply Finset.sup'_le
    intro a ha
    rw [(cut_reciprocal hn hmn hmw hw ha).2]
    apply div_le_div_of_nonneg_left (by positivity) hmin
    exact Finset.inf'_le _ ((q_cut_bijection hmn hmw hw).1 a ha)
  · have hh := (q_cut_bijection hmn hmw hw).2 q hq
    have hr := (cut_reciprocal hn hmn hmw hw hh.1).2
    rw [hh.2] at hr
    have hmineq : denominatorMin m n (m+n-w) (by omega) = reciprocalDenominator m n (m+n-w) q := heq
    rw [hmineq, ← hr]
    exact Finset.le_sup' (fun a : ℕ => mixedRisk m n a ((w-1-a : ℕ):ℝ)) hh.1

theorem atomic_barrier_closed_form {m n w : ℕ} (hn : 2 ≤ n) (hmn : n < m)
    (hmw : m ≤ w) (hw : w < m+n) :
    barrier m n w = (m:ℝ)/denominatorMin m n (m+n-w) (by omega) := by
  rw [atomic_barrier_eq_frontier hn hmn hmw hw, frontier_closed_form hn hmn hmw hw]

theorem last_gap_exact_positive {m n : ℕ} (hn : 2 ≤ n) (hmn : n < m) :
    barrier m n (m+n-1) = (m:ℝ)/((m:ℝ)+n-1) ∧ 0 < barrier m n (m+n-1) := by
  have he : m+n-(m+n-1) = 1 := by omega
  have hh := atomic_barrier_closed_form hn hmn (by omega : m ≤ m+n-1) (by omega : m+n-1 < m+n)
  simp only [he] at hh
  have hid : denominatorMin m n 1 (by omega) = (m:ℝ)+n-1 := by
    simp [denominatorMin, reciprocalDenominator]
  rw [hid] at hh
  refine ⟨hh, ?_⟩
  rw [hh]
  have hmR : (0:ℝ) < m := by exact_mod_cast (show 0 < m by omega)
  have hnR : (2:ℝ) ≤ n := by exact_mod_cast hn
  exact div_pos hmR (by linarith)

/-- All clauses of the original atomic-path theorem, with an attained minimum
over actual resident-set paths and actual optimal-refit squared residuals.
The separate constant-time evaluation remark is not part of this declaration. -/
theorem atomic_path_barrier_full {m n w : ℕ} (hn : 2 ≤ n) (hmn : n < m) (hmw : m ≤ w) :
    (∃ P : SupportPath m n w, peak P = barrier m n w ∧
      ∀ Q : SupportPath m n w, peak P ≤ peak Q) ∧
    (∀ hw : w < m+n, barrier m n w = frontier m n w (by omega) hw ∧
      barrier m n w = (m:ℝ)/denominatorMin m n (m+n-w) (by omega)) ∧
    (m+n ≤ w → barrier m n w = 0) ∧
    (barrier m n (m+n-1) = (m:ℝ)/((m:ℝ)+n-1) ∧ 0 < barrier m n (m+n-1)) ∧
    ((∃ P : SupportPath m n w, ∀ t ≤ P.length, supportRisk (P.state t) = 0) ↔ m+n ≤ w) := by
  refine ⟨?_, ?_, ?_, last_gap_exact_positive hn hmn, zero_risk_path_iff_width hn hmn⟩
  · by_cases hw : w < m+n
    · have hh := atomic_frontier_isLeast hn hmn hmw hw
      obtain ⟨P, hp⟩ := hh.1
      dsimp only at hp
      refine ⟨P, hp.trans (atomic_barrier_eq_frontier hn hmn hmw hw).symm, ?_⟩
      intro Q
      rw [hp]
      exact hh.2 ⟨Q, rfl⟩
    · have hw' : m+n ≤ w := by omega
      refine ⟨unionSupportPath hw', ?_, ?_⟩
      · rw [unionSupportPath_peak (by omega) (by omega), atomic_barrier_zero (by omega) (by omega) hw']
      · intro Q
        rw [unionSupportPath_peak (by omega) (by omega)]
        exact (supportRisk_nonneg (by omega) (by omega) (Q.state 0)).trans
          (Finset.le_sup' (fun t => supportRisk (Q.state t)) (by simp))
  · intro hw
    exact ⟨atomic_barrier_eq_frontier hn hmn hmw hw, atomic_barrier_closed_form hn hmn hmw hw⟩
  · intro hw
    exact atomic_barrier_zero (by omega) (by omega) hw

end Project.Structural.AtomicFrontier
