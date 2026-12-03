import VerifyCenteredUtility
open Lean Elab Command
run_cmd do
  let env ← getEnv
  let mut out : Array Json := #[]
  for name in #[`Project.CenteredUtility.a, `Project.CenteredUtility.supplied, `Project.CenteredUtility.A, `Project.CenteredUtility.B, `Project.CenteredUtility.activation_bounds, `Project.CenteredUtility.bias_literal, `Project.CenteredUtility.source_blocks, `Project.CenteredUtility.metadata, `Project.CenteredUtility.source_valid, `Project.CenteredUtility.metadata_int64, `Project.CenteredUtility.activation_exact, `Project.CenteredUtility.centered_row, `Project.CenteredUtility.contribution_exact, `Project.CenteredUtility.all_units_active, `Project.CenteredUtility.centeredSquaredNorm, `Project.CenteredUtility.norms_exact, `Project.CenteredUtility.unique_norm_minimum, `Project.CenteredUtility.weighted_sum, `Project.CenteredUtility.full_logits, `Project.CenteredUtility.same_observations, `Project.CenteredUtility.unique_maximum_zero, `Project.CenteredUtility.same_meanCE, `Project.CenteredUtility.all_eligible, `Project.CenteredUtility.deletion_geometry, `Project.CenteredUtility.stable_id_deletion, `Project.CenteredUtility.deleted_logits, `Project.CenteredUtility.full_rowCE, `Project.CenteredUtility.deleted_rowCE, `Project.CenteredUtility.batchMean_constant, `Project.CenteredUtility.immediate_rows, `Project.CenteredUtility.immediate_means, `Project.CenteredUtility.pair_formulas, `Project.CenteredUtility.strict_pair_reversal, `Project.CenteredUtility.other_effects, `Project.CenteredUtility.predicted_zero, `Project.CenteredUtility.euclidean_norms_exact, `Project.CenteredUtility.activation_table, `Project.CenteredUtility.cu2] do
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
  liftIO <| IO.FS.writeFile "../round4/complete_F16/ACTUAL_DECLARATIONS.json" (Json.arr out).pretty
