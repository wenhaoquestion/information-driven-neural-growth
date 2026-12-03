"""Verify the immutable F14 delivery, retain all prior accounting, publish shared-file handoff."""
import datetime,gzip,hashlib,json,pathlib,time
W=pathlib.Path(__file__).resolve().parent;B=W.parents[1];R=B.parent;D=W/'DELTA'
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def ref(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
t=time.monotonic();control=R/'research/continuous_20261012';assert read(control/'CONTROL.json')['mode']=='active' and not (control/'STOP.json').exists()
m=read(D/'MANIFEST.json')
payload_review=read(W/'review/FINAL_PAYLOAD_REVIEW.json');assert payload_review['passed'] and payload_review['manifest_sha256']==sha(D/'MANIFEST.json')
assert read(W/'review/ACTUAL_RUNTIME_REVIEW.json')['passed']
for x in m['files']:
 p=D/x['path'];assert p.stat().st_size==x['bytes'] and sha(p)==x['sha256']
for x in m['canonical_bindings']+m['external_task_artifacts']:
 assert sha(R/x['path'])==x['sha256']
 assert hashlib.sha256(gzip.decompress((D/x['snapshot']).read_bytes())).hexdigest()==x['sha256']
for x in m['new_lean_bindings']:
 assert sha(R/x['path'])==x['sha256'] and sha(D/x['snapshot'])==x['sha256']
for x in m['external_immutable_references']+m['paper_unchanged_bindings']:assert sha(R/x['path'])==x['sha256']
fresh=read(W/'runs/fresh01/RECEIPT.json');assert fresh['success'] and fresh['cleanup_known'] and read(W/'FRESH_RESULT.json')['passed']
assert len(list((W/'runs').glob('fresh*')))==1
from source.supervisor import snapshot
rows=snapshot();assert not any(r['pgid']==fresh['pid'] for r in rows),'new same-number group needs identity reconciliation; no signals'
old=W.parent/'complete_F13';assert sha(old/'runs/fresh01/RECEIPT.json')=='6f85d0bcf4520dd11c6a14df062f307ea1a2a6e0dcbc21400549cdd994ace8c7'
alloc=read(W/'BUDGET.json')['allocations_charged_in_full_seconds'];assert sum(alloc.values())==1800
account={'limit_seconds':1800,'conservative_charged_seconds':sum(alloc.values()),'allocations_charged_in_full_seconds':alloc,'fresh_attempts_consumed':1,'fresh_measured_seconds':fresh['elapsed_seconds_including_cleanup'],'fresh_cap_seconds':900,'prior_F13_charge_seconds_unchanged':1769.512128876002,'prior_F13_exit_reap_still_unknown':True,'unused_F13_budget_reused':False,'maximum_Lean_workers':2,'training_runs':0,'dependency_rebuilds':0,'full_union_replays':0,'paper_compiles':0,'accounting_note':'All root, reviewer and finalization allocations and the full fresh reservation charged, including failed test harness and read/write commands; actual fresh shown separately, no refund or second slot.'}
paths={p for p in W.rglob('*') if p.is_file()}|{R/x['path'] for x in m['canonical_bindings']+m['new_lean_bindings']}
logical=sum(p.stat().st_size for p in paths);allocated=sum(p.stat().st_blocks*512 for p in paths)
storage={'logical_bytes_before_final_records':logical,'allocated_file_bytes_before_final_records':allocated,'final_status_handoff_reserve_bytes':1048576,'conservative_total_bytes':max(logical,allocated)+1048576,'cap_bytes':268435456,'physical_APFS_volume_delta_certified':False};assert storage['conservative_total_bytes']<=storage['cap_bytes']
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
verification={'passed':True,'at_utc':now,'manifest':ref(D/'MANIFEST.json'),'payload_files_verified':len(m['files']),'canonical_and_task_snapshots_match':True,'external_bindings_match':True,'paper_unchanged':True,'F14_fresh_process_reaped_and_group_absent':True,'F13_unknown_exit_unchanged':True,'validation_seconds':time.monotonic()-t}
write(W/'FINAL_FREEZE_VERIFICATION.json',verification)
closure={'task_id':'R04-F14-DG3-RECOVERY01','state':'owner_complete_pending_coordinator_intake','closed_at_utc':now,'manifest':ref(D/'MANIFEST.json'),'verification':ref(W/'FINAL_FREEZE_VERIFICATION.json'),'counts':m['counts'],'original_changed_only':'F09-round4-DG3','coordinator_accepted_baseline':[233,36,1,196],'owner_completed_counts':[233,37,1,195],'owner_semantic_totals':[104,150,24355],'coordinator_accepted_semantic_baseline':[101,147,24296],'paper_pages':167,'paper_unchanged':True,'accounting':account,'storage':storage,'independent_reviews':[ref(W/'review/DG3_FIDELITY.json'),ref(W/'review/SUPERVISOR_REVIEW.json'),ref(W/'review/FINAL_CANONICAL_REVIEW.json'),ref(W/'review/FINAL_PACKAGING_REVIEW.json'),ref(W/'semantic/REVIEW.json'),ref(W/'review/ACTUAL_RUNTIME_REVIEW.json'),ref(W/'review/FINAL_PAYLOAD_REVIEW.json')],'next_steps':['Coordinator independent intake of frozen F14 delta','DG4 remains pending; future proof work needs a distinct bounded assignment','Next semantic boundary: phase4/publication/finite/manuscript/numerical_table.tex lines1-16','OP1-OP4 full dependency review and global dedup remain pending','CAND-F10-uniform-objective-transfer global dedup remains pending'],'semantic_denominator_complete':False,'global_research_gate':'not_met','global_full_formal_gate':'not_met'}
write(W/'FINAL_CLOSURE.json',closure)
p=control/'status/formal.json';status=read(p);status.update(task_id=closure['task_id'],state='ready_for_review',status='ready_for_review',updated_at_utc=now,current_milestone='owner_complete_pending_coordinator_intake',current_question='DG3 recovery, semantic delta and canonical integration completed; awaiting coordinator independent intake.',next_action='Coordinator intake of immutable F14 delivery; no second fresh attempt.',remaining=closure['next_steps'][1:]+['Both global gates remain not_met'],current_batch_evidence={'new_original_credit_owner_complete':1,'coordinator_acceptance':'pending','fresh_attempts_consumed':1,'fresh_success':True,'semantic_integration':True,'canonical_integration':True,'F13_historical_unknown_exit_preserved':True},completed_claims_or_experiments={'source_records':233,'canonical_complete_original_proofs':37,'checked_refutations':1,'unfinished_registered':195,'canonical_scoped_declarations':1373,'canonical_modules':79,'new_original_completions':1,'manual_distinct_full_sources':104,'manual_path_copies':150,'manual_lines':24355,'experiments':0},coordinator_accepted_counts=[233,36,1,196],coordinator_accepted_semantic_counts=[101,147,24296],closure_manifest=str((D/'MANIFEST.json').relative_to(R)),closure_manifest_sha256=sha(D/'MANIFEST.json'),current_batch_admission=str((W/'FRESH_ADMISSION.json').relative_to(R)),current_batch_command_wall_seconds=1800,owned_running_processes=0,owned_live_process_groups=0)
status['cumulative_compute']['current_F14']=account;status['artifacts'] += [ref(D/'MANIFEST.json'),ref(W/'FINAL_CLOSURE.json'),ref(W/'FINAL_FREEZE_VERIFICATION.json')]
status['child_states']={'/root/dg3_fidelity':'completed_review','/root/semantic_intake':'completed_review','/root/supervisor_review':'completed_review'}
status['message_ids']=list(dict.fromkeys(status.get('message_ids',[])+['R04-F14-C001']))
status['last_delivery']={'message_id':'R04-F14-C001','state':'shared_file_ready_pending_coordinator_intake','stable_handoff':'research/continuous_20261012/messages/formal/R04-F14_HANDOFF.json','retry_count':0}
status.pop('current_F13_evidence',None)
write(p,status)
write(control/'messages/formal/R04-F14_HANDOFF.json',{'message_id':'R04-F14-C001','task_id':closure['task_id'],'delivery':'shared_files_only','requested_action':'Independent coordinator intake; no new compute or additional fresh retry implied.','closure':ref(W/'FINAL_CLOSURE.json'),'manifest':ref(D/'MANIFEST.json'),'owner_completed_counts':[233,37,1,195],'accepted_baseline_unchanged_until_intake':[233,36,1,196],'semantic_totals':[104,150,24355],'F13_unknown_exit_preserved':True,'both_global_gates':'not_met'})
write(B/'round4/LATEST_F14_CHECKPOINT.json',{'manifest':ref(D/'MANIFEST.json'),'closure':ref(W/'FINAL_CLOSURE.json'),'state':'owner_complete_pending_coordinator_intake'})
print(json.dumps({'closure_sha256':sha(W/'FINAL_CLOSURE.json'),'manifest_sha256':sha(D/'MANIFEST.json'),'fresh_seconds':fresh['elapsed_seconds_including_cleanup'],'storage':storage}))
