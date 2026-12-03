import Lean

open Lean

def obj (xs : List (String × Json)) : Json := Json.mkObj xs
def str (s : String) : Json := toJson s

unsafe def main : IO Unit := do
  let sysroot ← findSysroot
  initSearchPath sysroot
  let sp ← searchPathRef.get
  let targets := ["Project.GaugeTranslationBasic", "Project.GaugeTranslationGradient",
    "Project.GaugeTranslationAdam", "Project.GaugeTranslationSource", "VerifyGaugeTranslation"]
  let allPaths ← SearchPath.findAllWithExt sp "olean"
  let mut sets : Array Json := #[]
  for target in targets do
    let mut names : List Name := []
    let mut matchingPaths : Array Json := #[]
    for path in allPaths do
      if let some m ← searchModuleNameOfFileName path sp then
        if target.toName.isPrefixOf m then
          names := names.insert m
          matchingPaths := matchingPaths.push (obj [("module", str m.toString), ("path", str path.toString)])
    unless names == [target.toName] do
      throw <| IO.userError s!"not exact singleton: {target}: {names}"
    let resolved ← findOLean target.toName
    let mut selected := #[resolved]
    let server := OLeanLevel.server.adjustFileName resolved
    let privateFile := OLeanLevel.private.adjustFileName resolved
    let hasServer ← server.pathExists
    let hasPrivate ← privateFile.pathExists
    if hasServer then
      selected := selected.push server
      if hasPrivate then selected := selected.push privateFile
    let parts ← readModuleDataParts selected
    sets := sets.push <| obj [("target", str target), ("matched_names", toJson (names.map Name.toString)),
      ("enumerated_matches", toJson matchingPaths), ("resolved", str resolved.toString),
      ("server_exists", toJson hasServer), ("private_exists", toJson hasPrivate),
      ("default_target_read_parts", toJson (selected.map (·.toString))),
      ("part_isModule", toJson (parts.map (fun x => x.1.isModule))),
      ("part_imports", toJson (parts.map (fun x => x.1.imports.map (fun i => i.module.toString)))),
      ("part_import_flags", toJson (parts.map (fun x => x.1.imports))),
      ("part_constant_counts", toJson (parts.map (fun x => x.1.constants.size)))]
  let envVars ← ["LEAN_NUM_THREADS", "LEAN_PATH", "LEAN_SRC_PATH", "LEAN_SYSROOT", "PATH", "HOME", "TMPDIR", "LANG", "LC_ALL", "DYLD_FALLBACK_LIBRARY_PATH", "DYLD_INSERT_LIBRARIES", "DYLD_LIBRARY_PATH", "LD_LIBRARY_PATH", "LD_PRELOAD"].mapM fun n => do
    return (n, toJson (← IO.getEnv n))
  withImportModules #[{module := `VerifyGaugeTranslation}] {} fun env => do
    let mut mods : Array Json := #[]
    for idx in [:env.header.modules.size] do
      let m := env.header.modules[idx]!
      let md := env.header.moduleData[idx]!
      let path ← findOLean m.module
      let server := OLeanLevel.server.adjustFileName path
      let privateFile := OLeanLevel.private.adjustFileName path
      mods := mods.push <| obj [("module", str m.module.toString), ("resolved", str path.toString),
        ("isModule", toJson md.isModule), ("hasData", toJson m.hasData),
        ("importAll", toJson m.importAll), ("server_exists", toJson (← server.pathExists)),
        ("isExported", toJson m.isExported), ("isMeta", toJson m.isMeta),
        ("irPhases", str (reprStr m.irPhases)),
        ("private_exists", toJson (← privateFile.pathExists)),
        ("ir_sig_exists", toJson (← (path.withExtension "ir.sig").pathExists)),
        ("ir_exists", toJson (← (path.withExtension "ir").pathExists)),
        ("imports", toJson (md.imports.map (fun i => i.module.toString))),
        ("import_flags", toJson md.imports)]
    IO.println <| (obj [("sysroot", str sysroot.toString), ("cwd", str (← IO.currentDir).toString),
      ("search_path", toJson (sp.map (·.toString))), ("environment", obj envVars),
      ("targets", toJson sets), ("imported_modules", toJson mods),
      ("semantics", str "Metadata only: exact runtime resolution and import loading, no kernel replay, no proof output, no accepted proof credit.")]).compress
