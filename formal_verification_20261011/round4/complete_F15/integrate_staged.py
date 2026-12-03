"""Stage reviewed DG4 component closure and one frozen table; zero independent original credit."""
import collections,copy,datetime,gzip,hashlib,json
from pathlib import Path
F=Path(__file__).resolve().parent;B=F.parents[1];R=B.parent
staged={};changes={};now=datetime.datetime.now(datetime.timezone.utc).isoformat()
def raw(p):return staged.get(p,p.read_bytes())
def read(p):return json.loads(raw(p))
def sha(p):return hashlib.sha256(raw(p)).hexdigest()
def write(p,x):
 b=(json.dumps(x,indent=2,ensure_ascii=False)+'\n').encode()
 if p.is_relative_to(B) and not p.is_relative_to(F):staged[p]=b
 else:p.write_bytes(b)
def ref(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def mutate(rel,x):
 p=B/rel;b=p.read_bytes();q=F/'before'/(rel.replace('/','__')+'.gz')
 if not q.exists():q.write_bytes(gzip.compress(b,mtime=0))
 assert gzip.decompress(q.read_bytes())==b
 changes[rel]={'path':str(p.relative_to(R)),'before_sha256':hashlib.sha256(b).hexdigest(),'before_bytes':len(b),'before_snapshot':str(q.relative_to(F))};write(p,x)
cdir=R/'research/continuous_20261012';assert read(cdir/'CONTROL.json')['mode']=='active' and not any((cdir/n).exists() for n in ('STOP','STOP.json'))
assert read(F/'FRESH_RESULT.json')['passed'] and read(F/'runs/fresh01/RECEIPT.json')['success']
fid=read(F/'review/FINAL_FIDELITY.json');assert fid['full_component_pass'] and read(F/'review/SEMANTIC_REVIEW.json')['passed']
strict=read(F/'STRICT_AUDIT.json');assert strict['passed']
for d in strict['sources']:assert sha(B/d['path'])==d['sha256']
for d in read(F/'BEFORE.json')['canonical']+read(F/'BEFORE.json')['lean_before']:assert sha(R/d['path'])==d['sha256']
new=read(F/'VERIFIED_THEOREMS.json');defs=read(F/'AUDITED_DEFINITIONS.json');assert len(new)==5 and not defs
old=read(B/'technical/verified_declarations.json');assert len(old)==1373
verified=old+new;by={x['declaration']:x for x in verified};assert len(by)==1378
newnames={d['declaration'] for d in new};group=fid['claims']['F09-round4-DG4']['complete_declaration_group']
assert set(group)==newnames|{'Project.EndpointSelection.centered_norm_sq'}
deps=read(B/'technical/lean_direct_dependencies.json')+read(F/'DIRECT_DEPENDENCIES.json')
mutate('technical/verified_declarations.json',verified);mutate('technical/lean_direct_dependencies.json',deps)
mutate('technical/declarations.json',read(B/'technical/declarations.json')+[{**d,'statement':None} for d in new])
r=read(B/'audit/claim_registry.json');prior=copy.deepcopy(r);c=next(x for x in r['claims'] if x['id']=='F09-round4-DG4');orig=read(F/'ORIGINAL_RECORD.json');assert c==orig
findings=['Full DG4 algebraic component reviewed against exact source and compiler types: every real six-class row and real scalar, actual mean=sum/6, Euclidean squared norm with factor6, centered vector and norm translation invariance.', 'Accepted EndpointSelection.centered_norm_sq is reused. Five new bridge theorems, zero definitions; one inherited theorem reference is not new credit.', 'Independent original completion credit remains0; DG3 is already complete and did not require DG4. No estimator quality, controller adoption, training reachability or experiment-arm implication.', 'Scoped fresh VerifyCenteredRowGauge uses the same pinned Lean kernel; no full-union replay or independent kernel implementation.']
c.update(status='kernel_checked_faithful_component',blocker=None,lean={'module':['Project.CenteredRowGauge','Project.EndpointSelection'],'declaration':group,'compilation_status':'passed','axiom_status':'passed','transitive_axioms':['Classical.choice','Quot.sound','propext'],'evidence':'technical/verified_declarations.json','compositional_replay':'technical/kernel_replay.json'},fidelity={'status':'independently_reviewed_complete_nonindependent_component','reviewer':'F15 independent source fidelity review','findings':findings,'evidence':'round4/complete_F15/review/FINAL_FIDELITY.json'},lean_subclaims=['LEAN-'+n for n in group],completion_scope={'source_path':c['canonical_source']['path'],'source_sha256':c['canonical_source']['sha256'],'statement_sha256':c['statement_sha256'],'scope':'Complete DG4 component, zero independent-original completion credit.','full_clause_map':'round4/complete_F15/review/FINAL_FIDELITY.json','independent_original_completion_credit':0})
c['definitions']={**c['definitions'],'status':'actual_six_coordinate_mean_and_Euclidean_centering_reviewed','source_model_bridge':'round4/complete_F15/PRE_VERIFICATION_CLAUSE_MAP.json'}
c['quantifier_order']={**c['quantifier_order'],'status':'reviewed_against_compiled_type'}
c['dependencies']={**c['dependencies'],'status':'accepted_identity_reused_exact_mean_translation_bridges_discharged','required_model_bridges_status':'all_DG4_algebraic_bridges_discharged'}
c['source_proof']['historical_kernel_status']=c['source_proof']['kernel_status'];c['source_proof']['kernel_status']='complete_nonindependent_component_by_F15'
c['paper']['warning']='Historical manuscript mapping preserved byte-for-byte; F15 closes only the DG4 algebraic component.'
c['component_accounting']={'component_closed':True,'independent_original_completion_credit':0,'retained_historical_relationship_note':True,'note':'The original relationship object is preserved exactly as intake history. Component closure is recorded separately; original-proof accounting remains233/37/1/195, with195 including this closed non-independent component and194 other unresolved records.'}
for k in ['original_statement','statement_sha256','canonical_source','hypotheses','original_component_relationship']:assert c[k]==orig[k]
assert c['quantifier_order']['text']==orig['quantifier_order']['text']
for a,b in zip(prior['claims'],r['claims']):
 if a['id']!=c['id']:assert a==b
mapping=read(B/'proof_notes/round4_mapping.json');reviews=read(B/'audit/declaration_fidelity_reviews.json')
reviews['modules']['Project.CenteredRowGauge']={'status':'independent_scoped_statement_review_passed','reviewer':'F15 independent full-component source review','source_sha256':new[0]['source_sha256'],'declarations':[d['declaration'] for d in new],'findings':findings,'round4_review':'round4/complete_F15/review/FINAL_FIDELITY.json','accepted_replay':'round4/complete_F15/runs/fresh01/RECEIPT.json'}
for d in new:
 m={'declaration':d['declaration'],'module':d['module'],'lean_source':str((B/d['source']).relative_to(R)),'lean_line':d['line'],'lean_source_sha256':d['source_sha256'],'statement':d['statement'],'compiled_declaration_type':d['statement'],'original_parent_id':c['id'],'source':c['canonical_source']['path'],'source_line':65,'source_sha256':c['canonical_source']['sha256'],'source_anchor':'DG4','scoped_claim':'Exact exported algebraic statement supporting complete non-independent DG4; no original-completion credit.','scoped_status':'strict_build_actual_type_axiom_and_independent_fidelity_passed','parent_status':'complete_nonindependent_component_only','full_clause_map':'round4/complete_F15/review/FINAL_FIDELITY.json','authoritative_local_evidence':'round4/complete_F15/VERIFIED_THEOREMS.json'}
 mapping['declarations'].append(m);r['auxiliary_declarations'].append({'id':'LEAN-'+d['declaration'],'declaration':d['declaration'],'module':d['module'],'record_class':'auxiliary_proof_declaration','source_parent_id':c['id'],'proved_scope':m['scoped_claim'],'scope_is_not_parent_completion':True,'status':'kernel_checked_faithful_scoped_declaration','lean_source':m['lean_source'],'lean_sha256':d['source_sha256'],'statement':d['statement'],'compiled_declaration_type':d['statement'],'axioms':d['axioms'],'kernel_evidence':d,'fidelity':reviews['modules'][d['module']],'mapping_source':m,'lean_direct_dependencies':next(x['dependencies'] for x in deps if x['declaration']==d['declaration'])})
mapping['generated_utc']=now;mapping['evidence'].append({'path':'round4/complete_F15/VERIFIED_THEOREMS.json','sha256':sha(F/'VERIFIED_THEOREMS.json'),'public_proof_declarations_added':5,'definitions_excluded':0,'new_original_completion_credit':0})
reviews.setdefault('complete_component_groups',{})[c['id']]=group;reviews.setdefault('component_group_metadata',{})[c['id']]={'findings':findings,'statement_sha256':c['statement_sha256'],'independent_original_completion_credit':0,'independent_review':ref(F/'review/FINAL_FIDELITY.json')}
mutate('proof_notes/round4_mapping.json',mapping);mutate('audit/declaration_fidelity_reviews.json',reviews)
depmap={d['declaration']:d['dependencies'] for d in deps};allnames=set(by)
mutate('audit/lean_proof_dependency_graph.json',{'status':'compiler_extracted_direct_constants','nodes':sorted(allnames),'edges':[{'from':x,'to':n} for n,dd in depmap.items() for x in dd if x in allnames],'external_dependencies':{n:[x for x in dd if x not in allnames] for n,dd in depmap.items()},'warning':'Compiled constant graph; definitions separate and no semantic completeness implied.'})
r['proof_integration'].update(updated_utc=now,source_claim_count=233,auxiliary_declaration_count=1378,strict_source_verified=37,strict_scoped_declarations=1378,complete_nonindependent_components=1,compositional_evidence='technical/kernel_replay.json')
for x in r['proof_integration']['mapping_files']:x['sha256']=sha(B/x['path'])
assert sum(x['status']=='kernel_checked_faithful' for x in r['claims'])==37
mutate('audit/claim_registry.json',r)
composition={'schema_version':3,'updated_utc':now,'mode':'accepted_F14_plus_F15_nonindependent_DG4_component','accepted_modules':80,'accepted_scoped_declarations':1378,'full_union_fresh_VerifyAll_success':False,'same_pinned_Lean_kernel':True,'independent_kernel_implementation':False,'prior_accepted_composition':ref(B/'round4/complete_F14/COMPOSITION.json'),'prior_accepted_checkpoint':ref(B/'round4/complete_F14/DELTA/MANIFEST.json'),'strict_changed_scope':ref(F/'STRICT_AUDIT.json'),'actual_exports':ref(F/'ACTUAL_DECLARATIONS.json'),'complete_component_fidelity':ref(F/'review/FINAL_FIDELITY.json'),'fresh_DG4_receipt':ref(F/'runs/fresh01/RECEIPT.json'),'runtime_bindings':ref(F/'RUNTIME_BINDINGS.json'),'fresh_post_identity_guard':ref(F/'guards/after_fresh.json'),'new_complete_component':'F09-round4-DG4','statement_sha256':c['statement_sha256'],'complete_group':group,'new_theorems':5,'inherited_group_declarations':1,'definitions_not_theorem_credit':0,'new_independent_original_completions':0,'counts':[233,37,1,195],'counting_note':'195 records outside independent-original proof/refutation =1 closed nonindependent component +194 other unresolved records.','historical_costs_and_F13_unknown_exit_preserved':True,'semantic_denominator_complete':False,'global_research_gate':'not_met','global_full_formal_gate':'not_met','coordinator_intake':'pending','owner_complete_only':True}
write(F/'COMPOSITION.json',composition);mutate('technical/kernel_replay.json',composition);mutate('technical/accepted_scope_evidence.json',composition)
scope=read(B/'technical/build_scope.json');scope.update(mode='accepted_composition_with_F15_component',accepted_modules=80,accepted_declarations=1378,new_build_this_task=True,replay_composition='technical/kernel_replay.json',changed_scope_strict='round4/complete_F15/STRICT_AUDIT.json',new_scoped_wrapper='lean/VerifyCenteredRowGauge.lean');scope['included_modules']+=['Project.CenteredRowGauge'];assert len(set(scope['included_modules']))==80;mutate('technical/build_scope.json',scope)
ind=read(B/'round4/independent_fidelity_reviews.json');ind['F15_DG4_component']={'source_id':c['id'],'independent_review':ref(F/'review/FINAL_FIDELITY.json'),'composition':ref(F/'COMPOSITION.json'),'new_complete_originals':0,'complete_component':True};mutate('round4/independent_fidelity_reviews.json',ind)
# Append the independently reviewed single table; all historical source objects unchanged.
sem=read(F/'semantic/STAGED_MANUAL_SOURCES.json');assert sem['proposed_added_full_reads']=={'groups':1,'paths':1,'lines':16}
manual=read(B/'round4/manual_semantic_reviews.json');oldmanual=copy.deepcopy(manual['sources']);assert len(oldmanual)==104 and sha(B/'round4/manual_semantic_reviews.json')==sem['historical_baseline']['manual_sha256']
manual['sources']+=sem['sources'];manual['next_priority_paths']=sem['live_priority_replacement']['new_paths'];manual['next_task']='Continue the explicit pending frozen include boundary with accepted parent context; numerical raw arrays and reproduction certificates, OP1–OP4 full dependency review, and global dedup remain pending.'
tranche={'manifest':ref(F/'semantic/MANIFEST.json'),'historical_baseline':sem['historical_baseline'],'added':sem['proposed_added_full_reads'],'totals':sem['proposed_totals_after_intake'],'line_ledger':ref(F/'SOURCE_READ_LEDGER.json'),'no_source_or_proof_credit':True}
manual['F15_semantic_tranche']=tranche;assert manual['sources'][:104]==oldmanual;mutate('round4/manual_semantic_reviews.json',manual)
inv=read(B/'round4/source_semantic_inventory.json');oldinv=copy.deepcopy(inv['sources']);graph=read(B/'round4/source_dependency_graph.json');segments=[]
for s in sem['sources']:
 assert sha(R/s['path'])==s['sha256'];parts=(R/s['path']).read_bytes().splitlines(keepends=True);assert len(parts)==s['line_count'];copies=[x['path'] for x in s['exact_byte_paths']]
 for p in copies:assert sha(R/p)==s['sha256']
 si=copy.deepcopy(s)
 for seg in si['segments']:
  lo,hi=seg['lines'];b=b''.join(parts[lo-1:hi]);assert b.decode()==seg['original_passage'] and hashlib.sha256(b).hexdigest()==seg['passage_sha256']
  seg.update(source={'path':s['path'],'sha256':s['sha256'],'frozen_path':'audit/frozen_sources/'+s['path'],'line_start':lo,'line_end':hi},exact_byte_occurrences=copies,review_status='source_passage_and_context_read_not_kernel_proof',formal_status='not_reviewed_against_lean',lean_mapping=[],paper_mapping=[],lean_disposition='Numerical table provenance only; no theorem credit.',paper_disposition='Paper unchanged; exact source placement not upgraded by reading.')
  segments.append(seg)
  for dep in seg['dependencies']:graph['edges'].append({'dependent':seg['id'],'prerequisite':dep,'relation':'source_provenance_or_parent_context','source':seg['source']})
 inv['sources'].append(si)
assert inv['sources'][:104]==oldinv
inv['staged_obligations']+=segments;inv['staged_counts']=dict(collections.Counter(s['classification'] for s in inv['staged_obligations']));inv['next_priority_paths']=manual['next_priority_paths'];inv['next_unprocessed_segment']=sem['live_priority_replacement']['next_precise_unread_boundary'];inv['current_registered_overlay'].update(generated_utc=now,records=233,complete_originals=37,unfinished=195,complete_nonindependent_components=1,other_unresolved_records=194,scope=composition['counting_note']);inv['F15_semantic_tranche']=tranche;mutate('round4/source_semantic_inventory.json',inv)
graph['F15_semantic_tranche']={'new_segments':len(segments),'source_record_credit':0,'proof_credit':0,'review':ref(F/'review/SEMANTIC_REVIEW.json')};mutate('round4/source_dependency_graph.json',graph)
coverage=read(B/'round4/corpus_coverage.json');matches=[]
for g in coverage['frozen_groups']:
 if g['sha256']==sem['sources'][0]['sha256']:
  assert g['status']=='pending_individual_pass';g.update(status='full_file_inventory_pass',reviewed_path=sem['sources'][0]['path'],review_manifest='round4/complete_F15/semantic/MANIFEST.json');matches.append(g['sha256'])
assert len(matches)==1;coverage['generated_utc']=now;coverage['F15_semantic_tranche']=tranche;mutate('round4/corpus_coverage.json',coverage)
progress=read(B/'round4/audit_progress.json');progress['updated_utc']=now;progress['current_registered_checkpoint'].update(source_records=233,fully_verified_original_claims=37,checked_refutations=1,unfinished=195,auxiliary_declarations=1378,complete_nonindependent_components=1,other_unresolved_records=194,counting_note=composition['counting_note']);progress.update(frozen_groups_fully_read_in_round4=105,frozen_path_copies_covered_in_round4=151,frozen_source_lines_read_in_round4=24371,pending_frozen_exact_byte_groups=35,next_unresolved_sources=[inv['next_unprocessed_segment']],next_task=manual['next_task'],staged_obligations=inv['staged_counts']);progress['F15_completion']={'component':'F09-round4-DG4','new_original_credit':0,'new_theorems':5,'composition':'technical/kernel_replay.json','semantic_manifest':'round4/complete_F15/semantic/MANIFEST.json'};mutate('round4/audit_progress.json',progress)
write(F/'INTEGRATION_CHECKS.json',{'only_changed_original_record':'F09-round4-DG4','other232_records_unchanged':True,'original_statement_hypotheses_source_and_relationship_preserved':True,'old1373_exports_unchanged':True,'counts':[233,37,1,195],'complete_nonindependent_components':1,'other_unresolved_records':194,'new_theorems':5,'new_original_credit':0,'scope':[80,1378],'old104_manual_and_inventory_objects_unchanged':True,'semantic_totals':[105,151,24371],'conservative_source_read_lines':read(F/'SOURCE_READ_LEDGER.json')['conservative_tranche_total'],'both_global_gates':'not_met'})
for rel,x in changes.items():x.update(after_sha256=sha(B/rel),after_bytes=len(raw(B/rel)))
write(F/'CANONICAL_DELTA.json',{'files':list(changes.values()),'paper_changed':False,'old_source_records_changed_only':['F09-round4-DG4'],'independent_original_credit':0})
for p,b in staged.items():
 q=F/'staged_canonical'/p.relative_to(B);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
print('Staged only:233/37/1/195; DG4component1;80/1378; semantic105/151/24371.')
