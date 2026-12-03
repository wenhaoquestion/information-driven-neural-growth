"""Publish the same E16 Stage1 checkpoint, without granting target execution."""
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
import hashlib,json,os,time
BASE=Path(__file__).resolve().parent.parent
ROOT=BASE.parents[2]
OLD=BASE.parent/'real_fair_execution_v2'
CO=ROOT/'research/continuous_20261012'
TASK='R04-E16-BOUNDED-IO-SCREENED01'
STATE='source_ready_for_independent_delta_review'
SLOT='FAIR01/main/20114300/screened/attempt01'
def raw(p):return p.read_bytes()
def sha(p):return hashlib.sha256(raw(p)).hexdigest()
def read(p):return json.loads(raw(p))
def rel(p):return str(p.relative_to(ROOT))
def pin(p):return {'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size}
def encode(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def write(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    data=encode(v);assert len(data)<1048576
    p.write_bytes(data)
    assert raw(p)==data
    return pin(p)
def run():
    at=datetime.now(timezone.utc).isoformat()
    assert not (CO/'STOP.json').exists() and read(CO/'CONTROL.json')['mode']=='active'
    forbidden=[BASE/'admissions/RUNTIME_ADMISSION.json',BASE/'admissions/ENTRY_APPROVAL.json',CO/'reviews/FAIR01_E16_STAGE2_ACCEPTANCE.json']
    assert not any(p.exists() for p in forbidden)
    assert not list((BASE/'runs').iterdir()) and not list((BASE/'outer_runs').iterdir())
    spec=read(BASE/'admissions/RUNTIME_SPEC.json')
    assert spec['task']==TASK and spec['state']==STATE and spec['execution_admission'] is False
    source_manifest=read(BASE/'SOURCE_MANIFEST.json')
    assert source_manifest['source_files']==spec['source_files']
    assert source_manifest['runtime_spec']['sha256']==sha(BASE/'admissions/RUNTIME_SPEC.json')
    for path,h in spec['source_files'].items():assert sha(Path(path))==h,path
    proof=read(BASE/'revisions/envelope_r1/RESOURCE_ENVELOPE.json')
    assert proof['complete'] is True and proof['open_items']==[] and proof['execution_admission'] is False
    assert sha(BASE/'revisions/envelope_r1/RESOURCE_ENVELOPE.json')==spec['resource_contract']['sha256']
    plan=read(BASE/'revisions/tests_r1/PLAN_FINAL01.json')
    for path,h in plan['source_files'].items():
        p=Path(path);p=p if p.is_absolute() else ROOT/p
        assert sha(p)==h,path
    test=read(BASE/'revisions/tests_r1/RESULT_REVIEW.json')
    assert test['final_passed']==test['final_unique_cases']==30
    assert test['historical_fixture_failures']==2 and test['total_case_executions']==57
    assert test['all_final_source_pins_match'] and test['all_3_test_direct_children_reaped']
    assert test['test_conservative_seconds']==6 and test['execution_admission_granted'] is False
    assert test['final_plan_sha256']==sha(BASE/'revisions/tests_r1/PLAN_FINAL01.json')
    hist=BASE/'history/E15_checkpoint';hm=read(hist/'MANIFEST.json')
    assert sha(hist/'MANIFEST.json')=='bfd4bb3e5556686102b28106bcc6f9766e13ef94870cedb23e4311929b8aaca1'
    for row in hm['files']:
        p=hist/row['path'];assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],str(p)
    snap=BASE/'preparation/STAGE1';snap.mkdir(exist_ok=True)
    for name in ['CONTROL.json','RESUME08.json','RESUME08_NEXT_STEP_EN.md','AUTHORIZATION.md']:
        dest=snap/name
        if dest.exists():assert raw(dest)==raw(CO/name)
        else:dest.write_bytes(raw(CO/name))
    status_path=CO/'status/experiments.json';status=read(status_path)
    prior=snap/'PRIOR_EXPERIMENT_STATUS.json'
    if not prior.exists():prior.write_bytes(raw(status_path))
    start=read(BASE/'preparation/START.json');baseline=set(start['baseline_closed_record_ids'])
    token=os.environ['E15_COMMAND_LEASE_ID'];current_path=OLD/'coordination/records'/(token+'.json')
    current=read(current_path)
    assert current['role']=='experiments' and current['phase']=='preparation'
    assert 'conservative_command_charge_seconds' not in current
    rows=[]
    for p in sorted((OLD/'coordination/records').glob('*.json')):
        if p.name in baseline:continue
        d=read(p)
        if d.get('role') not in ['experiments','implementation','evidence']:continue
        if p==current_path:continue
        assert 'conservative_command_charge_seconds' in d, 'another role command remains pending: '+p.name
        assert d['phase']=='preparation' and d['child_reaped'] and not d['child_cleanup_unknown']
        dest=snap/'command_records'/p.name;dest.parent.mkdir(exist_ok=True)
        if dest.exists():assert raw(dest)==raw(p)
        else:dest.write_bytes(raw(p))
        rows.append((p,d))
    by_role=Counter()
    for p,d in rows:by_role[d['role']]+=d['conservative_command_charge_seconds']
    closed=sum(by_role.values());charge=15+closed+2
    assert charge<=780
    failures=[{'lease_id':d['id'],'role':d['role'],'returncode':d['returncode'],'charge_seconds':d['conservative_command_charge_seconds'],'kind':'retained_changed_guard_fixture_failure' if d['id'] in test['test_command_ids'] else 'retained_metadata_bookkeeping_failure'} for p,d in rows if d['returncode']!=0]
    ledger={
      'schema':'E16-stage1-resource-ledger-v1','task':TASK,'at_utc':at,'budget_reset':False,'task_completed':False,
      'total_allocation_seconds':1800,'preparation_allocation_seconds':780,'charged_seconds':charge,
      'preparation_remaining_seconds':780-charge,'target_reserved_unused_seconds':900,'final_closure_reserved_unused_seconds':120,
      'total_remaining_seconds':1800-charge,'unused_retired_seconds':0,
      'initial_two_read_commands_charged_seconds':4,'pause_only_bookkeeping_charged_seconds':11,
      'closed_post_baseline_command_count':len(rows),'closed_post_baseline_seconds_by_role':dict(by_role),
      'current_checkpoint_command':{'lease_id':token,'canonical_record':rel(current_path),'expected_conservative_charge_seconds':2,'state_at_snapshot':'executing; authoritative record closes after this child exits','completion_requirement':'returncode0,child_reaped true,child_cleanup_unknown false,ceil(elapsed_seconds)+1 equals2; verify canonical lease record before any later continuation'},
      'test_seconds_cap_within_preparation':60,'test_seconds_charged':6,'test_seconds_remaining':54,
      'retained_failures':failures,'target_seconds_used':0,'target_phase_entries':0,'physical_slot_consumed':False,
      'command_measure':'Sum ceil(elapsed_seconds)+1 for each closed post-baseline preparation lease across all three roles, plus preserved initial4 and STOP07manual11. Current checkpoint2 included once and must be confirmed by wrapper receipt.',
      'reasoning_orchestration_and_unobserved_native_costs':'unknown,not zero; outside the command measure',
      'prior_costs_preserved':{'E15_charged_seconds':406,'E15_retired_seconds':1394,'E14_charged_seconds':653,'E14_retired_seconds':1147,'theory_separate_seconds':840,'F21_separate_seconds':900},
      'test_artifact_peak_upper_bytes':6291456,'test_artifact_cap_bytes':8388608,
      'retained_partition_bytes':939524096,'batch_artifact_cap_bytes':1073741824,'protected_failure_reserve_bytes':67108864,
      'storage_scope':'Byte reservation proof; not a continuous RSS, successful completion, or speed guarantee.'}
    ledger_pin=write(BASE/'STAGE1_RESOURCE_LEDGER.json',ledger)
    process={
      'schema':'E16-stage1-command-reconciliation-v1','task':TASK,'closed_records_checked':len(rows),
      'all_closed_direct_children_reaped':True,'closed_cleanup_unknown_count':0,'target_phase_records':0,
      'currently_executing_checkpoint_lease_id':token,'checkpoint_is_last_owned_command':True,
      'children_completed':['e10_review','e16_tests','execution_review'],
      'scope':'Canonical lease receipts prove direct child reaping; no new OS-wide descendant/session clearance is claimed. There was no E16 numerical/target process.',
      'slot':SLOT,'slot_issued':False,'slot_consumed':False}
    process_pin=write(BASE/'preparation/STAGE1/PROCESS_RECONCILIATION.json',process)
    entries=[]
    excluded={'STAGE1_MANIFEST.json','STAGE1_HANDOFF.json','STAGE1_STORAGE_CENSUS.json'}
    for p in sorted(BASE.rglob('*')):
        assert not p.is_symlink(),str(p)
        if p.is_file() and str(p.relative_to(BASE)) not in excluded:
            entries.append({'path':str(p.relative_to(BASE)),'bytes':p.stat().st_size,'sha256':sha(p)})
    manifest={'schema':'E16-stage1-payload-manifest-v1','task':TASK,'state':STATE,'at_utc':at,'execution_admission':False,
      'root':rel(BASE),'bound_files':len(entries),'bound_bytes':sum(x['bytes'] for x in entries),'files':entries,
      'excluded':sorted(excluded),'exclusion_reason':'Manifest excludes itself; handoff pins manifest; census depends on final publications. The executing checkpoint record lives in shared v2 coordination and closes after publication. No production payload excluded.'}
    manifest_pin=write(BASE/'STAGE1_MANIFEST.json',manifest)
    handoff={
      'schema':'E16-stage1-handoff-v1','task':TASK,'continuation_id':'RESUME08-E16-STAGE1-CONTINUE01','at_utc':at,
      'state':STATE,'stage1_complete':True,'task_open':True,'task_completed':False,'execution_admission':False,
      'physical_slot':SLOT,'slot_issued':False,'slot_consumed':False,
      'source_manifest':pin(BASE/'SOURCE_MANIFEST.json'),'runtime_spec':pin(BASE/'admissions/RUNTIME_SPEC.json'),
      'resource_envelope':pin(BASE/'revisions/envelope_r1/RESOURCE_ENVELOPE.json'),'payload_manifest':manifest_pin,'resource_ledger':ledger_pin,
      'test_plan':pin(BASE/'revisions/tests_r1/PLAN_FINAL01.json'),'test_review':pin(BASE/'revisions/tests_r1/RESULT_REVIEW.json'),
      'process_reconciliation':process_pin,'readme':pin(BASE/'STAGE1_README.md'),
      'historical_E15_manifest':pin(hist/'MANIFEST.json'),'STOP07_handoff':pin(BASE/'preparation/STOP07/HANDOFF.json'),
      'source_count':len(spec['source_files']),'effective_sources_after_five_genuine_documents':len(spec['source_files'])+5,
      'source_payload_bytes':sum(Path(p).stat().st_size for p in spec['source_files']),
      'source_payload_and_future_documents_upper_bytes':sum(Path(p).stat().st_size for p in spec['source_files'])+1458176,
      'tests':{'final_unique_cases':30,'final_passed':30,'all_case_executions':57,'all_passed_executions':55,'historical_fixture_failures':2,'conservative_command_seconds':6,'final_source_pins':27,'scope':'Only changed nonlearning guards and isolated purestdlib fixtures; no full-target or numerical run; no global failure-path/admission pass.'},
      'scientific':{'frozen_design_sha256':spec['scientific_design_sha256'],'design_F19_sha256':spec['design_approval']['sha256'],'new_FAIR01_fits':0,'performance_size_total_cost_advantage':None,'scientific_acceptance':False,'both_global_gates_unmet':True,'official_test_or_saved_prediction_reads':0,'numerical_or_rng_execution':0},
      'budget':ledger,'storage_census_path':rel(BASE/'STAGE1_STORAGE_CENSUS.json'),
      'next_dependency':['Actual independent F22 exact source/resource delta pass for this frozen spec and evidence.','Coordinator acceptance bound to the same spec and F22 review.','Explicit same-E16 Stage2 continuation, while all original budgets and one physical slot remain unchanged.'],
      'stage1_stop_rule':'End Stage1 now with task open. No F22 polling, acknowledgement loop, target, renamed retry, candidate/scratch/fixed/utility launch, or closure-reserve charge.',
      'authority_documents_created':[],'delivery_scope':'Published in shared workspace; no cross-chat notification sent.'}
    handoff_pin=write(BASE/'STAGE1_HANDOFF.json',handoff)
    shared=CO/'messages/experiments/E16_STAGE1_HANDOFF.json';shared_pin=write(shared,handoff)
    status.update(state=STATE,status=STATE,updated_at_utc=at,task_id=TASK,current_task=TASK,current_task_id=TASK,active_children=[])
    status['previous_delivery']=status.get('delivery')
    status['delivery']={'state':STATE,'handoff':handoff_pin,'shared_handoff':shared_pin,'task_open':True,'execution_admission':False}
    status['E16'].update(state=STATE,source_ready_for_independent_delta_review=True,stage1_complete=True,task_open=True,execution_admission=False,slot_consumed=False,slot_issued=False,resumed_by='RESUME08')
    status['E16_resource_ledger']=ledger
    status.setdefault('remaining',{})['E16']=ledger
    status.setdefault('cumulative_compute',{})['R04_E16']=ledger
    status['next_action']='Stage1 delivered; wait for actual F22 delta review, exact coordinator acceptance and explicit same-E16 Stage2 continuation. No action in this turn.'
    status['next_dependency']=handoff['next_dependency']
    status['dependencies']=handoff['next_dependency']
    status['authorization_verified']={'CONTROL_active':True,'STOP_absent':True,'control_sha256_at_stage1_freeze':sha(CO/'CONTROL.json'),'source':'RESUME08 authorizes Stage1 continuation only; no execution admission is inferred.','resume08':pin(CO/'RESUME08.json')}
    status['pause']={'active':False,'resumed_by':'RESUME08','preserved_stop07_handoff':rel(BASE/'preparation/STOP07/HANDOFF.json')}
    status['owned_process_reconciliation']=process
    status.setdefault('artifacts',[]).extend([handoff_pin,manifest_pin,ledger_pin])
    status.setdefault('completed_claims_or_experiments',[]).append('E16 Stage1 source/resource delta frozen; final30 changed-guard fixtures passed,2 earlier fixture failures retained. No FAIR01 numerical fit or advantage; independent F22 and Stage2 authority remain pending.')
    write(status_path,status)
    files=[p for p in BASE.rglob('*') if p.is_file()]
    retained=sum(p.stat().st_size for p in files)
    shared_bytes=status_path.stat().st_size+shared.stat().st_size
    outside_paths=[p for p,d in rows]+[OLD/'coordination/root_commands.jsonl',OLD/'coordination/implementation_commands.jsonl']+[CO/name for name in ['CONTROL.json','RESUME08.json','RESUME08_NEXT_STEP_EN.md','AUTHORIZATION.md']]+[CO/'messages/experiments/STOP07_HANDOFF.json']
    other_external_bytes=sum(p.stat().st_size for p in outside_paths if p.is_file())
    future_caps=1458176;self_record=65536;publication_temporary=1048576;census_cap=65536
    upper=retained+shared_bytes+other_external_bytes+future_caps+self_record+publication_temporary+census_cap
    assert upper<16777216
    census={'schema':'E16-stage1-storage-census-v1','task':TASK,'regular_files_before_census':len(files),'retained_v3_bytes_before_census':retained,'whole_shared_status_and_handoff_bytes':shared_bytes,'other_external_records_logs_and_authority_bytes':other_external_bytes,'future_document_caps_bytes':future_caps,'current_external_record_reserve_bytes':self_record,'one_publication_temporary_reserve_bytes':publication_temporary,'census_file_reserve_bytes':census_cap,'preparation_peak_conservative_upper_bytes':upper,'preparation_partition_cap_bytes':16777216,'symlinks':0,'protected_failure_reserve_bytes':67108864,'historical_copies_and_all_failures_included':True,'test_peak_upper_bytes':6291456,'scope':'Logical artifact-byte upper bound including retained historical copies, failed fixtures, command receipt copies, shared publications, pending final receipt and future authority-document caps. Not disk allocated blocks or RSS.'}
    write(BASE/'STAGE1_STORAGE_CENSUS.json',census)
    for row in entries:
        p=BASE/row['path'];assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],row['path']
    assert raw(shared)==raw(BASE/'STAGE1_HANDOFF.json')
    assert sha(BASE/'revisions/envelope_r1/RESOURCE_ENVELOPE.json')==spec['resource_contract']['sha256']
    elapsed=(time.monotonic_ns()-current['start_monotonic_ns'])/1e9
    assert elapsed<0.9,'checkpoint exceeded expected2-second command charge; reconcile canonical receipt before delivery'
    print(json.dumps({'state':STATE,'handoff':rel(BASE/'STAGE1_HANDOFF.json'),'handoff_sha256':sha(BASE/'STAGE1_HANDOFF.json'),'manifest_sha256':sha(BASE/'STAGE1_MANIFEST.json'),'manifest_members':len(entries),'runtime_spec_sha256':sha(BASE/'admissions/RUNTIME_SPEC.json'),'charged_preparation_seconds':charge,'remaining_preparation_seconds':780-charge,'remaining_target_seconds':900,'remaining_final_closure_seconds':120,'current_lease_id':token,'checkpoint_elapsed_before_exit':elapsed,'final_tests_passed':30,'historical_fixture_failures':2,'retained_command_failures':len(failures),'artifact_peak_upper_bytes':upper,'target_phase_entries':0},ensure_ascii=False,sort_keys=True))
if __name__=='__main__':run()
