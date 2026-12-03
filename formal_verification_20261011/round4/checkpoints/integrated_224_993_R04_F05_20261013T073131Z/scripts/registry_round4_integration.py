#!/usr/bin/env python3
"""Prepare reviewed Round 4 joins; do not run canonical integration/builds here."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
B=Path(__file__).resolve().parents[1];ROOT=B.parent
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
reviews=read(B/'round4/independent_fidelity_reviews.json')
registry=read(B/'audit/claim_registry.json');claims={c['id']:c for c in registry['claims']}
canonical=read(B/'audit/declaration_fidelity_reviews.json')
source_maps={}
for name in ['adam','curvature','coupling','four_state','coupled_loss','atomic_frontier','rare_source_scoped','duplication_conjugacy','rare_pareto','rare_price_limits','ordinary_duplication','rare_mixtures','finite_nested','orthogonal_birth','rare_main_remainder','orthogonal_remainder','hessian_rayleigh','tanh_sharpness','rare_recourse','parametric_encoder']:
 p=B/f'proof_notes/round4_{name}_mapping.json'
 if p.exists():
  data=read(p)
  for d in data.get('declarations',[]):
   name=d.get('declaration',d.get('name'));assert name
   source_maps[name]=dict(d,original_parent_id=d.get('original_parent_id',data.get('original_target'))) if d.get('original_parent_id',data.get('original_target')) else d
geo=read(B/'proof_notes/round4_geometry_mapping.json')
for clause in geo['source_clause_mapping']:
 for d in clause['declarations']:
  source_maps[d['name']]={'original_parent_id':'F09-structural-recourse-lem-risk' if 'lem:risk' in clause['source_clause'] else geo['source_claim'],'scoped_claim':clause['interpretation'],'source_clause':clause['source_clause']}
out=[];seen_modules=set();evidence=[]
for r in reviews['reviews']:
 if r['status'] not in {'complete_source_statement_faithful_and_audited','scoped_statement_faithful_and_audited'}:continue
 ev=r['evidence'];vp=B/ev['verified_declarations'];ds=[d for d in read(vp) if d['source']==r['lean_source']];assert ds;module=ds[0]['module']
 assert sha(B/r['lean_source'])==r['lean_sha256']
 assert all(d['source_sha256']==r['lean_sha256'] and d['compilation_status']=='passed' and d['axiom_audit']=='passed' and set(d['axioms'])<= {'propext','Classical.choice','Quot.sound'} for d in ds)
 names=[d['declaration'] for d in ds]
 assert set(r['declarations'])<=set(names)
 if r['status']=='complete_source_statement_faithful_and_audited':
  canonical['complete_source_groups'][r['original_claim_id']]=r['declarations']+r.get('completion_bridge_declarations',[])
  canonical['source_group_findings'][r['original_claim_id']]=r['findings']+r['remaining_scope']
  if r.get('source_metadata'):canonical['complete_source_metadata'][r['original_claim_id']]=r['source_metadata']
 if module in seen_modules:
  canonical['modules'][module]['findings'] += r['findings']+r['remaining_scope']
  continue
 seen_modules.add(module)
 canonical['modules'][module]={'status':'independent_scoped_statement_review_passed','reviewer':'corpus_registry','source_sha256':r['lean_sha256'],'declarations':names,'findings':r['findings']+r['remaining_scope'],'kernel_evidence_separately_required':True,'round4_review':'round4/independent_fidelity_reviews.json'}
 evidence.append({'path':ev['verified_declarations'],'sha256':sha(vp),'module':module,'public_proof_declarations':len(ds)})
 for d in ds:
  old=source_maps.get(d['declaration'],{});parent=old.get('original_parent_id',r['original_claim_id'])
  if module=='Project.RareSourceStochasticUpper' and d['declaration'].endswith(('stochasticPrice_upper_bound','stochastic_price_normalized_tendsto','stochastic_price_equivalent')):parent='F01-main-thm-main'
  if module=='Project.EndpointSelection':parent='F09-round3-C5' if d['declaration'].endswith(('refit_or_discard_full','source_controller_regret')) else 'F09-round3-C4'
  src=claims[parent]['canonical_source']
  out.append({'declaration':d['declaration'],'module':module,'lean_source':str((B/d['source']).relative_to(ROOT)),'lean_line':d['line'],'lean_source_sha256':d['source_sha256'],'statement':d['statement'],'compiled_declaration_type':d['elaborated_type_output'],'original_parent_id':parent,'source':src['path'],'source_line':src['line_start'],'source_sha256':src['sha256'],'source_anchor':src.get('anchor'),'scoped_claim':old.get('scoped_claim',old.get('scope','The exact audited declaration type below is the proved auxiliary scope; it alone is not the full original claim.')),'scoped_status':'strict_build_actual_type_axiom_and_independent_fidelity_passed','parent_status':'completion_only_by_separately_reviewed_source_group','source_clause':old.get('source_clause'),'authoritative_local_evidence':ev['verified_declarations']})
assert len(out)==len({d['declaration'] for d in out})
write(B/'proof_notes/round4_mapping.json',{'schema_version':1,'round':'R04-F01','generated_utc':datetime.now(timezone.utc).isoformat(),'original_source_count_unchanged':True,'full_semantic_denominator_complete':False,'evidence':evidence,'declarations':out})
write(B/'audit/declaration_fidelity_reviews.json',canonical)
print(json.dumps({'prepared_modules':sorted(seen_modules),'prepared_declarations':len(out),'canonical_registry_modified':False}))
