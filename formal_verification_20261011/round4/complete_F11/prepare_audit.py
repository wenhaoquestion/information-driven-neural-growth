"""Prepare exact changed-source declaration exports without touching prior wrappers."""
import hashlib,json,re
from pathlib import Path
W=Path(__file__).resolve().parent; B=W.parents[1]
rows=[]
for suffix in ['Basic','Gradient','Adam','Source']:
 p=B/'lean/Project'/('GaugeTranslation'+suffix+'.lean');s=p.read_text()
 ns='Project.GaugeTranslation'+suffix
 for m in re.finditer(r'^(?:noncomputable )?(theorem|lemma|def|abbrev) ([^\s:(]+)',s,re.M):
  kind,name=m.groups();rows.append({'declaration':ns+'.'+name,'kind':kind,'module':ns,'source':str(p.relative_to(B)),'line':s[:m.start()].count('\n')+1,'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
# Generated structure support is exported but receives no authored-theorem credit.
p=B/'lean/Project/GaugeTranslationSource.lean'; digest=hashlib.sha256(p.read_bytes()).hexdigest()
for name in ['SourceState','SourceState.mk','SourceState.core','SourceState.ids','SourceState.born','SourceState.nextId','SourceState.ext','SourceState.ext_iff']:
 rows.append({'declaration':'Project.GaugeTranslationSource.'+name,'kind':'structure_support','module':'Project.GaugeTranslationSource','source':str(p.relative_to(B)),'line':12,'source_sha256':digest})
(W/'DECLARATIONS.json').write_text(json.dumps(rows,indent=2)+'\n')
source='import VerifyGaugeTranslation\nset_option format.width 160\nset_option pp.universes true\n'
for r in rows:
 n=r['declaration'];source+=f'#check @{n}\n#print axioms {n}\n'
 if r['kind'] not in ('theorem','lemma'):source+=f'#print {n}\n'
(W/'AxiomAudit.lean').write_text(source)
source='''import VerifyGaugeTranslation
open Lean Elab Command
run_cmd do
  let env ← getEnv
  let mut out : Array Json := #[]
  for name in #['''+', '.join('`'+r['declaration'] for r in rows)+'''] do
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
  liftIO <| IO.FS.writeFile "../round4/complete_F11/ACTUAL_DECLARATIONS.json" (Json.arr out).pretty
'''
(W/'ExportAudit.lean').write_text(source)
print(json.dumps({'declarations':len(rows),'theorems':sum(r['kind'] in ('theorem','lemma') for r in rows),'definitions':sum(r['kind'] not in ('theorem','lemma') for r in rows)}))
