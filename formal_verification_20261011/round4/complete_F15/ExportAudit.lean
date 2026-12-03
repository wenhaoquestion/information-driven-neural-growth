import VerifyCenteredRowGauge
open Lean Elab Command
run_cmd do
  let env ← getEnv
  let mut out : Array Json := #[]
  for name in #[`Project.CenteredRowGauge.average_add_const, `Project.CenteredRowGauge.centered_add_const, `Project.CenteredRowGauge.centered_sum_zero, `Project.CenteredRowGauge.translated_norm_sq, `Project.CenteredRowGauge.dg4] do
    let some info := env.find? name | throwError "missing declaration {name}"
    let deps := info.getUsedConstantsAsSet.toList.map (fun n => Json.str n.toString)
    let typ ← liftTermElabM <| Meta.ppExpr info.type
    let value ← match (if info.isTheorem then none else info.value?) with
      | some value => do
        let doc ← liftTermElabM <| Meta.ppExpr value
        pure (Json.str doc.pretty)
      | none => pure Json.null
    out := out.push (Json.mkObj [("declaration",Json.str name.toString),
      ("actual_type",Json.str typ.pretty),("value",value),("dependencies",Json.arr deps.toArray)])
  liftIO <| IO.FS.writeFile "../round4/complete_F15/ACTUAL_DECLARATIONS.json" (Json.arr out).pretty
