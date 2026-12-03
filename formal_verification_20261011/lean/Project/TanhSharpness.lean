import Project.SoftmaxCurvature
import Mathlib.Analysis.SpecialFunctions.Artanh

set_option autoImplicit false

namespace Project.TanhSharpness

/-- Both derivatives are the derivatives of the actual real tanh function. -/
theorem tanh_deriv_eq : deriv Real.tanh = fun x => 1-(Real.tanh x)^2 :=
  funext (fun x => (Project.NeuralGradients.tanh_hasDerivAt x).deriv)

theorem tanh_second_deriv_eq (x : ℝ) :
    deriv (deriv Real.tanh) x = -2*Real.tanh x*(1-(Real.tanh x)^2) := by
  rw [tanh_deriv_eq]
  exact (Project.SoftmaxCurvature.tanh_slope_hasDerivAt x).deriv

theorem tanh_second_absolute_bound (x : ℝ) :
    |deriv (deriv Real.tanh) x| ≤ 4/(3*Real.sqrt 3) := by
  rw [tanh_second_deriv_eq]
  exact Project.SoftmaxCurvature.tanh_second_bound x

/-- The sharp bound occurs at a finite real input, not merely at a limit. -/
theorem tanh_second_bound_attained :
    |deriv (deriv Real.tanh) (Real.artanh (1/Real.sqrt 3))| = 4/(3*Real.sqrt 3) := by
  have hs : 0 < Real.sqrt 3 := Real.sqrt_pos.mpr (by norm_num)
  have hs2 : (Real.sqrt 3)^2=3 := Real.sq_sqrt (by norm_num)
  have hs1 : 1 < Real.sqrt 3 := by nlinarith
  have hx : 1/Real.sqrt 3 ∈ Set.Ioo (-1) 1 := by
    constructor
    · have hh : 0 < 1/Real.sqrt 3 := by positivity
      linarith
    · exact (div_lt_one hs).mpr hs1
  rw [tanh_second_deriv_eq, Real.tanh_artanh hx]
  have hsq : (1/Real.sqrt 3)^2 = (1 : ℝ)/3 := by rw [div_pow, hs2]; norm_num
  rw [hsq]
  have hneg : -2*(1/Real.sqrt 3)*(1-(1:ℝ)/3) ≤ 0 := by
    have hh : 0 < 1/Real.sqrt 3 := by positivity
    nlinarith
  rw [abs_of_nonpos hneg]
  ring

theorem tanh_second_isGreatest :
    IsGreatest (Set.range (fun x : ℝ => |deriv (deriv Real.tanh) x|)) (4/(3*Real.sqrt 3)) := by
  refine ⟨⟨Real.artanh (1/Real.sqrt 3),tanh_second_bound_attained⟩,?_⟩
  rintro y ⟨x,rfl⟩
  exact tanh_second_absolute_bound x

theorem tanh_second_sup :
    sSup (Set.range (fun x : ℝ => |deriv (deriv Real.tanh) x|)) = 4/(3*Real.sqrt 3) :=
  tanh_second_isGreatest.isLUB.csSup_eq (Set.range_nonempty _)

end Project.TanhSharpness
