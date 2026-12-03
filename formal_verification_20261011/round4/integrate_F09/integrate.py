from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,copy
R=Path.cwd();B=R/'formal_verification_20261011';W=B/'round4/integrate_F09'
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
now=datetime.now(timezone.utc).isoformat()
r=read(B/'audit/claim_registry.json');assert len(r['claims'])==229
assert (W/'review/dg_registry.json').is_file()
assert (B/'round4/checkpoints/integrated_229_1025_R04_F06_20261013/technical/kernel_replay.json').is_file()
before=copy.deepcopy(r);claims={c['id']:c for c in r['claims']}
F=B/'round4/resume_F07/corpus/proof_fidelity/FULL_PARENT_COMPLETION_RECOMMENDATIONS.json';f=read(F);b3=f['claims']['F09-round4-B3']
E=B/'round4/replay_F08/env_recovery03';prop=read(E/'PROPOSED_INTEGRATION.json');intake=read(R/'research/continuous_20261012/reviews/F08_ENV03_FINAL_INTAKE.json')
assert sha(E/'DELTA/MANIFEST.json')=='7c53ecf4d215bed14d02dc11ed62df523ee3c392baea42f5245a4c410e635750'
assert sha(E/'PROPOSED_INTEGRATION.json')=='c354c18a581b7ef2eb4c0d3ed79f3d290adededace7e7272ac790066bcd535a7'
manifest=read(E/'DELTA/MANIFEST.json')
for x in manifest['files']:
 p=E/'DELTA'/x['path'];assert sha(p)==x['sha256'] and p.stat().st_size==x['bytes'],p
for x in manifest['external_immutable_references']:
 p=R/x['path'];assert sha(p)==x['sha256'],p
assert intake['replay']['returncode']==0 and intake['composition']['source_fidelity_gaps']==[]
assert prop['complete_declaration_group']==b3['complete_declaration_group']==intake['B3_original']['complete_group']
assert len(prop['complete_declaration_group'])==97
assert b3['statement_sha256']==claims['F09-round4-B3']['statement_sha256']=='5d48bff68e4a1370937a8e144c80a2e791317bfcd8aa116dfc2caf4166db5276'
for k in ['canonical_source','canonical_proof_source']:
 assert b3[k]==claims['F09-round4-B3'][k] and sha(R/b3[k]['path'])==b3[k]['sha256']
staged=B/'round4/resume_F07/unified/partial_attempt/technical'
old=read(B/'technical/verified_declarations.json');ds=read(staged/'verified_declarations.json');by={d['declaration']:d for d in ds};oldnames={d['declaration'] for d in old};new=[d for d in ds if d['declaration'] not in oldnames]
assert len(ds)==1113 and len(old)==1025 and len(new)==88
for d in old:
 for k in ['elaborated_type_output','axioms','source_sha256']:assert by[d['declaration']][k]==d[k]
for d in ds:
 assert d['source_sha256']==sha(B/d['source']) and d['compilation_status']=='passed' and d['axiom_audit']=='passed'
 assert set(d['axioms']) <= {'propext','Classical.choice','Quot.sound'}
# Canonical export bytes are exactly the accepted strict union; do not copy generated wrappers.
for n in ['verified_declarations.json','lean_direct_dependencies.json','declarations.json']:(B/'technical'/n).write_bytes((staged/n).read_bytes())
reviews=read(B/'audit/declaration_fidelity_reviews.json');mapping=read(B/'proof_notes/round4_mapping.json')
for module,mb in b3['module_bindings'].items():
 if module not in {d['module'] for d in new}:continue
 reviews['modules'][module]={'status':'independent_scoped_statement_review_passed','reviewer':'F07 corpus fidelity plus coordinator F08 ENV03 intake','source_sha256':mb['source_sha256'],'declarations':mb['declarations'],'findings':mb['findings'],'kernel_evidence_separately_required':True,'round4_review':str(F.relative_to(B)),'accepted_replay':'round4/replay_F08/env_recovery03/DELTA/MANIFEST.json'}
for d in new:
 clauses=[x for x in b3['clause_mapping'] if d['declaration'] in x['declarations']]
 m={'declaration':d['declaration'],'module':d['module'],'lean_source':str((B/d['source']).relative_to(R)),'lean_line':d['line'],'lean_source_sha256':d['source_sha256'],'statement':d['statement'],'compiled_declaration_type':d['elaborated_type_output'],'original_parent_id':'F09-round4-B3','source':b3['canonical_source']['path'],'source_line':207,'source_sha256':b3['canonical_source']['sha256'],'source_anchor':'R04-B3','scoped_claim':'; '.join(x['original_clause'] for x in clauses) or 'Exact audited auxiliary declaration supporting the complete B3 group.','scoped_status':'strict_build_actual_type_axiom_and_independent_fidelity_passed','parent_status':'completion_only_by_separately_reviewed_source_group','source_clause':[x['clause_id'] for x in clauses],'authoritative_local_evidence':'round4/resume_F07/unified/partial_attempt/technical/verified_declarations.json'}
 mapping['declarations'].append(m)
 rev=reviews['modules'][d['module']]
 r['auxiliary_declarations'].append({'id':'LEAN-'+d['declaration'],'declaration':d['declaration'],'module':d['module'],'record_class':'auxiliary_proof_declaration','source_parent_id':'F09-round4-B3','proved_scope':m['scoped_claim'],'scope_is_not_parent_completion':True,'status':'kernel_checked_faithful_scoped_declaration','lean_source':m['lean_source'],'lean_sha256':d['source_sha256'],'statement':d['statement'],'compiled_declaration_type':d['elaborated_type_output'],'axioms':d['axioms'],'kernel_evidence':d,'fidelity':rev,'mapping_source':m})
names=b3['complete_declaration_group'];meta=b3['complete_source_metadata'];c=claims['F09-round4-B3']
c.update({'status':'kernel_checked_faithful','blocker':None,'lean':{'module':sorted({by[n]['module'] for n in names}),'declaration':names,'compilation_status':'passed','axiom_status':'passed','transitive_axioms':sorted({a for n in names for a in by[n]['axioms']}),'evidence':'technical/verified_declarations.json','compositional_replay':'technical/kernel_replay.json'},'fidelity':{'status':'independently_reviewed_complete_source_statement','reviewer':'F07 source fidelity and F08 ENV03 independent intake','findings':b3['independent_findings'][:-1]+['F08 ENV03 successful fresh VerifyBirthWitness replay closes the prior replay gap; F09 applies this accepted composition without a new proof run.']},'definitions':{'status':'source_and_formal_definitions_reviewed','items':meta['definitions'],'implementation_correspondence_claimed':False},'hypotheses':{'status':'independently_reviewed_complete_domain','items':meta['hypotheses'],'additional_preceding_hypotheses_possible':False},'quantifier_order':{'status':'reviewed_against_compiled_type','text':meta['quantifiers']},'lean_subclaims':['LEAN-'+n for n in names],'completion_scope':{'source_sha256':c['canonical_source']['sha256'],'source_path':c['canonical_source']['path'],'statement_sha256':c['statement_sha256'],'scope':'Complete original B3 conjunction and proof clauses via exactly97 declarations; no historical or program-level extension.'}})
c['dependencies']['required_model_bridges_status']='discharged_for_exact_B3_statement_by_reviewed_97_declaration_group'
reviews.setdefault('source_group_history',[]).append({'source_id':c['id'],'recorded_utc':now,'previous_complete_group':reviews.get('complete_source_groups',{}).get(c['id']),'previous_partial_group':reviews.get('partial_source_groups',{}).get(c['id']),'previous_findings':reviews.get('source_group_findings',{}).get(c['id'])});reviews['complete_source_groups'][c['id']]=names;reviews['complete_source_metadata'][c['id']]=meta;reviews['source_group_findings'][c['id']]=c['fidelity']['findings'];reviews.get('partial_source_groups',{}).pop(c['id'],None)
mapping['generated_utc']=now;mapping['evidence'].append({'path':'round4/resume_F07/unified/partial_attempt/technical/verified_declarations.json','sha256':sha(staged/'verified_declarations.json'),'modules':list(b3['module_bindings']),'public_proof_declarations_added':88,'accepted_composition':'technical/kernel_replay.json'})
dump(B/'proof_notes/round4_mapping.json',mapping);dump(B/'audit/declaration_fidelity_reviews.json',reviews)
dep=read(B/'technical/lean_direct_dependencies.json');depmap={d['declaration']:d['dependencies'] for d in dep}
for d in r['auxiliary_declarations']:d['lean_direct_dependencies']=depmap.get(d['declaration'])
allnames={d['declaration'] for d in r['auxiliary_declarations']}
dump(B/'audit/lean_proof_dependency_graph.json',{'status':'compiler_extracted_direct_constants','nodes':list(allnames),'edges':[{'from':x,'to':n} for n,dd in depmap.items() for x in dd if x in allnames],'external_dependencies':{n:[x for x in dd if x not in allnames] for n,dd in depmap.items()},'warning':'Compiled constant graph; distinct from incomplete semantic source dependency inventory.'})
# DG remains a separately registered source-only delta.
D=R/'theory_line_20261011/round4/deletion_gauge'
assert sha(D/'MANIFEST_v1.json')=='cc345ae19075e8e8c845f87c85827e06365232d5e77f28e7dcafb64d796fc2cf'
for entry in read(D/'MANIFEST_v1.json')['files']:
 assert sha(D/entry['path'])==entry['sha256'] and (D/entry['path']).stat().st_size==entry['bytes']
dg=read(W/'review/dg_registry.json');records=dg['records'];assert len(records)==4 and all(x['status']=='unformalized_source_statement' for x in records)
assert not ({c['id'] for c in records}&set(claims));r['claims'].extend(records)
dump(W/'DG_SOURCE_DELTA.json',{'task':'R04-F09-INTEGRATE-B3-DG01','created_utc':now,'records':records,'proof_credit':0,'manifest':'theory_line_20261011/round4/deletion_gauge/MANIFEST_v1.json','manifest_sha256':'cc345ae19075e8e8c845f87c85827e06365232d5e77f28e7dcafb64d796fc2cf','semantic_denominator_complete':False})
r['source_claim_deltas'].append({'id':'R04-F09-DG-SOURCE-v1','path':'round4/integrate_F09/DG_SOURCE_DELTA.json','sha256':sha(W/'DG_SOURCE_DELTA.json'),'snapshot_utc':now,'source_records_added':4,'source_record_ids':[c['id'] for c in records],'paper_review_not_kernel':True,'source_only_no_completion_credit':True})
r['latest_registered_source_cutoff_utc']=now
r['proof_integration'].update({'updated_utc':now,'source_claim_count':233,'auxiliary_declaration_count':1113,'strict_source_verified':33,'strict_scoped_declarations':1113,'compositional_evidence':'technical/kernel_replay.json'})
for m in r['proof_integration']['mapping_files']:m['sha256']=sha(B/m['path'])
assert sum(c['status']=='kernel_checked_faithful' for c in r['claims'])==33
for x in before['claims']:
 if x['id']!='F09-round4-B3':assert claims[x['id']]==x
assert r['semantic_denominator_complete'] is False
dump(B/'audit/claim_registry.json',r)
# Explicit composition avoids claiming a new full-union fresh VerifyAll result.
def ref(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
composition={'schema_version':2,'updated_utc':now,'mode':'accepted_composition_F06_plus_F07_strict_union_plus_F08_fresh_B3','accepted_modules':65,'accepted_scoped_declarations':1113,'full_union_fresh_VerifyAll_success':False,'new_replay_this_task':False,'assurance':'Fresh replay by the same Lean kernel, not an independent kernel implementation.','baseline':ref(B/'round4/checkpoints/integrated_229_1025_R04_F06_20261013/MANIFEST.json'),'baseline_fresh_replay':ref(B/'round4/checkpoints/integrated_229_1025_R04_F06_20261013/technical/kernel_replay.json'),'strict_union':ref(B/'round4/resume_F07/unified/partial_attempt/MANIFEST.json'),'prior_partial_with_failures':ref(B/'round4/checkpoints/partial_229_1025_B3_strict1113_R04_F07_20261014/MANIFEST.json'),'complete_source_fidelity':ref(F),'fresh_B3':ref(E/'DELTA/MANIFEST.json'),'fresh_B3_receipt':ref(E/'runs/fresh05/RECEIPT.json'),'independent_final_intake':ref(R/'research/continuous_20261012/reviews/F08_ENV03_FINAL_INTAKE.json'),'B3_statement_sha256':c['statement_sha256'],'complete_group':names,'new_theorems':88,'inherited_group_declarations':9,'definitions_not_theorem_credit':29,'prior_F08_seconds_preserved':865.3671103311353,'semantic_denominator_complete':False,'global_research_gate':'not_met','global_full_formal_gate':'not_met'}
dump(B/'technical/kernel_replay.json',composition);dump(B/'technical/accepted_scope_evidence.json',composition);dump(W/'COMPOSITION.json',composition)
scope=read(staged/'build_scope.json');scope.update({'mode':'accepted_compositional_scope_without_active_wrapper_changes','accepted_modules':65,'accepted_declarations':1113,'replay_composition':'technical/kernel_replay.json','active_VerifyAll_wrapper_scope':'unchanged accepted F06 61-module wrapper; staged65-module wrapper is retained as historical strict-build evidence','new_build_this_task':False});scope['explicitly_excluded_in_progress']=[m for m in scope.get('explicitly_excluded_in_progress',[]) if m not in {d['module'] for d in ds}];dump(B/'technical/build_scope.json',scope)
progress=read(B/'round4/audit_progress.json');progress['updated_utc']=now;progress['current_registered_checkpoint'].update({'source_records':233,'fully_verified_original_claims':33,'checked_refutations':1,'unfinished':199,'auxiliary_declarations':1113,'source_deltas':r['source_claim_deltas']});progress['F09_source_registration']={'new_source_records':4,'new_completed_originals':0,'historical_229_after_B3':{'complete':33,'refuted':1,'unfinished':195},'review_file':'round4/integrate_F09/review/dg_registry.json','whole_corpus_complete':False};progress['next_task']='O3 full original finite-step initialized witness, separately scoped; next semantic corpus segment is recorded in F09 corpus continuation proposal. No new proof attempted in F09.';progress['F09_corpus_continuation']=dg.get('corpus_update',dg.get('corpus',{}));dump(B/'round4/audit_progress.json',progress)
coverage=read(B/'round4/corpus_coverage.json');coverage['generated_utc']=now;coverage['F09_source_delta']={'registered_records':4,'source_registration_only':True,'proof_note_fully_read':True,'source_interface_fully_read':True,'historical_whole_file_counts_unchanged':True,'supplementary_review':'round4/integrate_F09/review/dg_registry.json','next_semantic_segment':dg.get('corpus_update',dg.get('corpus',{}))};dump(B/'round4/corpus_coverage.json',coverage)
dump(W/'INTEGRATION_CHECKS.json',{'created_utc':now,'original_229_status_changed_only':['F09-round4-B3'],'other228_original_records_exactly_unchanged_before_paper_mapping':True,'old1025_type_axiom_source_bindings_unchanged':True,'old_auxiliary_count':1025,'accepted_auxiliary_count':1113,'new_definitions_not_counted':29,'counts':{'registered_source_records':233,'complete_originals':33,'checked_refutations':1,'unfinished_registered':199,'old229_unfinished':195,'new_DG_pending':4,'accepted_modules':65,'scoped_declarations':1113},'semantic_denominator_complete':False,'new_build_or_replay':False})
print('Integrated exactly B3 plus four pending DG records:233/33/1/199;65/1113.')
