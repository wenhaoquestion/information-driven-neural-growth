"""Final small closure write, covered by the retained conservative command allowance."""
import datetime,hashlib,importlib.util,json,time
from pathlib import Path
t=time.monotonic();W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
assert read(R/'research/continuous_20261012/CONTROL.json')['mode']=='active'
assert not any((R/'research/continuous_20261012'/n).exists() for n in ['STOP','STOP.json'])
assert not (W/'FINAL_CLOSURE.json').exists()
spec=importlib.util.spec_from_file_location('f08_runner',W/'checker_runner.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
result=read(W/'DELTA/RESULT.json');verification=read(W/'DELTA_VERIFICATION.json');resource=read(W/'RESOURCE_SNAPSHOT.json')
assert verification['all_packaged_hashes_and_sizes_match']
helpers=[read(p) for p in sorted((W/'helpers').glob('*/RECEIPT.json'))]
attempts=[read(p) for p in sorted((W/'attempts').glob('*/RECEIPT.json'))]
guards=[read(p) for p in sorted((W/'guards').glob('*.json'))]
drivers=[read(p) for p in sorted(W.glob('DRIVER_*.json'))]
review_seconds=sum(json.loads(x)['elapsed_monotonic_seconds'] for x in (W/'review/REVIEW_COMMAND_LEDGER.jsonl').read_text().splitlines())
assert all(x['process_reaped'] for x in helpers+attempts)
assert all(x['process_group_absent_after_reap'] for x in attempts)
files=set(p for p in W.rglob('*') if p.is_file())|{B/p for p in resource['storage']['changed_cache_paths']}
logical=sum(p.stat().st_size for p in files);allocated=sum(p.stat().st_blocks*512 for p in files)
charged=m.charges();assert charged<=1800 and max(logical,allocated)+16*1024**2<256*1024**2
refs=[]
for name in ['DELTA/MANIFEST.json','DELTA_VERIFICATION.json','RESOURCE_SNAPSHOT.json','RUNTIME_BINDINGS.json','review/LAUNCH_REVIEW.json','review/BINDINGS_REVIEW.json']:
    p=W/name;refs.append({'path':str(p.relative_to(R)),'sha256':sha(p)})
final={'task_id':'R04-F08-B3-REPLAY-RECOVERY-01','completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'disposition':result['disposition'],'fresh_success':result['fresh_success'],'canonical_counts_unchanged':result['canonical_counts_unchanged'],'references':refs,'command_accounting':{'cumulative_seconds':charged,'limit_seconds':1800,'remaining_seconds':1800-charged,'helper_count':len(helpers),'helper_seconds':sum(x['elapsed_seconds_including_reap'] for x in helpers),'guard_count':len(guards),'guard_seconds':sum(x['elapsed_seconds'] for x in guards),'checker_count':len(attempts),'checker_seconds':sum(x['elapsed_seconds_including_reap'] for x in attempts),'reviewer_metadata_seconds':review_seconds,'uncovered_driver_overhead_seconds':sum(x['uncovered_driver_overhead_seconds'] for x in drivers),'conservative_miscellaneous_seconds':read(W/'UNWRAPPED_READ_ACCOUNTING.json')['conservative_charged_seconds'],'diagnostic_seconds':sum(x['elapsed_seconds_including_reap'] for x in attempts if x['kind']=='diagnostic'),'fresh_seconds':sum(x['elapsed_seconds_including_reap'] for x in attempts if x['kind']=='fresh'),'helper_failures_retained':sum(not x['normal_exit_zero'] for x in helpers),'checker_failures_retained':sum(not x['normal_exit_zero'] for x in attempts),'prior_F06_seconds':1543.0796947509807,'prior_F07_seconds':1739.5631546280347,'budget_reset':False,'reasoning_orchestration':'Unmeasured, not asserted zero; small untimed shell/read/edit/finalization commands have 50 conservative seconds charged.'},'storage':{'known_files':len(files),'known_logical_bytes':logical,'known_allocated_file_bytes':allocated,'reserve_bytes':16*1024**2,'bounded_bytes_including_reserve':max(logical,allocated)+16*1024**2,'limit_bytes':256*1024**2,'new_cache_or_package_files':resource['storage']['new_cache_or_package_file_count'],'physical_volume_delta_certified':False,'APFS_sharing_and_filesystem_metadata_unknown':True,'final_closure_status_handoff_growth':'Covered by retained16MiB reserve; no old package recursively copied.'},'processes':{'all_owned_helpers_returned_reaped':True,'all_owned_checker_processes_reaped_and_groups_absent':True,'active_owned_checker_processes':0,'no_project_or_dependency_rebuild_commands_in_F08':True,'metadata_Lean_run_invocations_including_failed':2,'children':'All child review work completed; compiler children remain idle.'},'next_action':result['remaining'],'research_gate':'not_met','full_formal_gate':'not_met','semantic_denominator_complete':False,'no_canonical_mutation':True,'closure_body_measured_before_serialization_seconds':time.monotonic()-t,'closure_body_charge':'Included in conservative20second RESUME03 addition; not additionally double-counted.'}
review_rows=[json.loads(x) for x in (W/'review/REVIEW_COMMAND_LEDGER.jsonl').read_text().splitlines()]
final['command_accounting'].update({'reviewer_metadata_failures_retained':sum(x['result']!='passed' for x in review_rows),'reviewer_conservative_unmeasured_allowance_included_seconds':sum(x['elapsed_monotonic_seconds'] for x in review_rows if 'timing_basis' in x),'driver_invocations':len(drivers),'driver_failures_retained':sum(bool(x['failure']) for x in drivers)})
if (W/'review/FINAL_BOUNDARY_REVIEW.json').exists():
    p=W/'review/FINAL_BOUNDARY_REVIEW.json';final['references'].append({'path':str(p.relative_to(R)),'sha256':sha(p)})
write(W/'FINAL_CLOSURE.json',final)
s=read(R/'research/continuous_20261012/status/formal.json')
s.update({'state':'ready_for_review','updated_at_utc':final['completed_utc'],'current_question':'F08 bounded execution closed; independent coordinator intake required.','next_action':result['remaining'][0],'current_milestone':result['disposition'],'current_batch_command_wall_seconds':charged,'current_batch_command_wall_seconds_completed':charged,'current_batch_running_replay_reservation_seconds':0,'closure_manifest':str((W/'DELTA/MANIFEST.json').relative_to(R)),'closure_manifest_sha256':sha(W/'DELTA/MANIFEST.json'),'current_final_closure':{'path':str((W/'FINAL_CLOSURE.json').relative_to(R)),'sha256':sha(W/'FINAL_CLOSURE.json')},'active_children':[],'child_states':{'/root/b1_spectral':'completed_idle','/root/b2_hessian':'completed_idle','/root/source_delta_review':'completed_idle'},'automatic_continuation_allowed':False})
s['pause_after_current']={'prior_requests':['SLEEP01','STOP02','STOP03'],'superseded_by':'RESUME03','human_resume_currently_effective':True,'bounded_F08_work_closed_no_automatic_retry':True}
s['cumulative_compute'].update({'F08_command_seconds_recorded_plus_conservative_misc':charged,'F08_metadata_helper_seconds':final['command_accounting']['helper_seconds'],'F08_reviewer_recorded_seconds':review_seconds,'F08_conservative_misc_seconds':50,'current_known_parent_processes':0,'checker_attempts':len(attempts),'fresh_attempts':sum(x['kind']=='fresh' for x in attempts),'metadata_helper_failures_retained':final['command_accounting']['helper_failures_retained']})
s['current_batch_evidence'].update({'fresh_success':result['fresh_success'],'canonical_B3_accepted':False,'proposed_integration_only':result['fresh_success'],'checker_attempts':result['checker_attempts']})
s['artifacts']+=refs+[{'path':str((W/'FINAL_CLOSURE.json').relative_to(R)),'sha256':sha(W/'FINAL_CLOSURE.json')}]
write(R/'research/continuous_20261012/status/formal.json',s)
print(json.dumps({'closure_sha256':sha(W/'FINAL_CLOSURE.json'),'cumulative_seconds':charged,'known_logical_bytes':logical,'known_allocated_bytes':allocated,'fresh_success':result['fresh_success']}))
