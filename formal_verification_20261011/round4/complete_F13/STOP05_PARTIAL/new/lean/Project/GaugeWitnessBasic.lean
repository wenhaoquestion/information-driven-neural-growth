import Project.DeletionSource

set_option autoImplicit false

namespace Project.GaugeWitnessBasic
open Project.DuplicationConjugacy Project.GaugeTranslationSource

noncomputable section

def q (k : Fin 6) : ℝ := if k = 0 then 1 else if k = 1 then -1 else 0
def coefficient (j : Fin 8) : ℝ := if j = 0 then 1 else if j = 1 then 2 else 3
def shift (j : Fin 8) : ℝ := if j = 0 then 2 else 0

def initialCoordinate (p : ℝ) : Coordinate := ⟨p,0,0,0⟩

/-- Every source block is an independent coordinate-valued field in this pure model. -/
def initial : SourceState 5 8 where
  core := {
    incoming := fun _ a => initialCoordinate (Sum.elim (fun _ : Fin 5 => 0) (fun _ : Unit => 1) a)
    outgoing := fun j k => initialCoordinate (coefficient j * q k)
    bias := fun _ => initialCoordinate 0
    clock := 0 }
  ids := fun j => j.val
  born := fun _ => 0
  nextId := 8

def shifted : SourceState 5 8 := rowTranslate shift initial
def tau : ℝ := Real.tanh 1

theorem tau_positive : 0 < tau := by
  rw [tau, Real.tanh_eq_sinh_div_cosh]
  exact div_pos (Real.sinh_pos_iff.mpr (by norm_num)) (Real.cosh_pos _)

def zeroInput : Fin 5 → ℝ := fun _ => 0

def repeatedEvaluation (n : ℕ) (hn : 0 < n) : SourceBatch 5 :=
  ⟨n,hn,fun _ => zeroInput,fun _ => 0⟩

def evaluation : SourceBatch 5 := repeatedEvaluation 2 (by decide)

end
end Project.GaugeWitnessBasic
