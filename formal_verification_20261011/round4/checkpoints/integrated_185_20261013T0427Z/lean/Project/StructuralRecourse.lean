import Mathlib.Analysis.Real.Sqrt
import Mathlib.Tactic

set_option autoImplicit false

/-!
Exact real algebra for the structural-recourse model.  The statistical/Hilbert
realization of the risk formula is a separate obligation; these declarations
prove the replacement and global-comparison conclusions for the displayed risk.
All real domains are stated explicitly, including the denominator conditions
that natural support counts supply in the manuscript.
-/
namespace Project.Structural

noncomputable def deletionRisk (m n q p : ℝ) : ℝ :=
  m * q * (n - p) / (m * (n - p) + p * q)
noncomputable def mixedRisk (m n a p : ℝ) : ℝ :=
  m * (m - a) * (n - p) / (m * n - a * p)
noncomputable def threshold (m n b : ℝ) : ℝ :=
  m * (n - b) / (n * (m - b))
noncomputable def increment (m n q p price : ℝ) : ℝ :=
  deletionRisk m n q p + price * (p - q)

lemma risk_den_pos {m n q p : ℝ}
    (hm : 0 < m) (hnp : p < n) (hp : 0 ≤ p) (hq : 0 ≤ q) :
    0 < m * (n - p) + p * q := by positivity

lemma risk_nonneg {m n q p : ℝ}
    (hm : 0 < m) (hnp : p < n) (hp : 0 ≤ p) (hq : 0 ≤ q) :
    0 ≤ deletionRisk m n q p := by
  unfold deletionRisk
  exact div_nonneg (by positivity) (le_of_lt (risk_den_pos hm hnp hp hq))

lemma risk_pos {m n q p : ℝ}
    (hm : 0 < m) (hnp : p < n) (hp : 0 ≤ p) (hq : 0 < q) :
    0 < deletionRisk m n q p := by
  unfold deletionRisk
  exact div_pos (by positivity) (risk_den_pos hm hnp hp (le_of_lt hq))

lemma mixed_equals_deletion {m n a p : ℝ} :
    mixedRisk m n a p = deletionRisk m n (m-a) p := by
  unfold mixedRisk deletionRisk
  congr 1
  ring

lemma threshold_pos {m n b : ℝ}
    (hn : 0 < n) (hmn : n < m) (hbn : b < n) :
    0 < threshold m n b := by
  have hm : 0<m := lt_trans hn hmn
  have hnb : 0<n-b := sub_pos.mpr hbn
  have hmb : 0<m-b := by linarith
  unfold threshold
  exact div_pos (mul_pos hm hnb) (mul_pos hn hmb)

/-- The sharp ratio at fixed new-feature count, proved without differentiability. -/
lemma replacement_ratio_bound {m n q p : ℝ}
    (hn : 0 < n) (hmn : n < m) (hp : 0 ≤ p) (hpn : p < n)
    (hqp : p < q) (hqm : q ≤ m) :
    threshold m n p * (q-p) ≤ deletionRisk m n q p := by
  have hm : 0 < m := lt_trans hn hmn
  have hq : 0 ≤ q := le_trans hp (le_of_lt hqp)
  have hd := risk_den_pos hm hpn hp hq
  have hmp : 0 < m-p := by linarith
  have hden : 0 < n*(m-p) := mul_pos hn hmp
  unfold threshold deletionRisk
  apply (le_div_iff₀ hd).2
  rw [div_mul_eq_mul_div, div_mul_eq_mul_div]
  apply (div_le_iff₀ hden).2
  have hprod : 0 ≤ m*(n-p)*p*(m-q)*(n+q-p) := by
    have : 0 ≤ n+q-p := by linarith
    positivity
  nlinarith [hprod]

lemma threshold_antitone {m n p b : ℝ}
    (hn : 0 < n) (hmn : n < m) (hpb : p ≤ b) (hbn : b < n) :
    threshold m n b ≤ threshold m n p := by
  have hm : 0 < m := lt_trans hn hmn
  have hmp : 0 < m-p := by linarith
  have hmb : 0 < m-b := by linarith
  unfold threshold
  apply (div_le_div_iff₀ (mul_pos hn hmb) (mul_pos hn hmp)).2
  have hprod : 0 ≤ m*n*(m-n)*(b-p) := by positivity
  nlinarith [hprod]

/-- Every nonempty allowed replacement is strictly worse below the sharp price. -/
theorem strict_replacement_trap {m n b q p price : ℝ}
    (hn : 0 < n) (hmn : n < m) (hbn : b < n)
    (hp : 0 ≤ p) (hpb : p ≤ b) (hq : 0 ≤ q) (hqm : q ≤ m)
    (hne : 0 < p ∨ 0 < q) (hprice : 0 < price)
    (hprice_upper : price < threshold m n b) :
    0 < increment m n q p price := by
  have hm := lt_trans hn hmn
  have hpn : p < n := lt_of_le_of_lt hpb hbn
  unfold increment
  by_cases hqp : p < q
  · have hb := replacement_ratio_bound hn hmn hp hpn hqp hqm
    have ht := threshold_antitone hn hmn hpb hbn
    have hmul := mul_le_mul_of_nonneg_right ht (le_of_lt (sub_pos.mpr hqp))
    have hstrict := mul_lt_mul_of_pos_right hprice_upper (sub_pos.mpr hqp)
    linarith
  · have hqp' : q ≤ p := le_of_not_gt hqp
    by_cases hqpos : 0 < q
    · have hr := risk_pos hm hpn hp hqpos
      have hv : 0 ≤ price*(p-q) := mul_nonneg (le_of_lt hprice) (sub_nonneg.mpr hqp')
      linarith
    · have hqzero : q = 0 := by linarith
      have hppos : 0 < p := by rcases hne with h | h <;> linarith
      have hr := risk_nonneg hm hpn hp hq
      have hv : 0 < price*(p-q) := by rw [hqzero]; positivity
      linarith

lemma full_replacement_risk {m n b : ℝ}
    (hm : 0 < m) (hn : 0 < n) :
    deletionRisk m n m b = m*(n-b)/n := by
  unfold deletionRisk
  have hden : m*(n-b)+b*m = m*n := by ring
  rw [hden]
  field_simp

/-- Endpoint tie and improving side share one exact factorization. -/
theorem endpoint_increment {m n b price : ℝ}
    (hn : 0 < n) (hmn : n < m) (hbn : b < n) :
    increment m n m b price = (threshold m n b-price)*(m-b) := by
  have hm := lt_trans hn hmn
  have hmb : m-b ≠ 0 := ne_of_gt (by linarith)
  unfold increment
  rw [full_replacement_risk hm hn]
  unfold threshold
  field_simp
  ring

/-- Small resident sets pay at least the linear size deficit. -/
theorem small_support_lower_bound {m n a p : ℝ}
    (hn : 0 < n) (hmn : n < m) (ha : 0 ≤ a) (hp : 0 ≤ p)
    (hs : a+p < n) :
    m*(n-a-p)/n ≤ mixedRisk m n a p := by
  have hm : 0 < m := lt_trans hn hmn
  have ham : a < m := by linarith
  have hpn : p < n := by linarith
  have hd : 0 < m*n-a*p := by
    have hh := risk_den_pos hm hpn hp (show 0 ≤ m-a by linarith)
    nlinarith
  unfold mixedRisk
  apply (div_le_div_iff₀ hn hd).2
  have hterm : 0 ≤ n*(m-n)+p*(2*n-a-p) := by
    have : 0 ≤ 2*n-a-p := by linarith
    positivity
  have hprod : 0 ≤ m*a*(n*(m-n)+p*(2*n-a-p)) := by positivity
  nlinarith [hprod]

/-- Every set below the compact width has strictly larger penalized risk. -/
theorem small_support_global_gap {m n a p price : ℝ}
    (hn : 0 < n) (hmn : n < m) (ha : 0 ≤ a) (hp : 0 ≤ p)
    (hs : a+p < n) (hprice : price < m/n) :
    price*n < mixedRisk m n a p + price*(a+p) := by
  have hl := small_support_lower_bound hn hmn ha hp hs
  have hmul := mul_lt_mul_of_pos_right hprice (show 0 < n-a-p by linarith)
  have hid : m/n*(n-a-p) = m*(n-a-p)/n := by ring
  rw [hid] at hmul
  nlinarith

/-- The rational risk is positive when both entire families are absent. -/
theorem mixed_risk_pos {m n a p : ℝ}
    (hn : 0 < n) (hmn : n < m) (_ha : 0 ≤ a) (hp : 0 ≤ p)
    (ham : a < m) (hpn : p < n) :
    0 < mixedRisk m n a p := by
  rw [mixed_equals_deletion]
  exact risk_pos (lt_trans hn hmn) hpn hp (sub_pos.mpr ham)

/-- The full compact family has zero risk, including the full-union corner. -/
lemma compact_risk_zero (m n a : ℝ) : mixedRisk m n a n = 0 := by
  simp [mixedRisk]

/-- The full old family has zero risk, including the full-union corner. -/
lemma old_risk_zero (m n p : ℝ) : mixedRisk m n m p = 0 := by
  simp [mixedRisk]

/-- Positive risk disappears exactly at a full-family support. -/
theorem mixed_zero_iff {m n a p : ℝ}
    (hn : 0 < n) (hmn : n < m) (ha : 0 ≤ a) (hp : 0 ≤ p)
    (ham : a ≤ m) (hpn : p ≤ n) :
    mixedRisk m n a p = 0 ↔ a=m ∨ p=n := by
  constructor
  · intro hz
    by_contra h
    push Not at h
    have hr := mixed_risk_pos hn hmn ha hp (lt_of_le_of_ne ham h.1)
      (lt_of_le_of_ne hpn h.2)
    linarith
  · rintro (rfl | rfl) <;> simp [mixedRisk]

/-- Comparison with the compact family, with equality only at its exact counts. -/
theorem unique_global_counts {m n a p price : ℝ}
    (hn : 0 < n) (hmn : n < m) (ha : 0 ≤ a) (hp : 0 ≤ p)
    (ham : a ≤ m) (hpn : p ≤ n) (hprice : 0 < price) (hupper : price < m/n)
    (hother : a ≠ 0 ∨ p ≠ n) :
    price*n < mixedRisk m n a p + price*(a+p) := by
  by_cases hs : a+p < n
  · exact small_support_global_gap hn hmn ha hp hs hupper
  · have hsn : n ≤ a+p := le_of_not_gt hs
    have hr : 0 ≤ mixedRisk m n a p := by
      by_cases ham' : a=m
      · rw [ham', old_risk_zero]
      · by_cases hpn' : p=n
        · rw [hpn', compact_risk_zero]
        · exact le_of_lt (mixed_risk_pos hn hmn ha hp
            (lt_of_le_of_ne ham ham') (lt_of_le_of_ne hpn hpn'))
    by_cases hstrict : n < a+p
    · have := mul_lt_mul_of_pos_left hstrict hprice
      linarith
    · have heq : a+p=n := by linarith
      have ham' : a<m := by linarith
      have hpn' : p<n := by
        rcases hother with hh | hh
        · have : 0 < a := lt_of_le_of_ne ha (Ne.symm hh)
          linarith
        · exact lt_of_le_of_ne hpn hh
      have hh := mixed_risk_pos hn hmn ha hp ham' hpn'
      nlinarith

/-- Deterministic two-query error transfer used after the stability proposition. -/
theorem query_error_preserves_gap {old candidate oldApprox candidateApprox δ ε : ℝ}
    (hgap : δ ≤ candidate-old) (ho : |oldApprox-old| ≤ ε)
    (hc : |candidateApprox-candidate| ≤ ε) (hstrict : 2*ε < δ) :
    oldApprox < candidateApprox := by
  have ho' := (abs_le.mp ho).2
  have hc' := (abs_le.mp hc).1
  linarith

end Project.Structural
