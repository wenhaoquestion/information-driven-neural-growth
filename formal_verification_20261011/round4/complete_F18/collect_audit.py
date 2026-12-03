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
  'type_log':'round4/complete_F18/runs/root-axioms/stdout.log',
  'exact_export':'round4/complete_F18/ACTUAL_DECLARATIONS.json'})
proofs=[d for d in rows if d['kind'] in ('theorem','lemma')]
defs=[d for d in rows if d['kind'] not in ('theorem','lemma')]
assert proofs
write('VERIFIED_THEOREMS.json',proofs);write('AUDITED_DEFINITIONS.json',defs)
write('DIRECT_DEPENDENCIES.json',[{'declaration':d['declaration'],'dependencies':d['dependencies']} for d in actual])
successful=read(W/'FINAL_COMPILE_TAGS.json')
# All failed attempts are retained separately; only final source outputs bind this strict pass.
for name in successful:assert read(W/'runs'/name/'RECEIPT.json')['success'],name
tag=read(W/'AUTHOR_FINAL_STRICT_TAG.json')['tag']
author=read(W/('source/author_runs/'+tag+'/RECEIPT.json'));assert author['success'] and author['process_reaped'] and author['group_absent']
assert sha(W/('source/attempt_'+tag+'.lean'))==sha(B/'lean/Project/CenteredUtilityEnvelope.lean')
sources=sorted({d['source'] for d in decls}|{'lean/VerifyCenteredUtilityEnvelope.lean'})
evidence=['AUTHOR_FINAL_STRICT_TAG.json','source/author_runs/'+tag+'/RECEIPT.json','source/attempt_'+tag+'.lean','source/proof_notes.json']+['runs/'+n+'/RECEIPT.json' for n in successful]+['DECLARATIONS.json','ACTUAL_DECLARATIONS.json','VERIFIED_THEOREMS.json','AUDITED_DEFINITIONS.json','DIRECT_DEPENDENCIES.json','runs/root-axioms/stdout.log','AxiomAudit.lean','ExportAudit.lean']
write('STRICT_AUDIT.json',{'passed':True,
 'scope':'One new CU4 generic/source norm envelope module and any whole optional CU3 corollary, scoped wrapper; accepted CU1/CU2 dependencies reused without rebuild',
 'new_theorems':len(proofs),'definitions_not_theorem_credit':len(defs),'generated_structure_support_not_theorem_credit':0,
 'nonproof_export_rows':len(defs),'public_declarations':len(rows),
 'axioms':sorted({a for d in rows for a in d['axioms']}),
 'sources':[{'path':p,'sha256':sha(B/p)} for p in sources],
 'evidence':[{'path':p,'sha256':sha(W/p)} for p in evidence],
 'fresh_replay_yet':False,'same_Lean_kernel':True,'original_credit_yet':0})
print(json.dumps({'theorems':len(proofs),'nonproof_rows':len(defs),'strict_passed':True}))
