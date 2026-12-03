"""Schema/lifecycle fake records, source-only until separately admitted.
No real admission, grant, attempt ID reservation, certificate or process exists.
"""
from pathlib import Path
import copy
import json
from fake_durable import p,h,write_bytes,mkdir
from journal_reader import need,Rejected
from attempt_reader import parse_attempt


def schema_cases(state,development):
    from scientific_validator import validate_normalized_schema,Rejected as SR
    bindings=dict(root_id='schema-only',source_sha256='0'*64,data_sha256='0'*64,protocol_sha256='0'*64,costs_sha256='0'*64,config_sha256='0'*64)
    obs=dict(root_id='schema-only',exit_code=0,reaped=False,poisoned=True,open_calls=[],failed_calls=[],complete=False)
    rows={k:'0'*64 for k in ('fit','gate','development')}
    fit=dict(arm='candidate',seed=17,initial_state=state,terminal_state=state,terminal_epoch=120,checkpoints=[],selected_epoch=20,selected_state=state,development={k:development[k] for k in ('losses','correct')},events=[],calls=[],streams=[])
    bundle=dict(schema='scientific-evidence-v2',kind='schema-fixture-only',**bindings,shape=dict(d=2,c=6,n=4,g=2,v=2),seeds=[17],execution=obs,fits=[fit],utilities=[],cohort_receipt=dict(category='cohort_complete',cost=0,fit_count=1,utility_count=0),prior_attempts=[],partition_row_order_sha256=rows,metric_bindings=[])
    # Required fields are present solely to exercise the schema guards. Explicit
    # false authority and non-admission purpose cannot pass validate_evidence.
    admission=dict(**bindings,purpose='NOT_AN_ADMISSION',trusted_external_audit=False,source_bound_operation_trace_audit=False,bundle_sha256='0'*64,numpy_version='2.3.5',partition_row_order_sha256=rows,postexit_observation=obs,receipt_inventory_sha256='0'*64,prior_attempt_inventory_sha256='0'*64,metric_inventory_sha256='0'*64,member_inventory={},max_raw_bytes=1,software_fixture_only=True,external_authority=False)
    validate_normalized_schema(bundle,admission)
    mutations=[('null_fit','bundle.fits[0]',lambda b,a:b['fits'].__setitem__(0,None)),('scalar_fit','bundle.fits[0]',lambda b,a:b['fits'].__setitem__(0,7)),('retained_ce','development',lambda b,a:b['fits'][0]['development'].__setitem__('ce',0.)),('retained_work','bundle.fits[0]',lambda b,a:b['fits'][0].__setitem__('work',0)),('inventory_null','member_inventory',lambda b,a:a.__setitem__('member_inventory',None)),('member_null','admitted member',lambda b,a:a['member_inventory'].__setitem__('fake',None))]
    results=[]
    for name,label,mutate in mutations:
        b,a=copy.deepcopy(bundle),copy.deepcopy(admission);mutate(b,a)
        try:validate_normalized_schema(b,a);raise RuntimeError('schema adversary accepted: '+name)
        except SR as exc:
            need(label in str(exc),'wrong rejection path for '+name)
            results.append(dict(case=name,rejection=str(exc),expected_guard=label))
    return results


def lifecycle_cases(root):
    root=Path(root).absolute();mkdir(root,parents=True,exist_ok=False);mkdir(root/'trials')
    source=str(Path(__file__).resolve());zeros='0'*64
    spec=dict(attempt_id='FAKE_NOT_RESERVED',mode='engineering',sources={source:h(Path(__file__).read_bytes())},config={},plan_path=str(root/'external-plan'),plan_sha256=zeros,resource_limits={'threads':1,'aggregate_bytes':32*1024**2},resource_receipt_path=str(root/'external-resource'),output_root=str(root/'outputs'),command=['FAKE_NOT_EXECUTED'],validator={'path':source,'entrypoint':'fake','sha256':h(Path(__file__).read_bytes())},source_freeze_path=str(root/'external-freeze'),source_freeze_sha256=zeros,aggregate_root=str(root/'FAKE-aggregate'),mock_process_fixture=True)
    schema='R04-E05-R1-attempt-v1'
    def write(name,v):write_bytes(root/name,p(v));return h(p(v))
    claim=dict(schema=schema,reserved_by_pid=1,reserved_at_ns=1,spec=spec,spec_sha256=h(p(spec)));ch=write('claim.json',claim)
    start=dict(schema=schema,claim_sha256=ch,spec_sha256=claim['spec_sha256'],parent_pid=1,nonce_sha256=zeros,mock_process_fixture=True);st=write('start.json',start)
    child=dict(schema=schema,claim_sha256=ch,start_sha256=st,child_pid=2,parent_pid=1,mock_process_fixture=True);cs=write('child_started.json',child)
    write('exit.json',dict(**child,exit_code=0,reaped=True,unresolved_process=False,observed_at_ns=2,observation='mock engineering fixture'))
    write('child_report.json',dict(schema='R04-E05-R1-child-report-v1',claim_sha256=ch,start_sha256=st,child_started_sha256=cs,child_pid=2,parent_pid=1,success=True,scientific_poison=False,mock_process_fixture=True,trials=[],result={'fake_only':True}))
    evidence=dict(schema='R04-E05-R1-evidence-v1',accepted=True,kind='engineering',attempt_claim_sha256=ch,plan_sha256=zeros,mock_process_fixture=True,resource_summary={},evidence_files={},validated_trial_roots=[])
    write('certificate.json',dict(schema='R04-E05-R1-certificate-v1',claim_sha256=ch,kind='engineering',mock_process_fixture=True,fresh_reconciliation=False,approval=None,evidence=evidence,published_by_pid=1,published_at_ns=3))
    inv={str(x.relative_to(root)):h(x.read_bytes()) for x in root.rglob('*') if x.is_file()}
    raw=p(dict(schema=schema,attempt_id=spec['attempt_id'],root=str(root),spec_sha256=claim['spec_sha256']))
    result=parse_attempt(root,inv,spec,raw,h(raw),{});need(result['authority'] is False,'mock acquired authority')
    try:parse_attempt(root,inv,spec,raw,h(raw),{},require_scientific=True);raise RuntimeError('engineering certificate promoted')
    except Rejected as exc:need('engineering/mock' in str(exc),'wrong engineering exclusion')
    return {'engineering_exclusion':True,'lifecycle_byte_crosscheck_only':True,'authority':False}
