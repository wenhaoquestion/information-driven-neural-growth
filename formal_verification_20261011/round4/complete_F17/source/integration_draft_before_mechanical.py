"""Stage five IC source records, complete nonindependent CU1, and one semantic include."""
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
new=read(F/'VERIFIED_THEOREMS.json');defs=read(F/'AUDITED_DEFINITIONS.json');assert len(new)==27 and len(defs)==3
old=read(B/'technical/verified_declarations.json');assert len(old)==1411
verified=old+new;by={x['declaration']:x for x in verified};assert len(by)==1438
group=fid['claims']['F09-round4-CU1']['complete_declaration_group']
assert 'Project.CeDeletionIdentity.cu1' in group and all(n in by for n in group)
deps=read(B/'technical/lean_direct_dependencies.json')+read(F/'DIRECT_DEPENDENCIES.json')
mutate('technical/verified_declarations.json',verified);mutate('technical/lean_direct_dependencies.json',deps)
mutate('technical/declarations.json',read(B/'technical/declarations.json')+[{**d,'statement':None} for d in new])
r=read(B/'audit/claim_registry.json');prior=copy.deepcopy(r['claims']);assert len(prior)==237
incoming=read(F/'registration/CLAIMS.json');r['claims']+=copy.deepcopy(incoming)
c=next(x for x in r['claims'] if x['id']=='F09-round4-CU1');orig=copy.deepcopy(c)
findings=['Complete CU1 for every finite nonempty class type, including singleton classes, arbitrary real logits, true label, signed activation/outgoing row and contribution; positive normalizers and exact softmax logsumexp factorization.', 'Generic raw-versus-centered deletion gives equal predictive distributions and CE; logit and contribution translations preserve the exact identity.', 'Actual six-class source bridge derives tanh/affine logits and survivor sum, slices whole coordinate states and stable IDs, preserves global/output fields, and proves arbitrary-label row and nonempty-batch mean immediate identities.', 'No binary64 refinement, scientific execution, optimizer recovery, controller adoption or estimator-efficiency conclusion. CU3/CU4 and all five new IC records remain pending.', 'One new closed nonindependent CU1 component, zero independent-original completion credit. CU2 current registration fields were repaired in a separate reviewed metadata-only delta.']
c.update(status='kernel_checked_faithful_component',blocker=None,lean={'module':['Project.CeDeletionIdentity'],'declaration':group,'compilation_status':'passed','axiom_status':'passed','transitive_axioms':['Classical.choice','Quot.sound','propext'],'evidence':'technical/verified_declarations.json','compositional_replay':'technical/kernel_replay.json'},fidelity={'status':'independently_reviewed_complete_nonindependent_component','reviewer':'F17 independent full generic-C CU1 source fidelity review','findings':findings,'evidence':'round4/complete_F17/review/FINAL_FIDELITY.json'},lean_subclaims=['LEAN-'+n for n in group],completion_scope={'source_path':c['canonical_source']['path'],'source_sha256':c['canonical_source']['sha256'],'statement_sha256':c['statement_sha256'],'scope':'Complete CU1 generic identity and actual source deletion/mean bridge; zero independent original credit.','full_clause_map':'round4/complete_F17/review/FINAL_FIDELITY.json','independent_original_completion_credit':0})
c['definitions']['status']='actual_state_activation_norm_deletion_and_batch_endpoint_definitions_reviewed';c['definitions']['actual_definition_exports']='round4/complete_F17/AUDITED_DEFINITIONS.json';c['definitions']['source_model_bridge']='round4/complete_F17/review/SOURCE_MODEL_BRIDGE.json'
c['quantifier_order']['status']='reviewed_against_compiled_type';c['dependencies'].update(status='accepted_dependencies_and_full_CU2_bridges_discharged',required_model_bridges_status='all_CU1_generic_and_source_model_clauses_discharged')
c['source_proof']['historical_kernel_status']='pending';c['source_proof']['kernel_status']='complete_nonindependent_component_by_F17_composition'
c['component_accounting']={'component_closed':True,'independent_original_completion_credit':0,'current_relationship_pending_false':True,'historical_pending_record':'round4/complete_F17/ORIGINAL_RECORD.json'}
c['original_component_relationship']['pending']=False
assert not c['original_component_relationship']['independent_original_completion_eligible'] and c['original_component_relationship']['independent_original_completion_credit']==0
for k in ['original_statement','statement_sha256','canonical_source','hypotheses']:assert c[k]==orig[k]
assert {k:v for k,v in c['original_component_relationship'].items() if k!='pending'}=={k:v for k,v in orig['original_component_relationship'].items() if k!='pending'}
for a,z in zip(prior,r['claims'][:237]):
 if a['id']!='F09-round4-CU1':assert a==z
cu2=next(x for x in r['claims'] if x['id']=='F09-round4-CU2');assert cu2['original_component_relationship']['independent_original_completion_credit']==1 and not cu2['original_component_relationship']['pending']
for pending in [x['id'] for x in incoming]+['F09-round4-CU3','F09-round4-CU4']:assert next(x for x in r['claims'] if x['id']==pending)['status']=='pending_formalization'
r['source_claim_deltas'].append({'id':'R04-F17-CU1-AND-REGISTRY01','path':'round4/complete_F17/registration/CLAIMS.json','sha256':sha(F/'registration/CLAIMS.json'),'frozen_manifest':'round4/complete_F17/registration/MANIFEST.json','snapshot_utc':now,'source_records_added':5,'source_record_ids':[x['id'] for x in incoming],'paper_review_not_kernel':True,'independent_original_completion_eligible_count':1})
r['latest_registered_source_cutoff_utc']=now
mapping=read(B/'proof_notes/round4_mapping.json');reviews=read(B/'audit/declaration_fidelity_reviews.json')
reviews['modules']['Project.CeDeletionIdentity']={'status':'independent_scoped_statement_review_passed','reviewer':'F17 independent source/model review','source_sha256':new[0]['source_sha256'],'declarations':[d['declaration'] for d in new],'findings':findings,'round4_review':'round4/complete_F17/review/FINAL_FIDELITY.json','accepted_replay':'round4/complete_F17/runs/fresh01/RECEIPT.json'}
for d in new:
 m={'declaration':d['declaration'],'module':d['module'],'lean_source':str((B/d['source']).relative_to(R)),'lean_line':d['line'],'lean_source_sha256':d['source_sha256'],'statement':d['statement'],'compiled_declaration_type':d['statement'],'original_parent_id':c['id'],'source':c['canonical_source']['path'],'source_line':5,'source_sha256':c['canonical_source']['sha256'],'source_anchor':'CU1','scoped_claim':'Exact exported supporting declaration for complete nonindependent CU1; no original completion credit.','scoped_status':'strict_build_actual_type_axiom_and_independent_fidelity_passed','parent_status':'complete_nonindependent_component_CU1','full_clause_map':'round4/complete_F17/review/FINAL_FIDELITY.json','authoritative_local_evidence':'round4/complete_F17/VERIFIED_THEOREMS.json'}
 mapping['declarations'].append(m);r['auxiliary_declarations'].append({'id':'LEAN-'+d['declaration'],'declaration':d['declaration'],'module':d['module'],'record_class':'auxiliary_proof_declaration','source_parent_id':c['id'],'proved_scope':m['scoped_claim'],'scope_is_not_parent_completion':True,'status':'kernel_checked_faithful_scoped_declaration','lean_source':m['lean_source'],'lean_sha256':d['source_sha256'],'statement':d['statement'],'compiled_declaration_type':d['statement'],'axioms':d['axioms'],'kernel_evidence':d,'fidelity':reviews['modules'][d['module']],'mapping_source':m,'lean_direct_dependencies':next(x['dependencies'] for x in deps if x['declaration']==d['declaration'])})
mapping['generated_utc']=now;mapping['evidence'].append({'path':'round4/complete_F17/VERIFIED_THEOREMS.json','sha256':sha(F/'VERIFIED_THEOREMS.json'),'public_proof_declarations_added':27,'definitions_excluded':3,'new_original_completion_credit':0})
reviews.setdefault('complete_component_groups',{})[c['id']]=group;reviews.setdefault('component_group_metadata',{})[c['id']]={'findings':findings,'statement_sha256':c['statement_sha256'],'independent_original_completion_credit':0,'independent_review':ref(F/'review/FINAL_FIDELITY.json')}
mutate('proof_notes/round4_mapping.json',mapping);mutate('audit/declaration_fidelity_reviews.json',reviews)
depmap={d['declaration']:d['dependencies'] for d in deps};allnames=set(by)
mutate('audit/lean_proof_dependency_graph.json',{'status':'compiler_extracted_direct_constants','nodes':sorted(allnames),'edges':[{'from':x,'to':n} for n,dd in depmap.items() for x in dd if x in allnames and n in allnames],'external_dependencies':{n:[x for x in dd if x not in allnames] for n,dd in depmap.items() if n in allnames},'warning':'Compiled constant graph; definitions separate and no semantic completeness implied.'})
r['proof_integration'].update(updated_utc=now,source_claim_count=242,auxiliary_declaration_count=1438,strict_source_verified=38,strict_scoped_declarations=1438,complete_nonindependent_components=2,compositional_evidence='technical/kernel_replay.json')
for x in r['proof_integration']['mapping_files']:x['sha256']=sha(B/x['path'])
assert collections.Counter(x['status'] for x in r['claims'])['kernel_checked_faithful']==38
mutate('audit/claim_registry.json',r)
composition={'schema_version':3,'updated_utc':now,'mode':'accepted_F16_plus_F17_metadata_repair_and_full_CU1_component','accepted_modules':82,'accepted_scoped_declarations':1438,'full_union_fresh_VerifyAll_success':False,'same_pinned_Lean_kernel':True,'independent_kernel_implementation':False,'prior_accepted_composition':ref(B/'round4/complete_F16/COMPOSITION.json'),'prior_accepted_checkpoint':ref(B/'round4/complete_F16/DELTA/MANIFEST.json'),'metadata_only_repair':ref(F/'metadata_repair/MANIFEST.json'),'metadata_repair_receipt':ref(F/'metadata_repair/APPLICATION_RECEIPT.json'),'strict_changed_scope':ref(F/'STRICT_AUDIT.json'),'actual_exports':ref(F/'ACTUAL_DECLARATIONS.json'),'complete_component_fidelity':ref(F/'review/FINAL_FIDELITY.json'),'fresh_CU1_receipt':ref(F/'runs/fresh01/RECEIPT.json'),'runtime_bindings':ref(F/'RUNTIME_BINDINGS.json'),'fresh_post_identity_guard':ref(F/'guards/after_fresh.json'),'new_complete_component':'F09-round4-CU1','statement_sha256':c['statement_sha256'],'complete_group':group,'new_theorems':27,'definitions_not_theorem_credit':3,'new_independent_original_completions':0,'new_source_records':5,'counts':[242,38,1,203],'partition':[242,38,1,2,201],'counting_note':'242=38 complete independent originals +1 checked refutation +2 closed nonindependent components(CU1,DG4) +201 other unresolved. Legacy remainder203 includes both components. CU3/CU4 and all5 IC records remain pending.','historical_costs_and_F13_unknown_exit_preserved':True,'semantic_denominator_complete':False,'global_research_gate':'not_met','global_full_formal_gate':'not_met','coordinator_intake':'pending','owner_complete_only':True}
write(F/'COMPOSITION.json',composition);mutate('technical/kernel_replay.json',composition);mutate('technical/accepted_scope_evidence.json',composition)
scope=read(B/'technical/build_scope.json');scope.update(mode='accepted_composition_with_F17_CU1',accepted_modules=82,accepted_declarations=1438,new_build_this_task=True,replay_composition='technical/kernel_replay.json',changed_scope_strict='round4/complete_F17/STRICT_AUDIT.json',new_scoped_wrapper='lean/VerifyCeDeletionIdentity.lean');scope['included_modules']+=['Project.CeDeletionIdentity'];assert len(set(scope['included_modules']))==82;mutate('technical/build_scope.json',scope)
ind=read(B/'round4/independent_fidelity_reviews.json');ind['F17_CU1']={'source_id':c['id'],'independent_review':ref(F/'review/FINAL_FIDELITY.json'),'composition':ref(F/'COMPOSITION.json'),'new_complete_originals':0,'new_component_closures':1,'new_source_records':5,'CU3_CU4_and_IC_pending':True};mutate('round4/independent_fidelity_reviews.json',ind)
sem=read(F/'semantic/STAGED_MANUAL_SOURCES.json');assert sem['proposed_added_full_reads']=={'groups':1,'paths':1,'lines':61}
manual=read(B/'round4/manual_semantic_reviews.json');oldmanual=copy.deepcopy(manual['sources']);assert len(oldmanual)==106 and sha(B/'round4/manual_semantic_reviews.json')==sem['historical_baseline']['manual_sha256']
manual['sources']+=sem['sources'];manual['next_priority_paths']=sem['live_priority_replacement']['new_paths'];manual['next_task']='Read the explicit next frozen include boundary; full numerical arrays/reproduction evidence, OP1–OP4 dependencies and global dedup remain pending.'
tranche={'manifest':ref(F/'semantic/MANIFEST.json'),'historical_baseline':sem['historical_baseline'],'added':sem['proposed_added_full_reads'],'totals':sem['proposed_totals_after_intake'],'line_ledger':ref(F/'SOURCE_READ_LEDGER.json'),'no_source_or_proof_credit':True}
manual['F17_semantic_tranche']=tranche;assert manual['sources'][:106]==oldmanual;mutate('round4/manual_semantic_reviews.json',manual)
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
assert inv['sources'][:106]==oldinv
inv['staged_obligations']+=segments;inv['staged_counts']=dict(collections.Counter(s['classification'] for s in inv['staged_obligations']));inv['next_priority_paths']=manual['next_priority_paths'];inv['next_unprocessed_segment']=sem['live_priority_replacement']['next_precise_unread_boundary'];inv['current_registered_overlay'].update(generated_utc=now,records=242,complete_originals=38,unfinished=203,complete_nonindependent_components=2,other_unresolved_records=201,scope=composition['counting_note']);inv['F17_semantic_tranche']=tranche;mutate('round4/source_semantic_inventory.json',inv)
graph['F17_semantic_tranche']={'new_segments':len(segments),'source_record_credit':0,'proof_credit':0,'review':ref(F/'review/SEMANTIC_REVIEW.json')};mutate('round4/source_dependency_graph.json',graph)
coverage=read(B/'round4/corpus_coverage.json');matches=[]
for g in coverage['frozen_groups']:
 if g['sha256']==sem['sources'][0]['sha256']:
  assert g['status']=='pending_individual_pass';g.update(status='full_file_inventory_pass',reviewed_path=sem['sources'][0]['path'],review_manifest='round4/complete_F17/semantic/MANIFEST.json');matches.append(g['sha256'])
assert len(matches)==1;coverage['generated_utc']=now;coverage['F17_semantic_tranche']=tranche;mutate('round4/corpus_coverage.json',coverage)
progress=read(B/'round4/audit_progress.json');progress['updated_utc']=now;progress['current_registered_checkpoint'].update(source_records=242,fully_verified_original_claims=38,checked_refutations=1,unfinished=203,auxiliary_declarations=1438,complete_nonindependent_components=2,other_unresolved_records=201,counting_note=composition['counting_note']);progress.update(frozen_groups_fully_read_in_round4=107,frozen_path_copies_covered_in_round4=153,frozen_source_lines_read_in_round4=24481,pending_frozen_exact_byte_groups=33,next_unresolved_sources=[inv['next_unprocessed_segment']],next_task=manual['next_task'],staged_obligations=inv['staged_counts']);progress['F17_completion']={'component':'F09-round4-CU1','new_original_credit':0,'new_component_closures':1,'new_theorems':27,'composition':'technical/kernel_replay.json','semantic_manifest':'round4/complete_F17/semantic/MANIFEST.json'};mutate('round4/audit_progress.json',progress)
write(F/'INTEGRATION_CHECKS.json',{'old236_non_CU1_records_unchanged_after_metadata_repair':True,'CU2_current_credit_and_pending_fixed':True,'five_new_exact_full_pending_IC_source_records':True,'old1411_exports_unchanged':True,'partition':[242,38,1,2,201],'legacy_remainder':203,'new_theorems':27,'new_original_credit':0,'new_component_closures':1,'scope':[82,1438],'old106_manual_and_inventory_objects_unchanged':True,'semantic_totals':[107,153,24481],'conservative_source_read_lines':read(F/'SOURCE_READ_LEDGER.json')['conservative_tranche_total'],'both_global_gates':'not_met'})
# Render all views inside staging, so every canonical byte is reviewed before application.
for p,b in staged.items():q=S/p.relative_to(B);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
required=['scripts/registry_render.py','audit/discovery_summary.json','checkpoints/accepted_20261011/audit/claim_registry.json']
required+=['audit/'+r['source_snapshot_deltas'][-1]]+[x['path'] for x in r.get('source_clarification_deltas',[])]
for rel in required:
 q=S/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(B/rel,q)
subprocess.run([sys.executable,str(S/'scripts/registry_render.py')],cwd=R,check=True)
for rel in ['audit/DASHBOARD.md','audit/CLAIM_REGISTRY.md','audit/dependency_graph.json','audit/dependency_graph.dot','audit/UNFINISHED_IDS.txt']:mutate_bytes(rel,(S/rel).read_bytes())
runtime=read(F/'RUNTIME_BINDINGS.json');fresh=read(F/'runs/fresh01/RECEIPT.json')
shared=f'''The live registry contains242 source records:38 complete independent originals,1 checked refutation,2 closed nonindependent components(CU1,DG4), and201 other unresolved records. The legacy remainder203 includes both components; UNFINISHED_IDS lists201. Five complete IC supplier/example/cost records are newly registered and all remain pending, with no completion credit. Only IC1 is eligible for at most one future independent supplier completion. CU3/CU4 remain pending.

F17 first repaired the accepted CU2 current metadata to credit1/pendingfalse through a separate independently reviewed metadata-only delta; this added no proof credit and used no Lean/fresh. The historical F16 finding and contradictory snapshot remain intact. The subsequent canonical delta is explicitly based on that post-repair registry.

F17 closes CU1 as a nonindependent component: generic finite nonempty C including C=1, arbitrary real logits/labels/signed contributions, positive normalizers and exact CE logsumexp identity. Raw and centered physical deletion give the same probabilities/CE. The actual six-class tanh/affine source bridge derives survivor logits, complete state/ID slicing and arbitrary-label nonempty-batch row/mean immediate identities. No optimizer recovery, float64 refinement, scientific execution, controller admission or estimator-efficiency claim follows. CU1 current relationship.pending is false, independent eligibility remains false and credit remains0.

The composition has82 mathematical modules and1438 authored theorem declarations. This task adds27 theorems and3 definitions, with no theorem credit for definitions. Strict type/axiom/dependency exports, independent full-source fidelity and one scoped fresh VerifyCeDeletionIdentity passed. Fresh elapsed{fresh['elapsed_seconds_including_cleanup']}seconds with exit0,reaping and an absent process group. The same pinned Lean kernel imported{runtime['serialized_imported_modules']} modules with{len(runtime['identities'])} file identities guarded before/after; no dependency rebuild or full-union VerifyAll replay occurred. Both global gates remain not_met and coordinator intake is pending.

Semantic coverage adds one complete61-line coordinate experiment include,12segments and21dependency edges, reaching107groups/153paths/24481lines. All106 prior source objects remain exact. The full new reading union is991/1000lines. Source/small saved-result checks passed without rerunning scientific code; historical96-node raw results, figure renderer/pixels and execution/precision certification remain unresolved.33 frozen groups and809 indexed unfrozen files remain pending. Next is phase9/research_20261007/research/adversarial/coordinate_obstructions.tex:1-40 of214lines, a partial unread entry window rather than full-file coverage.

All1411 prior exports,81 prior mathematical sources, and the167-page manuscript/PDF are unchanged. PriorF13 unknown fresh exit/reap and1769.512128876002-second charge, and allF14-F16 frozen evidence and budgets, are preserved. The full1800-second F17 allocation is conservatively charged, including one900-second fresh reservation and120-second finalization reserve, without old-balance reuse or refunds.
'''
mutate_bytes('README_ZH.md',('# Research paper and partial formal proof archive\n\n'+shared+'\n[Research paper](output/unified_research_paper.pdf) · [Coverage dashboard](audit/DASHBOARD.md) · [F17 manifest](round4/complete_F17/DELTA/MANIFEST.json)\n').encode())
mutate_bytes('REPRODUCE.md',('# Inspect the accepted composition\n\n'+shared+'\nInspect technical/kernel_replay.json, actual exports and the F17 fidelity review. Historical scripts and consumed admissions do not authorize reruns. Prior packages retain their original path/hash conventions; snapshot paths resolve relative to the owning manifest. Static native load-command strings are not a full dynamic-image certificate.\n').encode())
s=(B/'technical/ASSURANCE.md').read_text();start=s.index('## Current composition');end=s.index('## Evidence and reproducibility');mutate_bytes('technical/ASSURANCE.md',(s[:start]+'## Current composition: F17 owner complete, coordinator intake pending\n\n'+shared+'\n'+s[end:]).encode())
for rel,x in changes.items():x.update(after_sha256=sha(B/rel),after_bytes=len(raw(B/rel)))
write(F/'CANONICAL_DELTA.json',{'files':list(changes.values()),'paper_changed':False,'old_source_records_changed_only':['F09-round4-CU1'],'prior_separate_metadata_repair':'metadata_repair/DELTA.json','new_source_records':5,'independent_original_credit':0,'all_views_staged_before_review':True})
for p,b in staged.items():q=S/p.relative_to(B);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
print('Staged242=38+1+2+201;82/1438; semantic107/153/24481; prior CU2 repair retained.')
