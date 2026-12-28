import Paid

/- Purely an executable interface to the formulas. No output is used as a proof. -/
open Paid

private def firstBills (t : Int) (l : List Block) : List Block → List Nat
  | [] => []
  | b :: r => (b.fee + tailBill l b r t) :: firstBills t (l ++ [b]) r

private def row (bs : List Block) (t : Int) : IO Unit := do
  let bills := stop bs t :: value bs t :: firstBills t [] bs
  IO.println (String.intercalate " " (bills.map toString))

def main : IO Unit := do
  for n in [:4] do
    for ws in [:4^n] do
      for ps in [:3^n] do
        let bs := (List.range n).map fun i =>
          let k := n - 1 - i
          Block.mk (ws / 4^k % 4) (ps / 3^k % 3)
        for j in [:width bs + 3] do
          row bs ((j : Int) - 1)
  for t in [4, 1] do
    row [⟨4,1⟩, ⟨3,2⟩, ⟨2,1⟩] t
