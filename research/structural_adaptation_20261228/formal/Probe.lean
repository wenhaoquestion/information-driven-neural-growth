import Price

/- Emit the two prices on the finite test cases for a separate implementation
to check. No evaluation result enters the proof in Price.lean. -/
open ReLUPrice

private def c (i : Nat) := 1 + i % 3

private def tariffs : List (String × Tariff) :=
  [("uniform", unitPrice),
   ("reuse_even", ⟨fun i => i % 2, fun _ => 1⟩),
   ("max", ⟨c, fun i => max (c i) (c (i+1))⟩),
   ("sum", ⟨c, fun i => c i + c (i+1)⟩)]

def main : IO Unit := do
  for (name, p) in tariffs do
    for n in [:7] do
      for code in [:3^n] do
        let d : Signal := fun i =>
          if i < n then Int.ofNat (code / 3^(n-1-i) % 3) - 1 else 0
        IO.println s!"{name} {n} {code} {price p d n} {gridPrice p d n}"
