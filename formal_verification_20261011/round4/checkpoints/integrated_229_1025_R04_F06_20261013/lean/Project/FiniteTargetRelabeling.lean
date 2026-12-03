import Project.HierarchyChannels

set_option autoImplicit false

noncomputable section
namespace Project.FiniteTargetRelabeling
open scoped BigOperators
open Project.FiniteChannels Project.SourceMassHierarchy

variable {Y Z : Type*} [Fintype Y] [Fintype Z]

lemma entropy_relabel (e : Z ≃ Y) (v : Y → ℝ) :
    entropy (fun z => v (e z)) = entropy v := by
  unfold entropy
  rw [e.sum_comp (fun y => Project.FiniteKLDistortion.xlog (v y))]

lemma totalRisk_relabel (e : Z ≃ Y) (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ)
    (Q : Partition) : totalRisk p (fun i z => P i (e z)) Q = totalRisk p P Q := by
  unfold totalRisk
  apply Finset.sum_congr rfl
  intro S _
  have he : Project.FiniteKLDistortion.centroid p (fun i z => P i (e z)) S =
      fun z => Project.FiniteKLDistortion.centroid p P S (e z) := rfl
  rw [he,entropy_relabel]

lemma flatTotalOptimum_relabel (e : Z ≃ Y) (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ)
    (j : Fin 4) : flatTotalOptimum p (fun i z => P i (e z)) j = flatTotalOptimum p P j := by
  unfold flatTotalOptimum
  congr 1
  funext Q
  exact totalRisk_relabel e p P Q.val

lemma entropyMass_relabel (e : Z ≃ Y) (v : Y → ℝ) :
    entropyMass (fun z => v (e z)) = entropyMass v := by
  have hm : vectorMass (fun z => v (e z)) = vectorMass v := e.sum_comp v
  unfold entropyMass
  rw [hm]
  exact congrArg (fun t : ℝ => vectorMass v*t) (entropy_relabel e (fun y => v y/vectorMass v))

lemma channelRisk_relabel {W : Type*} [Fintype W] (e : Z ≃ Y)
    (p : Fin 4 → ℝ) (P : Fin 4 → Y → ℝ) (K : Fin 4 → W → ℝ) :
    channelRisk p (fun i z => P i (e z)) K = channelRisk p P K := by
  unfold channelRisk
  apply Finset.sum_congr rfl
  intro w _
  have he : outputJoint p (fun i z => P i (e z)) K w = fun z => outputJoint p P K w (e z) := rfl
  rw [he,entropyMass_relabel]

end Project.FiniteTargetRelabeling
