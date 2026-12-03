import VerifyCenteredUtilityEnvelope
open Lean Elab Command
run_cmd do
  let env ← getEnv
  let mut out : Array Json := #[]
  for name in #[`Project.CenteredUtilityEnvelope.maximum, `Project.CenteredUtilityEnvelope.minimum, `Project.CenteredUtilityEnvelope.spread, `Project.CenteredUtilityEnvelope.l2Norm, `Project.CenteredUtilityEnvelope.finiteMean, `Project.CenteredUtilityEnvelope.extrema_bounds, `Project.CenteredUtilityEnvelope.exponential_enclosure, `Project.CenteredUtilityEnvelope.log_enclosure, `Project.CenteredUtilityEnvelope.ce_interval, `Project.CenteredUtilityEnvelope.ce_abs_spread, `Project.CenteredUtilityEnvelope.difference_l2, `Project.CenteredUtilityEnvelope.spread_l2, `Project.CenteredUtilityEnvelope.l2_scaled, `Project.CenteredUtilityEnvelope.tanh_abs_lt_one, `Project.CenteredUtilityEnvelope.centered_ce_envelope, `Project.CenteredUtilityEnvelope.mean_mono, `Project.CenteredUtilityEnvelope.mean_const, `Project.CenteredUtilityEnvelope.mean_abs, `Project.CenteredUtilityEnvelope.mean_envelope, `Project.CenteredUtilityEnvelope.tanh_mean_envelope, `Project.CenteredUtilityEnvelope.cu4, `Project.CenteredUtilityEnvelope.source_activation_bound, `Project.CenteredUtilityEnvelope.source_row_bound, `Project.CenteredUtilityEnvelope.source_mean_envelope, `Project.CenteredUtilityEnvelope.stable_mean_envelope, `Project.CenteredUtilityEnvelope.tanh_row_envelope, `Project.CenteredUtilityEnvelope.source_row_chain, `Project.CenteredUtilityEnvelope.source_cu4, `Project.CenteredUtilityEnvelope.Observation, `Project.CenteredUtilityEnvelope.observable, `Project.CenteredUtilityEnvelope.observable_equal, `Project.CenteredUtilityEnvelope.StrictCorrect, `Project.CenteredUtilityEnvelope.no_mandatory_strict_rule, `Project.CenteredUtilityEnvelope.tie_and_abstention, `Project.CenteredUtilityEnvelope.unique_l2_minimum, `Project.CenteredUtilityEnvelope.cu3] do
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
  liftIO <| IO.FS.writeFile "../round4/complete_F18/ACTUAL_DECLARATIONS.json" (Json.arr out).pretty
