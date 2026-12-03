"""Bind independent complete B1/B2 reviews to the successful unified evidence."""
import json,hashlib,subprocess,sys
from pathlib import Path
from datetime import datetime,timezone
B=Path(__file__).resolve().parents[2];ROOT=B.parent;O=Path(__file__).resolve().parent/'unified'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
assert read(ROOT/'research/continuous_20261012/CONTROL.json')['mode']=='active'
assert not any((ROOT/'research/continuous_20261012'/s).exists() for s in ['STOP','STOP.json'])
assert not (O/'INTEGRATION_RECEIPT.json').exists()
rp=B/'round4/recovery_F06/source_review/proof_fidelity/FULL_PARENT_COMPLETION_RECOMMENDATIONS.json'
assert sha(rp)=='b76318e54761b8af1f3e6f9d6a2596a9b0f1bc8bb3d61a831244d61088515a5a'
rec=read(rp);r=read(B/'audit/claim_registry.json');claims={c['id']:c for c in r['claims']}
assert len(claims)==229 and sum(c['status']=='kernel_checked_faithful' for c in claims.values())==30
verified={d['declaration']:d for d in read(B/'technical/verified_declarations.json')}
assert len(verified)==1025
scope=read(B/'technical/build_scope.json');assert len(scope['included_modules'])==61
assert scope['frozen_module_manifest_sha256']==sha(O/'MODULE_MANIFEST.json')
assert all(c['exit_code']==0 for c in read(B/scope['commands']))
replay=read(B/'technical/kernel_replay.json')
assert replay['exit_code']==0 and replay['source_unchanged'] and replay['mode']=='fresh_same_kernel'
assert replay['log']=='round4/recovery_F06/unified/replay/kernel_replay.log'
assert len(replay['project_source_sha256'])==62
assert all(sha(B/p)==h for p,h in replay['project_source_sha256'].items())
review=read(B/'audit/declaration_fidelity_reviews.json')
independent=read(B/'round4/independent_fidelity_reviews.json')
mapping=read(B/'proof_notes/round4_mapping.json')
prior_mapping_count=len(mapping['declarations']);all_before=read(O/'before/audit/claim_registry.json')
now=datetime.now(timezone.utc).isoformat();history=[];new_mapped=[]
for cid,c in rec['claims'].items():
 original=claims[cid]
 assert original['statement_sha256']==c['statement_sha256'] and original['original_statement']==c['original_statement_verbatim']
 assert original['canonical_source']==c['canonical_source']
 for d in c['theorem_only_evidence']:
  v=verified[d['declaration']]
  assert v['source_sha256']==d['source_sha256']==sha(B/v['source'])
  assert ''.join(v['elaborated_type_output'].split())==''.join(d['elaborated_type_output'].split()), d['declaration']
  assert v['axiom_audit']==v['compilation_status']=='passed' and set(v['axioms'])<= {'propext','Classical.choice','Quot.sound'}
 assert c['complete_declaration_group']==rec['complete_source_groups'][cid]
 history.append({'source_id':cid,'superseded_at_utc':now,'previous_partial_group':review['partial_source_groups'].pop(cid),'previous_source_group_findings':review['source_group_findings'][cid],'superseded_by':str(rp.relative_to(B)),'reason':'Complete original conjunction now has independent review and unified current kernel evidence; historical missing-scope findings retained here.'})
 review['complete_source_groups'][cid]=c['complete_declaration_group']
 review['complete_source_metadata'][cid]=c['complete_source_metadata']
 review['source_group_findings'][cid]=rec['source_group_findings'][cid]
 ds=[verified[n] for n in c['new_theorem_declarations']];module=ds[0]['module'];source=ds[0]['source']
 assert module not in review['modules']
 review['modules'][module]={'status':'independent_scoped_statement_review_passed','reviewer':rec['reviewer'],'source_sha256':c['final_source_sha256'],'declarations':c['new_theorem_declarations'],'definitions_separately_reviewed':[d['declaration'] for d in c['definition_bindings']],'findings':c['independent_findings'],'kernel_evidence_separately_required':True,'round4_review':str(rp.relative_to(B))}
 ev='round4/recovery_F06/unified/verified_'+module.split('.')[-1]+'.json'
 write(B/ev,ds)
 bridge=[n for n in c['complete_declaration_group'] if n not in c['new_theorem_declarations']]
 independent['reviews'].append({'original_claim_id':cid,'status':'complete_source_statement_faithful_and_audited','source':c['canonical_source'],'statement_sha256':c['statement_sha256'],'lean_source':source,'lean_sha256':c['final_source_sha256'],'declarations':c['new_theorem_declarations'],'definition_bindings':c['definition_bindings'],'completion_bridge_declarations':bridge,'findings':c['independent_findings'],'remaining_scope':rec['assurance_limits'],'source_metadata':c['complete_source_metadata'],'evidence':{'verified_declarations':ev,'independent_full_review':str(rp.relative_to(B)),'independent_full_review_sha256':sha(rp),'unified_verified_declarations':'technical/verified_declarations.json','unified_replay':'technical/kernel_replay.json'}})
 mapping['evidence'].append({'path':'technical/verified_declarations.json','sha256':sha(B/'technical/verified_declarations.json'),'module':module,'public_proof_declarations':len(ds),'independent_full_review':str(rp.relative_to(B)),'independent_full_review_sha256':sha(rp)})
 for d in ds:
  clauses=[x['source_clause'] for x in c['clause_mapping'] if d['declaration'] in x['declarations']]
  src=c['canonical_source']
  row={'declaration':d['declaration'],'module':module,'lean_source':str((B/source).relative_to(ROOT)),'lean_line':d['line'],'lean_source_sha256':d['source_sha256'],'statement':d['statement'],'compiled_declaration_type':d['elaborated_type_output'],'original_parent_id':cid,'source':src['path'],'source_line':src['line_start'],'source_sha256':src['sha256'],'source_anchor':src.get('anchor'),'scoped_claim':'Exact compiler-exported theorem scope, reviewed as part of the complete original conjunction; no standalone parent completion from an auxiliary.','scoped_status':'strict_build_actual_type_axiom_and_independent_fidelity_passed','parent_status':'completion_only_by_separately_reviewed_source_group','source_clause':clauses,'authoritative_local_evidence':'technical/verified_declarations.json','independent_full_review':str(rp.relative_to(B))}
  new_mapped.append(row)
mapping['declarations']+=new_mapped
assert len(new_mapped)==32 and len({d['declaration'] for d in mapping['declarations']})==len(mapping['declarations'])
review.setdefault('source_group_history',[]).extend(history)
independent.setdefault('canonical_integration_history',[]).append({'at_utc':now,'task_id':'R04-F06-FRESH-RECOVERY','review':str(rp.relative_to(B)),'review_sha256':sha(rp),'strict_theorem_count':1025,'new_theorems':32,'excluded_definition_count':6,'full_source_completions':['F09-round4-B1','F09-round4-B2'],'fresh_replay_sha256':sha(B/'technical/kernel_replay.json'),'immutable_checkpoint':'pending_immediate_freeze'})
mapping['generated_utc']=now
write(O/'SUPERSEDED_PARTIAL_REVIEWS.json',history)
write(B/'audit/declaration_fidelity_reviews.json',review)
write(B/'round4/independent_fidelity_reviews.json',independent)
write(B/'proof_notes/round4_mapping.json',mapping)
with (O/'registry_integrate.log').open('w') as f:
 completed=subprocess.run([sys.executable,str(B/'scripts/registry_integrate.py')],stdout=f,stderr=subprocess.STDOUT,cwd=B)
assert completed.returncode==0,(O/'registry_integrate.log').read_text()
after=read(B/'audit/claim_registry.json');new={c['id']:c for c in after['claims']};old={c['id']:c for c in all_before['claims']}
assert set(new)==set(old)
for cid,c in old.items():
 for field in ['original_statement','statement_sha256','canonical_source']:assert new[cid][field]==c[field],(cid,field)
 if cid not in rec['claims']:assert new[cid]['status']==c['status'],cid
for cid in rec['claims']:assert new[cid]['status']=='kernel_checked_faithful' and 'proved_component_scope' not in new[cid]
assert after['proof_integration']['strict_source_verified']==32 and after['proof_integration']['strict_scoped_declarations']==1025
full=sum(c['status']=='kernel_checked_faithful' for c in new.values());ref=sum(c['status']=='refuted_original_with_checked_counterexample' for c in new.values())
receipt={'created_utc':now,'source_records':len(new),'complete_original_proofs':full,'checked_refutations':ref,'unfinished':len(new)-full-ref,'new_original_completions':list(rec['claims']),'new_theorem_declarations':32,'new_definition_count_excluded':6,'strict_scoped_declarations':1025,'stable_modules':61,'actual_export_type_comparison':'All103 reviewed bindings exactly match unified exports after whitespace normalization','prior_round4_mapping_count':prior_mapping_count,'new_round4_mapping_count':len(mapping['declarations']),'all_previous_statuses_preserved_except_reviewed_B1_B2':True,'all_original_statements_hashes_and_sources_preserved':True,'registry_sha256':sha(B/'audit/claim_registry.json'),'independent_review_sha256':sha(rp),'fresh_replay_sha256':sha(B/'technical/kernel_replay.json'),'semantic_denominator_complete':False,'immutable_checkpoint':'pending_immediate_freeze'}
write(O/'INTEGRATION_RECEIPT.json',receipt)
print(json.dumps(receipt,ensure_ascii=False))
