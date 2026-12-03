"""Stage reviewed whole CU4/CU3 components and explicitly partial semantic coverage."""
import collections,copy,datetime,gzip,hashlib,json,shutil,subprocess,sys
from pathlib import Path
F=Path(__file__).resolve().parent;B=F.parents[1];R=B.parent;S=F/'staged_canonical'
staged={};changes={};now=datetime.datetime.now(datetime.timezone.utc).isoformat()
def raw(p):return staged[p] if p in staged else p.read_bytes()
def read(p):return json.loads(raw(p))
def sha(p):return hashlib.sha256(raw(p)).hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def ref(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def mutate_bytes(rel,b):
 p=B/rel;old=p.read_bytes();q=F/'before'/(rel.replace('/','__')+'.gz')
 assert q.exists() and gzip.decompress(q.read_bytes())==old
 changes[rel]={'path':str(p.relative_to(R)),'before_sha256':hashlib.sha256(old).hexdigest(),'before_bytes':len(old),'before_snapshot':str(q.relative_to(F))};staged[p]=b

def mutate(rel,x):mutate_bytes(rel,(json.dumps(x,indent=2,ensure_ascii=False)+'\n').encode())
cdir=R/'research/continuous_20261012';assert read(cdir/'CONTROL.json')['mode']=='active' and not any((cdir/n).exists() for n in ('STOP','STOP.json'))
assert read(F/'FRESH_RESULT.json')['passed'] and read(F/'runs/fresh01/RECEIPT.json')['success']
fid=read(F/'review/FINAL_FIDELITY.json');assert fid['full_component_pass'] and read(F/'review/SEMANTIC_REVIEW.json')['passed']
selected=read(F/'FROZEN_COMPONENTS.json')['component_ids'];assert 'F09-round4-CU4' in selected and set(selected)<={'F09-round4-CU4','F09-round4-CU3'};closed=len(selected)
assert len(selected)==len(set(selected)), 'Duplicate component IDs must not inflate closure counts'
assert read(F/'STRICT_AUDIT.json')['passed']
assert all(fid['claims'][name]['full_component_pass'] for name in selected)
for d in read(F/'STRICT_AUDIT.json')['sources']:assert sha(B/d['path'])==d['sha256']
for d in read(F/'BEFORE.json')['canonical']+read(F/'BEFORE.json')['lean_before']+read(F/'BEFORE.json')['source_bindings']:assert sha(R/d['path'])==d['sha256']
new=read(F/'VERIFIED_THEOREMS.json');defs=read(F/'AUDITED_DEFINITIONS.json');N=len(new);D=len(defs);assert (N,D)==(28,8)
old=read(B/'technical/verified_declarations.json');assert len(old)==1438
verified=old+new;by={x['declaration']:x for x in verified};assert len(by)==1438+N
groups={name:fid['claims'][name]['complete_declaration_group'] for name in selected};assert all(n in by for g in groups.values() for n in g)
assert set(d['declaration'] for d in new)<=set(n for g in groups.values() for n in g)
deps=read(B/'technical/lean_direct_dependencies.json')+read(F/'DIRECT_DEPENDENCIES.json')
mutate('technical/verified_declarations.json',verified);mutate('technical/lean_direct_dependencies.json',deps);mutate('technical/declarations.json',read(B/'technical/declarations.json')+[{**d,'statement':None} for d in new])
r=read(B/'audit/claim_registry.json');prior=copy.deepcopy(r['claims']);assert len(prior)==242
originals={x['id']:x for x in read(F/'ORIGINAL_RECORDS.json')};claimby={x['id']:x for x in r['claims']}
findings=['Full CU4 generic finite nonempty class probability/logsumexp range enclosure and unsquared Euclidean L2 norm envelope; arbitrary signed activation and strict finite-tanh activation bound.', 'Actual source physical and stable-ID deletion and complete state endpoint use the accepted CU1 bridge; arbitrary-label fixed nonempty dataset mean envelope.', 'Only complete source components identified by FROZEN_COMPONENTS are closed, each with zero independent-original credit. Optional CU3 is counted only when the complete observation interface and impossibility theorem passed.', 'No binary64 refinement, reachability, recovery, global-argmin, empirical efficacy, IC proof or external novelty conclusion.']
for name in selected:
 c=claimby[name];assert c==originals[name];group=groups[name]
 c.update(status='kernel_checked_faithful_component',blocker=None,lean={'module':['Project.CenteredUtilityEnvelope'],'declaration':group,'compilation_status':'passed','axiom_status':'passed','transitive_axioms':['Classical.choice','Quot.sound','propext'],'evidence':'technical/verified_declarations.json','compositional_replay':'technical/kernel_replay.json'},fidelity={'status':'independently_reviewed_complete_nonindependent_component','reviewer':'F18 independent whole-source component review','findings':findings,'evidence':'round4/complete_F18/review/FINAL_FIDELITY.json'},lean_subclaims=['LEAN-'+n for n in group],completion_scope={'source_path':c['canonical_source']['path'],'source_sha256':c['canonical_source']['sha256'],'statement_sha256':c['statement_sha256'],'scope':'Complete original '+name+' supporting component; zero independent-original credit.','full_clause_map':'round4/complete_F18/review/FINAL_FIDELITY.json','independent_original_completion_credit':0})
 c['definitions'].update(status='actual_exported_definitions_and_complete_source_interface_reviewed',actual_definition_exports='round4/complete_F18/AUDITED_DEFINITIONS.json',source_model_bridge='round4/complete_F18/review/SOURCE_MODEL_BRIDGE.json')
 c['quantifier_order']['status']='reviewed_against_compiled_type';c['dependencies'].update(status='accepted_CU1_CU2_dependencies_and_current_full_component_bridges_discharged',required_model_bridges_status='all_selected_original_source_clauses_discharged')
 c['source_proof']['historical_kernel_status']='pending';c['source_proof']['kernel_status']='complete_nonindependent_component_by_F18_composition';c['original_component_relationship']['pending']=False
 c['component_accounting']={'component_closed':True,'independent_original_completion_credit':0,'current_relationship_pending_false':True,'historical_pending_record':'round4/complete_F18/ORIGINAL_RECORDS.json'}
 assert not c['original_component_relationship']['independent_original_completion_eligible'] and c['original_component_relationship']['independent_original_completion_credit']==0
 for k in ['original_statement','statement_sha256','canonical_source','hypotheses']:assert c[k]==originals[name][k]
 assert {k:v for k,v in c['original_component_relationship'].items() if k!='pending'}=={k:v for k,v in originals[name]['original_component_relationship'].items() if k!='pending'}
for a,z in zip(prior,r['claims']):
 if a['id'] not in selected:assert a==z
assert claimby['F09-round4-CU2']['original_component_relationship']['independent_original_completion_credit']==1 and not claimby['F09-round4-CU2']['original_component_relationship']['pending']
assert not claimby['F09-round4-CU1']['original_component_relationship']['pending']
for x in r['claims']:
 if x['id'].startswith('F09-round4-IC'):assert x['status']=='pending_formalization'
mapping=read(B/'proof_notes/round4_mapping.json');reviews=read(B/'audit/declaration_fidelity_reviews.json')
reviews['modules']['Project.CenteredUtilityEnvelope']={'status':'independent_scoped_statement_review_passed','reviewer':'F18 independent source/model review','source_sha256':new[0]['source_sha256'],'declarations':[d['declaration'] for d in new],'findings':findings,'round4_review':'round4/complete_F18/review/FINAL_FIDELITY.json','accepted_replay':'round4/complete_F18/runs/fresh01/RECEIPT.json'}
for d in new:
 parents=[name for name,g in groups.items() if d['declaration'] in g];assert parents;c=claimby[parents[0]]
 m={'declaration':d['declaration'],'module':d['module'],'lean_source':str((B/d['source']).relative_to(R)),'lean_line':d['line'],'lean_source_sha256':d['source_sha256'],'statement':d['statement'],'compiled_declaration_type':d['statement'],'original_parent_id':c['id'],'original_parent_ids':parents,'source':c['canonical_source']['path'],'source_line':c['canonical_source']['line_start'],'source_sha256':c['canonical_source']['sha256'],'source_anchor':c['canonical_source']['anchor'],'scoped_claim':'Exact exported supporting declaration for selected complete nonindependent component; no original completion credit.','scoped_status':'strict_build_actual_type_axiom_and_independent_fidelity_passed','parent_status':'complete_nonindependent_component','full_clause_map':'round4/complete_F18/review/FINAL_FIDELITY.json','authoritative_local_evidence':'round4/complete_F18/VERIFIED_THEOREMS.json'}
 mapping['declarations'].append(m);r['auxiliary_declarations'].append({'id':'LEAN-'+d['declaration'],'declaration':d['declaration'],'module':d['module'],'record_class':'auxiliary_proof_declaration','source_parent_id':c['id'],'source_parent_ids':parents,'proved_scope':m['scoped_claim'],'scope_is_not_parent_completion':True,'status':'kernel_checked_faithful_scoped_declaration','lean_source':m['lean_source'],'lean_sha256':d['source_sha256'],'statement':d['statement'],'compiled_declaration_type':d['statement'],'axioms':d['axioms'],'kernel_evidence':d,'fidelity':reviews['modules'][d['module']],'mapping_source':m,'lean_direct_dependencies':next(x['dependencies'] for x in deps if x['declaration']==d['declaration'])})
mapping['generated_utc']=now;mapping['evidence'].append({'path':'round4/complete_F18/VERIFIED_THEOREMS.json','sha256':sha(F/'VERIFIED_THEOREMS.json'),'public_proof_declarations_added':N,'definitions_excluded':D,'new_original_completion_credit':0})
for name,g in groups.items():
 reviews.setdefault('complete_component_groups',{})[name]=g;reviews.setdefault('component_group_metadata',{})[name]={'findings':findings,'statement_sha256':claimby[name]['statement_sha256'],'independent_original_completion_credit':0,'independent_review':ref(F/'review/FINAL_FIDELITY.json')}
mutate('proof_notes/round4_mapping.json',mapping);mutate('audit/declaration_fidelity_reviews.json',reviews)
depmap={d['declaration']:d['dependencies'] for d in deps};allnames=set(by)
mutate('audit/lean_proof_dependency_graph.json',{'status':'compiler_extracted_direct_constants','nodes':sorted(allnames),'edges':[{'from':x,'to':n} for n,dd in depmap.items() for x in dd if x in allnames and n in allnames],'external_dependencies':{n:[x for x in dd if x not in allnames] for n,dd in depmap.items() if n in allnames},'warning':'Compiled constant graph; definitions separate and no semantic completeness implied.'})
r['proof_integration'].update(updated_utc=now,source_claim_count=242,auxiliary_declaration_count=1438+N,strict_source_verified=38,strict_scoped_declarations=1438+N,complete_nonindependent_components=2+closed,compositional_evidence='technical/kernel_replay.json')
for x in r['proof_integration']['mapping_files']:x['sha256']=sha(B/x['path'])
assert collections.Counter(x['status'] for x in r['claims'])['kernel_checked_faithful']==38
mutate('audit/claim_registry.json',r)
partition=[242,38,1,2+closed,201-closed]
composition={'schema_version':3,'updated_utc':now,'mode':'accepted_F17_plus_F18_full_supporting_components','accepted_modules':83,'accepted_scoped_declarations':1438+N,'full_union_fresh_VerifyAll_success':False,'same_pinned_Lean_kernel':True,'independent_kernel_implementation':False,'prior_accepted_composition':ref(B/'round4/complete_F17/COMPOSITION.json'),'prior_accepted_checkpoint':ref(B/'round4/complete_F17/DELTA/MANIFEST.json'),'prior_coordinator_acceptance':read(F/'BEFORE.json')['F17_coordinator_acceptance'],'strict_changed_scope':ref(F/'STRICT_AUDIT.json'),'actual_exports':ref(F/'ACTUAL_DECLARATIONS.json'),'complete_component_fidelity':ref(F/'review/FINAL_FIDELITY.json'),'fresh_receipt':ref(F/'runs/fresh01/RECEIPT.json'),'runtime_bindings':ref(F/'RUNTIME_BINDINGS.json'),'fresh_post_identity_guard':ref(F/'guards/after_fresh.json'),'new_complete_components':selected,'complete_groups':groups,'new_theorems':N,'definitions_not_theorem_credit':D,'new_independent_original_completions':0,'new_source_records':0,'new_component_closures':closed,'counts':[242,38,1,203],'partition':partition,'counting_note':f'242=38 complete independent originals +1 checked refutation +{2+closed} closed nonindependent components +{201-closed} other unresolved. Legacy remainder203 includes all components; five IC records remain pending.','historical_costs_and_F13_unknown_exit_preserved':True,'semantic_denominator_complete':False,'global_research_gate':'not_met','global_full_formal_gate':'not_met','coordinator_intake':'pending','owner_complete_only':True}
write(F/'COMPOSITION.json',composition);mutate('technical/kernel_replay.json',composition);mutate('technical/accepted_scope_evidence.json',composition)
scope=read(B/'technical/build_scope.json');scope.update(mode='accepted_composition_with_F18_components',accepted_modules=83,accepted_declarations=1438+N,new_build_this_task=True,replay_composition='technical/kernel_replay.json',changed_scope_strict='round4/complete_F18/STRICT_AUDIT.json',new_scoped_wrapper='lean/VerifyCenteredUtilityEnvelope.lean');scope['included_modules']+=['Project.CenteredUtilityEnvelope'];assert len(set(scope['included_modules']))==83;mutate('technical/build_scope.json',scope)
ind=read(B/'round4/independent_fidelity_reviews.json');ind['F18_components']={'source_ids':selected,'independent_review':ref(F/'review/FINAL_FIDELITY.json'),'composition':ref(F/'COMPOSITION.json'),'new_complete_originals':0,'new_component_closures':closed,'new_source_records':0,'IC_all_pending':True};mutate('round4/independent_fidelity_reviews.json',ind)
# Partial semantic intake is integrated below using its final reviewed explicit schema.
sem=read(F/'semantic/STAGED_MANUAL_SOURCES.json');assert sem['sources']==[] and sem['proposed_added_full_reads']=={'groups':0,'path_copies':0,'source_lines':0}
assert sem['historical_baseline']=={'full_source_groups':107,'full_path_copies':153,'full_source_lines':24481,'partial_source_entries':0,'partial_reviewed_lines':0}
assert sem['proposed_totals_after_intake']=={'full_source_groups':107,'full_path_copies':153,'full_source_lines':24481}
assert len(sem['dependency_edges'])==6
assert sem['partial_inventory_delta']=={'source_entries':1,'path_entries':1,'reviewed_unique_lines':40,'segments':5}
assert sem['partial_inventory_after_intake']==sem['partial_inventory_delta']
assert sha(F/'semantic/STAGED_MANUAL_SOURCES.json')==read(F/'review/SEMANTIC_REVIEW.json')['staged_manual_sources_sha256']
partial=sem['partial_sources'];assert len(partial)==1 and partial[0]['reviewed_intervals']==[[1,40]] and partial[0]['unread_intervals']==[[41,214]] and not partial[0]['full_file_semantic_inventory_pass']
p=R/partial[0]['path'];assert sha(p)==partial[0]['sha256'];parts=p.read_bytes().splitlines(keepends=True);assert len(parts)==214
covered=[]
for seg in partial[0]['segments']:
 lo,hi=seg['lines'];assert 1<=lo<=hi<=40;b=b''.join(parts[lo-1:hi]);assert b.decode()==seg['original_passage'] and hashlib.sha256(b).hexdigest()==seg['passage_sha256'];covered+=list(range(lo,hi+1))
assert covered==list(range(1,41));segments=sem['partial_staged_obligations'];assert segments==partial[0]['segments'] and len(segments)==5
manual=read(B/'round4/manual_semantic_reviews.json');oldmanual=copy.deepcopy(manual);assert len(manual['sources'])==107 and not manual.get('partial_sources')
tranche={'manifest':ref(F/'semantic/MANIFEST.json'),'historical_baseline':sem['historical_baseline'],'added_full':sem['proposed_added_full_reads'],'full_totals_unchanged':sem['proposed_totals_after_intake'],'partial_added':sem['partial_inventory_delta'],'partial_scope':'lines1–40 of214 only;41–214 unread','line_ledger':ref(F/'SOURCE_READ_LEDGER.json'),'no_source_or_proof_credit':True}
manual['partial_sources']=copy.deepcopy(partial);manual['F18_partial_semantic_tranche']=tranche;manual['next_priority_paths']=[sem['next_unprocessed_segment']['path']];manual['next_task']='Continue explicit partial window41–80 of214; raw arrays, execution/precision, OP1–OP4 and global dedup remain pending.'
for k in oldmanual:
 if k not in ['next_priority_paths','next_task']:assert manual[k]==oldmanual[k]
mutate('round4/manual_semantic_reviews.json',manual)
inv=read(B/'round4/source_semantic_inventory.json');oldinv=copy.deepcopy(inv);assert len(inv['sources'])==107 and not inv.get('partial_sources')
inv['partial_sources']=copy.deepcopy(partial);inv['partial_staged_obligations']=copy.deepcopy(segments);inv['partial_staged_counts']=sem['partial_staged_counts'];inv['F18_partial_semantic_tranche']=tranche;inv['next_priority_paths']=manual['next_priority_paths'];inv['next_unprocessed_segment']=sem['next_unprocessed_segment'];inv['current_registered_overlay'].update(generated_utc=now,records=242,complete_originals=38,unfinished=203,complete_nonindependent_components=2+closed,other_unresolved_records=201-closed,scope=composition['counting_note'])
for k in oldinv:
 if k not in ['next_priority_paths','next_unprocessed_segment','current_registered_overlay']:assert inv[k]==oldinv[k]
mutate('round4/source_semantic_inventory.json',inv)
graph=read(B/'round4/source_dependency_graph.json');oldedges=copy.deepcopy(graph['edges']);graph['edges']+=sem['dependency_edges'];assert graph['edges'][:len(oldedges)]==oldedges;graph['F18_partial_semantic_tranche']={'new_partial_segments':5,'new_context_edges':6,'source_record_credit':0,'proof_credit':0,'review':ref(F/'review/SEMANTIC_REVIEW.json')};mutate('round4/source_dependency_graph.json',graph)
coverage=read(B/'round4/corpus_coverage.json');matches=[]
for g in coverage['frozen_groups']:
 if g['sha256']==partial[0]['sha256']:
  assert g['status']=='pending_individual_pass' and g.get('reviewed_path') is None
  g.update(reviewed_intervals=[[1,40]],unread_intervals=[[41,214]],partial_reviewed_line_count=40,partial_review_manifest='round4/complete_F18/semantic/MANIFEST.json');matches.append(g['sha256'])
assert len(matches)==1;coverage['generated_utc']=now;coverage['F18_partial_semantic_tranche']=tranche;mutate('round4/corpus_coverage.json',coverage)
progress=read(B/'round4/audit_progress.json');assert (progress['frozen_groups_fully_read_in_round4'],progress['frozen_path_copies_covered_in_round4'],progress['frozen_source_lines_read_in_round4'])==(107,153,24481)
assert progress['pending_frozen_exact_byte_groups']==33
progress['updated_utc']=now;progress['current_registered_checkpoint'].update(source_records=242,fully_verified_original_claims=38,checked_refutations=1,unfinished=203,auxiliary_declarations=1438+N,complete_nonindependent_components=2+closed,other_unresolved_records=201-closed,counting_note=composition['counting_note']);progress.update(next_unresolved_sources=[sem['next_unprocessed_segment']],next_task=manual['next_task']);progress['partial_semantic_coverage']=sem['partial_inventory_after_intake'];progress['F18_completion']={'components':selected,'new_original_credit':0,'new_component_closures':closed,'new_theorems':N,'composition':'technical/kernel_replay.json','partial_semantic_manifest':'round4/complete_F18/semantic/MANIFEST.json'};mutate('round4/audit_progress.json',progress)
write(F/'INTEGRATION_CHECKS.json',{'all_other_old_records_unchanged':242-closed,'CU2_repaired_metadata_and_CU1_component_preserved':True,'five_IC_records_remain_pending':True,'old1438_exports_unchanged':True,'partition':partition,'legacy_remainder':203,'new_theorems':N,'new_definitions':D,'new_original_credit':0,'new_component_closures':closed,'scope':[83,1438+N],'old107_full_manual_and_inventory_objects_unchanged':True,'semantic_full_totals':[107,153,24481],'partial_semantic_added':sem['partial_inventory_delta'],'pending_frozen_groups':33,'conservative_source_read_lines':read(F/'SOURCE_READ_LEDGER.json')['conservative_tranche_total'],'both_global_gates':'not_met'})
# Every generated view is first rendered inside staging for exact byte review.
for p,b in staged.items():q=S/p.relative_to(B);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
required=['scripts/registry_render.py','audit/discovery_summary.json','checkpoints/accepted_20261011/audit/claim_registry.json']
required+=['audit/'+r['source_snapshot_deltas'][-1]]+[x['path'] for x in r.get('source_clarification_deltas',[])]
for rel in required:q=S/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(B/rel,q)
subprocess.run([sys.executable,str(S/'scripts/registry_render.py')],cwd=R,check=True)
for rel in ['audit/DASHBOARD.md','audit/CLAIM_REGISTRY.md','audit/dependency_graph.json','audit/dependency_graph.dot','audit/UNFINISHED_IDS.txt']:mutate_bytes(rel,(S/rel).read_bytes())
runtime=read(F/'RUNTIME_BINDINGS.json');fresh=read(F/'runs/fresh01/RECEIPT.json')
cu3=('CU3 also closes: an actual full observation interface agrees for the CU2 supplied states, including all-input predictions, common labels/evaluation quantities, full outgoing rows/norms, IDs/eligibility and optimizer/clock metadata. Incoming parameters and hidden activations are excluded. No deterministic mandatory strict pair-order rule can be correct on both label0 witness evaluations; ties/abstention do not recover either strict ordering. The same unique minimum-norm ID0 has opposite harm ordering againstID1; no global-argmin claim.' if 'F09-round4-CU3' in selected else 'CU3 remains pending; no optional partial observation result receives component closure credit.')
shared=f'''The live registry contains242 source records:38 complete independent originals,1 checked refutation,{2+closed} closed nonindependent components, and{201-closed} other unresolved records. Legacy remainder203 includes all closed supporting components. F18 closes{closed} whole supporting components: {', '.join(selected)}. It adds no source records or independent-original credit; all five IC supplier/example/cost records remain pending. Accepted F17 and the prior CU2 two-field metadata repair chain remain intact.

CU4 covers every finite nonempty class type, includingC=1; arbitrary nonnegative probability weights summing1; exponential/log range enclosure; actual CE deletion range and absolute bounds; range(u)<=sqrt(2)*EuclideanL2norm(u); exact signed-activation norm scaling and strict finite-tanh activation bounds. Physical/stable-ID deletion and complete state endpoints use the accepted CU1 bridge. The mean envelope is on any fixed nonempty evaluation set with arbitrary labels. These are magnitude bounds, not sign/order guarantees, recovery claims or efficient-estimator evidence.

{cu3}

The composition has83 mathematical modules and{1438+N} authored theorem declarations, adding{N} theorems and{D} definitions; definitions receive no theorem credit. Strict actual types/axioms/dependencies and independent source fidelity passed, followed by one scoped fresh VerifyCenteredUtilityEnvelope in{fresh['elapsed_seconds_including_cleanup']}seconds with exit0/reaping/absent group. The same pinned kernel imported{runtime['serialized_imported_modules']} modules;{len(runtime['identities'])} bound file identities passed pre/post guards. No dependency rebuild or full-union VerifyAll replay occurred. Coordinator intake is pending and both global gates remain not_met.

Semantic intake is only coordinate_obstructions.tex lines1–40 of214:5 partial segments and6 context edges. Full coverage stays107groups/153paths/24481lines; partial coverage1entry/1path/40lines is recorded separately. All107 prior full sources, prior candidate/orientation data and full obligations remain unchanged. The target frozen group stays pending. Next window41–80 and all41–214 remain unread.33 frozen groups and809 initial unfrozen files remain unresolved. Total conservative reading union is{read(F/'SOURCE_READ_LEDGER.json')['conservative_tranche_total']}/1000lines. Raw arrays, numerical execution/precision certificates, OP1–OP4 and global dedup remain pending.

All1438 previous exports,82 mathematical sources and the167-page manuscript/PDF remain unchanged. No binary64 refinement, trained reachability, optimizer recovery, controller adoption, empirical efficacy or external novelty is asserted. All F13–F17 immutable evidence and charges are preserved, including F13 unknown exit/reap and1769.512128876002seconds. The full new1800seconds is conservatively charged including900fresh and120finalization reservations; no old allowance or second fresh is reused.
'''
mutate_bytes('README_ZH.md',('# Research paper and partial formal proof archive\n\n'+shared+'\n[Research paper](output/unified_research_paper.pdf) · [Coverage dashboard](audit/DASHBOARD.md) · [F18 manifest](round4/complete_F18/DELTA/MANIFEST.json)\n').encode())
mutate_bytes('REPRODUCE.md',('# Inspect the accepted composition\n\n'+shared+'\nInspect technical/kernel_replay.json and the frozen actual exports/fidelity reviews. Historical scripts and consumed admissions do not authorize reruns. Each prior package retains its own path/hash conventions. Native load-command records do not certify every dynamically loaded image.\n').encode())
s=(B/'technical/ASSURANCE.md').read_text();start=s.index('## Current composition');end=s.index('## Evidence and reproducibility');mutate_bytes('technical/ASSURANCE.md',(s[:start]+'## Current composition: F18 owner complete, coordinator intake pending\n\n'+shared+'\n'+s[end:]).encode())
assert len(changes)==24, 'All canonical data and generated views must be staged'
for rel,x in changes.items():x.update(after_sha256=sha(B/rel),after_bytes=len(raw(B/rel)))
write(F/'CANONICAL_DELTA.json',{'files':list(changes.values()),'paper_changed':False,'old_source_records_changed_only':selected,'new_source_records':0,'independent_original_credit':0,'new_component_closures':closed,'all_views_staged_before_review':True,'full_semantic_totals_unchanged':True,'partial_semantic_lines':40})
for p,b in staged.items():q=S/p.relative_to(B);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
print(json.dumps({'staged_partition':partition,'modules':83,'theorems':1438+N,'full_semantic':[107,153,24481],'partial_lines':40,'canonical_files':len(changes)}))
