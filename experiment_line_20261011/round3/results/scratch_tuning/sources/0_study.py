"""Bounded exploratory compact controls, using immutable round2 numerical kernels."""
import os, sys
for k in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; OLD=ROOT.parent/'round2'
sys.path.insert(0,str(OLD/'code'))
import controller as a
import numpy as np
import argparse, hashlib, json, math, resource, signal, shutil, time, traceback

WIDTHS=[13,14,15,16,17,20]; GRID=[8,12,16,24,32]; RATES=[.003,.01,.03]
TUNE=[20112100,20112101]; SEEDS=list(range(20112200,20112208))
ARMS=['cached','screened','grow_only']; BUDGET=22309159085; SOFT=300_000_000_000
def read(p):return json.loads(Path(p).read_text())
def write(p,v):Path(p).write_text(json.dumps(v,indent=2))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def config(h,lr,schedule):return {'width':int(h),'lr':float(lr),'schedule':schedule,'schedule_horizon':120,'batch':128,'clip':5.}
def ident(c,seed,end):return f"h{c['width']}_lr{c['lr']}_{c['schedule']}_s{seed}_e{end}"
def state_arrays(s):
    r={f'{g}_{k}':v for g in ['p','m','v','age'] for k,v in s[g].items()}
    return r|{k:np.asarray(s[k]) for k in ['ids','born','step','next_id']}
def load_state(path):
    with np.load(path) as f:
        s={g:{k:f[f'{g}_{k}'].copy() for k in ['w','b','v','c']} for g in ['p','m','v','age']}
        for k in ['ids','born']:s[k]=f[k].copy()
        for k in ['step','next_id']:s[k]=int(f[k])
    return s
def data():
    info=read(OLD/'configs/pendigits_split.json');p=OLD/'data_provenance/pendigits.tra'
    assert sha(p)==info['source_sha256'];raw=np.loadtxt(p,delimiter=',');x=raw[:,:-1]/100;y=raw[:,-1].astype(int)
    parts=info['parts'];assert len(set(sum(parts,[])))==sum(map(len,parts))==len(y)
    return (x[parts[0]],y[parts[0]]),(x[parts[2]],y[parts[2]])
def rate(c,e):
    return c['lr'] if c['schedule']=='constant' else c['lr']*(.1+.9*(1+math.cos(math.pi*e/119))/2)
def metric_work(s,n):return a.forward_work(s,n)+a.loss_work(s,n)
def block_work(c,epochs,initial=False):
    s=a.init(0,c['width'],d=16);epoch=sum(a.train_work(s,min(128,5242-i)) for i in range(0,5242,128))
    return epochs*epoch+metric_work(s,1132)+(8*a.params(s) if initial else 0)
def existing_work():
    return sum(read(p)['executed_work'] for p in (ROOT/'results').glob('*/completion.json'))
def ensure_budget(expected):
    assert existing_work()+expected<=SOFT,('soft_work_guard',existing_work(),expected,SOFT)
def frozen_sources():
    paths=list((ROOT/'code').glob('*.py'))+[OLD/'code/controller.py',OLD/'stage_a/code/cached_rank.py',OLD/'stage_a/code/adaptive_original.py']
    return {str(p.resolve()):sha(p) for p in paths}
def begin(name,meta):
    dest=ROOT/'results'/name;dest.mkdir(parents=True,exist_ok=False)
    signal.signal(signal.SIGALRM,lambda *x: (_ for _ in ()).throw(TimeoutError('600-second stage guard')));signal.alarm(600)
    sources=frozen_sources()
    freeze={'classification':'exploratory exposed Pendigits test','protocol_sha256':sha(ROOT/'PROTOCOL.md'),
            'split_sha256':sha(OLD/'configs/pendigits_split.json'),'sources':sources,**meta}
    write(dest/'freeze.json',freeze)
    for i,(p,h) in enumerate(sources.items()):
        q=dest/'sources'/f'{i}_{Path(p).name}';q.parent.mkdir(exist_ok=True);shutil.copy2(p,q)
    return dest,time.perf_counter()
def finish(dest,start,records,selection_work=0,extra=None):
    write(dest/'summary.json',records)
    write(dest/'completion.json',{'executed_segments':len(records),'executed_work':sum(r['segment_work'] for r in records)+selection_work,
        'selection_work':selection_work,'seconds':time.perf_counter()-start,'process_peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        'failures':[],**(extra or {})});signal.alarm(0)
def trial(dest,c,seed,end,fit,dev,previous=None):
    start=time.perf_counter();stem=ident(c,seed,end);p=dest/(stem+'.json');assert not p.exists()
    if previous:
        old=read(previous);s=load_state(Path(previous).with_suffix('.npz'));begin_epoch=old['end_epoch']
        ledger=a.Ledger(dict(old['cost']['work']),dict(old['cost']['example_visits']));history=list(old['history']);epoch_rows=list(old['epochs'])
        with np.load(Path(previous).with_name(Path(previous).stem+'_checkpoints.npz')) as f:cp={k:f[k].copy() for k in f.files}
        prior_seconds=old['cumulative_learner_seconds']
    else:
        s=a.init(seed,c['width'],d=16);begin_epoch=0;ledger=a.Ledger();history=[];epoch_rows=[];cp={};prior_seconds=0
    cost_start=ledger.total
    if not previous:ledger.add('initialization',8*a.params(s))
    initial_hash=a.model_digest(s)
    for e in range(begin_epoch,end):
        if time.perf_counter()-start>120:raise TimeoutError('120-second trial guard')
        bs=a.batches(seed,e,len(fit[1]),128);lr=rate(c,e);before=ledger.total
        updates,clipped=a.train(s,*fit,bs,lr,c,ledger)
        epoch_rows.append({'epoch':e+1,'lr':lr,'work':ledger.total-before,'updates':updates,'clipped':clipped,
                           'stream_sha256':a.digest(np.concatenate(bs))})
        if (e+1)%30==0 or e+1==end:
            tic=time.perf_counter();m=a.metrics(s,*dev);ledger.add('development_checkpoint',metric_work(s,len(dev[1])),2*len(dev[1]))
            history.append({'epoch':e+1,**m,'metric_seconds':time.perf_counter()-tic,'total_work':ledger.total,'model_sha256':a.model_digest(s)})
            for k,v in state_arrays(s).items():cp[f'e{e+1}_{k}']=v.copy()
    elapsed=time.perf_counter()-start
    r={'stem':stem,'seed':seed,'config':c,'begin_epoch':begin_epoch,'end_epoch':end,'previous':str(previous) if previous else None,
       'initial_model_sha256':initial_hash,'final_model_sha256':a.model_digest(s),'history':history,'epochs':epoch_rows,
       'cost':ledger.record(),'segment_work':ledger.total-cost_start,'segment_seconds':elapsed,'cumulative_learner_seconds':prior_seconds+elapsed,
       'width':a.width(s),'allocated_params':a.params(s),'nonzero_params':sum(int(np.count_nonzero(v)) for v in s['p'].values()),
       'dense_forward_proxy_per_row':a.forward_work(s,1),'state_bytes':a.state_bytes(s),'step':s['step']}
    write(p,r);np.savez_compressed(dest/(stem+'.npz'),**state_arrays(s));np.savez_compressed(dest/(stem+'_checkpoints.npz'),**cp)
    print(stem,'CE',history[-1]['ce'],'segment work',r['segment_work'],flush=True)
    return r
def smoke():
    ensure_budget(3_000_000_000);dest,start=begin('smoke',{'stage':'smoke'});fit,dev=data();rows=[]
    rows.append(trial(dest,config(32,.01,'constant'),20112200,60,fit,dev))
    old=load_state(OLD/'results/transfer_pilot/fixed32_20112200_lr0.01.npz');new=load_state(dest/(rows[0]['stem']+'.npz'))
    assert all(np.array_equal(state_arrays(old)[k],v) for k,v in state_arrays(new).items())
    rows.append(trial(dest,config(16,.01,'cosine'),20113000,10,fit,dev))
    finish(dest,start,rows,extra={'archived_fixed32_full_state_bitwise_equal':True})
def scratch_tuning():
    expected=sum(2*3*2*(block_work(config(h,.01,'constant'),120,True)+3*metric_work(a.init(0,h,d=16),1132)) for h in WIDTHS)
    ensure_budget(expected);dest,start=begin('scratch_tuning',{'stage':'scratch_tuning','widths':WIDTHS,'rates':RATES,'schedules':['constant','cosine'],'seeds':TUNE,'epochs':120,'expected_work':expected})
    fit,dev=data();rows=[]
    requests=[(config(h,lr,sch),seed) for h in WIDTHS for lr in RATES for sch in ['constant','cosine'] for seed in TUNE]
    order=np.random.default_rng(20113001).permutation(len(requests))
    for i in order:
        c,seed=requests[i];rows.append(trial(dest,c,seed,120,fit,dev))
    assert sum(r['segment_work'] for r in rows)==expected
    finish(dest,start,rows)
def budget_search():
    ensure_budget(BUDGET);dest,start=begin('budget_search',{'stage':'budget_search','widths':GRID,'rates':RATES,'schedule':'cosine120','seeds':TUNE,'budget':BUDGET,'selection_reserve':100000})
    fit,dev=data();rows=[];latest={};used=0;decisions=[]
    for h in GRID:
        for lr in RATES:
            c=config(h,lr,'cosine');pair=[]
            for seed in TUNE:
                r=trial(dest,c,seed,30,fit,dev);rows.append(r);pair.append(r);used+=r['segment_work']
            latest[(h,lr)]=pair
    assert used<=BUDGET-100000
    ranking=sorted(latest,key=lambda k:(np.mean([r['history'][-1]['ce'] for r in latest[k]]),k))
    survivors=ranking[:2]
    for end in [60,90,120]:
        for key in survivors:
            pair=latest[key];c=pair[0]['config'];required=2*block_work(c,30)
            affordable=pair[0]['end_epoch']==end-30 and used+required<=BUDGET-100000
            decisions.append({'config_key':list(key),'target':end,'required_work':required,'used_before':used,'affordable':affordable})
            if not affordable:continue
            updated=[]
            for old in pair:
                r=trial(dest,c,old['seed'],end,fit,dev,dest/(old['stem']+'.json'));rows.append(r);updated.append(r);used+=r['segment_work']
            latest[key]=updated
    candidates=[]
    for key,pair in latest.items():
        for i,hist in enumerate(pair[0]['history']):
            candidates.append({'config':pair[0]['config'],'epoch':hist['epoch'],'mean_development_ce':float(np.mean([r['history'][i]['ce'] for r in pair])),
                               'source_stems':[r['stem'] for r in pair]})
    best=min(candidates,key=lambda v:(v['mean_development_ce'],v['config']['width'],v['epoch'],v['config']['lr']))
    feasible=[v for v in candidates if v['mean_development_ce']<=best['mean_development_ce']+.005]
    compact=min(feasible,key=lambda v:(v['config']['width'],v['mean_development_ce'],v['epoch'],v['config']['lr']))
    selection_work=int(6*len(ranking)*math.ceil(math.log2(len(ranking)))+12*len(candidates)*math.ceil(math.log2(max(2,len(candidates)))))
    assert used+selection_work<=BUDGET
    write(dest/'search_decisions.json',{'initial_ranking':[list(k) for k in ranking],'survivors':[list(k) for k in survivors],'promotions':decisions,
                                      'candidates':candidates,'primary':compact,'secondary':best,'selection_work':selection_work,'unused_budget':BUDGET-used-selection_work})
    finish(dest,start,rows,selection_work,{'budget':BUDGET,'unused_budget':BUDGET-used-selection_work})
def selections():
    target=ROOT/'selections.json';assert not target.exists();rows=read(ROOT/'results/scratch_tuning/summary.json');bywidth={}
    for h in WIDTHS:
        options=[]
        for lr in RATES:
            for sch in ['constant','cosine']:
                pair=[r for r in rows if r['width']==h and r['config']['lr']==lr and r['config']['schedule']==sch];assert len(pair)==2
                for i,v in enumerate(pair[0]['history']):options.append({'config':pair[0]['config'],'epoch':v['epoch'],
                    'mean_development_ce':float(np.mean([r['history'][i]['ce'] for r in pair])),'source_stems':[r['stem'] for r in pair]})
        selected=min(options,key=lambda v:(v['mean_development_ce'],v['epoch'],v['config']['lr'],v['config']['schedule']))
        bywidth[str(h)]={'selected':selected,'options':options,'tuning_work':sum(r['segment_work'] for r in rows if r['width']==h),
                         'boundary_rate':selected['config']['lr'] in [min(RATES),max(RATES)],'horizon_boundary':selected['epoch']==120}
    budget=read(ROOT/'results/budget_search/search_decisions.json')
    write(target,{'same_width':bywidth,'grid_primary':budget['primary'],'grid_secondary':budget['secondary'],'data':'development only',
                  'protocol_sha256':sha(ROOT/'PROTOCOL.md'),'sources':frozen_sources(),'scratch_tuning_selection_work':12*6*24*5})
    print(json.dumps({h:v['selected'] for h,v in bywidth.items()},indent=2));print('grid',budget['primary'],budget['secondary'])
def pilot():
    chosen=read(ROOT/'selections.json');assert all(sha(p)==h for p,h in chosen['sources'].items())
    requests={};aliases=[]
    def add(label,seed,choice,dependency=None):
        c=choice['config'];end=choice['epoch'];key=ident(c,seed,end);requests[key]=(c,seed,end)
        aliases.append({'label':label,'seed':seed,'stem':key,'width_dependency':dependency})
    for seed in SEEDS:
        for arm in ARMS:
            p=OLD/'results/transfer_pilot'/f'{arm}_{seed}_lr0.01.json';r=read(p)
            add('scratch_'+arm,seed,chosen['same_width'][str(r['width'])]['selected'],{'arm':arm,'run':str(p.resolve()),'sha256':sha(p),'width':r['width'],'discovery_work':r['cost']['total_work']+r['development_evaluation']['work']})
        add('fixed16',seed,chosen['same_width']['16']['selected'])
        add('grid_primary',seed,chosen['grid_primary']);add('grid_secondary',seed,chosen['grid_secondary'])
    expected=sum(block_work(c,end,True)+(math.ceil(end/30)-1)*metric_work(a.init(0,c['width'],d=16),1132) for c,seed,end in requests.values())
    ensure_budget(expected);dest,start=begin('pilot',{'stage':'pilot','seeds':SEEDS,'selections_sha256':sha(ROOT/'selections.json'),'requests':aliases,'unique_models':len(requests),'expected_work':expected})
    fit,dev=data();rows=[];names=sorted(requests);order=np.random.default_rng(20113002).permutation(len(names))
    for i in order:
        c,seed,end=requests[names[i]];rows.append(trial(dest,c,seed,end,fit,dev))
    assert sum(r['segment_work'] for r in rows)==expected
    finish(dest,start,rows)
    write(dest/'evaluation_lock.json',{'files':{p.name:sha(p) for p in sorted(dest.iterdir()) if p.is_file()},'sources':frozen_sources(),
        'selections_sha256':sha(ROOT/'selections.json'),'protocol_sha256':sha(ROOT/'PROTOCOL.md'),'classification':'exposed-test exploratory evaluation only'})
def evaluate():
    dest=ROOT/'results/pilot';lock=read(dest/'evaluation_lock.json');assert not (dest/'test_metrics.json').exists()
    assert all(sha(dest/p)==h for p,h in lock['files'].items());assert all(sha(p)==h for p,h in lock['sources'].items())
    assert sha(ROOT/'selections.json')==lock['selections_sha256'];assert sha(ROOT/'PROTOCOL.md')==lock['protocol_sha256']
    start=time.perf_counter();raw=np.loadtxt(OLD/'data_provenance/pendigits.tes',delimiter=',');x=raw[:,:-1]/100;y=raw[:,-1].astype(int);rows=[];work=0
    for r in read(dest/'summary.json'):
        s=load_state(dest/(r['stem']+'.npz'));m=a.metrics(s,x,y);work+=metric_work(s,len(y));tic=time.perf_counter()
        for _ in range(30):a.forward(s,x)
        seconds=(time.perf_counter()-tic)/30;work+=30*a.forward_work(s,len(y))
        rows.append({'stem':r['stem'],'seed':r['seed'],'config':r['config'],'end_epoch':r['end_epoch'],'test':m,
                     'width':r['width'],'allocated_params':r['allocated_params'],'nonzero_params':r['nonzero_params'],'work':r['cost']['total_work'],
                     'learner_seconds':r['cumulative_learner_seconds'],'dense_forward_proxy_per_row':r['dense_forward_proxy_per_row'],
                     'inference_seconds_full_test':seconds,'development':r['history'][-1],'final_model_sha256':r['final_model_sha256']})
    write(dest/'test_metrics.json',rows);write(dest/'evaluation_timing.json',{'seconds':time.perf_counter()-start,'work':work,'models':len(rows),'test_rows':len(y),'exposed_test':True})
    print('Exposed-test evaluation models',len(rows))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['smoke','budget_search','scratch_tuning','select','pilot','evaluate']);args=parser.parse_args()
    try: {'smoke':smoke,'budget_search':budget_search,'scratch_tuning':scratch_tuning,'select':selections,'pilot':pilot,'evaluate':evaluate}[args.stage]()
    except BaseException as e:
        p=ROOT/'results'/f'failure_{args.stage}_{time.time_ns()}.json';p.parent.mkdir(parents=True,exist_ok=True);write(p,{'error':repr(e),'traceback':traceback.format_exc()});raise
