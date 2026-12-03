"""Reproducible stages. Predictive test evaluation is a separate explicit command."""
import os
for key in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[key]='1'
import argparse, hashlib,json,pathlib,time,traceback,zipfile,shutil,resource
import numpy as np
import adaptive as a
ROOT=pathlib.Path(__file__).resolve().parents[1]

def jsave(path,obj):path.write_text(json.dumps(obj,indent=2))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def data():
    folder=ROOT/'data'
    with zipfile.ZipFile(folder/'optdigits.zip') as z:
        for name in ['optdigits.tra','optdigits.tes','optdigits.names']:
            if not (folder/name).exists():(folder/name).write_bytes(z.read(name))
    raw=np.loadtxt(folder/'optdigits.tra',delimiter=',');x=raw[:,:64]/16;y=raw[:,64].astype(int)
    rng=np.random.default_rng(10112026);parts=[[],[],[]]
    for label in range(10):
        ids=rng.permutation(np.flatnonzero(y==label));n=len(ids);i=int(.7*n);j=i+int(.15*n)
        for p,v in zip(parts,[ids[:i],ids[i:j],ids[j:]]):p.extend(v.tolist())
    ids=[np.array(p) for p in parts]
    split={'seed':10112026,'fit_ids':parts[0],'structure_ids':parts[1],'development_ids':parts[2],
           'source':'https://archive.ics.uci.edu/static/public/80/optical+recognition+of+handwritten+digits.zip',
           'sha256':{f:sha(folder/f) for f in ['optdigits.zip','optdigits.tra','optdigits.tes']}}
    p=folder/'split.json'
    if p.exists():assert json.loads(p.read_text())==split
    else:jsave(p,split)
    assert len(set(parts[0])&set(parts[1]))==len(set(parts[0])&set(parts[2]))==len(set(parts[1])&set(parts[2]))==0
    return [(x[i],y[i]) for i in ids]

def save_run(dest,stem,r,s,snaps,dev):
    r['development_metrics']=a.metrics(s,*dev)
    jsave(dest/(stem+'.json'),r)
    arrays={f'{group}_{k}':v for group in ['p','m','v','age'] for k,v in s[group].items()}
    arrays.update(ids=s['ids'],born=s['born'],next_id=np.array(s['next_id']),step=np.array(s['step']))
    np.savez_compressed(dest/(stem+'.npz'),**arrays)
    np.savez_compressed(dest/(stem+'_checkpoints.npz'),**snaps)

def load_state(p):
    with np.load(p) as f:
        s={g:{k:f[f'{g}_{k}'].copy() for k in ['w','b','v','c']} for g in ['p','m','v','age']}
        for k in ['ids','born']:s[k]=f[k].copy()
        for k in ['next_id','step']:s[k]=int(f[k])
    return s

def stage(name,outname):
    dest=ROOT/'results'/outname;dest.mkdir(exist_ok=False);start=time.perf_counter()
    train,gate,dev=data();cfg=dict(a.DEFAULT);failure=[]
    if name=='smoke':cfg['epochs']=10;seeds=[10110000];lrs=[.01];methods=['adaptive_full','scheduled_gradmax','fixed8']
    elif name=='development':seeds=[10111000,10111001];lrs=[.003,.01,.03];methods=a.METHODS
    elif name=='development_low':seeds=[10111000,10111001];lrs=[.0003,.001];methods=a.METHODS
    elif name=='pilot':
        seeds=list(range(10112000,10112006));lrs=[None];methods=a.METHODS
        selected=json.loads((ROOT/'configs/selected_learning_rates.json').read_text())
    else:raise ValueError(name)
    freeze={'stage':name,'seeds':seeds,'lrs':lrs,'methods':methods,'config':cfg,'code_sha256':{p.name:sha(p) for p in sorted((ROOT/'code').glob('*.py'))},
            'split_sha256':sha(ROOT/'data/split.json'),'hard_wall_seconds':600}
    if name=='pilot':freeze['selected_learning_rates']=selected
    jsave(dest/'freeze.json',freeze)
    for p in sorted((ROOT/'code').glob('*.py')):shutil.copy2(p,dest/('snapshot_'+p.name))
    rows=[]
    for seed in seeds:
        full=None
        for rate in lrs:
            # Fixed random execution permutation independent of outcomes.
            order=np.random.default_rng(seed+int((rate or 0)*1e6)).permutation(methods)
            for method in order:
                lr=selected[method]['lr'] if name=='pilot' else rate;stem=f'{method}_{seed}'+('' if name=='pilot' else f'_lr{lr}')
                try:
                    if time.perf_counter()-start>600:raise TimeoutError('stage wall cap')
                    r,s,snaps=a.run(seed,method,lr,*train,*gate,cfg)
                    save_run(dest,stem,r,s,snaps,dev);rows.append({'stem':stem,'seed':seed,'method':str(method),'lr':lr,**r['development_metrics'],'seconds':r['learner_seconds'],'work':r['cost']['total_work']})
                    if method=='adaptive_full':full=r
                    print(stem,'width',r['width'],'dev_ce',r['development_metrics']['ce'],'seconds',r['learner_seconds'],flush=True)
                except Exception as e:
                    failure.append({'stem':stem,'error':repr(e),'traceback':traceback.format_exc()});jsave(dest/'failures.json',failure);raise
        if name=='pilot':
            for method in ['fixed_final','fixed_final_cost']:
                lr=selected['fixed32']['lr'];stem=f'{method}_{seed}'
                try:
                    r,s,snaps=a.run(seed,method,lr,*train,*gate,cfg,initial_width=full['width'],work_cap=full['cost']['total_work'] if method.endswith('cost') else None)
                    r['architecture_source']=f'adaptive_full_{seed}';r['architecture_discovery_work']=full['cost']['total_work'];r['combined_discovery_and_fit_work']=r['cost']['total_work']+full['cost']['total_work']
                    save_run(dest,stem,r,s,snaps,dev);rows.append({'stem':stem,'seed':seed,'method':method,'lr':lr,**r['development_metrics'],'seconds':r['learner_seconds'],'work':r['cost']['total_work']})
                    print(stem,'width',r['width'],'dev_ce',r['development_metrics']['ce'],'seconds',r['learner_seconds'],flush=True)
                except Exception as e:
                    failure.append({'stem':stem,'error':repr(e),'traceback':traceback.format_exc()});jsave(dest/'failures.json',failure);raise
    jsave(dest/'summary.json',rows);jsave(dest/'completion.json',{'completed':len(rows),'failures':failure,'elapsed_seconds':time.perf_counter()-start,'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
    if name=='development':
        selection={}
        for method in methods:
            means=[(float(np.mean([r['ce'] for r in rows if r['method']==method and r['lr']==lr])),lr) for lr in lrs]
            score,lr=min(means);selection[method]={'lr':lr,'mean_development_ce':score,'grid':[{'lr':l,'mean_ce':v} for v,l in means]}
        target=ROOT/'configs/selected_learning_rates.json'
        if target.exists():raise FileExistsError(target)
        jsave(target,selection)
    if name=='pilot':
        jsave(dest/'evaluation_lock.json',{'source_sha256':sha(pathlib.Path(__file__)),'run_hashes':{p.name:sha(p) for p in sorted(dest.glob('*.json'))},
                    'model_hashes':{p.name:sha(p) for p in sorted(dest.glob('*.npz')) if not p.name.endswith('_checkpoints.npz')},'message':'All pilot models complete before predictive test metrics.'})

def evaluate(outname):
    dest=ROOT/'results'/outname
    if (dest/'test_metrics.json').exists():raise FileExistsError('test metrics already exist')
    lock=json.loads((dest/'evaluation_lock.json').read_text())
    for filename,h in lock['model_hashes'].items():assert sha(dest/filename)==h
    for filename,h in lock['run_hashes'].items():assert sha(dest/filename)==h
    raw=np.loadtxt(ROOT/'data/optdigits.tes',delimiter=',');x=raw[:,:64]/16;y=raw[:,64].astype(int)
    start=time.perf_counter();out={}
    for filename in lock['model_hashes']:
        stem=filename[:-4];s=load_state(dest/filename);r=json.loads((dest/(stem+'.json')).read_text());m=a.metrics(s,x,y)
        tic=time.perf_counter()
        for _ in range(20):a.forward(s,x)
        seconds=(time.perf_counter()-tic)/20
        out[stem]={'seed':r['seed'],'method':r['method'],'width':r['width'],'params':r['params'],'nonzero_params':r['nonzero_params'],
                   'cost':r['cost'],'learner_seconds':r['learner_seconds'],'dense_forward_work_per_example':r['dense_forward_work_per_example'],
                   'inference_seconds_1797':seconds,'test':m,'development':r['development_metrics']}
    jsave(dest/'test_metrics.json',out);jsave(dest/'evaluation_timing.json',{'seconds':time.perf_counter()-start,'test_rows':len(y),'no_selection_after_evaluation':True})
    print(json.dumps({m:{'test_accuracy':float(np.mean([r['test']['accuracy'] for r in out.values() if r['method']==m])),
                        'test_ce':float(np.mean([r['test']['ce'] for r in out.values() if r['method']==m])),
                        'width':float(np.mean([r['width'] for r in out.values() if r['method']==m]))} for m in sorted(set(r['method'] for r in out.values()))},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['smoke','development','development_low','pilot','evaluate']);p.add_argument('--output',required=True);args=p.parse_args()
    if args.stage=='evaluate':evaluate(args.output)
    else:stage(args.stage,args.output)
