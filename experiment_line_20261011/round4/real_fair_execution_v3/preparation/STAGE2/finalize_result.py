from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import json,hashlib,os,time
B=Path(__file__).resolve().parents[2];R=B.parents[2];CO=R/'research/continuous_20261012';D=B.parent/'real_fair_execution_v2/coordination';S=B/'preparation/STAGE2'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size}
def write(p,v):
    raw=(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n').encode()
    assert len(raw)<1048576
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)
    assert p.read_bytes()==raw
    return pin(p)
def run():
    at=datetime.now(timezone.utc).isoformat();token=os.environ['E15_COMMAND_LEASE_ID'];current_path=D/'records'/(token+'.json');current=read(current_path)
    assert current['role']=='experiments' and current['phase']=='closure'
    assert not (CO/'STOP.json').exists() and not (CO/'STOP').exists() and read(CO/'CONTROL.json')['mode']=='active'
    spec=read(B/'admissions/RUNTIME_SPEC.json');stage1=read(B/'STAGE1_MANIFEST.json')
    for row in stage1['files']:
        p=B/row['path'];assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],row['path']
    for path,h in spec['source_files'].items():assert sha(Path(path))==h,path
    phase=read(D/'PHASE.json');assert phase['phase']=='target_failed_unknown' and phase['original_slot_entered_no_retry']
    target_path=D/'records'/(phase['lease_id']+'.json');target=read(target_path)
    assert target['returncode']==1 and target['child_reaped'] and not target['child_cleanup_unknown']
    assert target['conservative_command_charge_seconds']==2 and not target['outer_session_clearance_observed']
    assert sha(target_path)==sha(B/'results/TARGET_LEASE.json')
    assert sha(D/'PHASE.json')==sha(B/'results/TARGET_PHASE.json')
    result=read(B/'results/ACTUAL_RESULT.json');assert result['slot_consumed'] and result['target_attempts']==1
    start=read(S/'START.json');records=[];by_phase=Counter();by_role=Counter()
    for p in sorted((D/'records').glob('*.json')):
        d=read(p)
        if d.get('start_unix',0)<start['stage2_start_unix'] or d['role'] not in start['stage2_owned_roles']:continue
        if d['id']==token:continue
        assert 'conservative_command_charge_seconds' in d and d['child_reaped'] and not d['child_cleanup_unknown'],p.name
        records.append((p,d));by_phase[d['phase']]+=d['conservative_command_charge_seconds'];by_role[d['role']]+=d['conservative_command_charge_seconds']
        dest=S/'closed_command_records'/p.name;dest.parent.mkdir(exist_ok=True)
        if dest.exists():assert dest.read_bytes()==p.read_bytes()
        else:
            with dest.open('xb') as f:f.write(p.read_bytes())
    prep=367+by_phase['preparation'];target_charge=by_phase['target'];closure=by_phase['closure']+2
    assert prep==387 and target_charge==2 and closure<=120
    charged=prep+target_charge+closure;unused={'preparation':780-prep,'target':900-target_charge,'closure':120-closure}
    assert sum(unused.values())==1800-charged
    failures=[{'lease_id':d['id'],'phase':d['phase'],'role':d['role'],'returncode':d['returncode'],'charge_seconds':d['conservative_command_charge_seconds']} for p,d in records if d['returncode']!=0]
    ledger={'schema':'E16-complete-attempt-budget-v1','task':spec['task'],'at_utc':at,'total_allocation_seconds':1800,'stage1_charged_seconds':367,'stage2_preparation_charged_seconds':by_phase['preparation'],'preparation_charged_seconds':prep,'target_charged_seconds':target_charge,'target_actual_outer_wall_seconds':target['elapsed_seconds'],'closure_charged_seconds_with_current':closure,'total_conservative_charged_seconds':charged,'charged_seconds':charged,'unused_seconds_by_partition':unused,'unused_retired_seconds':1800-charged,'remaining_authorized_seconds':0,'budget_reset':False,'task_closed':True,'slot_consumed':True,'target_attempts':1,'retry_authorized':False,'closed_stage2_command_count':len(records),'closed_stage2_seconds_by_role':dict(by_role),'new_retained_failures':failures,'prior_failures_retained':'Stage1 two fixture failures and one ledger read failure plus all E15/history; Stage2 child PHASE read failure, actual target bootstrap failure and first final-publication metadata type error retained.','final_checkpoint_command':{'lease_id':token,'canonical_record':str(current_path),'expected_conservative_charge_seconds':2,'state_at_snapshot':'running; closes after publication','required_final_receipt':'returncode0,child_reaped true,child_cleanup_unknown false,conservative_command_charge_seconds2'},'measurement':'Existing Stage1 charge367 plus actual closed Stage2 lease ceil(elapsed)+1, including all owned children and failures; current final publication2 counted once and confirmed by successful wrapper completion. Tool polling/wait time not added.','final_closure_allocation_is_cap_not_actual120_seconds':True,'unmeasured_native_and_reasoning_costs':'unknown,not zero','separate_prior_costs_preserved':{'E15_charged':406,'E15_retired':1394,'E14_charged':653,'E14_retired':1147,'theory_charged':840,'F21_charged':900,'F22_charged':600,'coordinator_F22_intake_separate_charged':175}}
    ledger_pin=write(B/'FINAL_RESOURCE_LEDGER.json',ledger)
    missing=['RECEIPT.json','observer result','worker result','audit result','numerical witness/readback','model export','returned checkpoint']
    finalization={'schema':'E16-final-failed-attempt-closure-v1','task':spec['task'],'at_utc':at,'bounded_E16_execution_stage_complete':True,'scientific_goal_complete':False,'independent_result_acceptance':False,'result':'failed_before_training_during_checked_bootstrap','source_manifest':pin(B/'SOURCE_MANIFEST.json'),'runtime_spec':pin(B/'admissions/RUNTIME_SPEC.json'),'actual_result':pin(B/'results/ACTUAL_RESULT.json'),'target_lease':pin(target_path),'target_phase':pin(D/'PHASE.json'),'target_claim':pin(B/'results/TARGET_CLAIM.json'),'budget':ledger,'cleanup':result['cleanup'],'missing_expected_evidence':missing,'all_frozen_source_hashes_match':True,'all_stage1_manifest_members_unchanged':len(stage1['files']),'no_frozen_source_edit_or_retry':True,'protected_failure_reserve_bytes':67108864,'artifact_cap_bytes':1073741824,'future_action':'Independent actual-failure and cleanup intake only. No phase reset, original-slot retry or new execution is granted.','final_bookkeeping_receipt_note':'The actual target lease and earlier command receipts are closed and pinned. This metadata publication lease closes after these files are written; use its retained canonical ID for final charge verification. It does not re-enter target.'}
    closure_pin=write(B/'CLOSURE.json',finalization)
    entries=[];excluded={'MANIFEST.json','HANDOFF.json','FINAL_STORAGE_CENSUS.json'}
    for p in sorted(B.rglob('*')):
        assert not p.is_symlink(),str(p)
        if p.is_file() and str(p.relative_to(B)) not in excluded:entries.append({'path':str(p.relative_to(B)),'bytes':p.stat().st_size,'sha256':sha(p)})
    manifest_pin=write(B/'MANIFEST.json',{'schema':'E16-final-actual-attempt-manifest-v1','task':spec['task'],'at_utc':at,'outcome':result['outcome'],'target_attempts':1,'scientific_acceptance':False,'root':str(B),'files':entries,'bound_files':len(entries),'bound_bytes':sum(x['bytes'] for x in entries),'excluded':sorted(excluded),'external_target_lease':pin(target_path),'external_phase':pin(D/'PHASE.json'),'exclusion_reason':'Manifest excludes itself, handoff pins manifest, and final census depends on those publications. Final metadata command receipt closes after publication in shared v2 coordination.'})
    handoff={'schema':'E16-final-handoff-v1','task':spec['task'],'continuation_id':'RESUME08-E16-STAGE2-CONTINUE01','at_utc':at,'state':'closed_failed_original_once_pending_independent_result_intake','task_closed':True,'execution_stage_complete':True,'scientific_goal_complete':False,'scientific_acceptance':False,'both_global_gates_unmet':True,'outcome':result['outcome'],'failure':result['failure'],'slot':spec['slot'],'slot_consumed':True,'original_slot_never_retry':True,'physical_attempts':1,'target_elapsed_seconds':target['elapsed_seconds'],'target_conservative_charge_seconds':2,'manifest':manifest_pin,'closure':closure_pin,'resource_ledger':ledger_pin,'actual_result':pin(B/'results/ACTUAL_RESULT.json'),'target_lease':pin(target_path),'target_phase':pin(D/'PHASE.json'),'readme':pin(B/'RESULT_README.md'),'cleanup':result['cleanup'],'scientific_measurements':result['scientific_measurements'],'missing_evidence':missing,'budget':ledger,'source_integrity':result['source_integrity'],'comparison_conclusion':'No new accepted FAIR01 fitting or empirical quality/size/cost advantage. Startup failure is operational evidence only.','next_dependency':'Independent result/failure and unknown-cleanup intake; no automatic retry or follow-up experiment.','delivery':'Shared workspace only; no cross-chat confirmation sent.','final_storage_census_path':str(B/'FINAL_STORAGE_CENSUS.json')}
    handoff_pin=write(B/'HANDOFF.json',handoff)
    shared=CO/'messages/experiments/E16_FINAL_HANDOFF.json';shared_pin=write(shared,handoff)
    status_path=CO/'status/experiments.json';status=read(status_path)
    status.update(state=handoff['state'],status=handoff['state'],updated_at_utc=at,active_children=[],next_action='E16 original attempt ended in startup failure; await independent actual-failure and cleanup intake. No retry or new target authorized.',next_dependency=handoff['next_dependency'])
    status['previous_delivery']=status.get('delivery');status['delivery']={'state':handoff['state'],'handoff':handoff_pin,'shared_handoff':shared_pin,'result_intake_pending':True}
    status['E16'].update(state=handoff['state'],task_open=False,task_completed=True,execution_stage_complete=True,scientific_acceptance=False,execution_admission=False,original_admission_consumed=True,slot_issued=True,slot_consumed=True,target_attempts=1,result=handoff['outcome'],session_clearance=False,unknown_process_residual_preserved=True)
    status['E16_resource_ledger']=ledger;status.setdefault('remaining',{})['E16']=ledger;status.setdefault('cumulative_compute',{})['R04_E16']=ledger
    status['owned_process_reconciliation']=result['cleanup'];status['dependencies']=[handoff['next_dependency']]
    assert type(status['target_attempts_executed']) is int
    status['target_attempts_executed']+=1
    status['E16_target_attempt_record']={'task':spec['task'],'slot':spec['slot'],'lease_id':phase['lease_id'],'outcome':result['outcome']}
    status.setdefault('artifacts',[]).extend([handoff_pin,manifest_pin,closure_pin,ledger_pin])
    status.setdefault('completed_claims_or_experiments',[]).append('E16 original screened target slot consumed once; failed during isolated bootstrap import of codec_bounds before training. Actual target0.108852958seconds,charged2; direct child reaped, missing outer receipt leaves target_failed_unknown. No model or empirical advantage; frozen sources and all failures preserved.')
    status_path.write_text(json.dumps(status,sort_keys=True,ensure_ascii=False,indent=2)+'\n')
    files=[p for p in B.rglob('*') if p.is_file()];retained=sum(p.stat().st_size for p in files)
    external_paths=[p for p,d in records]+[D/'records'/'12acd36a8ed64ff1a57235bd6a91a30f.json',D/'root_commands.jsonl',D/'implementation_commands.jsonl',D/'PHASE.json',status_path,shared,CO/'messages/experiments/E16_STAGE1_HANDOFF.json',CO/'messages/experiments/STOP07_HANDOFF.json']+[Path(spec['resource_contract']['path']),R/'formal_verification_20261011/round4/execution_F22/EXECUTABLE_RESOURCE_REVIEW.json',CO/'reviews/FAIR01_E16_STAGE2_ACCEPTANCE.json']
    # Count all original E16 Stage1 command receipts represented by copies as well as their retained copies.
    for p in (B/'preparation/STAGE1/command_records').glob('*.json'):external_paths.append(D/'records'/p.name)
    external=sum(p.stat().st_size for p in set(external_paths) if p.exists())
    peak=retained+external+1048576+65536+65536
    assert peak<16777216
    census=write(B/'FINAL_STORAGE_CENSUS.json',{'schema':'E16-final-storage-census-v1','task':spec['task'],'retained_v3_files_before_census':len(files),'retained_v3_bytes_before_census':retained,'external_records_shared_status_messages_logs_and_approval_bytes':external,'one_publication_temp_reserve_bytes':1048576,'final_command_record_reserve_bytes':65536,'census_reserve_bytes':65536,'conservative_peak_upper_bytes':peak,'preparation_partition_cap_bytes':16777216,'total_artifact_cap_bytes':1073741824,'protected_failure_reserve_bytes':67108864,'symlinks':0,'all_historical_copies_and_failures_retained':True,'numerical_artifact_bytes_observed':0,'scope':'Logical retained and temporary artifact bound, not allocated disk blocks or RSS.'})
    for row in entries:
        p=B/row['path'];assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],row['path']
    assert shared.read_bytes()==(B/'HANDOFF.json').read_bytes()
    assert sha(target_path)==sha(B/'results/TARGET_LEASE.json') and sha(D/'PHASE.json')==sha(B/'results/TARGET_PHASE.json')
    elapsed=(time.monotonic_ns()-current['start_monotonic_ns'])/1e9;assert elapsed<0.9,'final metadata charge needs reconciliation'
    print(json.dumps({'outcome':result['outcome'],'slot_consumed':True,'phase_unchanged':phase['phase'],'target_lease_id':phase['lease_id'],'target_actual_wall_seconds':target['elapsed_seconds'],'target_charge_seconds':2,'total_charged_seconds':charged,'preparation_charged_seconds':prep,'closure_charged_seconds':closure,'unused_retired_seconds':1800-charged,'unused_partition_seconds':unused,'manifest_members':len(entries),'manifest_sha256':manifest_pin['sha256'],'handoff_sha256':handoff_pin['sha256'],'storage_peak_upper_bytes':peak,'current_final_lease_id':token,'checkpoint_elapsed_before_exit':elapsed},sort_keys=True))
if __name__=='__main__':run()
