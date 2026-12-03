"""Prospective R04 pilot orchestration. No test API except locked evaluate()."""
import os
for key in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:
    os.environ[key]='1'
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import argparse,hashlib,json,math,resource,signal,time,traceback,tempfile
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

def read(p):return json.loads(Path(p).read_text())
def sync_file(path):
    with Path(path).open('rb') as handle:os.fsync(handle.fileno())

def write(p,v):
    # A start intent must be durable before any corresponding model work.
    p=Path(p)
    with tempfile.NamedTemporaryFile(mode='w',dir=p.parent,prefix='.'+p.name+'.',suffix='.tmp',delete=False) as handle:
        handle.write(json.dumps(v,indent=2,allow_nan=False));handle.flush();os.fsync(handle.fileno());temp=handle.name
    os.replace(temp,p)
    fd=os.open(p.parent,os.O_RDONLY)
    try:os.fsync(fd)
    finally:os.close(fd)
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
            'declared_test_sha256':'4b9167b8a92baafafed7c8809aef86d0683a5e685c19d98d119fa6974f0f2479'}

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
            result=read(receipt)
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
    require_resolved_work()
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
    return sum(read(p)['segment_work'] for p in (ROOT/'results').glob('*/*_s*.json'))+sum(read(p).get('selection_work',0) for p in (ROOT/'results').glob('*/completion.json'))
def size_bytes():return sum(p.stat().st_size for p in ROOT.rglob('*') if p.is_file())

def begin(stage,metadata=None):
    guard();reviewed();dest=ROOT/'results'/stage;dest.mkdir(parents=True,exist_ok=True)
    assert not (dest/'completion.json').exists(),f'{stage} already complete'
    assert not list((ROOT/'results').glob('failure_*.json')),'prior failure requires independent review before any retry'
    assert not list(dest.glob('partial_*.json')),'partial trial cannot be silently replaced'
    current={'stage':stage,'signature':signature(),'metadata':metadata or {}}
    if (dest/'freeze.json').exists():assert read(dest/'freeze.json')==current
    else:write(dest/'freeze.json',current)
    assert size_bytes()<1_073_741_824,'artifact ceiling'
    signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('1800 second batch ceiling')));signal.alarm(1800)
    return dest,time.perf_counter()

def trial(dest,c,seed,arrays):
    guard();assert all_work()<TOTAL_CAP,'total work ceiling'
    stem=ident(c,seed);path=dest/(stem+'.json')
    if path.exists():
        old=read(path);assert old['request']==c and old['seed']==seed
        assert sha(path.with_suffix('.npz'))==old['state_file_sha256'];return old
    start=time.perf_counter();fit,gate,dev=arrays
    result=None;state=None;checkpoints={};work=0
    try:
        result,state,checkpoints=k.run(seed,c['arm'],c['lr'],c['schedule'],*fit,*gate,initial_width=c['width'],epochs=120)
        metrics=A.metrics(state,*dev);work=metric_work(state,len(dev[1]))
        np.savez_compressed(path.with_suffix('.npz'),**state_arrays(state));sync_file(path.with_suffix('.npz'))
        np.savez_compressed(dest/(stem+'_checkpoints.npz'),**checkpoints);sync_file(dest/(stem+'_checkpoints.npz'))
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
        np.savez_compressed(dest/('partial_'+stem+'.npz'),**partial_arrays);sync_file(dest/('partial_'+stem+'.npz'))
        write(dest/('partial_'+stem+'.json'),{'seed':seed,'request':c,'partial':partial,
            'segment_work':partial.get('cost',{}).get('total_work',0)+work,'work_status':'lower bound; failed in-flight operation may be uncharged',
            'seconds':time.perf_counter()-start,'error':repr(exc),'failure_class':type(exc).__name__})
        raise
    assert all_work()<=TOTAL_CAP,'total work ceiling crossed; retain evidence'
    print(stem,'gate-selected epoch',result['selected_epoch'],'width',record['width'],'devCE',metrics['ce'],'work',record['segment_work'],flush=True)
    return record

def finish(dest,start,rows,selection_work=0,extra=None):
    write(dest/'summary.json',rows)
    write(dest/'completion.json',{'trials':len(rows),'executed_work':sum(r['segment_work'] for r in rows)+selection_work,
        'files':{p.name:sha(p) for p in sorted(dest.iterdir()) if p.is_file() and p.name!='completion.json'},
        'selection_work':selection_work,'batch_seconds_this_invocation':time.perf_counter()-start,'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        'artifact_bytes':size_bytes(),'failures':[],**(extra or {})});signal.alarm(0)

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
            assert size_bytes()+16*1024*1024<1_073_741_824,'cannot reserve artifact allowance'
        rec=trial(dest,c,seed,arrays)
        assert rec['segment_work']<=trial_upper_bound(c),'declared upper bound invalid'
        rows.append(rec)
        assert sum(r['segment_work'] for r in rows)<=cap,f'{stage} work cap crossed; preserve partial results'
        assert size_bytes()<1_073_741_824,'artifact ceiling'
    finish(dest,start,rows,extra={'cap':cap,'unused_budget':cap-sum(r['segment_work'] for r in rows)})

def validate_stage(stage):
    dest=ROOT/'results'/stage
    assert read(dest/'freeze.json')['signature']==signature(),f'{stage}: original freeze signature differs'
    freeze=read(dest/'freeze.json');comp=read(dest/'completion.json')
    assert all(sha(dest/p)==h for p,h in comp['files'].items()),f'{stage}: completed artifacts changed'
    if 'requests' in freeze['metadata']:
        expected=sorted(ident(r['config'],r['seed']) for r in freeze['metadata']['requests'])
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
    stages=['tune_cached','tune_screened','tune_grow_only','tune_fixed','select_dynamic','pilot_dynamic','tune_conditional','select_fixed','pilot_fixed']
    for stage in stages:validate_stage(stage)
    paths=[p for s in stages for p in (ROOT/'results'/s).iterdir() if p.is_file()]
    write(target,{'signature':signature(),'clearance_sha256':sha(ROOT/'REVIEW_CLEARANCE.json'),'test_sha256':sha(ROOT/'data_provenance/sat.tst'),
        'files':{str(p.relative_to(ROOT)):sha(p) for p in sorted(paths)},'all_pretest_work':all_work(),'test_previously_decoded':False})
    print('Evaluation lock created',sha(target),flush=True)

def evaluate():
    guard();reviewed();lock=read(ROOT/'EVALUATION_LOCK.json');assert lock['signature']==signature()
    assert sha(ROOT/'REVIEW_CLEARANCE.json')==lock['clearance_sha256']
    assert all(sha(ROOT/p)==h for p,h in lock['files'].items()),'pre-test lock failed'
    assert sha(ROOT/'data_provenance/sat.tst')==lock['signature']['declared_test_sha256']
    dest=ROOT/'results/evaluation';assert not dest.exists();dest.mkdir()
    start=time.perf_counter();write(dest/'TEST_ACCESS.json',{'state':'opening locked test once','unix_time':time.time(),'lock_sha256':sha(ROOT/'EVALUATION_LOCK.json')})
    raw=np.loadtxt(ROOT/'data_provenance/sat.tst');split=read(ROOT/'configs/satellite_split.json');labels=split['labels']
    y=np.array([labels.index(int(v)) for v in raw[:,-1]]);x=(raw[:,:-1]-split['mean'])/split['std'];rows=[];arrays={'labels':y};work=0
    for stage in ['pilot_dynamic','pilot_fixed']:
        for rec in stage_rows(stage):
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
    write(dest/'metrics.json',rows);np.savez_compressed(dest/'per_example.npz',**arrays)
    write(dest/'completion.json',{'seconds':time.perf_counter()-start,'executed_work':work,'unique_models':len(rows),'test_rows':len(y),'lock_sha256':sha(ROOT/'EVALUATION_LOCK.json')})
    print('Locked test evaluation complete',len(rows),'models',flush=True)

STAGES={'tune_dynamic':tuning_dynamic,'tune_fixed':tuning_fixed,'select_dynamic':select_dynamic,'pilot_dynamic':pilot_dynamic,'tune_conditional':tuning_conditional,'select_fixed':select_fixed,'pilot_fixed':pilot_fixed,'freeze':freeze,'evaluate':evaluate}
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=list(STAGES));arg=parser.parse_args()
    try:STAGES[arg.stage]()
    except BaseException as exc:
        p=ROOT/'results'/f'failure_{arg.stage}_{time.time_ns()}.json';p.parent.mkdir(exist_ok=True,parents=True)
        write(p,{'stage':arg.stage,'error':repr(exc),'traceback':traceback.format_exc()});raise
