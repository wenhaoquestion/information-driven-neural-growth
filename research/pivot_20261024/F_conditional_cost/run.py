#!/usr/bin/env python3
import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[name]='1'
import argparse
import fcntl
import hashlib
import json
import math
import platform
import resource
import sys
import time
import traceback
from pathlib import Path

ROOT=Path(__file__).resolve().parent;PIVOT=ROOT.parent;PROJECT=ROOT.parents[2]

def save(path,value):
    tmp=path.with_suffix('.json.tmp');tmp.write_text(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+'\n');tmp.replace(path)

def control():
    for p in (PIVOT/'STOP.json',PROJECT/'research/continuous_20261012/STOP.json',PROJECT/'STOP.json'):
        if p.exists():raise RuntimeError(f'New STOP exists: {p}')
    state=json.loads((PIVOT/'THREADS.json').read_text());worker=next(w for w in state['workers'] if w['role']=='A_cheap_growth')
    assert worker.get('task_id')=='P09-F1-CONDITIONAL-COST','Current task changed'
    assert not any(v in (state.get('state','')+' '+worker.get('state','')).lower() for v in ('pause','stop')),'Round paused'
    return state

def check(deadline):
    control()
    if time.perf_counter()>=deadline:raise TimeoutError('F1 numerical budget reached')

def fit(index,condition,method,lr,d,run_id,deadline,steps=600,time_budget=None):
    path=ROOT/'runs'/f'{run_id}.json';mpath=ROOT/'models'/f'{run_id}.npz'
    if path.exists() or mpath.exists():raise FileExistsError(f'Preserving existing run {run_id}')
    t0=time.perf_counter();net=md.Network(index,method);init=time.perf_counter()-t0
    trace=[];checkpoint_seconds=0.;first_grad=None;last_grad=None;done=0
    def record():
        nonlocal checkpoint_seconds
        q=time.perf_counter();tr=md.metrics(net,d['train_x'],d['train_y']);vl=md.metrics(net,d['val_x'],d['val_y'])
        trace.append({'step':done,'seconds':time.perf_counter()-t0,'train':tr,'validation':vl})
        checkpoint_seconds+=time.perf_counter()-q
    record()
    while done<steps:
        if time.perf_counter()>=deadline:raise TimeoutError('Budget reached during fit')
        if time_budget is not None and time.perf_counter()-t0>=time_budget:break
        grad=net.update(d['train_x'],d['train_y'],lr);done+=1
        if done==1:first_grad=grad
        last_grad=grad
        if done%100==0:record()
        if done%50==0:control()
    if trace[-1]['step']!=done:record()
    fit_seconds=time.perf_counter()-t0
    q=time.perf_counter();test=md.metrics(net,d['test_x'],d['test_y']) if not run_id.startswith('tune_') else None
    evaluation_seconds=time.perf_counter()-q
    assert all(np.isfinite(trace[-1]['validation'][k]) for k in ('soft_mse','hard_mse'))
    q=time.perf_counter();np.savez_compressed(mpath,**net.state());storage_seconds=time.perf_counter()-q
    row={'run_id':run_id,'index':index,'condition':condition,'method':method,'lr':lr,'steps':done,
         'parameters':net.parameter_count(),'active_parameters_per_sample':650 if net.is_moe else net.parameter_count(),
         'train_experts_per_row':2 if net.is_moe else 1,'inference_experts_per_row':1,
         'fit_seconds':fit_seconds,'init_seconds':init,'checkpoint_seconds':checkpoint_seconds,
         'update_and_control_seconds':fit_seconds-init-checkpoint_seconds,'evaluation_seconds':evaluation_seconds,
         'storage_seconds':storage_seconds,'time_budget_seconds':time_budget,
         'budget_overshoot_seconds':None if time_budget is None else fit_seconds-time_budget,
         'first_task_router_gradient_norm':first_grad,'last_task_router_gradient_norm':last_grad,
         'training_rows':512*done,'training_expert_rows':512*done*(2 if net.is_moe else 1),
         'checkpoint_train_rows':512*len(trace),'checkpoint_val_rows':256*len(trace),
         'checkpoint_predictions_per_row':2 if net.is_moe else 1,
         'test':test,'terminal_validation':trace[-1]['validation'],'trace':trace,
         'model_path':str(mpath.relative_to(ROOT)),'model_sha256':hashlib.sha256(mpath.read_bytes()).hexdigest()}
    save(path,row)
    print(json.dumps({'run_id':run_id,'steps':done,'fit_seconds':fit_seconds,'validation_hard_mse':row['terminal_validation']['hard_mse'],
                      'test_hard_mse':test['hard_mse'] if test else None}),flush=True)
    return row

def benchmark(condition,index,deadline):
    dest=ROOT/'timings'/f'{condition}_{index}.json'
    if dest.exists():raise FileExistsError(dest)
    d=np.load(ROOT/'data'/f'{condition}_{index}.npz')
    nets={m:md.Network(index,m).load(ROOT/'models'/f'eval_{condition}_{index}_{m}.npz') for m in md.METHODS}
    rng=np.random.default_rng(md.seed(index,f'timing_{condition}'));allrows=[];prep=[];breakdown=[]
    stage_start=time.perf_counter()
    for bs in (1,32,512):
        check(deadline);ids=rng.choice(len(d['test_x']),size=bs,replace=False);x=d['test_x'][ids]
        iterations={}
        for m in md.METHODS:
            q=time.perf_counter()
            for _ in range(30):nets[m].hard(x)
            warm=time.perf_counter()-q;q=time.perf_counter_ns()
            for _ in range(5):nets[m].hard(x)
            calibration_ns=time.perf_counter_ns()-q
            count=min(10000,max(20,math.ceil(.015/(calibration_ns/5/1e9))))
            iterations[m]=count;prep.append({'batch':bs,'method':m,'warmup_seconds':warm,'warmup_calls':30,'calibration_calls':5,
                                           'calibration_seconds':calibration_ns/1e9,'iterations':count})
        for repeat in range(9):
            check(deadline);order=list(md.METHODS);rng.shuffle(order)
            for place,m in enumerate(order):
                net=nets[m];count=iterations[m];q=time.perf_counter_ns()
                for _ in range(count):net.hard(x)
                ns=time.perf_counter_ns()-q
                allrows.append({'batch':bs,'method':m,'repeat':repeat,'order':place,'iterations':count,'window_ns':ns,'per_call_ns':ns/count})
        for m in ('learned','frozen'):
            for repeat in range(30):breakdown.append({'batch':bs,'method':m,'repeat':repeat,**nets[m].breakdown(x)})
    result={'condition':condition,'index':index,'repetitions':allrows,'preparation':prep,'instrumented_breakdown':breakdown,
            'benchmark_seconds':time.perf_counter()-stage_start}
    save(dest,result);print(json.dumps({'benchmark':f'{condition}_{index}','seconds':result['benchmark_seconds']}),flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=('smoke','tune','evaluate','benchmark'));p.add_argument('--condition',choices=('shared','clear','ambiguous'))
    args=p.parse_args();control()
    for folder in ('batches','runs','models','data','timings'):(ROOT/folder).mkdir(exist_ok=True)
    previous=[json.loads(x.read_text()) for x in (ROOT/'batches').glob('*.json')]
    consumed=sum(b['numeric_seconds'] for b in previous);limit=min(29. if args.stage=='smoke' else 295.,295.-consumed)
    if limit<1:raise RuntimeError('Budget exhausted')
    lock=open(PIVOT/'TRAINING.lock','a+')
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:print('LOCK_BUSY: no numerical work started');return 75
    start=time.perf_counter();batch_id=f'{args.stage}_{args.condition}_{time.time_ns()}'
    batch={'batch_id':batch_id,'stage':args.stage,'condition':args.condition,'consumed_before_seconds':consumed,'limit_seconds':limit,
           'command':sys.argv,'python':sys.version,'executable':sys.executable,'platform':platform.platform(),
           'state':'running','rows':[],'thread_environment':{k:os.environ[k] for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS')},
           'source_sha256':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ('model.py','run.py','protocol.md')}}
    try:
        global md,np
        import model as md
        import numpy as np
        batch['numpy']=np.__version__;batch['numpy_config']=np.__config__.CONFIG
        deadline=start+limit;check(deadline)
        if args.stage=='smoke':
            batch['mechanism_checks']=md.mechanism_checks();d,diag=md.dataset(0,'shared')
            for m in md.METHODS:batch['rows'].append(fit(0,'shared',m,.003,d,f'smoke_{m}',deadline,steps=60)['run_id'])
        elif args.stage=='tune':
            if args.condition is None:raise ValueError('condition required')
            rows=[]
            for i in (100,101):
                d,_=md.dataset(i,args.condition)
                for m in md.METHODS:
                    for lr in (.003,.01):
                        r=fit(i,args.condition,m,lr,d,f'tune_{args.condition}_{i}_{m}_{lr}',deadline);rows.append(r);batch['rows'].append(r['run_id'])
            selection={}
            for m in md.METHODS:
                scores={str(lr):sum(r['terminal_validation']['hard_mse'] for r in rows if r['method']==m and r['lr']==lr)/2 for lr in (.003,.01)}
                selection[m]={'lr':float(min(scores,key=scores.get)),'mean_validation_hard_mse':scores}
            save(ROOT/f'selection_{args.condition}.json',selection)
        elif args.stage=='evaluate':
            if args.condition is None:raise ValueError('condition required')
            selection=json.loads((ROOT/f'selection_{args.condition}.json').read_text())
            for i in range(200,204):
                check(deadline);d,diag=md.dataset(i,args.condition);np.savez_compressed(ROOT/'data'/f'{args.condition}_{i}.npz',**d)
                save(ROOT/'data'/f'{args.condition}_{i}_diagnostics.json',diag)
                order=list(md.METHODS);np.random.default_rng(md.seed(i,f'fit_order_{args.condition}')).shuffle(order);rows={}
                for m in order:
                    row=fit(i,args.condition,m,selection[m]['lr'],d,f'eval_{args.condition}_{i}_{m}',deadline)
                    rows[m]=row;batch['rows'].append(row['run_id'])
                for base in ('dense_total','dense_active'):
                    m=f'{base}_time';row=fit(i,args.condition,m,selection[base]['lr'],d,f'eval_{args.condition}_{i}_{m}',deadline,steps=100000,time_budget=rows['learned']['fit_seconds'])
                    batch['rows'].append(row['run_id'])
        else:
            if args.condition is None:raise ValueError('condition required')
            for i in range(200,204):benchmark(args.condition,i,deadline)
        batch['state']='complete'
    except BaseException as exc:
        batch['state']='failed';batch['error']=repr(exc);batch['traceback']=traceback.format_exc();raise
    finally:
        batch['numeric_seconds']=time.perf_counter()-start;batch['peak_rss_bytes']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        save(ROOT/'batches'/f'{batch_id}.json',batch);fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
        print(json.dumps({'batch_id':batch_id,'state':batch['state'],'numeric_seconds':batch['numeric_seconds']}),flush=True)
    return 0

if __name__=='__main__':sys.exit(main())
