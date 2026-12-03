"""Collect actual compiler exports; never infer proof status from source text alone."""
import hashlib,json,re
from pathlib import Path
W=Path(__file__).resolve().parent;B=W.parents[1]
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,x):(W/n).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
decls=read(W/'DECLARATIONS.json');actual=read(W/'ACTUAL_DECLARATIONS.json')
by={x['declaration']:x for x in actual}
assert set(by)=={x['declaration'] for x in decls}
log=(W/'runs/root-axioms/stdout.log').read_text()
axioms={}
for name,items in re.findall(r"'([^']+)' depends on axioms: \[([^\]]*)\]",log,re.S):
 axioms[name]=[re.sub(r'\.\{[^}]*\}','',s.strip()) for s in items.split(',') if s.strip()]
for name in re.findall(r"'([^']+)' does not depend on any axioms",log):axioms[name]=[]
assert set(axioms)==set(by),(set(by)-set(axioms),set(axioms)-set(by))
assert all(set(a)<={'propext','Classical.choice','Quot.sound'} for a in axioms.values())
rows=[]
for d in decls:
 assert sha(B/d['source'])==d['source_sha256']
 rows.append({**d,'statement':by[d['declaration']]['actual_type'],
  'statement_origin':'compiler_exported_type_after_audit',
  'elaborated_type_output':by[d['declaration']]['actual_type'],
  'axioms':axioms[d['declaration']],'axiom_audit':'passed','compilation_status':'passed',
  'type_log':'round4/complete_F11/runs/root-axioms/stdout.log',
  'exact_export':'round4/complete_F11/ACTUAL_DECLARATIONS.json'})
proofs=[d for d in rows if d['kind'] in ('theorem','lemma')]
defs=[d for d in rows if d['kind'] not in ('theorem','lemma')]
assert len(proofs)==70 and len(defs)==33
write('VERIFIED_THEOREMS.json',proofs);write('AUDITED_DEFINITIONS.json',defs)
write('DIRECT_DEPENDENCIES.json',[{'declaration':d['declaration'],'dependencies':d['dependencies']} for d in actual])
successful=['root-basic','forward-007','adam-core01','adam-final01','root-source05','root-wrapper','root-axioms','root-exports']
# The intermediate Adam core compile is retained, final01 binds the full source.
for name in successful:assert read(W/'runs'/name/'RECEIPT.json')['success'],name
sources=sorted({d['source'] for d in decls}|{'lean/VerifyGaugeTranslation.lean'})
evidence=['runs/'+n+'/RECEIPT.json' for n in successful]+['DECLARATIONS.json','ACTUAL_DECLARATIONS.json','VERIFIED_THEOREMS.json','AUDITED_DEFINITIONS.json','DIRECT_DEPENDENCIES.json','runs/root-axioms/stdout.log','AxiomAudit.lean','ExportAudit.lean']
write('STRICT_AUDIT.json',{'passed':True,
 'scope':'Four new DG1 modules and scoped wrapper; accepted dependencies referenced without rebuild',
 'new_theorems':len(proofs),'definitions_not_theorem_credit':25,'generated_structure_support_not_theorem_credit':8,
 'nonproof_export_rows':len(defs),'public_declarations':len(rows),
 'axioms':sorted({a for d in rows for a in d['axioms']}),
 'sources':[{'path':p,'sha256':sha(B/p)} for p in sources],
 'evidence':[{'path':p,'sha256':sha(W/p)} for p in evidence],
 'fresh_replay_yet':False,'same_Lean_kernel':True,'original_credit_yet':0})
print(json.dumps({'theorems':len(proofs),'nonproof_rows':len(defs),'strict_passed':True}))
