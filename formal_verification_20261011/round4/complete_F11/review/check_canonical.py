"""Run only after owner announces actual integration and rendered-view completion."""
from pathlib import Path
import json,gzip,hashlib,time,traceback,collections
R=Path(__file__).resolve().parents[4];B=R/'formal_verification_20261011';W=Path(__file__).resolve().parents[1];V=W/'review'
def load(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def bind(p):return {'path':str(p.relative_to(R)),'sha256':sha(p),'bytes':p.stat().st_size}
def old(rel):return json.loads(gzip.decompress((W/'before'/(rel.replace('/','__')+'.gz')).read_bytes()))

def run():
 start=time.monotonic();assert not(R/'research/continuous_20261012/STOP.json').exists();assert load(R/'research/continuous_20261012/CONTROL.json')['mode']=='active'
 checks=[]
 def check(name,ok,detail=None):
  checks.append({'check':name,'passed':bool(ok),'detail':detail});assert ok,name
 before=load(W/'BEFORE.json');delta=load(W/'CANONICAL_DELTA.json');composition=load(W/'COMPOSITION.json');fid=load(V/'FINAL_FIDELITY.json');fresh=load(W/'runs/fresh01/RECEIPT.json');prior=load(W/'guards/before_fresh.json');after=load(W/'guards/after_fresh.json');runtime=load(W/'RUNTIME_BINDINGS.json');strict=load(W/'STRICT_AUDIT.json')
 check('fresh_single_scoped_success',fresh['success'] and fresh['returncode']==0 and fresh['identity_after_passed'] and fresh['target']=='VerifyGaugeTranslation' and fresh['command'][-2:]==['--fresh','VerifyGaugeTranslation'])
 check('fresh_terminal_cleanup_and_cap',all(fresh[k] for k in ['process_reaped','group_absent','cleanup_known','within_cap','normal_exit_zero']) and not fresh['cleanup_errors'] and fresh['elapsed_seconds_including_cleanup']<=fresh['cap_seconds'])
 check('one_fresh_attempt',len([p for p in (W/'runs').glob('fresh*') if p.is_dir()])==1)
 check('both_identity_guards_passed',prior['passed'] and after['passed'] and not prior['errors'] and not after['errors'])
 check('guard_approved_hashes_same',prior['approved_hashes']==after['approved_hashes'])
 for p,h in after['approved_hashes'].items():check('approved_artifact_hash:'+p,sha(W/p)==h)
 check('runtime_reference',fresh['runtime_bindings_sha256']==sha(W/'RUNTIME_BINDINGS.json'))
 check('fidelity_reference',fresh['fidelity_sha256']==sha(V/'FINAL_FIDELITY.json'))
 check('driver_reference',fresh['driver_sha256']==sha(W/'replay_driver.py'))
 check('environment_policy_reference',fresh['environment_policy_sha256']==sha(W/'ENVIRONMENT_POLICY.json'))
 check('guard_bound_counts',prior['bound_files']==after['bound_files']==len(runtime['identities']) and prior['absence_paths']==after['absence_paths']==len(runtime['absent_paths']))
 check('strict_fidelity_complete',strict['passed'] and fid['full_original_pass'] and strict['new_theorems']==70 and strict['definitions_not_theorem_credit']==25 and strict['generated_structure_support_not_theorem_credit']==8)
 for z in strict['sources']:check('strict_source_hash:'+z['path'],sha(B/z['path'])==z['sha256'])
 oldreg=old('audit/claim_registry.json');reg=load(B/'audit/claim_registry.json');oldclaims={c['id']:c for c in oldreg['claims']};claims={c['id']:c for c in reg['claims']};cid='F09-round4-DG1'
 check('original_denominator_unchanged',len(claims)==len(oldclaims)==233 and set(claims)==set(oldclaims))
 changed=[k for k in oldclaims if oldclaims[k]!=claims[k]];check('only_DG1_changed',changed==[cid],changed)
 check('233_35_1_197',sum(c['status']=='kernel_checked_faithful' for c in reg['claims'])==35 and before['counts']==[233,34,1,198] and claims[cid]['status']=='kernel_checked_faithful',{'complete':35,'refutation_preserved_by_other232_equality':1,'unfinished':197})
 check('original_text_and_hash_preserved',claims[cid]['original_statement']==oldclaims[cid]['original_statement'] and claims[cid]['statement_sha256']==oldclaims[cid]['statement_sha256']==load(W/'ORIGINAL_RECORD.json')['statement_sha256'])
 check('DG1_paper_mapping_unchanged',claims[cid]['paper']==oldclaims[cid]['paper'])
 for k in ['F09-round4-DG2','F09-round4-DG3','F09-round4-DG4']:
  if k in claims:check(k+'_unchanged',claims[k]==oldclaims[k])
 new=load(W/'VERIFIED_THEOREMS.json');ov=old('technical/verified_declarations.json');cv=load(B/'technical/verified_declarations.json');check('old1165_exports_prefix_unchanged',len(ov)==1165 and cv[:1165]==ov);check('exact70_theorem_append',len(cv)==1235 and cv[1165:]==new and len(new)==70)
 newnames={x['declaration'] for x in new};group=fid['claims'][cid]['complete_declaration_group'];inherited=[x['declaration'] for x in fid['existing_dependency_refs']]
 check('full79_theorem_group',len(group)==79 and len(set(group))==79 and len(inherited)==9 and set(group)==newnames|set(inherited) and claims[cid]['lean']['declaration']==group)
 defs=load(W/'AUDITED_DEFINITIONS.json');check('25defs_8support_no_theorem_credit',len(defs)==33 and not ({x['declaration'] for x in defs}&{x['declaration'] for x in cv}))
 dep=load(B/'technical/lean_direct_dependencies.json');od=old('technical/lean_direct_dependencies.json');check('old_direct_dependencies_unchanged',dep[:len(od)]==od)
 scope=load(B/'technical/build_scope.json');os=old('technical/build_scope.json');modules=['Project.GaugeTranslation'+x for x in ['Basic','Gradient','Adam','Source']];check('72module_union',scope['included_modules']==os['included_modules']+modules and len(set(scope['included_modules']))==72 and scope['accepted_declarations']==1235)
 check('Basic_has_zero_theorem_credit',not any(x['module']=='Project.GaugeTranslationBasic' for x in cv))
 for z in before['lean_before']:check('prior_Lean_source:'+z['path'],sha(R/z['path'])==z['sha256'])
 check('composition_current',composition['accepted_modules']==72 and composition['accepted_scoped_declarations']==1235 and composition['new_complete_original']==cid and composition['complete_group']==group and composition['new_theorems']==70 and composition['inherited_group_declarations']==9 and composition['definitions_not_theorem_credit']==25 and composition['generated_structure_support_not_theorem_credit']==8)
 check('no_full_union_or_global_completion_claim',composition['full_union_fresh_VerifyAll_success'] is False and composition['semantic_denominator_complete'] is False and composition['global_research_gate']==composition['global_full_formal_gate']=='not_met')
 check('both_canonical_composition_views_match',load(B/'technical/kernel_replay.json')==composition and load(B/'technical/accepted_scope_evidence.json')==composition)
 for k,v in composition.items():
  if isinstance(v,dict) and 'path' in v and 'sha256' in v:check('composition_ref:'+k,sha(R/v['path'])==v['sha256'])
 m=load(B/'round4/manual_semantic_reviews.json');om=old('round4/manual_semantic_reviews.json');inv=load(B/'round4/source_semantic_inventory.json');oi=old('round4/source_semantic_inventory.json');sem=load(W/'corpus/STAGED_MANUAL_SOURCES.json');check('historical94_manual_records_unchanged',len(om['sources'])==94 and m['sources'][:94]==om['sources']);check('historical94_inventory_records_unchanged',len(oi['sources'])==94 and inv['sources'][:94]==oi['sources']);check('exact_four_manual_appends',m['sources'][94:]==sem['sources'] and len(m['sources'])==len(inv['sources'])==98)
 p=load(B/'round4/audit_progress.json');check('semantic98_144_23908',[p[k] for k in ['frozen_groups_fully_read_in_round4','frozen_path_copies_covered_in_round4','frozen_source_lines_read_in_round4']]==[98,144,23908]);cov=load(B/'round4/corpus_coverage.json');check('42_pending_809_unfrozen',sum(g['status']=='pending_individual_pass' for g in cov['frozen_groups'])==42 and len(cov['unfrozen_initial_text_files'])==809 and p['pending_frozen_exact_byte_groups']==42)
 oldcov=old('round4/corpus_coverage.json');changed_cov=[(a['sha256'],a['status'],b['status']) for a,b in zip(oldcov['frozen_groups'],cov['frozen_groups']) if a!=b];check('only_four_coverage_groups_changed',len(changed_cov)==4 and all(a=='pending_individual_pass' and b=='full_file_inventory_pass' for _,a,b in changed_cov))
 cand=inv['F11_semantic_tranche']['candidate_obligations_pending_global_dedup'];check('uniform_candidate_remains_pending',len(cand)==1 and cand[0]['id']=='CAND-F10-uniform-objective-transfer' and cand[0]['global_dedup_complete'] is False)
 check('semantic_no_original_or_proof_credit',sem['source_record_credit_applied']==sem['proof_credit_applied']==0 and m['F11_semantic_tranche']['no_source_or_proof_credit'])
 sourceledger=load(W/'SOURCE_READ_LEDGER.json');check('733_unique_source_line_charge',sem['new_line_accounting']['conservative_total_max']==561 and sourceledger['conservative_unique_source_lines']==172 and 561+172==733<=1000)
 check('next_precise_unread',inv['next_unprocessed_segment']['path']=='phase2/manuscript/experiments.tex' and inv['next_unprocessed_segment']['line_start']==1 and inv['next_unprocessed_segment']['line_end']==355 and inv['next_unprocessed_segment']['read_in_this_tranche'] is False)
 paper=[z for z in before['canonical'] if z['path'].endswith(('unified_research_paper.tex','unified_research_paper.pdf'))]
 for z in paper:check('paper_unchanged:'+z['path'],sha(R/z['path'])==z['sha256'])
 check('canonical_delta_paper_false',delta['paper_changed'] is False and delta['old_source_records_changed_only']==[cid])
 initial={z['path']:z for z in before['canonical']};deltabind=[]
 for z in delta['files']:
  raw=gzip.decompress((W/z['before_snapshot']).read_bytes());check('delta_before:'+z['path'],hashlib.sha256(raw).hexdigest()==z['before_sha256'] and len(raw)==z['before_bytes'])
  check('delta_after:'+z['path'],sha(R/z['path'])==z['after_sha256'] and (R/z['path']).stat().st_size==z['after_bytes'])
  if z['path'] in initial:check('initial_snapshot_binding:'+z['path'],initial[z['path']]['sha256']==z['before_sha256'])
  deltabind.append(z['path'])
 # The fidelity review binds pre-integration canonical evidence; resolve those exact bytes through the saved delta snapshot.
 bypath={z['path']:z for z in delta['files']}
 for z in fid['existing_dependency_evidence']:
  if sha(R/z['path'])!=z['sha256']:
   check('fidelity_old_evidence_snapshot:'+z['path'],z['path'] in bypath and bypath[z['path']]['before_sha256']==z['sha256'])
 for path in ['README_ZH.md','REPRODUCE.md','technical/ASSURANCE.md']:
  s=(B/path).read_text();check('live_view_1235:'+path,'1235' in s)
  if path!='REPRODUCE.md':check('live_view_733:'+path,'733' in s)
 ledger=load(V/'FINAL_CANONICAL_REVIEW_LEDGER.json');elapsed=time.monotonic()-start;ledger['commands'].append({'label':'execute_final_canonical_review_after_owner_notification','inner_seconds':elapsed,'conservative_seconds':max(2,elapsed+0.5)});ledger['conservative_total_seconds']=sum(x['conservative_seconds'] for x in ledger['commands']);assert ledger['conservative_total_seconds']<=25;put(V/'FINAL_CANONICAL_REVIEW_LEDGER.json',ledger)
 report={'schema_version':1,'passed':True,'reviewer':'/root/corpus_f11','review_scope':'post-integration canonical records, prefix preservation, exact group, scoped fresh receipt/guard reference bindings and retained source inventory','checks':checks,'counts':[233,35,1,197],'only_original_changed':cid,'auxiliary_declarations':1235,'new_authored_theorems':70,'complete_group_size':79,'selected_existing_theorems':9,'definitions_excluded':25,'generated_structure_support_excluded':8,'accepted_modules':72,'semantic_totals':[98,144,23908],'new_source_lines':733,'whole_corpus_denominator_complete':False,'remaining_frozen_groups':42,'unfrozen_initial_files':809,'uniform_candidate_global_dedup_complete':False,'paper_unchanged':True,'paper_pages_inherited':167,'new_full_union_replay':False,'fresh_scope':fresh['target'],'fresh_elapsed_seconds':fresh['elapsed_seconds_including_cleanup'],'runtime_bound_files':len(runtime['identities']),'runtime_absence_paths':len(runtime['absent_paths']),'runtime_identity_limitation':'Exact pre/post guard results and referenced manifest hashes checked here; no redundant third full25k-file identity scan or kernel replay performed.','canonical_delta_file_count':len(delta['files']),'canonical_delta_binding':bind(W/'CANONICAL_DELTA.json'),'evidence':[bind(W/p) for p in ['BEFORE.json','INTEGRATION_CHECKS.json','COMPOSITION.json','STRICT_AUDIT.json','runs/fresh01/RECEIPT.json','guards/before_fresh.json','guards/after_fresh.json','RUNTIME_BINDINGS.json','review/FINAL_FIDELITY.json','corpus/MANIFEST.json','SOURCE_READ_LEDGER.json']],'command_budget':{'phase_cap_seconds':25,'phase_conservative_seconds':ledger['conservative_total_seconds'],'previous_fidelity_conservative_seconds':17,'total_review_conservative_seconds':17+ledger['conservative_total_seconds'],'review_allocation_seconds':65},'compiler_checker_data_execution':False,'canonical_mutations_by_reviewer':0,'new_corpus_reads_by_reviewer':0}
 put(V/'FINAL_CANONICAL_REVIEW.json',report);print(json.dumps({'passed':True,'sha256':sha(V/'FINAL_CANONICAL_REVIEW.json'),'checks':len(checks),'phase_conservative_seconds':ledger['conservative_total_seconds']}))
if __name__=='__main__':run()
