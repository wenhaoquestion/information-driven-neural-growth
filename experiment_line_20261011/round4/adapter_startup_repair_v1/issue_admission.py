"""Owner administrative issuance after independent final review; never executes target."""
from pathlib import Path
import hashlib,json,os,sys
BASE=Path(__file__).absolute().parent
CONTROL=BASE.parents[2]/'research/continuous_20261012'
def raw(v):return (json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def issue(mode):
    assert mode in ('fake','stage2','metadata')
    assert not any(os.path.lexists(CONTROL/n) for n in ('STOP','STOP.json'))
    c=json.loads((CONTROL/'CONTROL.json').read_bytes())
    assert c['mode']=='active' and any(w['role']=='experiments' and w['thread_id']=='01a162e0-7b20-7833-96d1-9d90d0579895' for w in c['workers'])
    review=json.loads((BASE/'FINAL_REVIEW.json').read_bytes())
    assert review['execution_source_decision']=='accepted_for_exact_e10_slots'
    for p,h in review['bindings'].items(): assert sha(p)==h,(p,'changed after review')
    name={'fake':'NEXT_BATCH_PLAN.json','stage2':'STAGE2_PLAN.json','metadata':'METADATA_PLAN.json'}[mode]
    plan=json.loads((BASE/name).read_bytes());freeze=json.loads((BASE/'SOURCE_FREEZE.json').read_bytes())
    sources=dict(freeze['sources'])
    for p in [BASE/'SOURCE_FREEZE.json',BASE/'NEXT_BATCH_PLAN.json',BASE/'STAGE2_PLAN.json',BASE/'METADATA_PLAN.json',BASE/'FINAL_REVIEW.json',BASE/'FINAL_REVIEW.md',BASE/'OUTER_DESIGN.md',BASE.with_name('adapter_witness_bridge_v1')/'SOURCE_FREEZE.json']:
        sources[str(p)]=sha(p)
    if mode in ('fake','stage2'):
        p=BASE/'review/METADATA_EVIDENCE_REVIEW.json'
        intake=json.loads(p.read_bytes());assert intake['decision']=='accepted_startup_metadata'
        for path,h in intake['bindings'].items():assert sha(path)==h
        sources[str(p)]=sha(p)
    if mode=='stage2':
        p=BASE/'review/FAKE_EVIDENCE_REVIEW.json'
        intake=json.loads(p.read_bytes());assert intake['decision']=='accepted_engineering_fake'
        for path,h in intake['bindings'].items():assert sha(path)==h
        sources[str(p)]=sha(p)
    for p,h in sources.items():assert sha(p)==h
    a={k:plan[k] for k in ['runtime','worker_argv','environment','import_paths','cwd','output_root','overhead_root','claim_path','numeric_argv','expected_report','supervised_call']}
    a.update(schema='E08-execution-admission-v1',decision='approved_once',attempt_id=plan['task'],mode=mode,source_files=sources,
       control_path=str(CONTROL/'CONTROL.json'),stop_paths=[str(CONTROL/'STOP'),str(CONTROL/'STOP.json')],platform='darwin',
       target={'path':str(BASE/plan['target']),'entrypoint':'main','report':'REPORT.json'},
       limits=dict(outside_seconds=120,inner_seconds=90,cleanup_seconds=10,worker_bytes=33554432,worker_closure_bytes=1048576,overhead_bytes=1048576,overhead_closure_bytes=262144,max_files=20000,max_directories=4096))
    assert not any(Path(plan[k]).exists() for k in ('output_root','overhead_root'))
    assert not (BASE/'outer_runs'/Path(plan['output_root']).name).exists()
    blob=raw(a);assert len(blob)<=262144
    path=Path(plan['admission_path'])
    assert path.parent==BASE/'admissions'
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    try:
        view=memoryview(blob)
        while view:
            n=os.write(fd,view);assert n>0;view=view[n:]
        os.fsync(fd)
    finally:os.close(fd)
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
    assert path.read_bytes()==blob
    h=sha(path)
    execution={'mode':mode,'admission':str(path),'admission_sha256':h,'outer_argv':[plan['runtime']['path'],'-I','-S','-B',str(BASE/'outer.py'),mode,h],
       'coordinator_argv':plan['coordinator_argv_template'][:-1]+[h], 'environment':plan['environment'],'cwd':str(BASE),
       'reservation_seconds':135,'maximum_outer_capture_bytes':16384,'review_required_before_execution':True}
    p=BASE/('EXECUTION_'+mode+'.json')
    with p.open('x') as f:json.dump(execution,f,indent=2);f.write('\n')
    print(json.dumps({'execution':str(p),'admission_sha256':h}))
if __name__=='__main__':issue(sys.argv[1])
