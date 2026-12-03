import Project.DuplicationConjugacy

set_option autoImplicit false

namespace Project.GaugeTranslationBasic
open Project.DuplicationConjugacy

/-- A parameter-only displacement leaves both moments and the local age intact. -/
def shiftCoordinate (a : ℝ) (s : Coordinate) : Coordinate :=
  { s with parameter := s.parameter + a }

/-- Class-common outgoing row translation. No optimizer field is transformed. -/
def translate {A J C : Type*} (a : J → ℝ) (s : State A J C) : State A J C :=
  { s with outgoing := fun j k => shiftCoordinate (a j) (s.outgoing j k) }

end Project.GaugeTranslationBasic
