"""Run only after the owner announces actual integration and rendered-view completion."""
from pathlib import Path
import json,gzip,hashlib,time,traceback,math
R=Path(__file__).resolve().parents[4]
B=R/'formal_verification_20261011'
W=Path(__file__).resolve().parents[1]
V=W/'review'
def load(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def bind(p):return {'path':str(p.relative_to(R)),'sha256':sha(p),'bytes':p.stat().st_size}
def old(rel):return json.loads(gzip.decompress((W/'before'/(rel.replace('/','__')+'.gz')).read_bytes()))

def run():
 start=time.monotonic()
 control=R/'research/continuous_20261012'
 assert load(control/'CONTROL.json')['mode']=='active'
 assert not(control/'STOP').exists() and not(control/'STOP.json').exists()
 checks=[]
 def check(name,ok,detail=None):
  checks.append({'check':name,'passed':bool(ok),'detail':detail})
  assert ok,name
 before=load(W/'BEFORE.json')
 delta=load(W/'CANONICAL_DELTA.json')
 composition=load(W/'COMPOSITION.json')
 fid=load(V/'FINAL_FIDELITY.json')
 fresh=load(W/'runs/fresh01/RECEIPT.json')
 prior=load(W/'guards/before_fresh.json')
 after=load(W/'guards/after_fresh.json')
 runtime=load(W/'RUNTIME_BINDINGS.json')
 strict=load(W/'STRICT_AUDIT.json')
 check('fresh_single_scoped_success',fresh['success'] and fresh['returncode']==0 and fresh['identity_after_passed'] and fresh['target']=='VerifyDeletionGauge' and fresh['command'][-2:]==['--fresh','VerifyDeletionGauge'])
 check('fresh_terminal_cleanup_and_cap',all(fresh[k] for k in ['process_reaped','group_absent','cleanup_known','within_cap','normal_exit_zero']) and not fresh['cleanup_errors'] and fresh['elapsed_seconds_including_cleanup']<=fresh['cap_seconds'])
 check('one_fresh_attempt',len([p for p in (W/'runs').glob('fresh*') if p.is_dir()])==1)
 check('both_identity_guards_passed',prior['passed'] and after['passed'] and not prior['errors'] and not after['errors'])
 check('guard_approved_hashes_same',prior['approved_hashes']==after['approved_hashes'])
 for p,h in after['approved_hashes'].items():check('approved_artifact_hash:'+p,sha(W/p)==h)
 for key,path in [('runtime_bindings_sha256','RUNTIME_BINDINGS.json'),('fidelity_sha256','review/FINAL_FIDELITY.json'),('driver_sha256','replay_driver.py'),('environment_policy_sha256','ENVIRONMENT_POLICY.json')]:
  check('fresh_reference:'+key,fresh[key]==sha(W/path))
 check('guard_bound_counts',prior['bound_files']==after['bound_files']==len(runtime['identities']) and prior['absence_paths']==after['absence_paths']==len(runtime['absent_paths']))
 check('strict_fidelity_complete',strict['passed'] and fid['full_original_pass'] and strict['new_theorems']==70 and strict['definitions_not_theorem_credit']==23 and strict['generated_structure_support_not_theorem_credit']==0)
 for z in strict['sources']:check('strict_source_hash:'+z['path'],sha(B/z['path'])==z['sha256'])
 for z in load(V/'FIDELITY_MANIFEST.json')['files']:check('frozen_fidelity_member:'+z['path'],sha(R/z['path'])==z['sha256'])
 for z in before['source_bindings']:
  check('original_source_current:'+z['path'],sha(R/z['path'])==z['sha256'])
  check('original_source_frozen:'+z['frozen_path'],sha(W/z['frozen_path'])==z['sha256'])

 oldreg=old('audit/claim_registry.json');reg=load(B/'audit/claim_registry.json')
 oldclaims={c['id']:c for c in oldreg['claims']};claims={c['id']:c for c in reg['claims']};cid='F09-round4-DG2'
 original=load(W/'ORIGINAL_RECORD.json')
 check('original_denominator_unchanged',len(claims)==len(oldclaims)==233 and set(claims)==set(oldclaims))
 changed=[k for k in oldclaims if oldclaims[k]!=claims[k]]
 check('only_DG2_changed_other232_exact',changed==[cid],changed)
 check('pre_integration_DG2_original_snapshot_exact',oldclaims[cid]==original)
 check('233_36_1_196',sum(c['status']=='kernel_checked_faithful' for c in reg['claims'])==36 and before['counts']==[233,35,1,197] and claims[cid]['status']=='kernel_checked_faithful',{'complete':36,'refutation_preserved_by_other232_equality':1,'unfinished':196})
 current=claims[cid]
 for k in ['original_statement','statement_sha256','hypotheses','canonical_source','canonical_proof_source','source_occurrences','source_proof','conclusion','paper']:
  check('DG2_original_field_preserved:'+k,current[k]==original[k])
 check('DG2_quantifier_text_preserved',current['quantifier_order']['text']==original['quantifier_order']['text'])
 for k,v in original['definitions'].items():
  if k!='status':check('DG2_original_definition_context:'+k,current['definitions'][k]==v)
 check('DG2_no_runtime_refinement_added',current['definitions']['implementation_correspondence_claimed'] is False)
 for other in ['F09-round4-DG1','F09-round4-DG3','F09-round4-DG4']:check(other+'_unchanged',claims[other]==oldclaims[other])

 new=load(W/'VERIFIED_THEOREMS.json');ov=old('technical/verified_declarations.json');cv=load(B/'technical/verified_declarations.json')
 check('old1235_exports_prefix_unchanged',len(ov)==1235 and cv[:1235]==ov)
 check('exact70_theorem_append',len(cv)==1305 and cv[1235:]==new and len(new)==70)
 newnames={x['declaration'] for x in new};group=fid['claims'][cid]['complete_declaration_group'];inherited=[x['declaration'] for x in fid['existing_dependency_refs']]
 check('full78_theorem_group',len(group)==len(set(group))==78 and len(inherited)==8 and set(group)==newnames|set(inherited) and current['lean']['declaration']==group)
 defs=load(W/'AUDITED_DEFINITIONS.json')
 check('23defs_no_theorem_credit',len(defs)==23 and not ({x['declaration'] for x in defs}&{x['declaration'] for x in cv}))
 dep=load(B/'technical/lean_direct_dependencies.json');od=old('technical/lean_direct_dependencies.json')
 expecteddep=[z for z in load(W/'DIRECT_DEPENDENCIES.json') if z['declaration'] in newnames]
 check('old_direct_dependencies_unchanged_exact_new70',dep[:len(od)]==od and dep[len(od):]==expecteddep and len(expecteddep)==70)
 scope=load(B/'technical/build_scope.json');os=old('technical/build_scope.json')
 modules=['Project.StableIdDeletion','Project.DeletionEndpoints','Project.DeletionSource']
 check('75module_union',scope['included_modules']==os['included_modules']+modules and len(set(scope['included_modules']))==75 and scope['accepted_declarations']==1305)
 check('prior72_Lean_source_bindings_complete',len(before['lean_before'])==72)
 for z in before['lean_before']:check('prior_Lean_source:'+z['path'],sha(R/z['path'])==z['sha256'])
 check('composition_current',composition['accepted_modules']==75 and composition['accepted_scoped_declarations']==1305 and composition['new_complete_original']==cid and composition['complete_group']==group and composition['new_theorems']==70 and composition['inherited_group_declarations']==8 and composition['definitions_not_theorem_credit']==23 and composition['generated_structure_support_not_theorem_credit']==0)
 check('no_full_union_or_global_completion_claim',composition['full_union_fresh_VerifyAll_success'] is False and composition['semantic_denominator_complete'] is False and composition['global_research_gate']==composition['global_full_formal_gate']=='not_met')
 check('both_canonical_composition_views_match',load(B/'technical/kernel_replay.json')==composition and load(B/'technical/accepted_scope_evidence.json')==composition)
 for k,v in composition.items():
  if isinstance(v,dict) and 'path' in v and 'sha256' in v:check('composition_ref:'+k,sha(R/v['path'])==v['sha256'])

 m=load(B/'round4/manual_semantic_reviews.json');om=old('round4/manual_semantic_reviews.json')
 inv=load(B/'round4/source_semantic_inventory.json');oi=old('round4/source_semantic_inventory.json')
 sem=load(W/'corpus/STAGED_MANUAL_SOURCES.json')
 check('historical98_manual_records_unchanged',len(om['sources'])==98 and m['sources'][:98]==om['sources'])
 check('historical98_inventory_records_unchanged',len(oi['sources'])==98 and inv['sources'][:98]==oi['sources'])
 check('exact_three_manual_appends',m['sources'][98:]==sem['sources'] and len(m['sources'])==len(inv['sources'])==101)
 for staged,actual in zip(sem['sources'],inv['sources'][98:]):
  check('new_inventory_source:'+staged['path'],all(actual[k]==staged[k] for k in ['path','sha256','line_count','exact_byte_paths']) and len(actual['segments'])==len(staged['segments']))
  check('new_inventory_raw_segments:'+staged['path'],all(all(a[k]==s[k] for k in ['id','lines','original_passage','passage_sha256','classification','dependencies']) for s,a in zip(staged['segments'],actual['segments'])))
 p=load(B/'round4/audit_progress.json');cov=load(B/'round4/corpus_coverage.json')
 check('semantic101_147_24296',[p[k] for k in ['frozen_groups_fully_read_in_round4','frozen_path_copies_covered_in_round4','frozen_source_lines_read_in_round4']]==[101,147,24296])
 check('39_pending_809_unfrozen',sum(g['status']=='pending_individual_pass' for g in cov['frozen_groups'])==39 and len(cov['unfrozen_initial_text_files'])==809 and p['pending_frozen_exact_byte_groups']==39)
 oldcov=old('round4/corpus_coverage.json')
 changedcov=[(a['sha256'],a['status'],b['status']) for a,b in zip(oldcov['frozen_groups'],cov['frozen_groups']) if a!=b]
 check('only_three_coverage_groups_changed',len(oldcov['frozen_groups'])==len(cov['frozen_groups']) and len(changedcov)==3 and {h for h,_,_ in changedcov}=={z['sha256'] for z in sem['sources']} and all(a=='pending_individual_pass' and b=='full_file_inventory_pass' for _,a,b in changedcov))
 cand=inv['F12_semantic_tranche']['candidate_obligations_pending_global_dedup']
 check('uniform_candidate_remains_pending',len(cand)==1 and cand[0]['id']=='CAND-F10-uniform-objective-transfer' and cand[0]['global_dedup_complete'] is False)
 queue=load(W/'corpus/ORIENTATION_INTAKE_QUEUE.json')
 check('OP1_OP4_pending_zero_credit',queue['claim_labels']==['OP1','OP2','OP3','OP4'] and queue['source_semantic_pass_complete'] is False and queue['global_dedup_complete'] is False and queue['proposed_canonical_registrations']==[] and queue['registration_credit']==queue['proof_credit']==0)
 for label,obj in [('manual',m['pending_orientation_intake']),('inventory',inv['pending_orientation_intake']),('tranche',inv['F12_semantic_tranche']['orientation_intake_queue'])]:
  check('orientation_queue_bound:'+label,sha(B/obj['path'])==obj['sha256']==sha(W/'corpus/ORIENTATION_INTAKE_QUEUE.json') and obj['registration_credit']==obj['proof_credit']==0)
 check('semantic_no_original_or_proof_credit',sem['source_record_credit_applied']==sem['proof_credit_applied']==0 and m['F12_semantic_tranche']['no_source_or_proof_credit'])
 sourceledger=load(W/'SOURCE_READ_LEDGER.json')
 check('844_unique_source_line_charge',sem['new_line_accounting']['conservative_total_max']==645 and sourceledger['new_root_unique_lines']==199 and 645+199==844<=1000)
 boundary=inv['next_unprocessed_segment']
 check('next_precise_unread',boundary['path']=='phase3/manuscript/betting_followup_table.tex' and boundary['line_start']==1 and boundary['line_end']==14 and boundary['read_in_this_tranche'] is False)
 for f in load(W/'corpus/MANIFEST.json')['files']:check('frozen_corpus_member:'+f['path'],sha(W/'corpus'/f['path'])==f['sha256'])

 for z in before['canonical']:
  if z['path'].endswith(('unified_research_paper.tex','unified_research_paper.pdf')):check('paper_unchanged:'+z['path'],sha(R/z['path'])==z['sha256'])
 check('canonical_delta_paper_false',delta['paper_changed'] is False and delta['old_source_records_changed_only']==[cid])
 initial={z['path']:z for z in before['canonical']}
 for z in delta['files']:
  raw=gzip.decompress((W/z['before_snapshot']).read_bytes())
  check('delta_before:'+z['path'],hashlib.sha256(raw).hexdigest()==z['before_sha256'] and len(raw)==z['before_bytes'])
  check('delta_after:'+z['path'],sha(R/z['path'])==z['after_sha256'] and (R/z['path']).stat().st_size==z['after_bytes'])
  if z['path'] in initial:check('initial_snapshot_binding:'+z['path'],initial[z['path']]['sha256']==z['before_sha256'])
 bypath={z['path']:z for z in delta['files']}
 for z in fid['existing_dependency_evidence']:
  if sha(R/z['path'])!=z['sha256']:check('fidelity_old_evidence_snapshot:'+z['path'],z['path'] in bypath and bypath[z['path']]['before_sha256']==z['sha256'])
 for path in ['README_ZH.md','REPRODUCE.md','technical/ASSURANCE.md']:
  text=(B/path).read_text()
  check('live_view_1305:'+path,'1305' in text)
  if path!='REPRODUCE.md':check('live_view_844:'+path,'844' in text)
 failed=[];receipt_paths=[]
 for rp in sorted((W/'runs').glob('*/RECEIPT.json')):
  rr=load(rp);receipt_paths.append(str(rp.relative_to(W)))
  if 'success' in rr:
   check('retained_run_terminal:'+str(rp.relative_to(W)),rr.get('process_reaped') is True and rr.get('group_absent') is True)
   if not rr['success']:failed.append({'path':str(rp.relative_to(W)),'returncode':rr.get('returncode'),'reason':rr.get('reason'),'sha256':sha(rp)})
 check('failed_attempts_retained',len(failed)>=1,failed)

 ledger=load(V/'FINAL_CANONICAL_REVIEW_LEDGER.json');elapsed=time.monotonic()-start
 ledger['commands'].append({'label':'execute_final_canonical_review_after_owner_notification','inner_seconds':elapsed,'conservative_seconds':max(2,math.ceil(elapsed)),'new_corpus_source_lines':0})
 ledger['conservative_total_seconds']=sum(x['conservative_seconds'] for x in ledger['commands'])
 total=13+ledger['conservative_total_seconds']
 assert ledger['conservative_total_seconds']<=ledger['phase_command_cap_seconds'] and total<=65
 put(V/'FINAL_CANONICAL_REVIEW_LEDGER.json',ledger)
 report={'schema_version':1,'passed':True,'reviewer':'/root/corpus_f11','review_scope':'Post-integration canonical preservation, complete DG2 group, scoped fresh/guards/runtime bindings and retained semantic intake; independent of Lean authorship.',
  'checks':checks,'counts':[233,36,1,196],'only_original_changed':cid,'other_original_records_exactly_unchanged':232,
  'auxiliary_declarations':1305,'prior_theorem_prefix_preserved':1235,'new_authored_theorems':70,'complete_group_size':78,
  'selected_existing_theorems':8,'definitions_excluded':23,'generated_structure_support_excluded':0,'accepted_modules':75,'prior72_source_hashes_unchanged':True,
  'semantic_totals':[101,147,24296],'historical98_manual_and_inventory_prefixes_unchanged':True,'new_source_lines':844,
  'whole_corpus_denominator_complete':False,'remaining_frozen_groups':39,'unfrozen_initial_files':809,
  'uniform_candidate_global_dedup_complete':False,'OP1_OP4_pending_zero_credit':True,'paper_unchanged':True,'paper_pages_inherited':167,
  'new_full_union_replay':False,'fresh_scope':fresh['target'],'fresh_elapsed_seconds':fresh['elapsed_seconds_including_cleanup'],
  'runtime_bound_files':len(runtime['identities']),'runtime_absence_paths':len(runtime['absent_paths']),
  'runtime_identity_limitation':'Exact pre/post guard results and referenced manifest hashes checked; no redundant full identity scan or kernel replay by reviewer.',
  'retained_failed_receipts':failed,'terminal_run_receipts':receipt_paths,
  'resource_closure_scope':'All observed run receipts terminal/reaped, including failures and the sole fresh attempt; final owner resource accounting/package closure is separate.',
  'canonical_delta_file_count':len(delta['files']),'canonical_delta_binding':bind(W/'CANONICAL_DELTA.json'),
  'evidence':[bind(W/p) for p in ['BEFORE.json','INTEGRATION_CHECKS.json','COMPOSITION.json','STRICT_AUDIT.json','runs/fresh01/RECEIPT.json','guards/before_fresh.json','guards/after_fresh.json','RUNTIME_BINDINGS.json','review/FINAL_FIDELITY.json','corpus/MANIFEST.json','SOURCE_READ_LEDGER.json']],
  'command_budget':{'phase_cap_seconds':ledger['phase_command_cap_seconds'],'phase_conservative_seconds':ledger['conservative_total_seconds'],'previous_fidelity_conservative_seconds':13,'total_review_conservative_seconds':total,'review_allocation_seconds':65},
  'compiler_checker_data_execution':False,'canonical_mutations_by_reviewer':0,'new_corpus_reads_by_reviewer':0}
 put(V/'FINAL_CANONICAL_REVIEW.json',report)
 print(json.dumps({'passed':True,'sha256':sha(V/'FINAL_CANONICAL_REVIEW.json'),'checks':len(checks),'phase_conservative_seconds':ledger['conservative_total_seconds'],'total_review_seconds':total}))

if __name__=='__main__':
 start=time.monotonic()
 try:run()
 except BaseException as e:
  p=V/'FINAL_CANONICAL_REVIEW_LEDGER.json'
  if p.exists():
   ledger=load(p)
   ledger['commands'].append({'label':'failed_final_canonical_review_attempt_retained','conservative_seconds':max(2,math.ceil(time.monotonic()-start)),'error':str(e),'new_corpus_source_lines':0})
   ledger['conservative_total_seconds']=sum(x['conservative_seconds'] for x in ledger['commands']);put(p,ledger)
  put(V/('CANONICAL_REVIEW_FAILURE_'+str(time.time_ns())+'.json'),{'passed':False,'error':str(e),'traceback':traceback.format_exc()})
  raise
