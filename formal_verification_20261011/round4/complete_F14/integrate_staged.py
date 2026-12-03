"""Integrate only complete reviewed DG3 and the bounded semantic tranche after fresh success."""
import collections,copy,datetime,gzip,hashlib,json
from pathlib import Path
W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent
staged={}
def effective_bytes(p):return staged[p] if p in staged else p.read_bytes()
def read(p):return json.loads(effective_bytes(p))
def sha(p):return hashlib.sha256(effective_bytes(p)).hexdigest()
now=datetime.datetime.now(datetime.timezone.utc).isoformat();changes={}
def write(p,x):
 data=(json.dumps(x,indent=2,ensure_ascii=False)+'\n').encode()
 if p.is_relative_to(B) and not p.is_relative_to(W):staged[p]=data
 else:p.write_bytes(data)
def save(p):
 if str(p) in changes:return
 raw=p.read_bytes();dest=W/'before'/((str(p.relative_to(B)).replace('/','__'))+'.gz')
 if not dest.exists():
  with gzip.open(dest,'wb') as f:f.write(raw)
 changes[str(p)]={'path':str(p.relative_to(R)),'before_sha256':hashlib.sha256(raw).hexdigest(),'before_bytes':len(raw),'before_snapshot':str(dest.relative_to(W))}
def mutate(rel,x):
 p=B/rel;save(p);write(p,x)
def ref(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
cdir=R/'research/continuous_20261012';assert read(cdir/'CONTROL.json')['mode']=='active'
assert not any((cdir/n).exists() for n in ('STOP','STOP.json'))
fresh=read(W/'runs/fresh01/RECEIPT.json');assert fresh['success'] and read(W/'FRESH_RESULT.json')['passed']
assert read(W/'guards/after_fresh.json')['passed']
fidelity=read(W/'review/FINAL_FIDELITY.json');assert fidelity['full_original_pass']
assert read(W/'semantic/REVIEW.json')['passed']
strict=read(W/'STRICT_AUDIT.json');assert strict['passed']
for x in strict['sources']:assert sha(B/x['path'])==x['sha256']
for x in read(W/'BEFORE.json')['canonical']:assert sha(R/x['path'])==x['sha256']
for x in read(W/'BEFORE.json')['lean_before']:assert sha(R/x['path'])==x['sha256']
new=read(W/'VERIFIED_THEOREMS.json');defs=read(W/'AUDITED_DEFINITIONS.json');assert len(new)==68 and len(defs)==23
r=read(B/'audit/claim_registry.json');before=copy.deepcopy(r);assert len(r['claims'])==233
claims={c['id']:c for c in r['claims']};c=claims['F09-round4-DG3'];assert c==read(W/'ORIGINAL_RECORD.json')
oldverified=read(B/'technical/verified_declarations.json');assert len(oldverified)==1305
allverified=oldverified+new;by={d['declaration']:d for d in allverified};assert len(by)==1373
olddep=read(B/'technical/lean_direct_dependencies.json');newdep=read(W/'DIRECT_DEPENDENCIES.json')
newnames={d['declaration'] for d in new};dep=olddep+[d for d in newdep if d['declaration'] in newnames]
mutate('technical/verified_declarations.json',allverified);mutate('technical/lean_direct_dependencies.json',dep)
mutate('technical/declarations.json',read(B/'technical/declarations.json')+[{**d,'statement':None} for d in new])
inherited=[d['declaration'] for d in fidelity['existing_dependency_refs']]
assert inherited and all(n in by for n in inherited)
ni=len(inherited)
names=fidelity['claims']['F09-round4-DG3']['complete_declaration_group']
assert len(names)==68+ni and set(names)==newnames|set(inherited)
findings=['Every original DG3 clause, inherited domain and exact-real source correspondence was independently reviewed.',
 'The explicit5-input8-unit6-class state has W0,hidden biases1,output biases0,outgoing coefficient vector(1,2,3,3,3,3,3,3) times q; all four blocks have zero moments/ages and specified stable metadata.',
 'Source-valid natural/int64 state and exact initial binary64-format representability are proved; independent storage remains the inherited source-model premise without runtime aliasing refinement.',
 'The exact source END list gives epoch40 odd slot1 and event8; every unit passes probation and width8>4. The opportunity is conditionally admitted and optimizer clock0 is supplied metadata,not a reachable-history claim.',
 'Actual sum-of-squares scores and the lexicographic norm/stable-ID selector give strict ID0 to ID1 change under shift(2,0,...,0),with score vectors(2,8,18,...,18) and(26,8,18,...,18). Every unit retains a nonzero centered contribution at every input.',
 'Actual six-class cross-entropy reduces to f(u)=log(1+exp(-2u)+4exp(-u)); strict decrease and positive tanh1 imply stable-ID I1>I0>0 on the two-row evaluation and every nonempty repetition; the other six immediate effects are positive.',
 'Accepted DG2 specializes to simultaneous fixed-ID immediate/recovered vectors and means for all common prescribed streams; the source int64 prefix domain remains explicit.',
 f'68 new authored theorems plus{ni} inherited theorem exports support the original;23 definitions/abbreviations receive no theorem credit.',
 'The scoped fresh VerifySelectorGauge replay uses the same pinned Lean kernel; no full79-module VerifyAll replay is claimed.',
 'No recovered sign/order/magnitude/threshold,gate acceptance,cost,training reachability,float64 execution,whole-controller equivariance or independent DG4 credit is asserted.']

c.update(status='kernel_checked_faithful',blocker=None,
 lean={'module':sorted({by[n]['module'] for n in names}),'declaration':names,'compilation_status':'passed','axiom_status':'passed','transitive_axioms':['Classical.choice','Quot.sound','propext'],'evidence':'technical/verified_declarations.json','compositional_replay':'technical/kernel_replay.json'},
 fidelity={'status':'independently_reviewed_complete_source_statement','reviewer':'F14 independent source fidelity reviewer; scoped fresh replay','findings':findings,'evidence':'round4/complete_F14/review/FINAL_FIDELITY.json'},
 definitions={**copy.deepcopy(c['definitions']),'status':'source_and_formal_definitions_reviewed','actual_definition_exports':'round4/complete_F14/AUDITED_DEFINITIONS.json','source_model_bridge':'round4/complete_F14/SOURCE_MODEL_BRIDGE.md','implementation_correspondence_claimed':False},
 quantifier_order={**copy.deepcopy(c['quantifier_order']),'status':'reviewed_against_compiled_type','compiled_quantifier_explanation':'The explicit supplied state and shift satisfy the strict selector and two-row stable-ID immediate-effect conclusions. Every prescribed common nonempty fit-batch stream and finite natural horizon has simultaneous fixed-ID endpoint invariance; source-valid prefixes additionally require K at most2^63-1. Admission is conditional and no reachable history is assumed.'},
 lean_subclaims=['LEAN-'+n for n in names],
 completion_scope={'source_path':c['canonical_source']['path'],'source_sha256':c['canonical_source']['sha256'],'statement_sha256':c['statement_sha256'],'scope':f'Complete original DG3 conjunction and source bridges;68 new and{ni} inherited theorem declarations,23 definitions/abbreviations excluded from theorem credit.','full_clause_map':'round4/complete_F14/review/FINAL_FIDELITY.json'})
c['dependencies']['required_model_bridges_status']='discharged_for_exact_DG3_supplied_state_selector_CE_and_fixed_ID_endpoints'
c['dependencies']['status']='accepted_DG2_dependencies_and_DG3_source_bridges_discharged'
c['source_proof']['historical_kernel_status']=c['source_proof']['kernel_status']
c['source_proof']['kernel_status']='complete_original_by_F14_composition'
c['original_component_relationship']['independent_original_completion_credit']=1
c['original_component_relationship']['counting_note']+=' Historical intake note; current DG3 completion is recorded by F14, while DG4 remains pending.'
c['paper']['warning']='Original paper/source mapping preserved; DG3 now kernel-complete through F14 exact-real fidelity and scoped replay.'
c['notes']=['F09 source intake supplied zero kernel credit; F14 supplies only the reviewed exact-real DG3 proof, with no runtime/float64 refinement credit.']+c['notes'][1:]
mapping=read(B/'proof_notes/round4_mapping.json');reviews=read(B/'audit/declaration_fidelity_reviews.json')
for module in sorted({d['module'] for d in new}):
 ds=[d for d in new if d['module']==module]
 reviews['modules'][module]={'status':'independent_scoped_statement_review_passed','reviewer':'F14 independent full-source fidelity review','source_sha256':ds[0]['source_sha256'],'declarations':[d['declaration'] for d in ds],'findings':findings,'round4_review':'round4/complete_F14/review/FINAL_FIDELITY.json','accepted_replay':'round4/complete_F14/runs/fresh01/RECEIPT.json'}
for d in new:
 m={'declaration':d['declaration'],'module':d['module'],'lean_source':str((B/d['source']).relative_to(R)),'lean_line':d['line'],'lean_source_sha256':d['source_sha256'],'statement':d['statement'],'compiled_declaration_type':d['statement'],'original_parent_id':c['id'],'source':c['canonical_source']['path'],'source_line':57,'source_sha256':c['canonical_source']['sha256'],'source_anchor':'DG3','scoped_claim':'Exact exported auxiliary statement supporting the independently reviewed full DG3 clause conjunction.','scoped_status':'strict_build_actual_type_axiom_and_independent_fidelity_passed','parent_status':'completion_only_by_separately_reviewed_source_group','full_clause_map':'round4/complete_F14/review/FINAL_FIDELITY.json','authoritative_local_evidence':'round4/complete_F14/VERIFIED_THEOREMS.json'}
 mapping['declarations'].append(m)
 r['auxiliary_declarations'].append({'id':'LEAN-'+d['declaration'],'declaration':d['declaration'],'module':d['module'],'record_class':'auxiliary_proof_declaration','source_parent_id':c['id'],'proved_scope':m['scoped_claim'],'scope_is_not_parent_completion':True,'status':'kernel_checked_faithful_scoped_declaration','lean_source':m['lean_source'],'lean_sha256':d['source_sha256'],'statement':d['statement'],'compiled_declaration_type':d['statement'],'axioms':d['axioms'],'kernel_evidence':d,'fidelity':reviews['modules'][d['module']],'mapping_source':m})
mapping['generated_utc']=now;mapping['evidence'].append({'path':'round4/complete_F14/VERIFIED_THEOREMS.json','sha256':sha(W/'VERIFIED_THEOREMS.json'),'public_proof_declarations_added':68,'definitions_excluded':23,'generated_structure_support_excluded':0})
reviews['complete_source_groups'][c['id']]=names;reviews['source_group_findings'][c['id']]=findings
reviews['complete_source_metadata'][c['id']]={'definitions':c['definitions'],'hypotheses':c['hypotheses'],'quantifiers':c['quantifier_order'],'full_original_statement_sha256':c['statement_sha256'],'independent_review':ref(W/'review/FINAL_FIDELITY.json')}
mutate('proof_notes/round4_mapping.json',mapping);mutate('audit/declaration_fidelity_reviews.json',reviews)
depmap={d['declaration']:d['dependencies'] for d in dep}
for d in r['auxiliary_declarations']:
 if d['declaration'] in newnames:d['lean_direct_dependencies']=depmap[d['declaration']]
allnames=set(by)
mutate('audit/lean_proof_dependency_graph.json',{'status':'compiler_extracted_direct_constants','nodes':sorted(allnames),'edges':[{'from':x,'to':n} for n,dd in depmap.items() for x in dd if x in allnames],'external_dependencies':{n:[x for x in dd if x not in allnames] for n,dd in depmap.items()},'warning':'Compiled constant graph; definitions and generated structure support are separately audited and not theorem nodes. Semantic source inventory remains incomplete.'})
r['proof_integration'].update(updated_utc=now,source_claim_count=233,auxiliary_declaration_count=1373,strict_source_verified=37,strict_scoped_declarations=1373,compositional_evidence='technical/kernel_replay.json')
for m in r['proof_integration']['mapping_files']:m['sha256']=sha(B/m['path'])
for old in before['claims']:
 if old['id']!=c['id']:assert claims[old['id']]==old
assert sum(x['status']=='kernel_checked_faithful' for x in r['claims'])==37
assert c['original_statement']==read(W/'ORIGINAL_RECORD.json')['original_statement']
orig=read(W/'ORIGINAL_RECORD.json')
assert c['hypotheses']==orig['hypotheses'] and c['quantifier_order']['text']==orig['quantifier_order']['text']
assert all(c['definitions'][k]==v for k,v in orig['definitions'].items() if k!='status')
mutate('audit/claim_registry.json',r)
composition={'schema_version':3,'updated_utc':now,'mode':'accepted_F12_composition_plus_F14_strict_DG3_and_scoped_fresh','accepted_modules':79,'accepted_scoped_declarations':1373,'full_union_fresh_VerifyAll_success':False,'new_replay_this_task':True,'assurance':'Same pinned Lean kernel; not an independently implemented checker. No successful full79-module VerifyAll fresh replay.','prior_accepted_composition':ref(B/'round4/complete_F12/COMPOSITION.json'),'prior_accepted_checkpoint':ref(B/'round4/complete_F12/DELTA/MANIFEST.json'),'strict_changed_scope':ref(W/'STRICT_AUDIT.json'),'actual_exports':ref(W/'ACTUAL_DECLARATIONS.json'),'complete_source_fidelity':ref(W/'review/FINAL_FIDELITY.json'),'fresh_DG3_receipt':ref(W/'runs/fresh01/RECEIPT.json'),'runtime_bindings':ref(W/'RUNTIME_BINDINGS.json'),'fresh_post_identity_guard':ref(W/'guards/after_fresh.json'),'new_complete_original':'F09-round4-DG3','statement_sha256':c['statement_sha256'],'complete_group':names,'new_theorems':68,'inherited_group_declarations':ni,'definitions_not_theorem_credit':23,'generated_structure_support_not_theorem_credit':0,'historical_F06_F07_F08_F09_costs_unchanged':True,'semantic_denominator_complete':False,'global_research_gate':'not_met','global_full_formal_gate':'not_met','coordinator_intake':'pending','owner_complete_only':True,'F13_unknown_exit_preserved':True,'F13_historical_charge':1769.512128876002}
write(W/'COMPOSITION.json',composition);mutate('technical/kernel_replay.json',composition);mutate('technical/accepted_scope_evidence.json',composition)
scope=read(B/'technical/build_scope.json');scope.update(mode='accepted_composition_with_F14_incremental_scoped_build',accepted_modules=79,accepted_declarations=1373,new_build_this_task=True,replay_composition='technical/kernel_replay.json',changed_scope_strict='round4/complete_F14/STRICT_AUDIT.json',new_scoped_wrapper='lean/VerifySelectorGauge.lean')
scope['included_modules']=scope['included_modules']+['Project.'+s for s in ('GaugeWitnessBasic','RawNormWitness','SixClassWitnessCE','SelectorGaugeCounterexample')];assert len(set(scope['included_modules']))==79
mutate('technical/build_scope.json',scope)
ind=read(B/'round4/independent_fidelity_reviews.json');ind['F14_DG3_compositional_acceptance']={'source_id':c['id'],'statement_sha256':c['statement_sha256'],'complete_group':names,'independent_review':ref(W/'review/FINAL_FIDELITY.json'),'composition':ref(W/'COMPOSITION.json'),'new_complete_originals':1};mutate('round4/independent_fidelity_reviews.json',ind)

# Semantic inventory only: append exact-byte full reads, retain original101 records byte-for-byte as JSON values.
sem=read(W/'corpus/STAGED_MANUAL_SOURCES.json');assert sem['new_line_accounting']['conservative_total_max']+211==827 and 827<=1000
manual=read(B/'round4/manual_semantic_reviews.json');oldmanual=copy.deepcopy(manual['sources']);assert len(oldmanual)==101
assert sha(B/'round4/manual_semantic_reviews.json')==sem['historical_baseline']['manual_sha256']
manual['sources']+=sem['sources'];manual['next_priority_paths']=sem['live_priority_replacement']['new_paths'];manual['next_task']='Read phase4/publication/finite/manuscript/numerical_table.tex:1-16 with its accepted parent context; retain orientation full-dependency and global-dedup queues and uniform-objective-transfer candidate.'
orientation_queue={**sem['orientation_intake_queue'],'path':'round4/complete_F14/corpus/ORIENTATION_INTAKE_QUEUE.json'}
manual['pending_orientation_intake']=orientation_queue
manual['F14_semantic_tranche']={'manifest':ref(W/'corpus/MANIFEST.json'),'historical_baseline':sem['historical_baseline'],'new_full_reads':sem['proposed_added_full_reads'],'new_line_accounting':sem['new_line_accounting'],'no_source_or_proof_credit':True}
assert manual['sources'][:101]==oldmanual;mutate('round4/manual_semantic_reviews.json',manual)
inv=read(B/'round4/source_semantic_inventory.json');oldinv=copy.deepcopy(inv['sources']);graph=read(B/'round4/source_dependency_graph.json');newsegments=[]
for s in sem['sources']:
 assert sha(R/s['path'])==s['sha256'];parts=(R/s['path']).read_bytes().splitlines(keepends=True);assert len(parts)==s['line_count']
 copies=[x['path'] for x in s['exact_byte_paths']]
 for p in copies:assert sha(R/p)==s['sha256']
 si=copy.deepcopy(s)
 for seg in si['segments']:
  lo,hi=seg['lines'];raw=b''.join(parts[lo-1:hi]);assert raw.decode()==seg['original_passage'] and hashlib.sha256(raw).hexdigest()==seg['passage_sha256']
  seg.update(source={'path':s['path'],'sha256':s['sha256'],'frozen_path':'audit/frozen_sources/'+s['path'],'line_start':lo,'line_end':hi},exact_byte_occurrences=copies,review_status='source_passage_and_context_read_not_kernel_proof',formal_status='not_reviewed_against_lean',lean_mapping=[],paper_mapping=[],lean_disposition='No new proof credit from semantic inventory.',paper_disposition='Existing paper unchanged; no new editorial mapping asserted.')
  newsegments.append(seg)
  for depid in seg['dependencies']:graph['edges'].append({'dependent':seg['id'],'prerequisite':depid,'relation':'source_proof_uses_or_parent_component','source':seg['source']})
 inv['sources'].append(si)
assert inv['sources'][:101]==oldinv
inv['staged_obligations']+=newsegments;inv['staged_counts']=dict(collections.Counter(s['classification'] for s in inv['staged_obligations']))
inv['next_priority_paths']=sem['live_priority_replacement']['new_paths'];inv['next_unprocessed_segment']=sem['live_priority_replacement']['next_precise_unread_boundary']
inv['current_registered_overlay'].update(generated_utc=now,records=233,complete_originals=37,unfinished=195,scope='Historical101-pass baseline unchanged; F14 adds3 exact-byte passes with zero original-record/proof credit and independently completes original DG3.')
inv['F14_semantic_tranche']={'manifest':ref(W/'corpus/MANIFEST.json'),'historical_baseline':sem['historical_baseline'],'added':sem['proposed_added_full_reads'],'totals':sem['proposed_totals_after_intake'],'candidate_obligations_pending_global_dedup':sem['standalone_candidate_obligations'],'comparisons':sem['comparison_evidence'],'generated_table_provenance':sem['generated_table_provenance'],'orientation_intake_queue':orientation_queue,'semantic_denominator_complete':False}
inv['pending_orientation_intake']=orientation_queue
mutate('round4/source_semantic_inventory.json',inv);graph['F14_semantic_components']={'empirical_table_components':sem['empirical_table_components'],'candidate_obligations_pending_global_dedup':sem['standalone_candidate_obligations']};mutate('round4/source_dependency_graph.json',graph)
coverage=read(B/'round4/corpus_coverage.json');newhashes={s['sha256']:s for s in sem['sources']};changedgroups=[]
for group in coverage['frozen_groups']:
 if group['sha256'] in newhashes:
  assert group['status']=='pending_individual_pass';group.update(status='full_file_inventory_pass',reviewed_path=newhashes[group['sha256']]['path'],review_manifest='round4/complete_F14/corpus/MANIFEST.json');changedgroups.append(group['sha256'])
assert len(changedgroups)==3
coverage['generated_utc']=now;coverage['F14_semantic_tranche']={'historical_baseline':sem['historical_baseline'],'added':sem['proposed_added_full_reads'],'totals':sem['proposed_totals_after_intake'],'next_unread':inv['next_unprocessed_segment'],'source_record_credit':0,'proof_credit':0};mutate('round4/corpus_coverage.json',coverage)
progress=read(B/'round4/audit_progress.json');progress['updated_utc']=now;progress['current_registered_checkpoint'].update(source_records=233,fully_verified_original_claims=37,checked_refutations=1,unfinished=195,auxiliary_declarations=1373)
progress['F14_historical_fullread_baseline']=sem['historical_baseline'];progress.update(frozen_groups_fully_read_in_round4=104,frozen_path_copies_covered_in_round4=150,frozen_source_lines_read_in_round4=24355,pending_frozen_exact_byte_groups=36,next_unresolved_sources=[inv['next_unprocessed_segment']],next_task=manual['next_task'],staged_obligations=inv['staged_counts'])
progress['F14_completion']={'complete_original':'F09-round4-DG3','new_theorems':68,'definitions':23,'generated_structure_support':0,'source_record_count_unchanged':True,'composition':'technical/kernel_replay.json','semantic_manifest':'round4/complete_F14/corpus/MANIFEST.json'};mutate('round4/audit_progress.json',progress)
write(W/'INTEGRATION_CHECKS.json',{'at_utc':now,'only_changed_original':'F09-round4-DG3','other232_records_exactly_unchanged':True,'original_statement_and_sha_unchanged':True,'inherited_definition_context_and_bindings_preserved':True,'all_original_hypotheses_unchanged':True,'old1305_exports_unchanged':True,'counts':[233,37,1,195],'new_theorems':68,'definitions_excluded':23,'generated_structure_support_excluded':0,'accepted_scope':[79,1373],'historical101_sources_unchanged':True,'semantic_totals':[104,150,24355],'new_source_lines_conservative_max':827,'semantic_tranche_unique_lines':616,'root_source_context_charged_lines':211,'new_semantic_original_records':0,'new_semantic_proof_credit':0,'both_global_gates':'not_met'})
for x in changes.values():
 p=R/x['path'];x.update(after_sha256=sha(p),after_bytes=len(effective_bytes(p)))
write(W/'CANONICAL_DELTA.json',{'files':list(changes.values()),'paper_changed':False,'old_source_records_changed_only':['F09-round4-DG3']})
print('Integrated DG3:233/37/1/195;79 modules/1373 theorem exports. Semantic104/150/24355,zero semantic proof credit.')

for p,data in staged.items():
 dest=W/'staged_canonical'/p.relative_to(B);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
print('Only staged canonical bytes written; independent delta review required before application.')
