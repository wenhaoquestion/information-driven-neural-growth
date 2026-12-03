"""Prospective R04 pilot orchestration. No test API except locked evaluate()."""
import os
for key in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:
    os.environ[key]='1'
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import argparse,hashlib,json,math,resource,signal,time,traceback,tempfile,io,copy
import numpy as np
import kernel as k
import cached_rank as rank_cost
A=k.legacy
ROOT=Path(__file__).resolve().parents[1]
PROJECT=ROOT.parents[1]
CONTROL=PROJECT/'research/continuous_20261012'
RATES=[.003,.01,.03];SCHEDULES=['constant','cosine'];GRID=[8,12,16,24,32]
TUNE=[20114100,20114101];SEEDS=list(range(20114200,20114208))
ARMS=['cached','screened','grow_only'];TOTAL_CAP=1_500_000_000_000
CUMULATIVE_BYTES=2*1024**3;STAGE_BYTES=1024**3
FAILURE_HEADROOM_BYTES=32*1024**2
PRETEST_STAGES=['tune_cached','tune_screened','tune_grow_only','tune_fixed','select_dynamic',
                'pilot_dynamic','tune_conditional','select_fixed','pilot_fixed']
LEGACY_STAGES={'tune_cached','tune_screened','tune_grow_only','tune_fixed'}
V3_CLEARANCE_SHA256='bad80ae10d79ec3291230250d65618c6bb453b7dda6efb10cca779f79a1b2210'
RESOURCE_DECISION_SHA256='bed7fc9882d1c2e1731d53b8ebd4a10a206405ad050281ba2de5f72eba51ac14'
LINEAGE_NAME='PRETEST_LINEAGE_v4.json'
_RECEIPT_METADATA_CACHE={}


def read(p):return json.loads(Path(p).read_text())
def receipt_metadata(path):
    """Cache only guard fields, always keyed by fresh complete-byte SHA256.

    Stat metadata is deliberately insufficient: same-size/same-mtime changes
    invalidate this cache. Return a deep copy so callers cannot poison it.
    """
    path=Path(path);payload=path.read_bytes();digest=hashlib.sha256(payload).hexdigest()
    key=str(path.resolve());cached=_RECEIPT_METADATA_CACHE.get(key)
    if cached is None or cached[0]!=digest:
        record=json.loads(payload.decode('utf-8'))
        names=('stem','request','seed','state_file_sha256','checkpoint_file_sha256','segment_work')
        metadata={name:record[name] for name in names if name in record}
        cached=(digest,metadata);_RECEIPT_METADATA_CACHE[key]=cached
    return copy.deepcopy(cached[1])

def sync_file(path):
    with Path(path).open('rb') as handle:os.fsync(handle.fileno())

def json_bytes(value):return json.dumps(value,indent=2,allow_nan=False).encode('utf-8')

def stage_for(path):
    relative=Path(path).resolve().relative_to((ROOT/'results').resolve()) if (ROOT/'results').resolve() in Path(path).resolve().parents else None
    return ROOT/'results'/relative.parts[0] if relative and len(relative.parts)>1 else None

def resource_check(dest=None,extra_bytes=0,emergency=False):
    """Count retained evidence and the complete additional atomic-write payload.

    Existing targets remain counted until replacement, so extra_bytes also bounds
    temporary-file peak disk usage. Emergency writes still obey both hard caps.
    """
    assert isinstance(extra_bytes,int) and extra_bytes>=0
    total=size_bytes();stage=size_bytes(dest) if dest is not None else 0
    headroom=0 if emergency else FAILURE_HEADROOM_BYTES
    assert total+extra_bytes+headroom<=CUMULATIVE_BYTES,'2 GiB cumulative artifact ceiling (including temporary writes/headroom)'
    assert dest is None or stage+extra_bytes+headroom<=STAGE_BYTES,'1 GiB per-stage artifact ceiling (including temporary writes/headroom)'
    return {'cumulative_bytes':total,'stage_bytes':stage,'additional_bytes':extra_bytes,'failure_headroom_bytes':headroom}

def write_blob(p,payload,emergency=False):
    # Serialize fully before this preflight; never discover a large JSON size mid-write.
    p=Path(p);resource_check(stage_for(p),len(payload),emergency)
    with tempfile.NamedTemporaryFile(mode='wb',dir=p.parent,prefix='.'+p.name+'.',suffix='.tmp',delete=False) as handle:
        handle.write(payload);handle.flush();os.fsync(handle.fileno());temp=handle.name
    os.replace(temp,p)
    fd=os.open(p.parent,os.O_RDONLY)
    try:os.fsync(fd)
    finally:os.close(fd)
    resource_check(stage_for(p),emergency=emergency)

def write(p,v,emergency=False):
    # A start intent must be durable before any corresponding model work.
    write_blob(p,json_bytes(v),emergency)

def save_npz(p,arrays,emergency=False):
    buffer=io.BytesIO();np.savez_compressed(buffer,**arrays)
    write_blob(p,buffer.getvalue(),emergency)

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def guard():
    assert not (CONTROL/'STOP.json').exists(),'human stop present'
    c=read(CONTROL/'CONTROL.json');assert c['mode']=='active' and c['round']=='round04',c

def sources():
    paths=[ROOT/'code/kernel.py',ROOT/'code/study.py',ROOT/'code/analyze.py',ROOT.parent/'round2/code/controller.py',
           ROOT.parent/'round2/stage_a/code/cached_rank.py',ROOT.parent/'round2/stage_a/code/adaptive_original.py']
    return {str(p.relative_to(PROJECT)):sha(p) for p in paths}

def signature():
    return {'sources':sources(),'protocol_sha256':sha(ROOT/'PROTOCOL.md'),'split_sha256':sha(ROOT/'configs/satellite_split.json'),
            'declared_test_sha256':'4b9167b8a92baafafed7c8809aef86d0683a5e685c19d98d119fa6974f0f2479',
            'pretest_lineage_sha256':sha(ROOT/LINEAGE_NAME)}

def checked_project_path(name):
    assert isinstance(name,str) and not Path(name).is_absolute() and '..' not in Path(name).parts,'non-project lineage path'
    path=PROJECT/name;assert path.resolve().is_relative_to(PROJECT.resolve()),'lineage path escapes project'
    return path

def validate_lineage():
    """Only the four explicitly reviewed, completed v3 tuning stages may be reused."""
    lineage=read(ROOT/LINEAGE_NAME)
    assert set(lineage)=={'schema_version','amendment','legacy_signature','legacy_clearance','legacy_snapshot','resource_decision','completed_stages'},'unexpected lineage schema'
    assert lineage['schema_version']==1 and lineage['amendment']=='resource-only-v4'
    artifacts={str((ROOT/LINEAGE_NAME).relative_to(PROJECT)):sha(ROOT/LINEAGE_NAME)}
    def binding(ref):
        assert set(ref)=={'path','sha256'},'invalid lineage binding'
        p=checked_project_path(ref['path']);assert sha(p)==ref['sha256'],f'lineage artifact changed: {p}'
        artifacts[ref['path']]=ref['sha256'];return p
    clearance_path=binding(lineage['legacy_clearance'])
    assert lineage['legacy_clearance']['sha256']==V3_CLEARANCE_SHA256,'not the cleared v3 source lineage'
    assert clearance_path==ROOT/'resource_amendment_v4/original_v3/REVIEW_CLEARANCE.json','v3 clearance must retain its archived identity'
    old=read(clearance_path);legacy=lineage['legacy_signature']
    assert old['decision']=='cleared' and old['reviewer_role']=='theory' and old['signature']==legacy
    review=checked_project_path(old['review_artifact']);assert sha(review)==old['review_sha256']
    artifacts[old['review_artifact']]=old['review_sha256']
    snapshot_path=binding(lineage['legacy_snapshot'])
    assert lineage['legacy_snapshot']=={'path':old['reviewed_manifest_path'],'sha256':old['reviewed_manifest_sha256']},'original v3 snapshot binding differs'
    snapshot=read(snapshot_path);assert snapshot['signature']==legacy
    required=legacy['sources']|{str((ROOT/'PROTOCOL.md').relative_to(PROJECT)):legacy['protocol_sha256'],
                               str((ROOT/'configs/satellite_split.json').relative_to(PROJECT)):legacy['split_sha256']}
    assert all(snapshot['files'].get(name)==digest for name,digest in required.items()),'snapshot omits original source/protocol/split'
    for name,digest in snapshot['files'].items():
        checked_project_path(name)
        p=snapshot_path.parent/'files'/name;assert sha(p)==digest,'original v3 snapshot file changed'
        artifacts[str(p.relative_to(PROJECT))]=digest
    current=sources();runner=str((ROOT/'code/study.py').relative_to(PROJECT))
    assert set(current)==set(legacy['sources']),'source inventory changed'
    assert all(current[name]==digest for name,digest in legacy['sources'].items() if name!=runner),'resource amendment changed numerical kernel/analyzer/dependency'
    assert sha(ROOT/'configs/satellite_split.json')==legacy['split_sha256'],'split changed'
    assert legacy['declared_test_sha256']=='4b9167b8a92baafafed7c8809aef86d0683a5e685c19d98d119fa6974f0f2479'
    decision_path=binding(lineage['resource_decision'])
    assert lineage['resource_decision']['sha256']==RESOURCE_DECISION_SHA256,'resource decision differs'
    assert decision_path==CONTROL/'reviews/HB02_STORAGE_DECISION.json'
    decision=read(decision_path)
    assert decision['decision']=='approved_resource_only_pending_exact_lineage_review'
    assert decision['cumulative_artifact_limit_bytes']==CUMULATIVE_BYTES and decision['new_artifact_limit_per_stage_bytes']==STAGE_BYTES
    assert decision['training_search_proxy_ceiling']==TOTAL_CAP and decision['stage_wall_time_limit_seconds']==1800
    assert decision['numerical_or_scientific_changes_authorized'] is False
    approved=lineage['completed_stages'];assert set(approved)==LEGACY_STAGES,'legacy stage allowlist differs'
    for stage,item in approved.items():
        assert set(item)=={'freeze_sha256','completion_sha256'},'invalid legacy stage receipt'
        dest=ROOT/'results'/stage
        assert sha(dest/'freeze.json')==item['freeze_sha256'],f'{stage}: legacy freeze changed'
        assert sha(dest/'completion.json')==item['completion_sha256'],f'{stage}: legacy completion changed'
        frozen=read(dest/'freeze.json');assert frozen['stage']==stage and frozen['signature']==legacy,f'{stage}: wrong original source signature'
    # Reject an unlisted old freeze even before it is requested downstream.
    current_signature=signature()
    clearance=read(ROOT/'REVIEW_CLEARANCE.json')
    assert clearance['decision']=='cleared' and clearance['reviewer_role']=='theory','v4 exact theory clearance required'
    assert clearance['signature']==current_signature,'lineage/source not bound to current review'
    assert sha(checked_project_path(clearance['review_artifact']))==clearance['review_sha256'],'current theory review changed'
    for p in (ROOT/'results').glob('*/freeze.json'):
        assert p.parent.name in PRETEST_STAGES,'unexpected stage'
        expected=legacy if p.parent.name in approved else current_signature
        frozen=read(p);assert frozen['stage']==p.parent.name and frozen['signature']==expected,'unlisted legacy stage or source relabeling'
    return lineage,artifacts

def require_resolved_work():
    """Durable affordable reservations are start intents, never zero-cost retries."""
    root=ROOT/'results'
    assert not list(root.glob('failure_*.json')),'prior failure requires independent review before further work or test access'
    assert not list(root.glob('*/partial_*.json')),'retained partial work requires independent review globally'
    for path in root.glob('*/budget_reservations.json'):
        for intent in read(path):
            if not intent['affordable']:continue
            receipt=path.parent/(intent['stem']+'.json')
            assert receipt.exists(),f"unresolved affordable intent {intent['stem']}: in-flight work unknown; no automatic retry"
            result=receipt_metadata(receipt)
            assert result['stem']==intent['stem'] and result['request']==intent['request'] and result['seed']==intent['seed'],'terminal receipt does not match its intent'
            assert sha(receipt.with_suffix('.npz'))==result['state_file_sha256'],'terminal model receipt invalid'
            assert sha(receipt.with_name(receipt.stem+'_checkpoints.npz'))==result['checkpoint_file_sha256'],'terminal checkpoint receipt invalid'
            assert 0<result['segment_work']<=intent['reserved_upper_work'],'terminal work outside reserved range'
    for path in root.glob('*/selection_reservation.json'):
        intent=read(path)
        if not intent['affordable']:continue
        receipt=path.parent/'completion.json'
        assert receipt.exists(),f"unresolved selection intent {path.parent.name}: in-flight work unknown; no automatic retry"
        result=read(receipt)
        assert result['selection_work']==intent['reserved_work'],'selection receipt does not match intent'
        assert all(sha(path.parent/name)==h for name,h in result['files'].items()),'selection terminal artifacts invalid'

def reviewed():
    require_resolved_work();validate_lineage()
    c=read(ROOT/'REVIEW_CLEARANCE.json');assert c['decision']=='cleared',c
    assert c['signature']==signature(),'reviewed implementation/protocol differs'
    assert sha(ROOT/'data_provenance/sat.tst')==c['signature']['declared_test_sha256']
    assert sha(PROJECT/c['review_artifact'])==c['review_sha256']
    assert c['reviewer_role'] in ['theory','coordinator']

def data():
    info=read(ROOT/'configs/satellite_split.json');p=ROOT/'data_provenance/sat.trn'
    assert sha(p)==info['source_sha256'];raw=np.loadtxt(p);labels=info['labels']
    y=np.array([labels.index(int(v)) for v in raw[:,-1]]);x=(raw[:,:-1]-info['mean'])/info['std']
    parts=info['parts'];assert sorted(sum(parts,[]))==list(range(len(y)))
    return tuple((x[ids],y[ids]) for ids in parts)

def state_arrays(s):
    return {f'{g}_{p}':v for g in ['p','m','v','age'] for p,v in s[g].items()}|{v:np.asarray(s[v]) for v in ['ids','born','step','next_id']}

def load_state(p):
    with np.load(p) as f:
        s={g:{v:f[f'{g}_{v}'].copy() for v in ['w','b','v','c']} for g in ['p','m','v','age']}
        for v in ['ids','born']:s[v]=f[v].copy()
        for v in ['step','next_id']:s[v]=int(f[v])
    return s

def config(arm,lr,schedule,width=8):return {'arm':arm,'lr':lr,'schedule':schedule,'width':int(width)}
def ident(c,seed):return f"{c['arm']}_h{c['width']}_lr{c['lr']}_{c['schedule']}_s{seed}"
def metric_work(s,n):return A.forward_work(s,n)+A.loss_work(s,n)+n*(s['p']['c'].size+2)+3

def trial_upper_bound(c):
    # Fixed exact declared proxy. Dynamic upper uses width48, five branches,
    # two refit epochs each, full48-unit cache + full legacy fallback everyevent.
    n,ng,nd,d,classes=3102,662,671,36,6
    h=c['width'] if c['arm']=='fixed' else 48
    s=A.init(0,h,d=d,c=classes);copy=A.copy_work(s,s)+16
    ep=sum(A.train_work(s,min(128,n-i)) for i in range(0,n,128))
    common=8*A.params(s)+25*(metric_work(s,ng)+copy+2)+120*(5*n+(1 if c['schedule']=='constant' else 12))+copy+metric_work(s,nd)
    if c['arm']=='fixed':return common+120*ep
    e=h
    cache=(2*n*(d*h+h*classes)+n*5*h+n*classes+rank_cost.ce_work(n,classes)
           +e*(2*n*classes+rank_cost.ce_work(n,classes))+rank_cost.score_sort_work(n,e)
           +n*h+h*classes+2*n*h*classes+3*n*classes+10+2*(e-1))
    rank=cache+rank_cost.old_common_work(s,n,e)
    proposal=A.forward_work(s,n)+2*n*d*classes+10*classes*classes*d+4*classes*25
    candidate_gate=12*(A.loss_work(s,ng)+ng+1)
    selection=5*(6*ng+14)+12+3*4+6*4*2
    return common+24*(13*ep+5*copy+rank+proposal+candidate_gate+selection)

def all_work():
    return sum(receipt_metadata(p)['segment_work'] for p in (ROOT/'results').glob('*/*_s*.json'))+sum(read(p).get('selection_work',0) for p in (ROOT/'results').glob('*/completion.json'))
def size_bytes(root=None):return sum(p.stat().st_size for p in (ROOT if root is None else Path(root)).rglob('*') if p.is_file())

def begin(stage,metadata=None):
    guard();reviewed();assert stage in PRETEST_STAGES and stage not in LEGACY_STAGES,'legacy stages are immutable completed evidence'
    dest=ROOT/'results'/stage;resource_check(dest);dest.mkdir(parents=True,exist_ok=True)
    assert not (dest/'completion.json').exists(),f'{stage} already complete'
    assert not list((ROOT/'results').glob('failure_*.json')),'prior failure requires independent review before any retry'
    assert not list(dest.glob('partial_*.json')),'partial trial cannot be silently replaced'
    current={'stage':stage,'signature':signature(),'metadata':metadata or {}}
    if (dest/'freeze.json').exists():assert read(dest/'freeze.json')==current
    else:write(dest/'freeze.json',current)
    resource_check(dest)
    signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('1800 second batch ceiling')));signal.alarm(1800)
    return dest,time.perf_counter()

def trial(dest,c,seed,arrays):
    guard();resource_check(dest);assert all_work()<TOTAL_CAP,'total work ceiling'
    stem=ident(c,seed);path=dest/(stem+'.json')
    if path.exists():
        old=read(path);assert old['request']==c and old['seed']==seed
        assert sha(path.with_suffix('.npz'))==old['state_file_sha256'];return old
    start=time.perf_counter();fit,gate,dev=arrays
    result=None;state=None;checkpoints={};work=0
    try:
        result,state,checkpoints=k.run(seed,c['arm'],c['lr'],c['schedule'],*fit,*gate,initial_width=c['width'],epochs=120)
        metrics=A.metrics(state,*dev);work=metric_work(state,len(dev[1]))
        save_npz(path.with_suffix('.npz'),state_arrays(state))
        save_npz(dest/(stem+'_checkpoints.npz'),checkpoints)
        record={'stem':stem,'request':c,'seed':seed,'result':result,'development':metrics,'development_work':work,
                'segment_work':result['cost']['total_work']+work,'seconds':time.perf_counter()-start,
                'state_file_sha256':sha(path.with_suffix('.npz')),'checkpoint_file_sha256':sha(dest/(stem+'_checkpoints.npz')),'model_sha256':A.model_digest(state),
                'width':A.width(state),'params':A.params(state),'nonzero_params':sum(int(np.count_nonzero(v)) for v in state['p'].values())}
        write(path,record)
    except BaseException as exc:
        fallback={'cost':result['cost'] if result is not None else {'total_work':0},'cost_unknown':True,
                  'failure_phase':'post-kernel evaluation/serialization' if result is not None else 'kernel'}
        partial=getattr(exc,'round4_partial',fallback)
        partial_arrays=getattr(exc,'round4_partial_arrays',checkpoints)
        if state is not None:partial_arrays=partial_arrays|{f'partial_selected_{n}':v for n,v in state_arrays(state).items()}
        save_npz(dest/('partial_'+stem+'.npz'),partial_arrays,emergency=True)
        write(dest/('partial_'+stem+'.json'),{'seed':seed,'request':c,'partial':partial,
            'segment_work':partial.get('cost',{}).get('total_work',0)+work,'work_status':'lower bound; failed in-flight operation may be uncharged',
            'seconds':time.perf_counter()-start,'error':repr(exc),'failure_class':type(exc).__name__},emergency=True)
        raise
    assert all_work()<=TOTAL_CAP,'total work ceiling crossed; retain evidence'
    print(stem,'gate-selected epoch',result['selected_epoch'],'width',record['width'],'devCE',metrics['ce'],'work',record['segment_work'],flush=True)
    return record

def finish(dest,start,rows,selection_work=0,extra=None):
    # The duplicated full rows are retained. Preflight BOTH complete serialized
    # outputs before the first write, including old targets/atomic temporary peaks.
    resource_check(dest);summary=json_bytes(rows)
    files={p.name:sha(p) for p in sorted(dest.iterdir()) if p.is_file() and p.name not in ['summary.json','completion.json']}
    files['summary.json']=hashlib.sha256(summary).hexdigest()
    replaced=(dest/'summary.json').stat().st_size if (dest/'summary.json').exists() else 0
    completion=json_bytes({'trials':len(rows),'executed_work':sum(r['segment_work'] for r in rows)+selection_work,
        'files':dict(sorted(files.items())),
        'selection_work':selection_work,'batch_seconds_this_invocation':time.perf_counter()-start,'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        'artifact_bytes':size_bytes()+len(summary)-replaced,'failures':[],**(extra or {})})
    resource_check(dest,len(summary)+len(completion))
    write_blob(dest/'summary.json',summary);write_blob(dest/'completion.json',completion)
    resource_check(dest);signal.alarm(0)

def execute(stage,requests,cap,metadata=None):
    metadata={'requests':[{'config':c,'seed':seed} for c,seed in requests],**(metadata or {})}
    dest,start=begin(stage,metadata);arrays=data();rows=[]
    # Order is deterministic, independent of outcomes; paired seeds remain explicit.
    for c,seed in sorted(requests,key=lambda v:ident(*v)):
        if not (dest/(ident(c,seed)+'.json')).exists():
            require_resolved_work()
            reserve=trial_upper_bound(c)
            used=sum(r['segment_work'] for r in rows)
            reservations=read(dest/'budget_reservations.json') if (dest/'budget_reservations.json').exists() else []
            reservations.append({'stem':ident(c,seed),'request':c,'seed':seed,'inflight_work_status':'unknown until verified terminal receipt','reserved_upper_work':reserve,'actual_stage_work_before':used,
                'actual_total_work_before':all_work(),'stage_cap':cap,'total_cap':TOTAL_CAP,
                'affordable':used+reserve<=cap and all_work()+reserve<=TOTAL_CAP})
            write(dest/'budget_reservations.json',reservations)
            assert used+reserve<=cap,f'{stage} cannot reserve next complete trial'
            assert all_work()+reserve<=TOTAL_CAP,'cannot reserve trial within total ceiling'
            resource_check(dest,16*1024*1024)
        rec=trial(dest,c,seed,arrays)
        assert rec['segment_work']<=trial_upper_bound(c),'declared upper bound invalid'
        rows.append(rec)
        assert sum(r['segment_work'] for r in rows)<=cap,f'{stage} work cap crossed; preserve partial results'
        resource_check(dest)
    finish(dest,start,rows,extra={'cap':cap,'unused_budget':cap-sum(r['segment_work'] for r in rows)})

def validate_stage(stage):
    assert stage in PRETEST_STAGES,'unexpected stage'
    lineage,_=validate_lineage();dest=ROOT/'results'/stage
    frozen=read(dest/'freeze.json');comp=read(dest/'completion.json')
    expected=lineage['legacy_signature'] if stage in lineage['completed_stages'] else signature()
    assert frozen['stage']==stage and frozen['signature']==expected,f'{stage}: original freeze signature differs'
    assert all(Path(name).name==name for name in comp['files']),'invalid completed-file path'
    assert {p.name for p in dest.iterdir() if p.is_file()}==set(comp['files'])|{'completion.json'},f'{stage}: unexpected completed artifact'
    assert all(sha(dest/p)==h for p,h in comp['files'].items()),f'{stage}: completed artifacts changed'
    if 'requests' in frozen['metadata']:
        expected=sorted(ident(r['config'],r['seed']) for r in frozen['metadata']['requests'])
        rows=read(dest/'summary.json')
        assert sorted(r['stem'] for r in rows)==expected and len(expected)==len(set(expected)),f'{stage}: request cohort incomplete'
        assert comp['trials']==len(expected) and not comp['failures']
        assert comp['executed_work']==sum(r['segment_work'] for r in rows)+comp['selection_work']
    return comp

def stage_rows(stage):
    validate_stage(stage)
    return read(ROOT/'results'/stage/'summary.json')

def stage_artifact(stage,name):
    validate_stage(stage)
    return read(ROOT/'results'/stage/name)

def tuning_dynamic():
    for arm in ARMS:
        if (ROOT/'results'/('tune_'+arm)/'completion.json').exists():
            validate_stage('tune_'+arm);continue
        execute('tune_'+arm,[(config(arm,lr,sch),s) for lr in RATES for sch in SCHEDULES for s in TUNE],300_000_000_000)

def tuning_fixed():execute('tune_fixed',[(config('fixed',lr,sch,h),s) for h in GRID for lr in RATES for sch in SCHEDULES for s in TUNE],300_000_000_000)

def choices(rows,arm,width=None):
    out=[]
    for lr in RATES:
        for sch in SCHEDULES:
            pair=[r for r in rows if r['request']['arm']==arm and r['request']['lr']==lr and r['request']['schedule']==sch and (width is None or r['request']['width']==width)]
            assert sorted(r['seed'] for r in pair)==TUNE
            out.append({'config':pair[0]['request'],'mean_development_ce':float(np.mean([r['development']['ce'] for r in pair])),
                'source_stems':[r['stem'] for r in pair],'tuning_trial_work':sum(r['segment_work'] for r in pair)})
    return sorted(out,key=lambda v:(v['mean_development_ce'],v['config']['lr'],v['config']['schedule']))

def reserve_selection(dest,work):
    used=all_work()
    write(dest/'selection_reservation.json',{'actual_total_work_before':used,'reserved_work':work,'inflight_work_status':'unknown until verified terminal completion','cap':TOTAL_CAP,'affordable':used+work<=TOTAL_CAP})
    assert used+work<=TOTAL_CAP,'cannot reserve selection within total ceiling'

def select_dynamic():
    dest,start=begin('select_dynamic');out={};reserve_selection(dest,3*12*6*3)
    for arm in ARMS:
        opts=choices(stage_rows('tune_'+arm),arm);out[arm]={'selected':opts[0],'options':opts}
    write(dest/'selections.json',out);finish(dest,start,[],selection_work=3*12*6*3)

def pilot_dynamic():
    selected=stage_artifact('select_dynamic','selections.json')
    execute('pilot_dynamic',[(selected[a]['selected']['config'],s) for a in ARMS for s in SEEDS],500_000_000_000)

def tuning_conditional():
    dyn=stage_rows('pilot_dynamic');widths=sorted({r['width'] for r in dyn if r['request']['arm']=='screened'});new=sorted(set(widths)-set(GRID))
    execute('tune_conditional',[(config('fixed',lr,sch,h),s) for h in new for lr in RATES for sch in SCHEDULES for s in TUNE],500_000_000_000,{'requested_widths':widths,'new_widths':new,'reused_widths':sorted(set(widths)&set(GRID))})

def select_fixed():
    dest,start=begin('select_fixed');base=stage_rows('tune_fixed');extra=stage_rows('tune_conditional')
    widths=sorted({r['request']['width'] for r in base+extra})
    reserve_selection(dest,len(widths)*12*6*3+12*30*math.ceil(math.log2(30)))
    bywidth={str(h):{'selected':choices(base+extra,'fixed',h)[0],'options':choices(base+extra,'fixed',h)} for h in widths}
    candidates=[o for h in GRID for o in bywidth[str(h)]['options']]
    best=min(candidates,key=lambda v:(v['mean_development_ce'],v['config']['width'],v['config']['lr'],v['config']['schedule']))
    compact=min([v for v in candidates if v['mean_development_ce']<=best['mean_development_ce']+.005],key=lambda v:(v['config']['width'],v['mean_development_ce'],v['config']['lr'],v['config']['schedule']))
    write(dest/'selections.json',{'bywidth':bywidth,'grid_best':best,'grid_compact':compact,'fixed16':bywidth['16']['selected']})
    finish(dest,start,[],selection_work=len(widths)*12*6*3+12*len(candidates)*math.ceil(math.log2(len(candidates))))

def pilot_fixed():
    selected=stage_artifact('select_fixed','selections.json');dyn=stage_rows('pilot_dynamic');requests={};aliases=[]
    for seed in SEEDS:
        d=next(r for r in dyn if r['request']['arm']=='screened' and r['seed']==seed)
        for label,choice in [('scratch_same_width',selected['bywidth'][str(d['width'])]['selected']),('fixed16',selected['fixed16']),('grid_compact',selected['grid_compact']),('grid_best',selected['grid_best'])]:
            c=choice['config'];stem=ident(c,seed);requests[stem]=(c,seed)
            aliases.append({'label':label,'seed':seed,'stem':stem,'width_discovery_stem':d['stem'] if label=='scratch_same_width' else None})
    execute('pilot_fixed',list(requests.values()),300_000_000_000,{'aliases':aliases})

def freeze():
    guard();reviewed();target=ROOT/'EVALUATION_LOCK.json';assert not target.exists()
    stages=PRETEST_STAGES
    lineage,lineage_artifacts=validate_lineage();resource_check()
    for stage in stages:validate_stage(stage)
    paths=[p for s in stages for p in (ROOT/'results'/s).iterdir() if p.is_file()]
    write(target,{'signature':signature(),'clearance_sha256':sha(ROOT/'REVIEW_CLEARANCE.json'),'test_sha256':sha(ROOT/'data_provenance/sat.tst'),
        'files':{str(p.relative_to(ROOT)):sha(p) for p in sorted(paths)},'all_pretest_work':all_work(),'test_previously_decoded':False,
        'legacy_signature':lineage['legacy_signature'],'lineage_sha256':sha(ROOT/LINEAGE_NAME),'lineage_artifacts':lineage_artifacts})
    print('Evaluation lock created',sha(target),flush=True)

def evaluate():
    guard();reviewed();resource_check();lock=read(ROOT/'EVALUATION_LOCK.json');assert lock['signature']==signature()
    lineage,lineage_artifacts=validate_lineage()
    assert lock['legacy_signature']==lineage['legacy_signature'] and lock['lineage_sha256']==sha(ROOT/LINEAGE_NAME)
    assert lock['lineage_artifacts']==lineage_artifacts,'locked lineage/source/resource-decision bindings changed'
    assert sha(ROOT/'REVIEW_CLEARANCE.json')==lock['clearance_sha256']
    assert all(sha(ROOT/p)==h for p,h in lock['files'].items()),'pre-test lock failed'
    assert sha(ROOT/'data_provenance/sat.tst')==lock['signature']['declared_test_sha256']
    dest=ROOT/'results/evaluation';assert not dest.exists();resource_check(dest,16*1024*1024);dest.mkdir()
    start=time.perf_counter();write(dest/'TEST_ACCESS.json',{'state':'opening locked test once','unix_time':time.time(),'lock_sha256':sha(ROOT/'EVALUATION_LOCK.json')})
    raw=np.loadtxt(ROOT/'data_provenance/sat.tst');split=read(ROOT/'configs/satellite_split.json');labels=split['labels']
    y=np.array([labels.index(int(v)) for v in raw[:,-1]]);x=(raw[:,:-1]-split['mean'])/split['std'];rows=[];arrays={'labels':y};work=0
    for stage in ['pilot_dynamic','pilot_fixed']:
        for rec in stage_rows(stage):
            guard();resource_check(dest)
            s=load_state(ROOT/'results'/stage/(rec['stem']+'.npz'));assert A.model_digest(s)==rec['model_sha256']
            m=A.metrics(s,x,y);loss=A.losses(s,x,y);_,_,prob=A.forward(s,x);work+=4*A.forward_work(s,len(y))+2*rank_cost.ce_work(len(y),6)+len(y)*9+4
            assert abs(m['ce']-float(loss.mean()))<1e-12
            tic=time.perf_counter()
            for _ in range(20):A.forward(s,x)
            latency=(time.perf_counter()-tic)/20;work+=20*A.forward_work(s,len(y))
            arrays[rec['stem']+'_ce']=loss;arrays[rec['stem']+'_prob']=prob
            rows.append({'stem':rec['stem'],'stage':stage,'seed':rec['seed'],'request':rec['request'],'test':m,'width':rec['width'],'params':rec['params'],
                'nonzero_params':rec['nonzero_params'],'fit_work':rec['segment_work'],'learner_seconds':rec['seconds'],
                'selected_epoch':rec['result']['selected_epoch'],'dense_forward_work_per_row':A.forward_work(s,1),'inference_seconds_full_test':latency,'model_sha256':rec['model_sha256']})
    metrics=json_bytes(rows);buffer=io.BytesIO();np.savez_compressed(buffer,**arrays);per_example=buffer.getvalue()
    resource_check(dest,len(metrics)+len(per_example)+64*1024)
    write_blob(dest/'metrics.json',metrics);write_blob(dest/'per_example.npz',per_example)
    write(dest/'completion.json',{'seconds':time.perf_counter()-start,'executed_work':work,'unique_models':len(rows),'test_rows':len(y),'lock_sha256':sha(ROOT/'EVALUATION_LOCK.json')})
    resource_check(dest)
    print('Locked test evaluation complete',len(rows),'models',flush=True)

STAGES={'tune_dynamic':tuning_dynamic,'tune_fixed':tuning_fixed,'select_dynamic':select_dynamic,'pilot_dynamic':pilot_dynamic,'tune_conditional':tuning_conditional,'select_fixed':select_fixed,'pilot_fixed':pilot_fixed,'freeze':freeze,'evaluate':evaluate}
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=list(STAGES));arg=parser.parse_args()
    try:STAGES[arg.stage]()
    except BaseException as exc:
        p=ROOT/'results'/f'failure_{arg.stage}_{time.time_ns()}.json';p.parent.mkdir(exist_ok=True,parents=True)
        write(p,{'stage':arg.stage,'error':repr(exc),'traceback':traceback.format_exc()},emergency=True);raise
