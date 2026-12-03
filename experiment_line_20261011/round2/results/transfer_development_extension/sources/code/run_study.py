"""Round2 bounded stages with independent files and post-lock test evaluation."""
import os
for name in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[name]='1'
import argparse,hashlib,json,pathlib,resource,signal,shutil,time,traceback
import numpy as np
import controller as a
ROOT=pathlib.Path(__file__).resolve().parents[1]
ARMS={'original':('adaptive_full',{'rank_mode':'original','screen_keep':0}),
      'cached':('adaptive_full',{'rank_mode':'cached','screen_keep':0}),
      'q1':('adaptive_full',{'rank_mode':'cached','screen_keep':1}),
      'q2':('adaptive_full',{'rank_mode':'cached','screen_keep':2}),
      'screened':('adaptive_full',{'rank_mode':'cached'}),
      'fixed8':('fixed8',{}),'fixed32':('fixed32',{}),
      'grow_only':('adaptive_grow',{'rank_mode':'cached','screen_keep':0}),
      'gradmax':('scheduled_gradmax',{}),'fixed32_cost':('fixed32',{})}
TRANSFER=['original','cached','screened','fixed8','fixed32','grow_only','gradmax']

def jsave(p,v):p.write_text(json.dumps(v,indent=2))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def alarm(*args):raise TimeoutError('stage 600-second signal guard')

def get_data(task):
    if task=='optical':
        folder=ROOT.parent/'data';raw=np.loadtxt(folder/'optdigits.tra',delimiter=',');x=raw[:,:-1]/16;y=raw[:,-1].astype(int)
        original=json.loads((folder/'split.json').read_text());parts=[original[k] for k in ['fit_ids','structure_ids','development_ids']]
        info={'task':task,'source_sha256':sha(folder/'optdigits.tra'),'inherited_split_sha256':sha(folder/'split.json'),'parts':parts,'scale':16}
    elif task=='pendigits':
        folder=ROOT/'data_provenance';raw=np.loadtxt(folder/'pendigits.tra',delimiter=',');x=raw[:,:-1]/100;y=raw[:,-1].astype(int)
        parts=[[],[],[]];rng=np.random.default_rng(20112026)
        for label in range(10):
            ids=rng.permutation(np.flatnonzero(y==label));n=len(ids);cut1=int(.7*n);cut2=cut1+int(.15*n)
            for p,v in zip(parts,[ids[:cut1],ids[cut1:cut2],ids[cut2:]]):p.extend(v.tolist())
        info={'task':task,'source_sha256':sha(folder/'pendigits.tra'),'split_seed':20112026,'parts':parts,'scale':100}
    else:raise ValueError(task)
    sets=[set(p) for p in parts];assert len(set.union(*sets))==len(y)==sum(len(s) for s in sets)
    info['part_names']=['fit','structure','development'];info['part_counts']=list(map(len,parts))
    path=ROOT/'configs'/f'{task}_split.json'
    if path.exists():assert json.loads(path.read_text())==info
    else:jsave(path,info)
    return [(x[ids].copy(),y[ids].copy()) for ids in parts]

def save(dest,stem,r,s,checkpoints,dev):
    tic=time.perf_counter();r['development']=a.metrics(s,*dev)
    r['development_evaluation']={'seconds':time.perf_counter()-tic,'work':a.forward_work(s,len(dev[1]))+a.loss_work(s,len(dev[1])),'examples':len(dev[1]),'outside_production_training':True}
    jsave(dest/(stem+'.json'),r)
    arrays={f'{g}_{k}':v for g in ['p','m','v','age'] for k,v in s[g].items()}
    arrays.update(ids=s['ids'],born=s['born'],step=np.array(s['step']),next_id=np.array(s['next_id']))
    np.savez_compressed(dest/(stem+'.npz'),**arrays);np.savez_compressed(dest/(stem+'_checkpoints.npz'),**checkpoints)

def load_state(path):
    with np.load(path) as f:
        s={g:{k:f[f'{g}_{k}'].copy() for k in ['w','b','v','c']} for g in ['p','m','v','age']}
        for k in ['ids','born']:s[k]=f[k].copy()
        for k in ['step','next_id']:s[k]=int(f[k])
    return s

def stage(args):
    dest=ROOT/'results'/args.output;dest.mkdir(exist_ok=False);start=time.perf_counter();signal.signal(signal.SIGALRM,alarm);signal.alarm(600)
    task='optical' if args.stage in ['smoke','development','shadows'] else 'pendigits'
    fit,structure,dev=get_data(task);cfg=dict(a.DEFAULT);chosen=None;selected=None
    if args.stage=='smoke':seeds=[20110000];rates=[.003];arms=['original','cached','q1'];cfg['epochs']=10
    elif args.stage=='development':seeds=[20111000,20111001];rates=[.003];arms=['original','cached','q1','q2']
    elif args.stage=='shadows':seeds=[20111000,20111001];rates=[.003];arms=['q1','q2']
    elif args.stage=='transfer_smoke':seeds=[20112000];rates=[.003];arms=['cached','screened','fixed32'];cfg['epochs']=10
    elif args.stage=='transfer_development':seeds=[20112100,20112101];rates=args.rates or [.001,.003,.01];arms=TRANSFER
    elif args.stage in ['transfer_pilot','transfer_shadows']:seeds=list(range(20112200,20112208));rates=[None];arms=TRANSFER if args.stage=='transfer_pilot' else ['screened'];selected=json.loads((ROOT/'configs/selected_transfer_rates.json').read_text())
    else:raise ValueError(args.stage)
    if task=='pendigits':chosen=json.loads((ROOT/'configs/selected_screen.json').read_text());cfg['screen_keep']=chosen['q']
    source_files=list((ROOT/'code').glob('*.py'))+list((ROOT/'stage_a/code').glob('*.py'))
    freeze={'stage':args.stage,'task':task,'seeds':seeds,'rates':rates,'arms':arms,'config':cfg,'selected_screen':chosen,'selected_rates':selected,
            'split_sha256':sha(ROOT/'configs'/f'{task}_split.json'),'source_sha256':{str(p.relative_to(ROOT)):sha(p) for p in source_files},
            'primary':'screened minus cached test CE; tolerance .005; mean structural-work ratio target .85','signal_guard_seconds':600}
    jsave(dest/'freeze.json',freeze)
    for p in source_files:
        target=dest/'sources'/p.relative_to(ROOT);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
    rows=[];failures=[]
    for seed in seeds:
        screened=None
        for rate in rates:
            order=np.random.default_rng(np.random.SeedSequence([seed,int((rate or 0)*1e6),99])).permutation(arms)
            for arm in order:
                lr=selected[arm]['lr'] if selected else rate;method,extra=ARMS[arm];run_cfg=cfg|extra|{'shadows':args.stage in ['shadows','transfer_shadows'],'deadline_seconds':120}
                # Non-screen arms explicitly override globally chosen q.
                if arm not in ['screened','q1','q2']:run_cfg['screen_keep']=0
                stem=f'{arm}_{seed}_lr{lr}'
                try:
                    r,s,cp=a.run(seed,method,lr,*fit,*structure,run_cfg);r.update(arm=str(arm),task=task,stage=args.stage)
                    save(dest,stem,r,s,cp,dev);rows.append({'stem':stem,'arm':str(arm),'seed':seed,'lr':lr,**r['development'],
                                                       'width':r['width'],'work':r['cost']['total_work'],'structural_work':r['structural_work'],
                                                       'seconds':r['learner_seconds'],'development_evaluation':r['development_evaluation'],'shadow_work':r['shadow_cost']['total_work'],'model_sha256':r['final_model_sha256']})
                    if arm=='screened':screened=r
                    print(stem,'dev_ce',r['development']['ce'],'width',r['width'],'work',r['cost']['total_work'],'seconds',r['learner_seconds'],flush=True)
                except BaseException as error:
                    failures.append({'stem':stem,'error':repr(error),'traceback':traceback.format_exc()});jsave(dest/'failures.json',failures);raise
        if args.stage=='transfer_pilot':
            arm='fixed32_cost';lr=selected['fixed32']['lr'];stem=f'{arm}_{seed}_lr{lr}'
            try:
                r,s,cp=a.run(seed,'fixed32',lr,*fit,*structure,cfg|{'screen_keep':0,'deadline_seconds':120},work_cap=screened['cost']['total_work'])
                r.update(arm=arm,task=task,stage=args.stage,budget_source=f'screened_{seed}',budget_discovery_cost=screened['cost']['total_work'])
                save(dest,stem,r,s,cp,dev);rows.append({'stem':stem,'arm':arm,'seed':seed,'lr':lr,**r['development'],'width':r['width'],
                    'work':r['cost']['total_work'],'structural_work':r['structural_work'],'seconds':r['learner_seconds'],'development_evaluation':r['development_evaluation'],'shadow_work':0,'model_sha256':r['final_model_sha256']})
            except BaseException as error:
                failures.append({'stem':stem,'error':repr(error),'traceback':traceback.format_exc()});jsave(dest/'failures.json',failures);raise
    jsave(dest/'summary.json',rows);jsave(dest/'completion.json',{'completed':len(rows),'failures':failures,'seconds':time.perf_counter()-start,'process_peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
    if args.stage=='transfer_pilot':
        jsave(dest/'evaluation_lock.json',{'runs':{p.name:sha(p) for p in dest.glob('*.json')},'models':{p.name:sha(p) for p in dest.glob('*.npz') if not p.stem.endswith('_checkpoints')},'source_sha256':freeze['source_sha256'],'primary':freeze['primary']})
    signal.alarm(0)

def evaluate(args):
    dest=ROOT/'results'/args.output;target=dest/'test_metrics.json'
    if target.exists():raise FileExistsError(target)
    lock=json.loads((dest/'evaluation_lock.json').read_text())
    for category in ['runs','models']:
        for name,h in lock[category].items():assert sha(dest/name)==h
    for filename,h in lock['source_sha256'].items():assert sha(ROOT/filename)==h
    start=time.perf_counter();raw=np.loadtxt(ROOT/'data_provenance/pendigits.tes',delimiter=',');x=raw[:,:-1]/100;y=raw[:,-1].astype(int);rows=[]
    for filename in lock['models']:
        stem=pathlib.Path(filename).stem;r=json.loads((dest/(stem+'.json')).read_text());s=load_state(dest/filename);metrics=a.metrics(s,x,y)
        tic=time.perf_counter()
        for repeat in range(30):a.forward(s,x)
        inference=(time.perf_counter()-tic)/30
        rows.append({'stem':stem,'arm':r['arm'],'seed':r['seed'],'test':metrics,'width':r['width'],'allocated_params':r['params'],'nonzero_params':r['nonzero_params'],
            'work':r['cost']['total_work'],'structural_work':r['structural_work'],'learner_seconds':r['learner_seconds'],'inference_seconds_full_test':inference,
            'dense_forward_proxy_per_row':a.forward_work(s,1),'development':r['development'],'lr':r['lr']})
    jsave(target,rows);jsave(dest/'evaluation_timing.json',{'seconds':time.perf_counter()-start,'test_rows':len(y),'selected_before_test':True});print('Evaluated locked models:',len(rows),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['smoke','development','shadows','transfer_smoke','transfer_development','transfer_pilot','transfer_shadows','evaluate']);p.add_argument('--output',required=True);p.add_argument('--rates',nargs='+',type=float);args=p.parse_args()
    if args.stage=='evaluate':evaluate(args)
    else:stage(args)
