"""STOP05 save/cleanup accounting only. No proof, replay, review or canonical promotion."""
import datetime,gzip,hashlib,json,os,shutil,time
from pathlib import Path
start=time.monotonic();W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent;D=W/'STOP05_PARTIAL'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def write(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def ref(p):return {'path':str(p.relative_to(R)),'sha256':sha(p),'bytes':p.stat().st_size}
c=R/'research/continuous_20261012';stop=read(c/'STOP.json')
assert stop['stop_id']=='STOP05' and read(c/'CONTROL.json')['mode']=='stopped'
assert not D.exists(),'Never overwrite an existing checkpoint'
before=read(W/'BEFORE.json');unchanged=[]
for x in before['canonical']+before['lean_before']:
 unchanged.append({'path':x['path'],'unchanged':sha(R/x['path'])==x['sha256'],'sha256':sha(R/x['path'])})
assert all(x['unchanged'] for x in unchanged)
receipts=[(p,read(p)) for p in (W/'runs').glob('*/RECEIPT.json')]
observations=[]
for p in (W/'runs').glob('*/RUNNING.json'):
 d=read(p);pid=d['pid'];pgid=d.get('pgid',pid)
 try:os.killpg(pgid,0);state='present'
 except ProcessLookupError:state='absent'
 except BaseException as e:state=repr(e)
 observations.append({'run':p.parent.name,'pid':pid,'pgid':pgid,'observed_group':state})
assert all(x['observed_group']=='absent' for x in observations),observations
fresh=read(W/'runs/fresh01/RECEIPT.json');assert not fresh['success']
assert len(list((W/'runs').glob('fresh*')))==1
assert not (W/'CANONICAL_DELTA.json').exists() and not (W/'COMPOSITION.json').exists()
write(W/'STOP05_PROCESS_CLOSURE.json',{'at_utc':now(),'groups':observations,'all_owned_groups_observed_absent':True,'fresh_original_supervisor_reap_confirmed':False,'fresh_exit_status_unknown':True,'original_fresh_receipt_unchanged':ref(W/'runs/fresh01/RECEIPT.json'),'supplemental_absence_probe':ref(W/'STOP05_CLEANUP_PROBE.json'),'interpretation':'Stop barrier interrupted the only fresh attempt. Supervisor retained an unknown reap/PermissionError receipt. Subsequent PID/group observations confirm absence, not a recovered exit code or successful kernel verification.'})
root_other=sum(d.get('elapsed_seconds',d.get('elapsed_seconds_including_cleanup',0)) for p,d in receipts if d.get('owner') not in ('selector','ce','semantic','review') and p.parent.name!='fresh01')
guards=sum(read(p)['elapsed_seconds'] for p in (W/'guards').glob('*.json'))
overhead=sum(read(p)['uncovered_overhead_seconds'] for p in W.glob('DRIVER_*.json'))
fresh_cap=read(W/'FRESH_ADMISSION.json')['cap_seconds']
account={'limit_seconds':1800,'agent_allocations_charged_in_full':{'selector':250,'ce':300,'semantic':45,'fidelity_review':65},'miscellaneous_command_reserve_seconds':40,'root_and_runtime_excluding_fresh_seconds':root_other,'identity_guard_seconds':guards,'uncovered_driver_seconds':overhead,'fresh_observed_seconds':fresh['elapsed_seconds_including_cleanup'],'fresh_admitted_cap_charged_in_full_seconds':fresh_cap,'full_cap_charge_reason':'Conservative accounting includes the unobserved cleanup interval after the stop-triggered supervisor receipt; no later work may treat the unused portion as a new replay allowance.','finalization_reserve_charged_in_full_seconds':120,'conservative_charged_seconds':700+root_other+guards+overhead+fresh_cap+120,'fresh_attempts_consumed':1,'fresh_success':False,'fresh_retry_permitted_in_F13':False,'all_owned_groups_now_absent':True,'fresh_supervisor_reap_status_still_unknown':True,'prior_F06_seconds_unchanged':1543.0796947509807,'prior_F07_seconds_unchanged':1739.5631546280347,'prior_F08_seconds_unchanged':865.3671103311353,'prior_F09_seconds_unchanged':89.77434391211625,'prior_F10_seconds_unchanged':1547.1582210831111,'prior_F11_seconds_unchanged':1565.4829692089993,'prior_F12_seconds_unchanged':1253.8040813339994}
assert account['conservative_charged_seconds']<1800
write(W/'STOP05_ACCOUNTING.json',account)
write(W/'STOP05_UNCHANGED_CANONICAL.json',{'at_utc':now(),'all_unchanged':True,'bindings':unchanged,'accepted_counts':[233,36,1,196],'accepted_scope':[75,1305],'accepted_semantic_counts':[101,147,24296],'new_original_credit':0,'canonical_promotion_performed':False})
new=[]
for x in read(W/'STRICT_AUDIT.json')['sources']:
 p=B/x['path'];assert sha(p)==x['sha256'];module=p.relative_to(B/'lean').with_suffix('')
 for f in [p,(B/'lean/.lake/build/lib/lean'/module).with_suffix('.olean')]:
  q=D/'new'/f.relative_to(B);q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,q);new.append({**ref(f),'snapshot':str(q.relative_to(D))})
artifacts=[]
for p in sorted(W.rglob('*')):
 if not p.is_file() or p.is_relative_to(D):continue
 q=D/'task'/(str(p.relative_to(W))+'.gz');q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(gzip.compress(p.read_bytes(),mtime=0));artifacts.append({**ref(p),'snapshot':str(q.relative_to(D))})
files=[{'path':str(p.relative_to(D)),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(D.rglob('*')) if p.is_file()]
manifest={'task':'R04-F13-DG3-AND-CORPUS01','stop_id':'STOP05','created_utc':now(),'state':'paused_partial_no_original_promotion','immutable':True,'files':files,'new_lean_bindings':new,'external_task_artifacts':artifacts,'prior_accepted_checkpoint':ref(B/'round4/complete_F12/DELTA/MANIFEST.json'),'canonical_unchanged':ref(W/'STOP05_UNCHANGED_CANONICAL.json'),'accepted_counts':[233,36,1,196],'accepted_scope':[75,1305],'accepted_semantic_counts':[101,147,24296],'staged_only':{'new_strict_theorems':68,'definitions_without_theorem_credit':23,'full_original_fidelity_pass':True,'complete_group_count':76,'new_semantic_lines':827,'proposed_semantic_totals':[104,150,24355]},'fresh_attempts':1,'fresh_success':False,'post_identity_guard_performed':False,'canonical_integration':False,'new_original_credit':0,'no_automatic_retry':True,'resume_requires_new_explicit_human_message':True,'global_research_gate':'not_met','global_full_formal_gate':'not_met'}
write(D/'MANIFEST.json',manifest)
paths={p for p in W.rglob('*') if p.is_file()}|{R/x['path'] for x in new}|{c/'status/formal.json'}
logical=sum(p.stat().st_size for p in paths);allocated=sum(p.stat().st_blocks*512 for p in paths)
storage={'limit_bytes':268435456,'retained_files':len(paths),'logical_bytes_before_final_records':logical,'allocated_file_bytes_before_final_records':allocated,'final_records_status_reserve_bytes':1048576,'conservative_total_bytes':max(logical,allocated)+1048576,'canonical_overwrites_except_status':0,'scope':'All F13 retained files, partial snapshots, new Lean sources/objects, full formal status and final-record reserve; no prior package cache copies','APFS_volume_delta_certified':False}
assert storage['conservative_total_bytes']<storage['limit_bytes']
closure={'task':manifest['task'],'stop_id':'STOP05','state':'paused_partial_checkpoint_saved','at_utc':now(),'manifest':ref(D/'MANIFEST.json'),'accounting':account,'storage':storage,'process_closure':ref(W/'STOP05_PROCESS_CLOSURE.json'),'accepted_counts':[233,36,1,196],'accepted_scope':[75,1305],'accepted_semantic_counts':[101,147,24296],'paper_unchanged':True,'paper_pages':167,'staged_only':manifest['staged_only'],'fresh_result':'interrupted_by_human_stop_not_kernel_rejection_or_success','fresh_retry_permitted_in_F13':False,'canonical_promotion':False,'new_original_credit':0,'pending':['New explicit human resume required before any research','One F13 fresh attempt consumed; any later recovery requires separately bounded authorization and review of the cleanup observer failure','Canonical promotion, final canonical review and successful final packaging were not performed','Semantic staging not integrated; original orientation/global-dedup queues remain pending'],'global_research_gate':'not_met','global_full_formal_gate':'not_met'}
write(W/'STOP05_CLOSURE.json',closure)
p=c/'status/formal.json';status=read(p)
status.update(state='paused',status='paused',updated_at_utc=now(),current_milestone='STOP05_partial_saved_no_canonical_promotion',current_question='Research paused by explicit human stop; preserve F13 strict/fidelity/staging work without original completion credit.',next_action='Remain stopped. Only a new explicit human resume and appropriate bounded recovery admission may restart research.',current_batch_command_wall_seconds=account['conservative_charged_seconds'],current_batch_evidence={'strict_new_theorems_unpromoted':68,'definitions_no_theorem_credit':23,'full_original_fidelity_pass':True,'fresh_attempts_consumed':1,'fresh_success':False,'post_identity_guard':False,'canonical_integration':False,'new_original_credit':0,'semantic_integration':False,'all_owned_groups_now_absent':True,'fresh_supervisor_reap_status_unknown':True},current_F13_evidence=manifest['staged_only'],stop_id='STOP05',closure_manifest=str((D/'MANIFEST.json').relative_to(R)),closure_manifest_sha256=sha(D/'MANIFEST.json'),child_states={'/root/corpus_f11':'completed_idle','/root/dg1_forward':'completed_idle','/root/dg1_adam':'interrupted_by_STOP05'})
status['completed_claims_or_experiments']={'new_original_completions_this_task':0,'canonical_complete_original_proofs':36,'checked_refutations':1,'source_records':233,'unfinished_registered':196,'canonical_scoped_declarations':1305,'canonical_modules':75,'new_DG_pending':2,'manual_distinct_full_sources':101,'manual_path_copies':147,'manual_lines':24296,'experiments':0}
status['remaining']=['STOP05 active; no automatic continuation','DG3 strict proof/fidelity staged, fresh interrupted and no completion credit','196 registered originals unfinished, including DG3-DG4','Semantic staging unintegrated; accepted totals remain101/147/24296','Both global gates remain not_met']
status['cumulative_compute']={**status.get('cumulative_compute',{}),'current_F13_STOP05':account}
status['artifacts']=status.get('artifacts',[])+[ref(D/'MANIFEST.json'),ref(W/'STOP05_CLOSURE.json'),ref(W/'STOP05_PROCESS_CLOSURE.json')]
write(p,status)
write(c/'messages/formal/STOP05_HANDOFF.json',{'type':'local_stop_acknowledgement_no_cross_chat_send','stop_id':'STOP05','task':manifest['task'],'at_utc':now(),'checkpoint':ref(D/'MANIFEST.json'),'closure':ref(W/'STOP05_CLOSURE.json'),'formal_status':str(p.relative_to(R)),'fresh_success':False,'new_original_credit':0,'all_owned_groups_now_absent':True,'supervisor_reap_status_not_reconstructed':True,'resume_requires_new_explicit_human_message':True})
write(W/'STOP05_FINALIZATION_RECEIPT.json',{'success':True,'scope':'pause save/cleanup/accounting only','elapsed_seconds':time.monotonic()-start,'charged_to_full120_finalization_reserve':True,'manifest_sha256':sha(D/'MANIFEST.json'),'no_cross_chat_message_sent':True})
assert time.monotonic()-start<120
print(json.dumps({'checkpoint_sha256':sha(D/'MANIFEST.json'),'closure_sha256':sha(W/'STOP05_CLOSURE.json'),'conservative_seconds':account['conservative_charged_seconds'],'storage_bytes':storage['conservative_total_bytes'],'all_owned_groups_absent':True,'canonical_credit':0,'checkpoint_files':len(files)}))
