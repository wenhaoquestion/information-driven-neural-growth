"""Promote only the independently reviewed B3 conjunction after unified checks."""
import hashlib, json, subprocess, sys
from pathlib import Path
from datetime import datetime, timezone
B = Path(__file__).resolve().parents[2]
R = B.parent
O = Path(__file__).resolve().parent/'unified'
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
assert read(R/'research/continuous_20261012/CONTROL.json')['mode']=='active'
assert not any((R/'research/continuous_20261012'/n).exists() for n in ['STOP','STOP.json'])
assert not (O/'INTEGRATION_RECEIPT.json').exists()
rp=B/'round4/resume_F07/corpus/proof_fidelity/FULL_PARENT_COMPLETION_RECOMMENDATIONS.json'
assert sha(rp)=='8ea6c4ee805862bd4d5e3204b0fe1b03e6c312151b501e7bbd2a924475477f1b'
rec=read(rp)
cid='F09-round4-B3'
c=rec['claims'][cid]
assert not c['open_source_gaps']
r=read(B/'audit/claim_registry.json')
before=read(O/'before/audit/claim_registry.json')
old={v['id']:v for v in before['claims']}
claims={v['id']:v for v in r['claims']}
assert len(claims)==229 and sum(v['status']=='kernel_checked_faithful' for v in claims.values())==32
assert claims[cid]['original_statement']==c['original_statement_verbatim']
assert claims[cid]['statement_sha256']==c['statement_sha256']
assert claims[cid]['canonical_source']==c['canonical_source']
assert claims[cid]['canonical_proof_source']==c['canonical_proof_source']
verified={d['declaration']:d for d in read(B/'technical/verified_declarations.json')}
scope=read(B/'technical/build_scope.json')
mf=read(O/'MODULE_MANIFEST.json')
assert scope['frozen_module_manifest_sha256']==sha(O/'MODULE_MANIFEST.json')
assert set(verified)==set(mf['declarations']) and len(scope['included_modules'])==65
assert all(d['exit_code']==0 for d in read(B/scope['commands']))
dependencies=read(B/'technical/lean_direct_dependencies.json')
assert len(dependencies)==len(verified) and {d['declaration'] for d in dependencies}==set(verified)
dependency_command=next(d for d in read(B/scope['commands']) if d['command'][-1]=='DependencyAudit.lean')
write(O/'DEPENDENCY_BINDING_CHECK.json',{'declarations':len(dependencies),'domain_matches_verified_declarations':True,'files':[{'path':p,'sha256':sha(B/p)} for p in ['technical/lean_direct_dependencies.json','lean/DependencyAudit.lean',scope['commands'],dependency_command['log']]],'command':dependency_command})
replay=read(B/'technical/kernel_replay.json')
assert replay['exit_code']==0 and replay['source_unchanged'] and replay['mode']=='fresh_same_kernel_delta_with_unchanged_baseline'
assert replay['log']=='round4/resume_F07/unified/replay_delta/kernel_replay.log'
assert len(replay['project_source_sha256'])==66
assert all(sha(B/p)==h for p,h in replay['project_source_sha256'].items())
assert len(replay['unchanged_baseline_project_source_sha256'])==61
assert len(replay['fresh_replayed_project_source_sha256'])==23
assert all(sha(B/p)==h for p,h in replay['fresh_replayed_project_source_sha256'].items())
assert {verified[n]['source'] for n in c['complete_declaration_group']} <= set(replay['fresh_replayed_project_source_sha256'])
assert sha(B/'round4/resume_F07/unified/baseline_evidence/technical/kernel_replay.json')==replay['baseline_successful_replay_sha256']
assert read(B/'round4/resume_F07/unified/replay/kernel_replay_receipt.json')['exit_code']==124
supplement_path=B/'round4/resume_F07/replay_policy_review/REPLAY_POLICY_SUPPLEMENT.json'
supplement=read(supplement_path)
assert supplement['policy_valid'] and supplement['delta_fresh_success_observed']
assert not supplement['full65_fresh_success']
assert supplement['bindings']['delta_receipt']['sha256']==sha(B/'round4/resume_F07/unified/replay_delta/kernel_replay_receipt.json')
assert supplement['fresh_project_closure_source_sha256']==replay['fresh_replayed_project_source_sha256']
assert supplement['bindings']['accepted_manifest']['sha256']==replay['baseline_manifest_sha256']
assert all(q['status']=='passed' for q in supplement['requirements'] if q['id']!='honest_scope')
write(O/'REPLAY_POLICY_INTAKE.json',{'supplement':str(supplement_path.relative_to(B)),'sha256':sha(supplement_path),'policy_valid':True,'delta_success_observed':True,'mode':replay['mode'],'full65_fresh_success':False,'original_review_preserved':True})
for d in c['theorem_only_evidence']:
    v=verified[d['declaration']]
    assert v['source_sha256']==d['source_sha256']==sha(B/v['source'])
    assert ''.join(v['elaborated_type_output'].split())==''.join(d['elaborated_type_output'].split()),d['declaration']
    assert v['axiom_audit']==v['compilation_status']=='passed'
    assert set(v['axioms']) <= {'propext','Classical.choice','Quot.sound'}
assert set(c['complete_declaration_group']) <= set(verified)
assert set(c['complete_declaration_group']) <= {d['declaration'] for d in c['theorem_only_evidence']}
review=read(B/'audit/declaration_fidelity_reviews.json')
independent=read(B/'round4/independent_fidelity_reviews.json')
mapping=read(B/'proof_notes/round4_mapping.json')
assert cid not in review['complete_source_groups']
now=datetime.now(timezone.utc).isoformat()
review.setdefault('source_group_history',[]).append({'source_id':cid,'superseded_at_utc':now,'previous_partial_group':review.get('partial_source_groups',{}).pop(cid,None),'previous_source_group_findings':review['source_group_findings'].get(cid),'superseded_by':str(rp.relative_to(B)),'reason':'Independent complete original-source review and unified actual types, axioms, dependencies, strict build, fresh23-source dependency-closure replay and unchanged accepted F06 baseline; separate supplemental replay policy reviewed.'})
review['complete_source_groups'][cid]=c['complete_declaration_group']
review['complete_source_metadata'][cid]=c['complete_source_metadata']
review['source_group_findings'][cid]=c['independent_findings']
new_names=c['new_theorem_declarations']
assert len(new_names)==len(set(new_names))==88
assert set(new_names)=={d['declaration'] for d in verified.values() if d['module'].startswith('Project.BirthWitness')}
new_modules=sorted({verified[n]['module'] for n in new_names})
assert len(new_modules)==4
definitions=c['definition_bindings']
assert len(definitions)==len({d['declaration'] for d in definitions})==29
geometry_dir=B/'round4/resume_F07/geometry'
gd=read(geometry_dir/'final/verified_definitions.json')
gd_receipt=read(geometry_dir/gd['receipt'])
assert gd_receipt['exit_code']==0 and gd_receipt['source_unchanged_during_check']
assert sha(geometry_dir/gd['receipt'])==gd['receipt_sha256']
geometry_log=geometry_dir/'final/actual_definition_types_and_axioms.log'
assert sha(geometry_log)==gd['compiler_log_sha256']
md=read(B/'round4/resume_F07/model_bounds/verified_definitions.json')
worker_defs={d.get('declaration',d.get('name')):d for d in gd['definitions']+md['definitions']}
definition_receipts=[]
for definition in definitions:
    name=definition['declaration'];worker=worker_defs[name]
    assert definition['source_sha256']==worker['source_sha256']==sha(B/definition['source'])
    assert set(worker['axioms']) <= {'propext','Classical.choice','Quot.sound'}
    raw=(B/definition['type_log']).read_text()
    body=worker.get('compiler_print',worker.get('kernel_definition'))
    assert ''.join(body.split()) in ''.join(raw.split()),name
    if name.startswith(('Project.BirthWitnessModel.','Project.BirthWitnessBounds.')):
        receipt_path=B/'round4/resume_F07/model_bounds'/worker['strict_success_receipt']
        receipt=read(receipt_path)
        assert receipt['exit_code']==0 and receipt['source_unchanged']
        assert sha(B/definition['type_log'])==sha(receipt_path.parent/'build.log')
    else:
        receipt_path=geometry_dir/gd['receipt']
        assert sha(B/definition['type_log'])==sha(geometry_log)
    definition_receipts.append({'declaration':name,'source':definition['source'],'source_sha256':definition['source_sha256'],'type_log':definition['type_log'],'type_log_sha256':sha(B/definition['type_log']),'successful_receipt':str(receipt_path.relative_to(B)),'successful_receipt_sha256':sha(receipt_path)})
write(O/'DEFINITION_BINDING_CHECK.json',{'definitions_not_theorems':29,'checks':definition_receipts,'compiler_definition_bodies_match_raw_logs':True})
for module in new_modules:
    ds=[verified[n] for n in new_names if verified[n]['module']==module]
    source=ds[0]['source'];h=sha(B/source)
    assert all(d['source_sha256']==h for d in ds)
    assert module not in review['modules']
    defs=[d for d in definitions if d['module']==module]
    review['modules'][module]={'status':'independent_scoped_statement_review_passed','reviewer':rec['reviewer'],'source_sha256':h,'declarations':[d['declaration'] for d in ds],'definitions_separately_reviewed':[d['declaration'] for d in defs],'findings':c['independent_findings'],'kernel_evidence_separately_required':True,'round4_review':str(rp.relative_to(B))}
    ev='round4/resume_F07/unified/verified_'+module.split('.')[-1]+'.json'
    write(B/ev,ds)
    independent['reviews'].append({'original_claim_id':cid,'status':'complete_source_statement_faithful_and_audited','source':c['canonical_source'],'statement_sha256':c['statement_sha256'],'lean_source':source,'lean_sha256':h,'declarations':[d['declaration'] for d in ds],'definition_bindings':defs,'completion_bridge_declarations':[n for n in c['complete_declaration_group'] if n not in new_names],'findings':c['independent_findings'],'remaining_scope':rec['assurance_limits'],'source_metadata':c['complete_source_metadata'],'evidence':{'verified_declarations':ev,'independent_full_review':str(rp.relative_to(B)),'independent_full_review_sha256':sha(rp),'unified_verified_declarations':'technical/verified_declarations.json','unified_replay':'technical/kernel_replay.json'}})
    mapping['evidence'].append({'path':'technical/verified_declarations.json','sha256':sha(B/'technical/verified_declarations.json'),'module':module,'public_proof_declarations':len(ds),'independent_full_review':str(rp.relative_to(B)),'independent_full_review_sha256':sha(rp)})
for name in new_names:
    d=verified[name];src=c['canonical_source']
    clauses=[x.get('source_clause',x.get('original_clause')) for x in c['clause_mapping'] if name in x['declarations']]
    mapping['declarations'].append({'declaration':name,'module':d['module'],'lean_source':str((B/d['source']).relative_to(R)),'lean_line':d['line'],'lean_source_sha256':d['source_sha256'],'statement':d['statement'],'compiled_declaration_type':d['elaborated_type_output'],'original_parent_id':cid,'source':src['path'],'source_line':src['line_start'],'source_sha256':src['sha256'],'source_anchor':src.get('anchor'),'scoped_claim':'Exact compiler-exported theorem scope in the reviewed complete B3 conjunction; auxiliary count is not source completion.','scoped_status':'strict_build_actual_type_axiom_and_independent_fidelity_passed','parent_status':'completion_only_by_separately_reviewed_source_group','source_clause':clauses,'authoritative_local_evidence':'technical/verified_declarations.json','independent_full_review':str(rp.relative_to(B))})
assert len({d['declaration'] for d in mapping['declarations']})==len(mapping['declarations'])
mapping['generated_utc']=now
independent.setdefault('canonical_integration_history',[]).append({'at_utc':now,'task_id':'R04-F07-B3-CORPUS-01','review':str(rp.relative_to(B)),'review_sha256':sha(rp),'strict_theorem_count':len(verified),'new_theorems':len(new_names),'excluded_definition_count':len(definitions),'full_source_completions':[cid],'fresh_replay_sha256':sha(B/'technical/kernel_replay.json'),'replay_mode':replay['mode'],'replay_policy_supplement':str(supplement_path.relative_to(B)),'replay_policy_supplement_sha256':sha(supplement_path),'immutable_checkpoint':'resolved_by_F07_final_closure_after_freeze'})
write(B/'audit/declaration_fidelity_reviews.json',review)
write(B/'round4/independent_fidelity_reviews.json',independent)
write(B/'proof_notes/round4_mapping.json',mapping)
with (O/'registry_integrate.log').open('w') as f:
    result=subprocess.run([sys.executable,str(B/'scripts/registry_integrate.py')],cwd=B,stdout=f,stderr=subprocess.STDOUT)
assert result.returncode==0,(O/'registry_integrate.log').read_text()
after=read(B/'audit/claim_registry.json');new={v['id']:v for v in after['claims']}
assert set(new)==set(old)
for identity,v in old.items():
    for field in ['original_statement','statement_sha256','canonical_source']:
        assert new[identity][field]==v[field],(identity,field)
    assert new[identity].get('canonical_proof_source')==v.get('canonical_proof_source'),identity
    if identity!=cid:assert new[identity]['status']==v['status'],identity
assert new[cid]['status']=='kernel_checked_faithful'
assert after['proof_integration']['strict_source_verified']==33
assert after['proof_integration']['strict_scoped_declarations']==len(verified)
receipt={'created_utc':now,'source_records':len(new),'complete_original_proofs':33,'checked_refutations':1,'unfinished':195,'new_original_completions':[cid],'new_theorem_declarations':len(new_names),'new_definition_count_excluded':len(definitions),'strict_scoped_declarations':len(verified),'stable_modules':65,'all_reviewed_exported_types_match':True,'all_previous_statuses_preserved_except_B3':True,'all_original_statements_hashes_and_sources_preserved':True,'registry_sha256':sha(B/'audit/claim_registry.json'),'independent_review_sha256':sha(rp),'fresh_replay_sha256':sha(B/'technical/kernel_replay.json'),'replay_mode':replay['mode'],'replay_policy_supplement':str(supplement_path.relative_to(B)),'replay_policy_supplement_sha256':sha(supplement_path),'semantic_denominator_complete':False,'coordinator_intake':'pending'}
write(O/'INTEGRATION_RECEIPT.json',receipt)
print(json.dumps(receipt,ensure_ascii=False))
