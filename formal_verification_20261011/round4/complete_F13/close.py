"""Validate frozen F13 bytes, charge the whole finalization reserve, update status."""
import datetime,gzip,hashlib,json,os,time
from pathlib import Path
started=time.monotonic();W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent;D=W/'DELTA'
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def ref(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
assert not (W/'FINAL_CLOSURE.json').exists()
m=read(D/'MANIFEST.json');manifest_sha=sha(D/'MANIFEST.json')
for x in m['files']:
 p=D/x['path'];assert sha(p)==x['sha256'] and p.stat().st_size==x['bytes']
for x in m['canonical_bindings']+m['external_task_artifacts']:
 assert sha(R/x['path'])==x['sha256']
 assert hashlib.sha256(gzip.decompress((D/x['snapshot']).read_bytes())).hexdigest()==x['sha256']
for x in m['new_lean_bindings']:
 assert sha(R/x['path'])==x['sha256'] and sha(D/x['snapshot'])==x['sha256']
for x in m['external_immutable_references']+m['paper_unchanged_bindings']:assert sha(R/x['path'])==x['sha256']
c=R/'research/continuous_20261012';assert read(c/'CONTROL.json')['mode']=='active'
assert not any((c/n).exists() for n in ('STOP','STOP.json'))
receipts=[read(p) for p in (W/'runs').glob('*/RECEIPT.json')]
for x in receipts:
 assert x['process_reaped'] and x['group_absent']
 if 'cleanup_known' in x:assert x['cleanup_known'] and x['within_cap']
 else:assert x['elapsed_seconds']<=x['cap_seconds']
 pgid=x.get('pgid')
 if pgid:
  try:os.killpg(pgid,0)
  except ProcessLookupError:pass
  else:raise AssertionError(('Owned process group present',pgid))
fresh=read(W/'runs/fresh01/RECEIPT.json');assert fresh['success'] and fresh['identity_after_passed']
assert len(list((W/'runs').glob('fresh*')))==1
root_seconds=sum(x.get('elapsed_seconds',x.get('elapsed_seconds_including_cleanup',0)) for x in receipts if x.get('owner') not in ('selector','ce','semantic','review'))
guards_seconds=sum(read(p)['elapsed_seconds'] for p in (W/'guards').glob('*.json'))
overhead_seconds=sum(read(p)['uncovered_overhead_seconds'] for p in W.glob('DRIVER_*.json'))
account={'limit_seconds':1800,'agent_allocations_charged_in_full':{'selector':250,'ce':300,'semantic':45,'fidelity_review':65},'miscellaneous_command_reserve_seconds':40,'root_and_runtime_receipt_seconds':root_seconds,'identity_guard_seconds':guards_seconds,'uncovered_driver_seconds':overhead_seconds,'finalization_reserve_charged_in_full_seconds':120,'conservative_charged_seconds':700+root_seconds+guards_seconds+overhead_seconds+120,'fresh_attempts':1,'fresh_elapsed_seconds':fresh.get('elapsed_seconds_including_cleanup',fresh.get('elapsed_seconds')),'fresh_cap_seconds':read(W/'FRESH_ADMISSION.json')['cap_seconds'],'maximum_heavy_threads':2,'maximum_concurrent_checkers':1,'dependency_installs':0,'training_or_experiment_runs':0,'paper_compiles':0,'full_union_replays':0,'same_pinned_Lean_kernel':True,'all_owned_processes_reaped':True,'prior_F06_seconds_unchanged':1543.0796947509807,'prior_F07_seconds_unchanged':1739.5631546280347,'prior_F08_seconds_unchanged':865.3671103311353,'prior_F09_seconds_unchanged':89.77434391211625,'prior_F10_seconds_unchanged':1547.1582210831111,'prior_F11_seconds_unchanged':1565.4829692089993,'prior_F12_seconds_unchanged':1253.8040813339994}
assert account['conservative_charged_seconds']<1800,account
allpaths={p for p in W.rglob('*') if p.is_file()}|{R/x['path'] for x in m['canonical_bindings']+m['new_lean_bindings']}
allpaths.add(c/'status/formal.json')
logical=sum(p.stat().st_size for p in allpaths);allocated=sum(p.stat().st_blocks*512 for p in allpaths)
storage={'limit_bytes':256*1024**2,'retained_task_files_and_full_canonical_overwrites_and_new_Lean_files':len(allpaths),'logical_bytes_before_final_records':logical,'allocated_file_bytes_before_final_records':allocated,'final_records_status_and_handoff_reserve_bytes':1024**2,'conservative_total_bytes':max(logical,allocated)+1024**2,'basis':'Every retained F13 file, full sizes of overwritten canonical files, new Lean sources and objects, full formal status, plus final-record/handoff reserve. Prior immutable packages are references, not copies.','APFS_volume_delta_certified':False}
assert storage['conservative_total_bytes']<storage['limit_bytes'],storage
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
v={'verified_at_utc':now,'manifest_sha256':manifest_sha,'all_payload_hashes_and_sizes_match':True,'all_canonical_and_task_compressed_snapshots_match':True,'new_Lean_source_and_object_snapshots_match':True,'all_external_prior_references_match':True,'paper_unchanged':True,'file_count':len(m['files']),'canonical_file_count':len(m['canonical_bindings']),'new_lean_file_count':len(m['new_lean_bindings']),'external_task_file_count':len(m['external_task_artifacts']),'validation_seconds_before_final_writes':time.monotonic()-started}
write(W/'FINAL_FREEZE_VERIFICATION.json',v)
assert read(W/'PACKAGE_RECEIPT.json')['elapsed_seconds']+time.monotonic()-started<115,'Reserve at least5s for final success writes'
closure={'task':m['task'],'status':'complete_bounded_task_ready_for_coordinator_intake','closed_at_utc':now,'manifest':str((D/'MANIFEST.json').relative_to(R)),'manifest_sha256':manifest_sha,'counts':m['counts'],'scope':m['scope'],'original_changed_only':'F09-round4-DG3','complete_declaration_group_count':m['complete_declaration_group_count'],'paper_unchanged':m['paper_unchanged_bindings'],'paper_pages':167,'accounting':account,'storage':storage,'final_verification':ref(W/'FINAL_FREEZE_VERIFICATION.json'),'independent_canonical_review':ref(W/'review/FINAL_CANONICAL_REVIEW.json'),'next_unread_boundary':read(W/'corpus/STAGED_MANUAL_SOURCES.json')['live_priority_replacement']['next_precise_unread_boundary'],'candidate_pending_global_dedup':'CAND-F10-uniform-objective-transfer','orientation_queue_registration_credit':0,'orientation_queue_proof_credit':0,'DG4_pending':True,'semantic_denominator_complete':False,'global_research_gate':'not_met','global_full_formal_gate':'not_met'}
write(W/'FINAL_CLOSURE.json',closure)
p=c/'status/formal.json';prior=read(p)
status={**prior,'task_id':m['task'],'state':'ready_for_review','status':'ready_for_review','updated_at_utc':now,'current_question':'Original DG3 and bounded semantic corpus integration complete; coordinator independent intake.','completed_claims_or_experiments':{'new_original_completions':1,'canonical_complete_original_proofs':37,'checked_refutations':1,'source_records':233,'unfinished_registered':195,'canonical_scoped_declarations':1373,'canonical_modules':79,'new_DG_pending':1,'manual_distinct_full_sources':104,'manual_path_copies':150,'manual_lines':24355,'experiments':0},'remaining':['195 registered originals unfinished, including DG4','Next semantic boundary phase4/publication/finite/manuscript/numerical_table.tex:1-16','Uniform-objective-transfer candidate pending global deduplication','Orientation OP1-OP4 core sources read; full dependency review and global deduplication pending with zero new claim/proof credit','Semantic denominator incomplete; both global gates not_met'],'next_action':'Coordinator independent intake of immutable F13 delta; subsequent work needs a new bounded assignment.','artifacts':prior['artifacts']+[ref(D/'MANIFEST.json'),ref(W/'FINAL_CLOSURE.json'),ref(W/'FINAL_FREEZE_VERIFICATION.json')],'cumulative_compute':{**prior['cumulative_compute'],'current_F13':account},'current_batch_evidence':{'canonical_DG3_completed':True,'exact_group_count':m['complete_declaration_group_count'],'new_theorems':68,'new_definitions_not_theorem_credit':23,'generated_structure_support_excluded':0,'new_public_declarations':91,'accepted_scope_is_compositional':True,'full79_fresh_VerifyAll_success':False,'fresh_attempts':1,'fresh_success':True,'semantic_source_record_credit':0,'semantic_proof_credit':0,'all_owned_processes_reaped':True},'closure_manifest':closure['manifest'],'closure_manifest_sha256':manifest_sha,'current_batch_admission':str((W/'ADMISSION.json').relative_to(R)),'current_batch_command_wall_seconds':account['conservative_charged_seconds'],'current_milestone':'canonical_integration_complete_ready_for_intake','message_ids':prior.get('message_ids',[]),'historical_status_snapshot':str((W/'PRIOR_FORMAL_STATUS.json.gz').relative_to(R)),'current_package':str(W.relative_to(R)),'child_states':{'/root/dg1_forward':'completed_idle','/root/dg1_adam':'completed_idle','/root/corpus_f11':'completed_idle'}}
status.pop('current_F13_evidence',None)  # Remove the pre-promotion working-status snapshot.
write(p,status)
write(B/'round4/LATEST_F13_CHECKPOINT.json',{'path':closure['manifest'],'sha256':manifest_sha,'counts':m['counts'],'paper_unchanged':True})
write(W/'FINALIZATION_RECEIPT.json',{'success':True,'package_seconds':read(W/'PACKAGE_RECEIPT.json')['elapsed_seconds'],'close_seconds_before_receipt':time.monotonic()-started,'charged_to_full120_seconds_reserve':True,'manifest_sha256':manifest_sha})
assert read(W/'PACKAGE_RECEIPT.json')['elapsed_seconds']+time.monotonic()-started<120
print(json.dumps({'manifest_sha256':manifest_sha,'closure_sha256':sha(W/'FINAL_CLOSURE.json'),'accounting':account,'storage':storage}))
