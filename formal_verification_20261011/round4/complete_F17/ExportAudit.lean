import VerifyCeDeletionIdentity
open Lean Elab Command
run_cmd do
  let env ← getEnv
  let mut out : Array Json := #[]
  for name in #[`Project.CeDeletionIdentity.tiltedSum, `Project.CeDeletionIdentity.classMean, `Project.CeDeletionIdentity.centeredVector, `Project.CeDeletionIdentity.tiltedSum_ratio, `Project.CeDeletionIdentity.positive_normalizers, `Project.CeDeletionIdentity.ce_deletion_identity, `Project.CeDeletionIdentity.tiltedSum_logit_translation, `Project.CeDeletionIdentity.ce_delta_logit_translation, `Project.CeDeletionIdentity.contribution_translation, `Project.CeDeletionIdentity.classMean_add_const, `Project.CeDeletionIdentity.centeredVector_add_const, `Project.CeDeletionIdentity.centered_deletion_observations, `Project.CeDeletionIdentity.centered_deletion_identity, `Project.CeDeletionIdentity.finite_mean_identity, `Project.CeDeletionIdentity.network_delete_logits, `Project.CeDeletionIdentity.physical_delete_fields, `Project.CeDeletionIdentity.source_deleted_logits, `Project.CeDeletionIdentity.source_centered_contribution, `Project.CeDeletionIdentity.source_centered_translation, `Project.CeDeletionIdentity.source_deleted_observations, `Project.CeDeletionIdentity.source_row_identity, `Project.CeDeletionIdentity.source_immediate_rows, `Project.CeDeletionIdentity.source_immediate_mean, `Project.CeDeletionIdentity.stable_id_row_identity, `Project.CeDeletionIdentity.stable_id_mean_identity, `Project.CeDeletionIdentity.stable_id_legal, `Project.CeDeletionIdentity.source_activation_formula, `Project.CeDeletionIdentity.source_network_formula, `Project.CeDeletionIdentity.cu1, `Project.CeDeletionIdentity.source_cu1] do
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
  liftIO <| IO.FS.writeFile "../round4/complete_F17/ACTUAL_DECLARATIONS.json" (Json.arr out).pretty
