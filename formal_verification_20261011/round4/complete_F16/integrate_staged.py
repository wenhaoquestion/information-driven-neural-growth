"""Stage four exact CU records, one full CU2 completion, and one semantic include."""
import collections,copy,datetime,gzip,hashlib,json,shutil,subprocess,sys
from pathlib import Path
F=Path(__file__).resolve().parent;B=F.parents[1];R=B.parent;S=F/'staged_canonical'
staged={};changes={};now=datetime.datetime.now(datetime.timezone.utc).isoformat()
def raw(p):return staged.get(p,p.read_bytes())
def read(p):return json.loads(raw(p))
def sha(p):return hashlib.sha256(raw(p)).hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def ref(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def mutate_bytes(rel,b):
 p=B/rel;old=p.read_bytes();q=F/'before'/(rel.replace('/','__')+'.gz')
 assert q.exists() and gzip.decompress(q.read_bytes())==old
 changes[rel]={'path':str(p.relative_to(R)),'before_sha256':hashlib.sha256(old).hexdigest(),'before_bytes':len(old),'before_snapshot':str(q.relative_to(F))}
 staged[p]=b
def mutate(rel,x):mutate_bytes(rel,(json.dumps(x,indent=2,ensure_ascii=False)+'\n').encode())
cdir=R/'research/continuous_20261012';assert read(cdir/'CONTROL.json')['mode']=='active' and not any((cdir/n).exists() for n in ('STOP','STOP.json'))
assert read(F/'FRESH_RESULT.json')['passed'] and read(F/'runs/fresh01/RECEIPT.json')['success']
fid=read(F/'review/FINAL_FIDELITY.json');assert fid['full_component_pass'] and read(F/'review/SEMANTIC_REVIEW.json')['passed']
assert read(F/'review/REGISTRATION_REVIEW.json')['passed']
strict=read(F/'STRICT_AUDIT.json');assert strict['passed']
for d in strict['sources']:assert sha(B/d['path'])==d['sha256']
for d in read(F/'BEFORE.json')['canonical']+read(F/'BEFORE.json')['lean_before']:assert sha(R/d['path'])==d['sha256']
new=read(F/'VERIFIED_THEOREMS.json');defs=read(F/'AUDITED_DEFINITIONS.json');assert len(new)==33 and len(defs)==5
old=read(B/'technical/verified_declarations.json');assert len(old)==1378
verified=old+new;by={x['declaration']:x for x in verified};assert len(by)==1411
group=fid['claims']['F09-round4-CU2']['complete_declaration_group']
assert 'Project.CenteredUtility.cu2' in group and all(n in by for n in group)
deps=read(B/'technical/lean_direct_dependencies.json')+read(F/'DIRECT_DEPENDENCIES.json')
mutate('technical/verified_declarations.json',verified);mutate('technical/lean_direct_dependencies.json',deps)
mutate('technical/declarations.json',read(B/'technical/declarations.json')+[{**d,'statement':None} for d in new])
r=read(B/'audit/claim_registry.json');prior=copy.deepcopy(r['claims']);assert len(prior)==233
incoming=read(F/'registration/CLAIMS.json');r['claims']+=copy.deepcopy(incoming)
c=next(x for x in r['claims'] if x['id']=='F09-round4-CU2');orig=copy.deepcopy(c)
findings=['Complete frozen CU2 supplied-state source bridge: d5/h8/C6, exact artanh biases, all8 active, complete zero optimizer fields and stable-ID metadata, real-state validity.',
 'Every finite real input has the same full logits3q/2 and full predictive distribution across A/B, with unique label0 prediction and same CE on every common labelled batch.',
 'Identical full V and centered squared norm vector2/8/18x6 with unique norm minimumID0, event8 eligibility, and source-valid physical/stable-ID deletion.',
 'Every common nonempty all-label0 evaluation batch has exact mean immediate formulas and strict ID0/ID1 pair reversal; all other IDs have smaller positive effects. No global argmin reversal.',
 'No float64 refinement, source execution, training reachability, controller admission, recovery ordering or new estimator claim. CU1/CU3/CU4 are separately pending.',
 'One scoped fresh VerifyCenteredUtility uses the same pinned Lean kernel and accepted dependencies, without a full-union replay.']
c.update(status='kernel_checked_faithful',blocker=None,lean={'module':['Project.CenteredUtility'],'declaration':group,'compilation_status':'passed','axiom_status':'passed','transitive_axioms':['Classical.choice','Quot.sound','propext'],'evidence':'technical/verified_declarations.json','compositional_replay':'technical/kernel_replay.json'},fidelity={'status':'independently_reviewed_complete_original','reviewer':'F16 independent full CU2 source fidelity review','findings':findings,'evidence':'round4/complete_F16/review/FINAL_FIDELITY.json'},lean_subclaims=['LEAN-'+n for n in group],completion_scope={'source_path':c['canonical_source']['path'],'source_sha256':c['canonical_source']['sha256'],'statement_sha256':c['statement_sha256'],'scope':'Complete CU2 exact source-state counterexample; pairwise only.','full_clause_map':'round4/complete_F16/review/FINAL_FIDELITY.json','independent_original_completion_credit':1})
c['definitions']['status']='actual_state_activation_norm_deletion_and_batch_endpoint_definitions_reviewed';c['definitions']['actual_definition_exports']='round4/complete_F16/AUDITED_DEFINITIONS.json';c['definitions']['source_model_bridge']='round4/complete_F16/review/SOURCE_MODEL_BRIDGE.json'
c['quantifier_order']['status']='reviewed_against_compiled_type';c['dependencies'].update(status='accepted_dependencies_and_full_CU2_bridges_discharged',required_model_bridges_status='all_CU2_supplied_state_clauses_discharged')
c['source_proof']['historical_kernel_status']='pending';c['source_proof']['kernel_status']='complete_original_by_F16_composition'
c['completion_accounting']={'independent_original_completion_credit':1,'historical_registration_relationship_preserved':True,'other_CU_components_closed':False}
for k in ['original_statement','statement_sha256','canonical_source','hypotheses','original_component_relationship']:assert c[k]==orig[k]
assert r['claims'][:233]==prior
for pending in ['F09-round4-CU1','F09-round4-CU3','F09-round4-CU4']:assert next(x for x in r['claims'] if x['id']==pending)['status']=='pending_formalization'
r['source_claim_deltas'].append({'id':'R04-F16-CU-SOURCE-BRIDGE01','path':'round4/complete_F16/registration/CLAIMS.json','sha256':sha(F/'registration/CLAIMS.json'),'frozen_manifest':'round4/complete_F16/registration/MANIFEST.json','snapshot_utc':now,'source_records_added':4,'source_record_ids':[x['id'] for x in incoming],'paper_review_not_kernel':True,'independent_original_completion_eligible_count':1})
r['latest_registered_source_cutoff_utc']=now
mapping=read(B/'proof_notes/round4_mapping.json');reviews=read(B/'audit/declaration_fidelity_reviews.json')
reviews['modules']['Project.CenteredUtility']={'status':'independent_scoped_statement_review_passed','reviewer':'F16 independent source/model review','source_sha256':new[0]['source_sha256'],'declarations':[d['declaration'] for d in new],'findings':findings,'round4_review':'round4/complete_F16/review/FINAL_FIDELITY.json','accepted_replay':'round4/complete_F16/runs/fresh01/RECEIPT.json'}
for d in new:
 m={'declaration':d['declaration'],'module':d['module'],'lean_source':str((B/d['source']).relative_to(R)),'lean_line':d['line'],'lean_source_sha256':d['source_sha256'],'statement':d['statement'],'compiled_declaration_type':d['statement'],'original_parent_id':c['id'],'source':c['canonical_source']['path'],'source_line':16,'source_sha256':c['canonical_source']['sha256'],'source_anchor':'CU2','scoped_claim':'Exact exported supporting declaration for complete CU2; only the full group receives one original completion.','scoped_status':'strict_build_actual_type_axiom_and_independent_fidelity_passed','parent_status':'complete_original_CU2','full_clause_map':'round4/complete_F16/review/FINAL_FIDELITY.json','authoritative_local_evidence':'round4/complete_F16/VERIFIED_THEOREMS.json'}
 mapping['declarations'].append(m);r['auxiliary_declarations'].append({'id':'LEAN-'+d['declaration'],'declaration':d['declaration'],'module':d['module'],'record_class':'auxiliary_proof_declaration','source_parent_id':c['id'],'proved_scope':m['scoped_claim'],'scope_is_not_parent_completion':True,'status':'kernel_checked_faithful_scoped_declaration','lean_source':m['lean_source'],'lean_sha256':d['source_sha256'],'statement':d['statement'],'compiled_declaration_type':d['statement'],'axioms':d['axioms'],'kernel_evidence':d,'fidelity':reviews['modules'][d['module']],'mapping_source':m,'lean_direct_dependencies':next(x['dependencies'] for x in deps if x['declaration']==d['declaration'])})
mapping['generated_utc']=now;mapping['evidence'].append({'path':'round4/complete_F16/VERIFIED_THEOREMS.json','sha256':sha(F/'VERIFIED_THEOREMS.json'),'public_proof_declarations_added':33,'definitions_excluded':5,'new_original_completion_credit':1})
reviews.setdefault('complete_source_groups',{})[c['id']]=group;reviews.setdefault('complete_source_metadata',{})[c['id']]={'findings':findings,'statement_sha256':c['statement_sha256'],'independent_original_completion_credit':1,'independent_review':ref(F/'review/FINAL_FIDELITY.json')}
reviews.setdefault('source_group_findings',{})[c['id']]=findings
mutate('proof_notes/round4_mapping.json',mapping);mutate('audit/declaration_fidelity_reviews.json',reviews)
depmap={d['declaration']:d['dependencies'] for d in deps};allnames=set(by)
mutate('audit/lean_proof_dependency_graph.json',{'status':'compiler_extracted_direct_constants','nodes':sorted(allnames),'edges':[{'from':x,'to':n} for n,dd in depmap.items() for x in dd if x in allnames and n in allnames],'external_dependencies':{n:[x for x in dd if x not in allnames] for n,dd in depmap.items() if n in allnames},'warning':'Compiled constant graph; definitions separate and no semantic completeness implied.'})
r['proof_integration'].update(updated_utc=now,source_claim_count=237,auxiliary_declaration_count=1411,strict_source_verified=38,strict_scoped_declarations=1411,complete_nonindependent_components=1,compositional_evidence='technical/kernel_replay.json')
for x in r['proof_integration']['mapping_files']:x['sha256']=sha(B/x['path'])
assert collections.Counter(x['status'] for x in r['claims'])['kernel_checked_faithful']==38
mutate('audit/claim_registry.json',r)
composition={'schema_version':3,'updated_utc':now,'mode':'accepted_F15_plus_F16_full_CU2_source_bridge','accepted_modules':81,'accepted_scoped_declarations':1411,'full_union_fresh_VerifyAll_success':False,'same_pinned_Lean_kernel':True,'independent_kernel_implementation':False,'prior_accepted_composition':ref(B/'round4/complete_F15/COMPOSITION.json'),'prior_accepted_checkpoint':ref(B/'round4/complete_F15/DELTA/MANIFEST.json'),'strict_changed_scope':ref(F/'STRICT_AUDIT.json'),'actual_exports':ref(F/'ACTUAL_DECLARATIONS.json'),'complete_source_fidelity':ref(F/'review/FINAL_FIDELITY.json'),'fresh_CU2_receipt':ref(F/'runs/fresh01/RECEIPT.json'),'runtime_bindings':ref(F/'RUNTIME_BINDINGS.json'),'fresh_post_identity_guard':ref(F/'guards/after_fresh.json'),'new_complete_original':'F09-round4-CU2','statement_sha256':c['statement_sha256'],'complete_group':group,'new_theorems':33,'definitions_not_theorem_credit':5,'new_independent_original_completions':1,'new_source_records':4,'counts':[237,38,1,198],'partition':[237,38,1,1,197],'counting_note':'237=38 independent originals +1 checked refutation +1 closed nonindependent DG4 component +197 other unresolved. Legacy remainder198 includes DG4. CU1/CU3/CU4 remain pending.','historical_costs_and_F13_unknown_exit_preserved':True,'semantic_denominator_complete':False,'global_research_gate':'not_met','global_full_formal_gate':'not_met','coordinator_intake':'pending','owner_complete_only':True}
write(F/'COMPOSITION.json',composition);mutate('technical/kernel_replay.json',composition);mutate('technical/accepted_scope_evidence.json',composition)
scope=read(B/'technical/build_scope.json');scope.update(mode='accepted_composition_with_F16_CU2',accepted_modules=81,accepted_declarations=1411,new_build_this_task=True,replay_composition='technical/kernel_replay.json',changed_scope_strict='round4/complete_F16/STRICT_AUDIT.json',new_scoped_wrapper='lean/VerifyCenteredUtility.lean');scope['included_modules']+=['Project.CenteredUtility'];assert len(set(scope['included_modules']))==81;mutate('technical/build_scope.json',scope)
ind=read(B/'round4/independent_fidelity_reviews.json');ind['F16_CU2']={'source_id':c['id'],'independent_review':ref(F/'review/FINAL_FIDELITY.json'),'composition':ref(F/'COMPOSITION.json'),'new_complete_originals':1,'new_source_records':4,'other_CU_components_pending':True};mutate('round4/independent_fidelity_reviews.json',ind)
sem=read(F/'semantic/STAGED_MANUAL_SOURCES.json');assert sem['proposed_added_full_reads']=={'groups':1,'paths':1,'lines':49}
manual=read(B/'round4/manual_semantic_reviews.json');oldmanual=copy.deepcopy(manual['sources']);assert len(oldmanual)==105 and sha(B/'round4/manual_semantic_reviews.json')==sem['historical_baseline']['manual_sha256']
manual['sources']+=sem['sources'];manual['next_priority_paths']=sem['live_priority_replacement']['new_paths'];manual['next_task']='Read the explicit next frozen include boundary; full numerical arrays/reproduction evidence, OP1–OP4 dependencies and global dedup remain pending.'
tranche={'manifest':ref(F/'semantic/MANIFEST.json'),'historical_baseline':sem['historical_baseline'],'added':sem['proposed_added_full_reads'],'totals':sem['proposed_totals_after_intake'],'line_ledger':ref(F/'SOURCE_READ_LEDGER.json'),'no_source_or_proof_credit':True}
manual['F16_semantic_tranche']=tranche;assert manual['sources'][:105]==oldmanual;mutate('round4/manual_semantic_reviews.json',manual)
inv=read(B/'round4/source_semantic_inventory.json');oldinv=copy.deepcopy(inv['sources']);graph=read(B/'round4/source_dependency_graph.json');segments=[]
for s in sem['sources']:
 assert sha(R/s['path'])==s['sha256'];parts=(R/s['path']).read_bytes().splitlines(keepends=True);assert len(parts)==s['line_count'];copies=[x['path'] for x in s['exact_byte_paths']]
 for p in copies:assert sha(R/p)==s['sha256']
 si=copy.deepcopy(s)
 for seg in si['segments']:
  lo,hi=seg['lines'];b=b''.join(parts[lo-1:hi]);assert b.decode()==seg['original_passage'] and hashlib.sha256(b).hexdigest()==seg['passage_sha256']
  seg.update(source={'path':s['path'],'sha256':s['sha256'],'frozen_path':'audit/frozen_sources/'+s['path'],'line_start':lo,'line_end':hi},exact_byte_occurrences=copies,review_status='source_passage_and_context_read_not_kernel_proof',formal_status='not_reviewed_against_lean',lean_mapping=[],paper_mapping=[],lean_disposition='Computational-check source/provenance intake only; no theorem credit.',paper_disposition='Paper unchanged; saved summaries do not certify execution.')
  segments.append(seg)
  for dep in seg['dependencies']:graph['edges'].append({'dependent':seg['id'],'prerequisite':dep,'relation':'source_provenance_or_parent_context','source':seg['source']})
 inv['sources'].append(si)
assert inv['sources'][:105]==oldinv
inv['staged_obligations']+=segments;inv['staged_counts']=dict(collections.Counter(s['classification'] for s in inv['staged_obligations']));inv['next_priority_paths']=manual['next_priority_paths'];inv['next_unprocessed_segment']=sem['live_priority_replacement']['next_precise_unread_boundary'];inv['current_registered_overlay'].update(generated_utc=now,records=237,complete_originals=38,unfinished=198,complete_nonindependent_components=1,other_unresolved_records=197,scope=composition['counting_note']);inv['F16_semantic_tranche']=tranche;mutate('round4/source_semantic_inventory.json',inv)
graph['F16_semantic_tranche']={'new_segments':len(segments),'source_record_credit':0,'proof_credit':0,'review':ref(F/'review/SEMANTIC_REVIEW.json')};mutate('round4/source_dependency_graph.json',graph)
coverage=read(B/'round4/corpus_coverage.json');matches=[]
for g in coverage['frozen_groups']:
 if g['sha256']==sem['sources'][0]['sha256']:
  assert g['status']=='pending_individual_pass';g.update(status='full_file_inventory_pass',reviewed_path=sem['sources'][0]['path'],review_manifest='round4/complete_F16/semantic/MANIFEST.json');matches.append(g['sha256'])
assert len(matches)==1;coverage['generated_utc']=now;coverage['F16_semantic_tranche']=tranche;mutate('round4/corpus_coverage.json',coverage)
progress=read(B/'round4/audit_progress.json');progress['updated_utc']=now;progress['current_registered_checkpoint'].update(source_records=237,fully_verified_original_claims=38,checked_refutations=1,unfinished=198,auxiliary_declarations=1411,complete_nonindependent_components=1,other_unresolved_records=197,counting_note=composition['counting_note']);progress.update(frozen_groups_fully_read_in_round4=106,frozen_path_copies_covered_in_round4=152,frozen_source_lines_read_in_round4=24420,pending_frozen_exact_byte_groups=34,next_unresolved_sources=[inv['next_unprocessed_segment']],next_task=manual['next_task'],staged_obligations=inv['staged_counts']);progress['F16_completion']={'original':'F09-round4-CU2','new_original_credit':1,'new_theorems':33,'composition':'technical/kernel_replay.json','semantic_manifest':'round4/complete_F16/semantic/MANIFEST.json'};mutate('round4/audit_progress.json',progress)
write(F/'INTEGRATION_CHECKS.json',{'old233_records_unchanged':True,'four_new_exact_full_source_records':True,'old1378_exports_unchanged':True,'partition':[237,38,1,1,197],'legacy_remainder':198,'new_theorems':33,'new_original_credit':1,'scope':[81,1411],'old105_manual_and_inventory_objects_unchanged':True,'semantic_totals':[106,152,24420],'conservative_source_read_lines':read(F/'SOURCE_READ_LEDGER.json')['conservative_tranche_total'],'both_global_gates':'not_met'})
# Render all views inside staging, so every canonical byte is reviewed before application.
for p,b in staged.items():q=S/p.relative_to(B);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
required=['scripts/registry_render.py','audit/discovery_summary.json','checkpoints/accepted_20261011/audit/claim_registry.json']
required+=['audit/'+r['source_snapshot_deltas'][-1]]+[x['path'] for x in r.get('source_clarification_deltas',[])]
for rel in required:
 q=S/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(B/rel,q)
subprocess.run([sys.executable,str(S/'scripts/registry_render.py')],cwd=R,check=True)
for rel in ['audit/DASHBOARD.md','audit/CLAIM_REGISTRY.md','audit/dependency_graph.json','audit/dependency_graph.dot','audit/UNFINISHED_IDS.txt']:mutate_bytes(rel,(S/rel).read_bytes())
runtime=read(F/'RUNTIME_BINDINGS.json');fresh=read(F/'runs/fresh01/RECEIPT.json')
shared=f'''The live registry contains237 source records:38 complete independent originals,1 checked refutation,1 closed non-independent DG4 component and197 other unresolved records. The historical accounting remainder198 includes DG4; UNFINISHED_IDS lists197. Four exact full CU records are newly registered, but only CU2 receives one independent completion. CU1/CU3/CU4 remain pending; CU4 is not implied by CU2.

F16 proves the full frozen CU2 supplied-state counterexample for d5/h8/C6. Both states have the same complete output weights, centered norm vector, predictions and optimizer metadata; all8 units are active on every input. Exact artanh biases realize the source activation tables. On every common nonempty all-label0 batch, IDs0/1 have strictly reversed immediate CE harm order. IDs2–7 have smaller positive harm than both, so this is pairwise reversal only. No global minimum reversal, recovery, float64 refinement, training reachability or controller admission is claimed.

The accepted composition has81 mathematical modules and1411 authored theorem declarations. F16 adds33 theorems and5 definitions; definitions have no theorem credit. Strict actual type/axiom/dependency extraction, independent full-source review and one scoped fresh VerifyCenteredUtility passed. Fresh elapsed{fresh['elapsed_seconds_including_cleanup']}seconds with exit0, reaping and known absent process group. It uses the same pinned Lean kernel, with{runtime['serialized_imported_modules']} imports and{len(runtime['identities'])} bound files guarded before/after. No dependency rebuild or full-union VerifyAll replay was performed. Both global gates remain not_met; this is owner completion pending coordinator acceptance.

Semantic intake adds one complete49-line computational-check include,10segments and12dependency edges. Coverage is106 groups/152 paths/24420 lines, with34 frozen groups and809 indexed unfrozen files still pending. The combined new source-read union is620/1000 lines. Saved summaries and source hashes were inspected without executing the scientific programs. Full raw arrays, reproduction/precision evidence, OP1–OP4 dependencies and global dedup remain pending. The next entirely unread include is phase9/research_20261007/manuscript/coordinate_experiment.tex:1–61.

All233 previous source records,1378 previous exports,80 previous mathematical sources,105 previous semantic source objects, and the167-page manuscript/PDF are preserved. F16 failed development/timeout receipts remain in the package. F13's historical unknown fresh exit/reap and1769.512128876002-second charge, and all other prior budgets/packages, are unchanged. The complete1800-second F16 allocation is conservatively charged, including its single900-second fresh reservation and120-second finalization reserve; no budget is reused or refunded.
'''
mutate_bytes('README_ZH.md',('# Research paper and partial formal proof archive\n\n'+shared+'\n[Research paper](output/unified_research_paper.pdf) · [Coverage dashboard](audit/DASHBOARD.md) · [F16 manifest](round4/complete_F16/DELTA/MANIFEST.json)\n').encode())
mutate_bytes('REPRODUCE.md',('# Inspect the accepted composition\n\n'+shared+'\nInspect technical/kernel_replay.json, actual exports and the F16 fidelity review. Historical scripts and consumed admissions do not authorize reruns. Prior packages retain their original path/hash conventions; snapshot paths resolve relative to the owning manifest. Static native load-command strings are not a full dynamic-image certificate.\n').encode())
s=(B/'technical/ASSURANCE.md').read_text();start=s.index('## Current composition');end=s.index('## Evidence and reproducibility');mutate_bytes('technical/ASSURANCE.md',(s[:start]+'## Current composition: F16 owner complete, coordinator intake pending\n\n'+shared+'\n'+s[end:]).encode())
for rel,x in changes.items():x.update(after_sha256=sha(B/rel),after_bytes=len(raw(B/rel)))
write(F/'CANONICAL_DELTA.json',{'files':list(changes.values()),'paper_changed':False,'old_source_records_changed_only':[],'new_source_records':4,'independent_original_credit':1,'all_views_staged_before_review':True})
for p,b in staged.items():q=S/p.relative_to(B);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
print('Staged237=38+1+1+197;81/1411; semantic106/152/24420; all prior records unchanged.')
