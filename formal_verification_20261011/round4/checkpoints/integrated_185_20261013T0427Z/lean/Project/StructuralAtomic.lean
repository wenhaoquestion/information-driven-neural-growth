import Project.StructuralRecourse

set_option autoImplicit false

namespace Project.Structural

/-- One resident feature is added or removed, with the other count unchanged. -/
def AtomicCounts (a p : ℕ → ℕ) (t : ℕ) : Prop :=
  (a (t+1)+1=a t ∧ p (t+1)=p t) ∨
  (a (t+1)=a t+1 ∧ p (t+1)=p t) ∨
  (a (t+1)=a t ∧ p (t+1)+1=p t) ∨
  (a (t+1)=a t ∧ p (t+1)=p t+1)

/-- Every count path from m to zero crosses each old-count cut, even with backtracking. -/
theorem crosses_old_count (a p : ℕ → ℕ) (m K cut : ℕ)
    (hstart : a 0=m) (hend : a K=0) (hcut : cut<m)
    (hstep : ∀ t<K, AtomicCounts a p t) :
    ∃ t, t<K ∧ a t=cut+1 ∧ a (t+1)=cut ∧ p (t+1)=p t := by
  have hex : ∃ t, t≤K ∧ a t≤cut := ⟨K, le_rfl, by omega⟩
  let j := Nat.find hex
  have hj : j≤K ∧ a j≤cut := Nat.find_spec hex
  have hj0 : j≠0 := by
    intro h
    have : a 0≤cut := by simpa [h] using hj.2
    omega
  obtain ⟨t, ht⟩ := Nat.exists_eq_succ_of_ne_zero hj0
  have htK : t<K := by omega
  have hprev : ¬ (t≤K ∧ a t≤cut) := Nat.find_min hex (by omega : t<j)
  have hprev' : cut<a t := by omega
  have hs := hstep t htK
  rw [show j=t+1 by omega] at hj
  rcases hs with h | h | h | h
  · exact ⟨t, htK, by omega, by omega, h.2⟩
  · omega
  · omega
  · omega

/-- Every zero-risk atomic path must actually instantiate the full union. -/
theorem zero_risk_path_needs_union (a p : ℕ → ℕ) (m n K : ℕ)
    (hm : 0<m) (hstart : a 0=m) (hend : a K=0)
    (hstep : ∀ t<K, AtomicCounts a p t)
    (hzero : ∀ t≤K, a t=m ∨ p t=n) :
    ∃ t, t≤K ∧ a t+p t=m+n := by
  have hcut : m-1<m := by omega
  obtain ⟨t, htK, hat, hat', hpt⟩ := crosses_old_count a p m K (m-1) hstart hend hcut hstep
  have ha : a t=m := by omega
  have hz := hzero (t+1) (by omega)
  have hp : p (t+1)=n := by omega
  exact ⟨t, by omega, by omega⟩

/-- Consequently any zero-risk path under a resident cap has cap at least m+n. -/
theorem zero_risk_width_lower (a p : ℕ → ℕ) (m n K w : ℕ)
    (hm : 0<m) (hstart : a 0=m) (hend : a K=0)
    (hstep : ∀ t<K, AtomicCounts a p t)
    (hzero : ∀ t≤K, a t=m ∨ p t=n)
    (hcap : ∀ t≤K, a t+p t≤w) : m+n≤w := by
  obtain ⟨t, ht, heq⟩ := zero_risk_path_needs_union a p m n K hm hstart hend hstep hzero
  have := hcap t ht
  omega

def unionPathOld (m n t : ℕ) : ℕ := m-(t-n)
def unionPathNew (n t : ℕ) : ℕ := min t n

/-- The lower bound is attained by adding all new features before removing old ones. -/
theorem union_path_attains (m n : ℕ) :
    unionPathOld m n 0=m ∧ unionPathNew n 0=0 ∧
    unionPathOld m n (m+n)=0 ∧ unionPathNew n (m+n)=n ∧
    (∀ t<m+n, AtomicCounts (unionPathOld m n) (unionPathNew n) t) ∧
    (∀ t≤m+n, unionPathOld m n t=m ∨ unionPathNew n t=n) ∧
    (∀ t≤m+n, unionPathOld m n t+unionPathNew n t≤m+n) := by
  refine ⟨by simp [unionPathOld], by simp [unionPathNew], by simp [unionPathOld],
    by simp [unionPathNew], ?_, ?_, ?_⟩
  · intro t ht
    unfold AtomicCounts unionPathOld unionPathNew
    by_cases htn : t<n
    · right; right; right
      constructor <;> omega
    · left
      constructor <;> omega
  · intro t ht
    unfold unionPathOld unionPathNew
    by_cases htn : t≤n
    · left; omega
    · right; omega
  · intro t ht
    unfold unionPathOld unionPathNew
    omega

end Project.Structural
