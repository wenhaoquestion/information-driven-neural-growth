import Project.RareSourceMixtures
import Mathlib.Algebra.BigOperators.Ring.Finset

set_option autoImplicit false
set_option maxRecDepth 4000

noncomputable section
namespace Project.FiniteChannels
open scoped BigOperators
open Project.FiniteKLDistortion

variable {I X Y Z W : Type*} [Fintype I] [Fintype X] [Fintype Y] [Fintype Z] [Fintype W]

/-- Homogeneous entropy for nonnegative vectors; unused outputs contribute exactly zero. -/
def vectorMass (v : Y → ℝ) : ℝ := ∑ y, v y

def entropyMass (v : Y → ℝ) : ℝ :=
  vectorMass v * Project.SourceMassHierarchy.entropy (fun y => v y/vectorMass v)

lemma vectorMass_nonnegative (v : Y → ℝ) (hv : ∀ y, 0 ≤ v y) : 0 ≤ vectorMass v :=
  Finset.sum_nonneg (fun y _ => hv y)

lemma vector_zero_of_mass_zero (v : Y → ℝ) (hv : ∀ y, 0 ≤ v y)
    (hm : vectorMass v = 0) (y : Y) : v y = 0 := by
  have hh := (Finset.sum_eq_zero_iff_of_nonneg (fun y _ => hv y)).mp hm y (Finset.mem_univ y)
  exact hh

lemma entropyMass_zero : entropyMass (fun _ : Y => (0:ℝ)) = 0 := by
  simp [entropyMass,vectorMass]

/-- Concavity at the whole nonnegative orthant, so zero-mass rows need no artificial posterior. -/
lemma entropy_concavity (μ : I → ℝ) (P : I → Y → ℝ)
    (hμ : ∀ i, 0 ≤ μ i) (hsum : ∑ i, μ i = 1) (hP : ∀ i y, 0 ≤ P i y) :
    (∑ i, μ i*Project.SourceMassHierarchy.entropy (P i)) ≤
      Project.SourceMassHierarchy.entropy (fun y => ∑ i, μ i*P i y) := by
  have hc (y : Y) : xlog (∑ i,μ i*P i y) ≤ ∑ i,μ i*xlog (P i y) := by
    have hh := Real.convexOn_mul_log.map_sum_le (t:=Finset.univ) (w:=μ) (p:=fun i => P i y)
      (fun i _ => hμ i) hsum (fun i _ => hP i y)
    simpa only [smul_eq_mul,xlog] using hh
  calc
    (∑ i, μ i*Project.SourceMassHierarchy.entropy (P i)) =
        ∑ y,-(∑ i,μ i*xlog (P i y)) := by
      simp_rw [Project.SourceMassHierarchy.entropy,mul_neg,Finset.mul_sum,Finset.sum_neg_distrib]
      rw [Finset.sum_comm]
    _ ≤ ∑ y,-xlog (∑ i,μ i*P i y) := Finset.sum_le_sum (fun y _ => neg_le_neg (hc y))
    _ = _ := by rw [Finset.sum_neg_distrib]; rfl

lemma entropyMass_scale (s : ℝ) (v : Y → ℝ) :
    entropyMass (fun y => s*v y) = s*entropyMass v := by
  by_cases hs : s = 0
  · simp [hs,entropyMass_zero]
  have hm : vectorMass (fun y => s*v y) = s*vectorMass v := by
    unfold vectorMass
    rw [Finset.mul_sum]
  rw [entropyMass,hm]
  have hc : (fun y => s*v y/(s*vectorMass v)) = fun y => v y/vectorMass v := by
    funext y
    exact mul_div_mul_left _ _ hs
  rw [hc]
  unfold entropyMass
  ring

/-- Revealing a finite auxiliary label can only reduce conditional entropy;
this inequality includes zero probabilities and zero output masses. -/
theorem entropyMass_sum (v : I → Y → ℝ) (hv : ∀ i y, 0 ≤ v i y) :
    (∑ i,entropyMass (v i)) ≤ entropyMass (fun y => ∑ i,v i y) := by
  let m : I → ℝ := fun i => vectorMass (v i)
  let M := vectorMass (fun y => ∑ i,v i y)
  have hm (i : I) : 0 ≤ m i := vectorMass_nonnegative (v i) (hv i)
  have hM : 0 ≤ M := vectorMass_nonnegative _ (fun y => Finset.sum_nonneg (fun i _ => hv i y))
  have hsum : ∑ i,m i = M := by
    unfold m M vectorMass
    rw [Finset.sum_comm]
  by_cases hzero : M = 0
  · have hmi : ∀ i, m i = 0 := fun i =>
      (Finset.sum_eq_zero_iff_of_nonneg (fun i _ => hm i)).mp (hsum.trans hzero) i (Finset.mem_univ i)
    have hz (i : I) : entropyMass (v i) = 0 := by
      unfold entropyMass
      change m i*_ = 0
      rw [hmi i,zero_mul]
    rw [Finset.sum_eq_zero (fun i _ => hz i)]
    unfold entropyMass
    change 0 ≤ M*_
    rw [hzero,zero_mul]
  have hMpos : 0 < M := lt_of_le_of_ne hM (Ne.symm hzero)
  let μ : I → ℝ := fun i => m i/M
  let P : I → Y → ℝ := fun i y => v i y/m i
  have hμ (i : I) : 0 ≤ μ i := div_nonneg (hm i) hM
  have hμsum : ∑ i,μ i = 1 := by
    unfold μ
    rw [← Finset.sum_div,hsum,div_self hzero]
  have hP (i : I) (y : Y) : 0 ≤ P i y := div_nonneg (hv i y) (hm i)
  have hprod (i : I) (y : Y) : m i*P i y = v i y := by
    by_cases hmi : m i = 0
    · have hvi := vector_zero_of_mass_zero (v i) (hv i) hmi y
      simp [P,hmi,hvi]
    · dsimp [P]
      field_simp
  have hmean : (fun y => ∑ i,μ i*P i y) = fun y => (∑ i,v i y)/M := by
    funext y
    rw [Finset.sum_div]
    apply Finset.sum_congr rfl
    intro i _
    dsimp [μ]
    rw [div_mul_eq_mul_div,hprod]
  have hconc := entropy_concavity μ P hμ hμsum hP
  calc
    (∑ i,entropyMass (v i)) = M*(∑ i,μ i*Project.SourceMassHierarchy.entropy (P i)) := by
      rw [Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro i _
      change m i*Project.SourceMassHierarchy.entropy (P i) = _
      dsimp [μ]
      field_simp
    _ ≤ M*Project.SourceMassHierarchy.entropy (fun y => ∑ i,μ i*P i y) :=
      mul_le_mul_of_nonneg_left hconc hM
    _ = entropyMass (fun y => ∑ i,v i y) := by rw [hmean]; rfl

abbrev Channel (X Z : Type*) [Fintype Z] :=
  {K : X → Z → ℝ // ∀ x, IsDistribution (K x)}

def outputJoint (p : X → ℝ) (P : X → Y → ℝ) (K : X → Z → ℝ) (z : Z) (y : Y) : ℝ :=
  ∑ x,p x*P x y*K x z

def channelRisk (p : X → ℝ) (P : X → Y → ℝ) (K : X → Z → ℝ) : ℝ :=
  ∑ z,entropyMass (outputJoint p P K z)

def compose (K : X → Z → ℝ) (G : Z → W → ℝ) (x : X) (w : W) : ℝ :=
  ∑ z,K x z*G z w

omit [Fintype X] in
lemma compose_isDistribution (K : Channel X Z) (G : Channel Z W) (x : X) :
    IsDistribution (compose K.val G.val x) := by
  constructor
  · intro w
    exact Finset.sum_nonneg (fun z _ => mul_nonneg ((K.property x).1 z) ((G.property z).1 w))
  · unfold compose
    rw [Finset.sum_comm]
    simp_rw [← Finset.mul_sum,fun z => (G.property z).2,mul_one]
    exact (K.property x).2

/-- Independent row choices give the exact probability of each deterministic function table. -/
def tableWeight (K : X → Z → ℝ) (f : X → Z) : ℝ := ∏ x,K x (f x)

lemma tableWeight_nonnegative (K : Channel X Z) (f : X → Z) : 0 ≤ tableWeight K.val f :=
  Finset.prod_nonneg (fun x _ => (K.property x).1 (f x))

lemma tableWeight_sum [DecidableEq X] (K : Channel X Z) : ∑ f : X → Z,tableWeight K.val f = 1 := by
  classical
  unfold tableWeight
  rw [← Fintype.prod_sum]
  simp_rw [fun x => (K.property x).2]
  simp

/-- A channel mixture has risk at least the mixture of its conditional risks.
The finite mixture label is revealed only on the right-hand side. -/
theorem channel_mixture_risk (p : X → ℝ) (P : X → Y → ℝ) (K : I → X → Z → ℝ)
    (μ : I → ℝ) (hp : ∀ x,0 ≤ p x) (hP : ∀ x y,0 ≤ P x y)
    (hK : ∀ i x z,0 ≤ K i x z) (hμ : ∀ i,0 ≤ μ i) :
    (∑ i,μ i*channelRisk p P (K i)) ≤
      channelRisk p P (fun x z => ∑ i,μ i*K i x z) := by
  have hj (i : I) (z : Z) (y : Y) : 0 ≤ outputJoint p P (K i) z y :=
    Finset.sum_nonneg (fun x _ => mul_nonneg (mul_nonneg (hp x) (hP x y)) (hK i x z))
  have he (z : Z) : outputJoint p P (fun x z => ∑ i,μ i*K i x z) z =
      fun y => ∑ i,μ i*outputJoint p P (K i) z y := by
    funext y
    unfold outputJoint
    simp_rw [Finset.mul_sum]
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro i _
    apply Finset.sum_congr rfl
    intro x _
    ring
  unfold channelRisk
  simp_rw [Finset.mul_sum]
  rw [Finset.sum_comm]
  apply Finset.sum_le_sum
  intro z _
  rw [he]
  have hh := entropyMass_sum (fun i y => μ i*outputJoint p P (K i) z y)
    (fun i y => mul_nonneg (hμ i) (hj i z y))
  simpa only [entropyMass_scale] using hh


/-- Integrating one table entry reproduces its original row distribution. -/
lemma table_expectation [DecidableEq X] (K : Channel X Z) (i : X) (h : Z → ℝ) :
    (∑ f : X → Z,tableWeight K.val f*h (f i)) = ∑ z,K.val i z*h z := by
  classical
  have hp (f : X → Z) : tableWeight K.val f*h (f i) =
      ∏ x,K.val x (f x)*(if x=i then h (f x) else 1) := by
    rw [Finset.prod_mul_distrib]
    simp [tableWeight]
  have hr (x : X) : (∑ z,K.val x z*(if x=i then h z else 1)) =
      if x=i then ∑ z,K.val i z*h z else 1 := by
    by_cases hx : x=i
    · subst x
      simp
    · simp [hx,(K.property x).2]
  calc
    (∑ f : X → Z,tableWeight K.val f*h (f i)) =
        ∑ f : X → Z,∏ x,K.val x (f x)*(if x=i then h (f x) else 1) :=
      Finset.sum_congr rfl (fun f _ => hp f)
    _ = ∏ x,∑ z,K.val x z*(if x=i then h z else 1) := (Fintype.prod_sum (fun x z => K.val x z*(if x=i then h z else 1))).symm
    _ = ∑ z,K.val i z*h z := by simp_rw [hr]; simp

omit [Fintype X] [Fintype Z] in
def deterministic (f : X → Z) (x : X) (z : Z) : ℝ := by
  classical
  exact if f x=z then 1 else 0

omit [Fintype X] in
lemma deterministic_isDistribution (f : X → Z) (x : X) : IsDistribution (deterministic f x) := by
  classical
  constructor
  · intro z
    unfold deterministic
    split_ifs <;> norm_num
  · simp [deterministic]

lemma table_reproduces [DecidableEq X] (K : Channel X Z) (x : X) (z : Z) :
    (∑ f : X → Z,tableWeight K.val f*deterministic f x z) = K.val x z := by
  classical
  have hh := table_expectation K x (fun a => if a=z then 1 else 0)
  simpa [deterministic] using hh

/-- The two tables are independent of each other and of the observed source. -/
def pairTableWeight (K : X → Z → ℝ) (G : Z → W → ℝ) (U : (X → Z) × (Z → W)) : ℝ :=
  tableWeight K U.1*tableWeight G U.2

lemma pairTableWeight_nonnegative (K : Channel X Z) (G : Channel Z W)
    (U : (X → Z) × (Z → W)) : 0 ≤ pairTableWeight K.val G.val U :=
  mul_nonneg (tableWeight_nonnegative K U.1) (tableWeight_nonnegative G U.2)

lemma pairTableWeight_sum [DecidableEq X] [DecidableEq Z] (K : Channel X Z) (G : Channel Z W) :
    (∑ U : (X → Z) × (Z → W),pairTableWeight K.val G.val U) = 1 := by
  classical
  rw [Fintype.sum_prod_type]
  unfold pairTableWeight
  simp_rw [← Finset.mul_sum,tableWeight_sum G,mul_one]
  exact tableWeight_sum K

lemma pair_fine_reproduces [DecidableEq X] [DecidableEq Z] (K : Channel X Z) (G : Channel Z W)
    (x : X) (z : Z) :
    (∑ U : (X → Z) × (Z → W),pairTableWeight K.val G.val U*deterministic U.1 x z) = K.val x z := by
  classical
  rw [Fintype.sum_prod_type]
  have hi (f : X → Z) : (∑ g : Z → W,pairTableWeight K.val G.val (f,g)*deterministic f x z) =
      tableWeight K.val f*deterministic f x z := by
    have hp (g : Z → W) : pairTableWeight K.val G.val (f,g)*deterministic f x z =
        (tableWeight K.val f*deterministic f x z)*tableWeight G.val g := by unfold pairTableWeight; ring
    simp_rw [hp,← Finset.mul_sum,tableWeight_sum G,mul_one]
  simp_rw [hi]
  exact table_reproduces K x z

lemma pair_coarse_reproduces [DecidableEq X] [DecidableEq Z] (K : Channel X Z) (G : Channel Z W)
    (x : X) (w : W) :
    (∑ U : (X → Z) × (Z → W),pairTableWeight K.val G.val U*deterministic (U.2 ∘ U.1) x w) =
      compose K.val G.val x w := by
  classical
  rw [Fintype.sum_prod_type]
  have hi (f : X → Z) : (∑ g : Z → W,pairTableWeight K.val G.val (f,g)*deterministic (g ∘ f) x w) =
      tableWeight K.val f*G.val (f x) w := by
    have hp (g : Z → W) : pairTableWeight K.val G.val (f,g)*deterministic (g ∘ f) x w =
        tableWeight K.val f*(tableWeight G.val g*deterministic g (f x) w) := by
      unfold pairTableWeight deterministic
      simp only [Function.comp_apply]
      ring
    simp_rw [hp,← Finset.mul_sum,table_reproduces G]
  simp_rw [hi]
  exact table_expectation K x (fun z => G.val z w)

/-- Joint fine/coarse table outputs recover the original Markov factorization. -/
theorem pair_joint_reproduces [DecidableEq X] [DecidableEq Z] (K : Channel X Z) (G : Channel Z W)
    (x : X) (z : Z) (w : W) :
    (∑ U : (X → Z) × (Z → W),pairTableWeight K.val G.val U*
      (deterministic U.1 x z*deterministic (U.2 ∘ U.1) x w)) = K.val x z*G.val z w := by
  classical
  have hpoint (f : X → Z) (g : Z → W) :
      deterministic f x z*deterministic (g ∘ f) x w = deterministic f x z*deterministic g z w := by
    unfold deterministic
    by_cases hf : f x=z
    · simp [hf]
    · simp [hf]
  rw [Fintype.sum_prod_type]
  have hi (f : X → Z) : (∑ g : Z → W,pairTableWeight K.val G.val (f,g)*
      (deterministic f x z*deterministic (g ∘ f) x w)) =
      (tableWeight K.val f*deterministic f x z)*G.val z w := by
    simp_rw [hpoint]
    have hp (g : Z → W) : pairTableWeight K.val G.val (f,g)*(deterministic f x z*deterministic g z w) =
        (tableWeight K.val f*deterministic f x z)*(tableWeight G.val g*deterministic g z w) := by
      unfold pairTableWeight
      ring
    simp_rw [hp,← Finset.mul_sum,table_reproduces G]
  simp_rw [hi,← Finset.sum_mul,table_reproduces K]

/-- Conditioning on both tables bounds both channel risks simultaneously,
without making the tables available to the original predictor. -/
theorem random_function_risk_bounds [DecidableEq X] [DecidableEq Z]
    (p : X → ℝ) (P : X → Y → ℝ) (hp : ∀ x,0 ≤ p x) (hP : ∀ x y,0 ≤ P x y)
    (K : Channel X Z) (G : Channel Z W) :
    (∑ U : (X → Z) × (Z → W),pairTableWeight K.val G.val U*channelRisk p P (deterministic U.1)) ≤
      channelRisk p P K.val ∧
    (∑ U : (X → Z) × (Z → W),pairTableWeight K.val G.val U*channelRisk p P (deterministic (U.2 ∘ U.1))) ≤
      channelRisk p P (compose K.val G.val) := by
  have hf := channel_mixture_risk p P (fun U : (X → Z) × (Z → W) => deterministic U.1)
    (pairTableWeight K.val G.val) hp hP
    (fun U x z => (deterministic_isDistribution U.1 x).1 z) (pairTableWeight_nonnegative K G)
  have hg := channel_mixture_risk p P (fun U : (X → Z) × (Z → W) => deterministic (U.2 ∘ U.1))
    (pairTableWeight K.val G.val) hp hP
    (fun U x w => (deterministic_isDistribution (U.2 ∘ U.1) x).1 w) (pairTableWeight_nonnegative K G)
  simp_rw [pair_fine_reproduces K G] at hf
  simp_rw [pair_coarse_reproduces K G] at hg
  exact ⟨hf,hg⟩


omit [Fintype Z] in
/-- The marginal output mass follows from the actual source posterior normalization. -/
lemma output_mass (p : X → ℝ) (P : X → Y → ℝ) (K : X → Z → ℝ)
    (hP : ∀ x,∑ y,P x y = 1) (z : Z) :
    vectorMass (outputJoint p P K z) = ∑ x,p x*K x z := by
  unfold vectorMass outputJoint
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro x _
  calc
    (∑ y,p x*P x y*K x z) = (p x*K x z)*(∑ y,P x y) := by
      rw [Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro y _
      ring
    _ = p x*K x z := by rw [hP x,mul_one]

lemma deterministic_risk_pointwise (p : X → ℝ) (P : X → Y → ℝ) (f : X → Z)
    (hP : ∀ x,∑ y,P x y = 1) :
    channelRisk p P (deterministic f) = ∑ x,p x*Project.SourceMassHierarchy.entropy
      (fun y => outputJoint p P (deterministic f) (f x) y /
        vectorMass (outputJoint p P (deterministic f) (f x))) := by
  classical
  let E : Z → ℝ := fun z => Project.SourceMassHierarchy.entropy
    (fun y => outputJoint p P (deterministic f) z y/vectorMass (outputJoint p P (deterministic f) z))
  change (∑ z,vectorMass (outputJoint p P (deterministic f) z)*E z) = ∑ x,p x*E (f x)
  simp_rw [output_mass p P (deterministic f) hP,Finset.sum_mul]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro x _
  simp [deterministic]

omit [Fintype Y] [Fintype Z] in
lemma deterministic_joint_fiber [DecidableEq Z] (p : X → ℝ) (P : X → Y → ℝ) (f : X → Z) (z : Z) (y : Y) :
    outputJoint p P (deterministic f) z y =
      moment p P (Finset.univ.filter (fun x => f x=z)) y := by
  classical
  simp [outputJoint,deterministic,moment,Finset.sum_filter]

omit [Fintype Z] in
lemma deterministic_mass_fiber [DecidableEq Z] (p : X → ℝ) (P : X → Y → ℝ) (f : X → Z)
    (hP : ∀ x,∑ y,P x y = 1) (z : Z) :
    vectorMass (outputJoint p P (deterministic f) z) =
      mass p (Finset.univ.filter (fun x => f x=z)) := by
  classical
  rw [output_mass p P (deterministic f) hP]
  simp [deterministic,mass,Finset.sum_filter]

omit [Fintype Z] in
/-- Pushforward of a finite weight law, used to obtain a distribution on all actual hierarchies. -/
def pushWeight (μ : I → ℝ) (f : I → Z) (z : Z) : ℝ := by
  classical
  exact ∑ i,if f i=z then μ i else 0

omit [Fintype Z] in
lemma pushWeight_nonnegative (μ : I → ℝ) (f : I → Z) (hμ : ∀ i,0 ≤ μ i) (z : Z) :
    0 ≤ pushWeight μ f z := by
  classical
  apply Finset.sum_nonneg
  intro i _
  split_ifs <;> first | exact hμ i | exact le_rfl

lemma pushWeight_sum (μ : I → ℝ) (f : I → Z) : ∑ z,pushWeight μ f z = ∑ i,μ i := by
  classical
  unfold pushWeight
  rw [Finset.sum_comm]
  simp

lemma pushWeight_expectation (μ : I → ℝ) (f : I → Z) (g : Z → ℝ) :
    (∑ z,pushWeight μ f z*g z) = ∑ i,μ i*g (f i) := by
  classical
  unfold pushWeight
  simp_rw [Finset.sum_mul]
  rw [Finset.sum_comm]
  simp

end Project.FiniteChannels
