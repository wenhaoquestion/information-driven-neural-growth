"""Integrate only complete reviewed DG1 and the bounded semantic tranche after fresh success."""
import collections,copy,datetime,gzip,hashlib,json
from pathlib import Path
W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
now=datetime.datetime.now(datetime.timezone.utc).isoformat();changes={}
def write(p,x):
 p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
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
fresh=read(W/'runs/fresh01/RECEIPT.json');assert fresh['success'] and fresh['identity_after_passed']
assert read(W/'guards/after_fresh.json')['passed']
fidelity=read(W/'review/FINAL_FIDELITY.json');assert fidelity['full_original_pass']
assert read(W/'review/SEMANTIC_INTAKE_REVIEW.json')['passed']
strict=read(W/'STRICT_AUDIT.json');assert strict['passed']
for x in strict['sources']:assert sha(B/x['path'])==x['sha256']
new=read(W/'VERIFIED_THEOREMS.json');defs=read(W/'AUDITED_DEFINITIONS.json');assert len(new)==70 and len(defs)==33
r=read(B/'audit/claim_registry.json');before=copy.deepcopy(r);assert len(r['claims'])==233
claims={c['id']:c for c in r['claims']};c=claims['F09-round4-DG1'];assert c==read(W/'ORIGINAL_RECORD.json')
oldverified=read(B/'technical/verified_declarations.json');assert len(oldverified)==1165
allverified=oldverified+new;by={d['declaration']:d for d in allverified};assert len(by)==1235
olddep=read(B/'technical/lean_direct_dependencies.json');newdep=read(W/'DIRECT_DEPENDENCIES.json')
newnames={d['declaration'] for d in new};dep=olddep+[d for d in newdep if d['declaration'] in newnames]
mutate('technical/verified_declarations.json',allverified);mutate('technical/lean_direct_dependencies.json',dep)
mutate('technical/declarations.json',read(B/'technical/declarations.json')+[{**d,'statement':None} for d in new])
inherited=[d['declaration'] for d in fidelity['existing_dependency_refs']]
assert len(inherited)==9 and all(n in by for n in inherited)
names=fidelity['claims']['F09-round4-DG1']['complete_declaration_group']
assert len(names)==79 and set(names)==newnames|set(inherited)
findings=['Every original DG1 clause and the exact-real d-by-h-by-six tanh/mean-CE full-state bridge was independently reviewed.',
 'Class-common outgoing translation preserves every W,b,V,c gradient; all-block norm and clipping use the source floor and clip5.',
 'Ordinary coordinate-age Adam commutes with translation while M,Q,A remain matched; no zero-sum Adam-update premise is used.',
 'Both trajectories are independently iterated from their own initial state over every prescribed nonempty minibatch sequence.',
 'Natural counters cover all finite horizons; source int64 validity uses initial clock plus horizon at most2^63-1 and preserves metadata.',
 '70 new authored theorems plus9 inherited theorem exports support the original;25 definitions/abbreviations and8 generated structure support rows receive no theorem credit.',
 'The scoped fresh VerifyGaugeTranslation replay uses the same pinned Lean kernel; no full72-module VerifyAll replay is claimed.',
 'No float64 refinement, memory aliasing, runtime guard, training reachability, deletion/recovery DG2 or selector DG3 result is asserted.']

c.update(status='kernel_checked_faithful',blocker=None,
 lean={'module':sorted({by[n]['module'] for n in names}),'declaration':names,'compilation_status':'passed','axiom_status':'passed','transitive_axioms':['Classical.choice','Quot.sound','propext'],'evidence':'technical/verified_declarations.json','compositional_replay':'technical/kernel_replay.json'},
 fidelity={'status':'independently_reviewed_complete_source_statement','reviewer':'F11 independent source fidelity reviewer; scoped fresh replay','findings':findings,'evidence':'round4/complete_F11/review/FINAL_FIDELITY.json'},
 definitions={'status':'source_and_formal_definitions_reviewed','actual_definition_exports':'round4/complete_F11/AUDITED_DEFINITIONS.json','implementation_correspondence_claimed':False},
 quantifier_order={'status':'reviewed_against_compiled_type','text':'For every positive finite d,h, valid exact-real full state and row translation, every prescribed common nonempty batch sequence and finite natural horizon; source integer contract additionally bounds initial clock plus horizon.'},
 lean_subclaims=['LEAN-'+n for n in names],
 completion_scope={'source_path':c['canonical_source']['path'],'source_sha256':c['canonical_source']['sha256'],'statement_sha256':c['statement_sha256'],'scope':'Complete original DG1 conjunction and actual-network bridges;70 new and9 inherited declarations,25 definitions/abbreviations and8 generated structure support rows excluded from theorem credit.','full_clause_map':'round4/complete_F11/review/FINAL_FIDELITY.json'})
c['dependencies']['required_model_bridges_status']='discharged_for_exact_DG1_full_state_finite_training_commutation'
mapping=read(B/'proof_notes/round4_mapping.json');reviews=read(B/'audit/declaration_fidelity_reviews.json')
for module in sorted({d['module'] for d in new}):
 ds=[d for d in new if d['module']==module]
 reviews['modules'][module]={'status':'independent_scoped_statement_review_passed','reviewer':'F11 independent full-source fidelity review','source_sha256':ds[0]['source_sha256'],'declarations':[d['declaration'] for d in ds],'findings':findings,'round4_review':'round4/complete_F11/review/FINAL_FIDELITY.json','accepted_replay':'round4/complete_F11/runs/fresh01/RECEIPT.json'}
for d in new:
 m={'declaration':d['declaration'],'module':d['module'],'lean_source':str((B/d['source']).relative_to(R)),'lean_line':d['line'],'lean_source_sha256':d['source_sha256'],'statement':d['statement'],'compiled_declaration_type':d['statement'],'original_parent_id':c['id'],'source':c['canonical_source']['path'],'source_line':41,'source_sha256':c['canonical_source']['sha256'],'source_anchor':'DG1','scoped_claim':'Exact exported auxiliary statement supporting the independently reviewed full DG1 clause conjunction.','scoped_status':'strict_build_actual_type_axiom_and_independent_fidelity_passed','parent_status':'completion_only_by_separately_reviewed_source_group','full_clause_map':'round4/complete_F11/review/FINAL_FIDELITY.json','authoritative_local_evidence':'round4/complete_F11/VERIFIED_THEOREMS.json'}
 mapping['declarations'].append(m)
 r['auxiliary_declarations'].append({'id':'LEAN-'+d['declaration'],'declaration':d['declaration'],'module':d['module'],'record_class':'auxiliary_proof_declaration','source_parent_id':c['id'],'proved_scope':m['scoped_claim'],'scope_is_not_parent_completion':True,'status':'kernel_checked_faithful_scoped_declaration','lean_source':m['lean_source'],'lean_sha256':d['source_sha256'],'statement':d['statement'],'compiled_declaration_type':d['statement'],'axioms':d['axioms'],'kernel_evidence':d,'fidelity':reviews['modules'][d['module']],'mapping_source':m})
mapping['generated_utc']=now;mapping['evidence'].append({'path':'round4/complete_F11/VERIFIED_THEOREMS.json','sha256':sha(W/'VERIFIED_THEOREMS.json'),'public_proof_declarations_added':70,'definitions_excluded':25,'generated_structure_support_excluded':8})
reviews['complete_source_groups'][c['id']]=names;reviews['source_group_findings'][c['id']]=findings
reviews['complete_source_metadata'][c['id']]={'definitions':c['definitions'],'hypotheses':c['hypotheses'],'quantifiers':c['quantifier_order'],'full_original_statement_sha256':c['statement_sha256'],'independent_review':ref(W/'review/FINAL_FIDELITY.json')}
mutate('proof_notes/round4_mapping.json',mapping);mutate('audit/declaration_fidelity_reviews.json',reviews)
depmap={d['declaration']:d['dependencies'] for d in dep}
for d in r['auxiliary_declarations']:
 if d['declaration'] in newnames:d['lean_direct_dependencies']=depmap[d['declaration']]
allnames=set(by)
mutate('audit/lean_proof_dependency_graph.json',{'status':'compiler_extracted_direct_constants','nodes':sorted(allnames),'edges':[{'from':x,'to':n} for n,dd in depmap.items() for x in dd if x in allnames],'external_dependencies':{n:[x for x in dd if x not in allnames] for n,dd in depmap.items()},'warning':'Compiled constant graph; definitions and generated structure support are separately audited and not theorem nodes. Semantic source inventory remains incomplete.'})
r['proof_integration'].update(updated_utc=now,source_claim_count=233,auxiliary_declaration_count=1235,strict_source_verified=35,strict_scoped_declarations=1235,compositional_evidence='technical/kernel_replay.json')
for m in r['proof_integration']['mapping_files']:m['sha256']=sha(B/m['path'])
for old in before['claims']:
 if old['id']!=c['id']:assert claims[old['id']]==old
assert sum(x['status']=='kernel_checked_faithful' for x in r['claims'])==35
assert c['original_statement']==read(W/'ORIGINAL_RECORD.json')['original_statement']
mutate('audit/claim_registry.json',r)
composition={'schema_version':3,'updated_utc':now,'mode':'accepted_F10_composition_plus_F11_strict_DG1_and_scoped_fresh','accepted_modules':72,'accepted_scoped_declarations':1235,'full_union_fresh_VerifyAll_success':False,'new_replay_this_task':True,'assurance':'Same pinned Lean kernel; not an independently implemented checker. No successful full72-module VerifyAll fresh replay.','prior_accepted_composition':ref(B/'round4/complete_F10/COMPOSITION.json'),'prior_accepted_checkpoint':ref(B/'round4/complete_F10/DELTA/MANIFEST.json'),'strict_changed_scope':ref(W/'STRICT_AUDIT.json'),'actual_exports':ref(W/'ACTUAL_DECLARATIONS.json'),'complete_source_fidelity':ref(W/'review/FINAL_FIDELITY.json'),'fresh_DG1_receipt':ref(W/'runs/fresh01/RECEIPT.json'),'runtime_bindings':ref(W/'RUNTIME_BINDINGS.json'),'fresh_post_identity_guard':ref(W/'guards/after_fresh.json'),'new_complete_original':'F09-round4-DG1','statement_sha256':c['statement_sha256'],'complete_group':names,'new_theorems':70,'inherited_group_declarations':9,'definitions_not_theorem_credit':25,'generated_structure_support_not_theorem_credit':8,'historical_F06_F07_F08_F09_costs_unchanged':True,'semantic_denominator_complete':False,'global_research_gate':'not_met','global_full_formal_gate':'not_met'}
write(W/'COMPOSITION.json',composition);mutate('technical/kernel_replay.json',composition);mutate('technical/accepted_scope_evidence.json',composition)
scope=read(B/'technical/build_scope.json');scope.update(mode='accepted_composition_with_F11_incremental_scoped_build',accepted_modules=72,accepted_declarations=1235,new_build_this_task=True,replay_composition='technical/kernel_replay.json',changed_scope_strict='round4/complete_F11/STRICT_AUDIT.json',new_scoped_wrapper='lean/VerifyGaugeTranslation.lean')
scope['included_modules']=scope['included_modules']+['Project.GaugeTranslation'+s for s in ('Basic','Gradient','Adam','Source')];assert len(set(scope['included_modules']))==72
mutate('technical/build_scope.json',scope)
ind=read(B/'round4/independent_fidelity_reviews.json');ind['F11_DG1_compositional_acceptance']={'source_id':c['id'],'statement_sha256':c['statement_sha256'],'complete_group':names,'independent_review':ref(W/'review/FINAL_FIDELITY.json'),'composition':ref(W/'COMPOSITION.json'),'new_complete_originals':1};mutate('round4/independent_fidelity_reviews.json',ind)

# Semantic inventory only: append exact-byte full reads, retain original94 records byte-for-byte as JSON values.
sem=read(W/'corpus/STAGED_MANUAL_SOURCES.json');assert sem['new_line_accounting']['conservative_total_max']<=1000
manual=read(B/'round4/manual_semantic_reviews.json');oldmanual=copy.deepcopy(manual['sources']);assert len(oldmanual)==94
assert sha(B/'round4/manual_semantic_reviews.json')==sem['historical_baseline']['manual_sha256']
manual['sources']+=sem['sources'];manual['next_priority_paths']=sem['live_priority_replacement']['new_paths'];manual['next_task']='Read exact pending phase2/manuscript/experiments.tex:1-355, then remaining pending index; continue global dedup without whole-corpus completion claims.'
manual['F11_semantic_tranche']={'manifest':ref(W/'corpus/MANIFEST.json'),'historical_baseline':sem['historical_baseline'],'new_full_reads':sem['proposed_added_full_reads'],'new_line_accounting':sem['new_line_accounting'],'no_source_or_proof_credit':True}
assert manual['sources'][:94]==oldmanual;mutate('round4/manual_semantic_reviews.json',manual)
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
assert inv['sources'][:94]==oldinv
inv['staged_obligations']+=newsegments;inv['staged_counts']=dict(collections.Counter(s['classification'] for s in inv['staged_obligations']))
inv['next_priority_paths']=sem['live_priority_replacement']['new_paths'];inv['next_unprocessed_segment']=sem['live_priority_replacement']['next_precise_unread_boundary']
inv['current_registered_overlay'].update(generated_utc=now,records=233,complete_originals=35,unfinished=197,scope='Historical94-pass baseline unchanged; F11 adds4 exact-byte passes with zero original-record/proof credit and independently completes original DG1.')
inv['F11_semantic_tranche']={'manifest':ref(W/'corpus/MANIFEST.json'),'historical_baseline':sem['historical_baseline'],'added':sem['proposed_added_full_reads'],'totals':sem['proposed_totals_after_intake'],'candidate_obligations_pending_global_dedup':sem['standalone_candidate_obligations'],'comparisons':sem['comparison_evidence'],'generated_table_provenance':sem['generated_table_provenance'],'semantic_denominator_complete':False}
mutate('round4/source_semantic_inventory.json',inv);graph['F11_semantic_components']={'empirical_table_components':sem['empirical_table_components'],'candidate_obligations_pending_global_dedup':sem['standalone_candidate_obligations']};mutate('round4/source_dependency_graph.json',graph)
coverage=read(B/'round4/corpus_coverage.json');newhashes={s['sha256']:s for s in sem['sources']};changedgroups=[]
for group in coverage['frozen_groups']:
 if group['sha256'] in newhashes:
  assert group['status']=='pending_individual_pass';group.update(status='full_file_inventory_pass',reviewed_path=newhashes[group['sha256']]['path'],review_manifest='round4/complete_F11/corpus/MANIFEST.json');changedgroups.append(group['sha256'])
assert len(changedgroups)==4
coverage['generated_utc']=now;coverage['F11_semantic_tranche']={'historical_baseline':sem['historical_baseline'],'added':sem['proposed_added_full_reads'],'totals':sem['proposed_totals_after_intake'],'next_unread':inv['next_unprocessed_segment'],'source_record_credit':0,'proof_credit':0};mutate('round4/corpus_coverage.json',coverage)
progress=read(B/'round4/audit_progress.json');progress['updated_utc']=now;progress['current_registered_checkpoint'].update(source_records=233,fully_verified_original_claims=35,checked_refutations=1,unfinished=197,auxiliary_declarations=1235)
progress['F11_historical_fullread_baseline']=sem['historical_baseline'];progress.update(frozen_groups_fully_read_in_round4=98,frozen_path_copies_covered_in_round4=144,frozen_source_lines_read_in_round4=23908,pending_frozen_exact_byte_groups=42,next_unresolved_sources=[inv['next_unprocessed_segment']],next_task=manual['next_task'],staged_obligations=inv['staged_counts'])
progress['F11_completion']={'complete_original':'F09-round4-DG1','new_theorems':70,'definitions':25,'generated_structure_support':8,'source_record_count_unchanged':True,'composition':'technical/kernel_replay.json','semantic_manifest':'round4/complete_F11/corpus/MANIFEST.json'};mutate('round4/audit_progress.json',progress)
write(W/'INTEGRATION_CHECKS.json',{'at_utc':now,'only_changed_original':'F09-round4-DG1','other232_records_exactly_unchanged':True,'original_statement_and_sha_unchanged':True,'old1165_exports_unchanged':True,'counts':[233,35,1,197],'new_theorems':70,'definitions_excluded':25,'generated_structure_support_excluded':8,'accepted_scope':[72,1235],'historical94_sources_unchanged':True,'semantic_totals':[98,144,23908],'new_source_lines_conservative_max':733,'semantic_tranche_unique_lines':561,'root_source_context_charged_lines':172,'new_semantic_original_records':0,'new_semantic_proof_credit':0,'both_global_gates':'not_met'})
for x in changes.values():
 p=R/x['path'];x.update(after_sha256=sha(p),after_bytes=p.stat().st_size)
write(W/'CANONICAL_DELTA.json',{'files':list(changes.values()),'paper_changed':False,'old_source_records_changed_only':['F09-round4-DG1']})
print('Integrated DG1:233/35/1/197;72 modules/1235 theorem exports. Semantic98/144/23908,zero semantic proof credit.')
