#!/usr/bin/env python3
"""Finite, locked D pilot. No legacy imports or runner integration."""
import os
for _name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS',
              'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[_name] = '1'
import argparse
import contextlib
import datetime
import fcntl
import hashlib
import io
import json
import platform
import resource
import signal
import sys
import time
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PIVOT = HERE.parent
ETA = .03
TASKS = ['linear', 'additive', 'interaction']
CHEAP = ['negative_instant_damage', 'donor_residual_projection',
         'unit_gradient_squared', 'contribution_second_moment']
INFO = ['fixed_entropy', 'standardized_entropy', 'quantile_label_mi', 'quantile_residual_mi']
DEADLINE = float('inf')
LIVE_RESULT = {}
LIVE_ARRAYS = {}

def check_control():
    for p in (ROOT/'STOP.json', ROOT/'research/STOP.json', PIVOT/'STOP.json',
              ROOT/'research/continuous_20261012/STOP.json'):
        if p.exists():
            raise RuntimeError(f'STOP file present: {p}')
    state = json.loads((PIVOT/'THREADS.json').read_text())
    bad = {'paused', 'stopped', 'stop_requested', 'pause_requested'}
    if state.get('state') in bad:
        raise RuntimeError(f'THREADS state: {state.get("state")}')
    for w in state.get('workers', []):
        if w.get('role') == 'D_information_value' and w.get('state') in bad:
            raise RuntimeError(f'D worker state: {w.get("state")}')
    if time.perf_counter() > DEADLINE:
        raise TimeoutError('Numerical deadline reached')
    return state

def rng_for(task, rep, purpose):
    name = f'PIVOT09/D_information_value/v1/{task}/{rep}/{purpose}'
    seed = int.from_bytes(hashlib.sha256(name.encode()).digest()[:8], 'big')
    return np.random.default_rng(seed), {'namespace': name, 'seed': seed}

def predict(p, x):
    h = np.tanh(x @ p['w'] + p['b'])
    return h @ p['v'] + p['c'], h

def loss_grad(p, x, y):
    f, h = predict(p, x)
    r = f-y
    d = r[:, None]*p['v'][None, :]*(1-h*h)/len(x)
    g = {'w': x.T@d, 'b': d.sum(0), 'v': h.T@r/len(x), 'c': np.array(r.mean())}
    return float(.5*np.mean(r*r)), g

def loss(p, x, y):
    f, _ = predict(p, x)
    return float(.5*np.mean((f-y)**2))

def clone(p):
    return {k: v.copy() for k, v in p.items()}

def train(p, x, y, steps):
    for k in range(steps):
        if k % 10 == 0:
            check_control()
        _, grad = loss_grad(p, x, y)
        for key in p:
            p[key] -= ETA*grad[key]
    return p

def entropy(a):
    _, counts = np.unique(a, return_counts=True)
    p = counts/counts.sum()
    return float(-np.sum(p*np.log2(p)))

def mi(a, b):
    _, aa = np.unique(a, return_inverse=True)
    _, bb = np.unique(b, return_inverse=True)
    joint = aa*(bb.max()+1)+bb
    return max(0., entropy(aa)+entropy(bb)-entropy(joint))

def qbin(a, n=8):
    # Values tied at an empirical quantile stay together.
    return np.searchsorted(np.quantile(a, np.arange(1,n)/n), a, side='right')

def fixed_bin(a, n=8):
    return np.searchsorted(np.linspace(-1,1,n+1)[1:-1], a, side='right')

def standard_bin(a):
    s = a.std()
    z = (a-a.mean())/s if s > 1e-15 else np.zeros_like(a)
    return np.searchsorted(np.array([-2,-1,-.5,0,.5,1,2]), z, side='right')

def rank(a):
    order = np.argsort(a, kind='stable')
    out = np.empty(len(a), float)
    start = 0
    while start < len(a):
        end = start+1
        while end < len(a) and a[order[end]] == a[order[start]]:
            end += 1
        out[order[start:end]] = (start+end-1)/2
        start = end
    return out

def spearman(a, b):
    a, b = rank(np.asarray(a)), rank(np.asarray(b))
    a -= a.mean(); b -= b.mean()
    den = np.linalg.norm(a)*np.linalg.norm(b)
    return float(a@b/den) if den > 1e-15 else 0.

def make_data(task, rep):
    gen, teacher_seed = rng_for(task, rep, 'teacher')
    rot, _ = np.linalg.qr(gen.normal(size=(5,5)))
    datasets, seeds = {}, [teacher_seed]
    for purpose, n in [('train',256), ('score',512), ('eval',2048)]:
        gen, seed = rng_for(task, rep, purpose)
        x = gen.normal(size=(n,5)); z = x@rot
        if task == 'linear':
            y = .8*z[:,0]-.4*z[:,1]
        elif task == 'additive':
            y = np.tanh(1.5*z[:,0])+.6*np.sin(1.5*z[:,1])-.3*z[:,2]
        else:
            y = .7*z[:,0]*z[:,1]+.5*np.sin(z[:,2]+z[:,3])+.3*np.tanh(z[:,4])
        y += .1*gen.normal(size=n)
        datasets[purpose] = (x, y); seeds.append(seed)
    return datasets, seeds, rot

def score_features(p, x, y, donor):
    f, h = predict(p, x); r = f-y
    c = h*p['v'][None,:]
    damage = np.mean(-r[:,None]*c+.5*c*c, axis=0)
    gnew = np.tanh(x@donor)
    corr = np.mean((r[:,None]-c)*gnew[:,None], axis=0)
    q = np.mean(gnew*gnew)
    _, grad = loss_grad(p,x,y)
    unit_g2 = np.sum(grad['w']**2,axis=0)+grad['b']**2+grad['v']**2
    cheap = np.column_stack([-damage, corr*corr/(q+1e-12),unit_g2,np.mean(c*c,axis=0)])
    one_step = -damage+ETA*corr*corr-.5*ETA**2*corr*corr*q
    t_info = time.perf_counter()
    yq, rq = qbin(y), qbin(r)
    info = np.array([[entropy(fixed_bin(h[:,j])), entropy(standard_bin(h[:,j])),
                      mi(qbin(h[:,j]),yq),mi(qbin(h[:,j]),rq)] for j in range(8)])
    info_time = time.perf_counter()-t_info
    sens = {'scale': {}, 'resolution': {}, 'quantile_entropy': [entropy(qbin(h[:,j])) for j in range(8)]}
    for a in [.25,1.,4.]:
        hs = a*h
        sens['scale'][str(a)] = {
          'fixed_entropy': [entropy(fixed_bin(hs[:,j])) for j in range(8)],
          'fixed_label_mi': [mi(fixed_bin(hs[:,j]),yq) for j in range(8)],
          'standardized_entropy': [entropy(standard_bin(hs[:,j])) for j in range(8)],
          'quantile_label_mi': [mi(qbin(hs[:,j]),yq) for j in range(8)],
          'quantile_residual_mi': [mi(qbin(hs[:,j]),rq) for j in range(8)],
          'function_error': float(np.max(np.abs(hs@(p['v']/a)-h@p['v'])))}
    for n in [4,8,16]:
        sens['resolution'][str(n)] = {
           'fixed_entropy':[entropy(fixed_bin(h[:,j],n)) for j in range(8)],
           'quantile_label_mi':[mi(qbin(h[:,j],n),qbin(y,n)) for j in range(8)],
           'quantile_residual_mi':[mi(qbin(h[:,j],n),qbin(r,n)) for j in range(8)]}
    return cheap, info, one_step, sens, info_time

def counterexample():
    b = np.array([0,1]); h = .25+.5*b; v = .7
    out = []
    for a in [1.,2.]:
        observed = a*h; observed_q = np.floor(observed).astype(int)
        out.append({'gain':a,'h':observed.tolist(),'quantized':observed_q.tolist(),
                    'entropy_bits':entropy(observed_q),'label_mi_bits':mi(observed_q,b),
                    'output':(v/a*observed).tolist()})
    assert out[0]['entropy_bits'] == 0. and out[1]['entropy_bits'] == 1.
    assert out[0]['output'] == out[1]['output']
    return out

def gradient_check():
    gen = np.random.default_rng(192019)
    x = gen.normal(size=(11,5)); y = gen.normal(size=11)
    p = {'w':gen.normal(size=(5,8))*.2,'b':gen.normal(size=8)*.1,
         'v':gen.normal(size=8)*.2,'c':np.array(.1)}
    _, g = loss_grad(p,x,y); errors = {}
    for key in p:
        idx = () if p[key].ndim == 0 else (0,)*p[key].ndim
        plus, minus = clone(p), clone(p)
        plus[key][idx] += 1e-6; minus[key][idx] -= 1e-6
        numeric = (loss(plus,x,y)-loss(minus,x,y))/2e-6
        errors[key] = float(abs(numeric-g[key][idx]))
    assert max(errors.values()) < 1e-7
    return errors

def fit_predict(groups, feature_indices):
    xs, ys = [], []
    for group in groups:
        if group['replicate'] < 4:
            x = np.array(group['features'])[:,feature_indices]; u = np.array(group['utility'])
            xs.append(x-x.mean(0)); ys.append(u-u.mean())
    x, y = np.concatenate(xs), np.concatenate(ys)
    scale = x.std(0); scale[scale < 1e-12] = 1.
    yscale = max(float(y.std()),1e-12)
    xx = x/scale
    coef = np.linalg.solve(xx.T@xx+np.eye(xx.shape[1]),xx.T@(y/yscale))
    predictions = []
    for group in groups:
        z = np.array(group['features'])[:,feature_indices]
        predictions.append(((z-z.mean(0))/scale@coef*yscale).tolist())
    return predictions, {'feature_names':[(CHEAP+INFO)[j] for j in feature_indices],
                         'feature_scale':scale.tolist(),'target_scale':yscale,'coef':coef.tolist(),
                         'ridge_lambda':1., 'training_replicates':[0,1,2,3]}

def summarize(groups):
    models = {}
    for name, ids in [('baseline_ridge',list(range(4))),('information_ridge',list(range(4,8))),
                      ('hybrid_all',list(range(8))),('hybrid_invariant',[0,1,2,3,5,6,7])]:
        predictions, models[name] = fit_predict(groups,ids)
        for g, pred in zip(groups,predictions):
            g['predictions'][name] = pred
    output = {'models':models,'development':{},'evaluation':{},'evaluation_by_task':{},'evaluation_by_replicate':{}}
    for g in groups:
        u = np.array(g['utility']); hi,lo = float(u.max()),float(u.min())
        span = hi-lo
        measures = {}
        for name, scores in g['predictions'].items():
            if name == 'random_expectation':
                chosen, utility, corr = None,float(u.mean()),0.
            else:
                chosen = int(np.argmax(scores)); utility = float(u[chosen]); corr = spearman(scores,u)
            measures[name] = {'chosen':chosen,'utility':utility,'regret':hi-utility,
              'normalized_regret':(hi-utility)/span if span>1e-12 else 0.,
              'noop_oracle_regret':max(0.,hi)-utility,'spearman':corr}
        g['measures'] = measures
    def aggregate(gs):
        return {name:{metric:float(np.mean([g['measures'][name][metric] for g in gs]))
                      for metric in ('utility','regret','normalized_regret','noop_oracle_regret','spearman')}
                for name in groups[0]['predictions']}
    dev = [g for g in groups if g['replicate']<4]; ev=[g for g in groups if g['replicate']>=4]
    output['development']=aggregate(dev); output['evaluation']=aggregate(ev)
    output['evaluation_by_task']={t:aggregate([g for g in ev if g['task']==t]) for t in TASKS}
    output['evaluation_by_replicate']={str(r):aggregate([g for g in ev if g['replicate']==r]) for r in range(4,8)}
    output['evaluation_positive_candidate_fraction'] = float(np.mean([u>0 for g in ev for u in g['utility']]))
    output['evaluation_groups_any_positive'] = sum(max(g['utility'])>0 for g in ev)
    output['evaluation_noop_loss_mean'] = float(np.mean([g['noop_loss'] for g in ev]))
    output['counts']={'groups':len(groups),'development_groups':len(dev),'evaluation_groups':len(ev),
                      'candidates':8*len(groups),'independent_replicates':8,'tasks':3,'checkpoints_per_world':2}
    return output

def run_experiment():
    global LIVE_RESULT, LIVE_ARRAYS
    groups, arrays, seeds = [], {}, []
    timers = {'pretrain':0.,'continuation_and_eval':0.,'cheap_scoring':0.,'information_scoring':0.,'sensitivity':0.}
    checks = {'gradient_abs_errors':gradient_check(),'max_damage_identity_error':0.}
    ex = counterexample()
    LIVE_RESULT = {'groups':groups,'seeds':seeds,'timers_seconds':timers,
                   'checks':checks,'counterexample':ex,'feature_names':CHEAP+INFO}
    LIVE_ARRAYS = arrays
    for task in TASKS:
      for rep in range(8):
        check_control()
        data, seed_meta, rot = make_data(task,rep); seeds += seed_meta
        prefix = f'{task}_r{rep}'
        arrays[prefix+'_teacher_rotation'] = rot
        for split,(x,y) in data.items():
            arrays[prefix+'_'+split+'_x']=x; arrays[prefix+'_'+split+'_y']=y
        gen, seed = rng_for(task,rep,'initialization'); seeds.append(seed)
        p = {'w':gen.normal(size=(5,8))/np.sqrt(5),'b':np.zeros(8),
             'v':gen.normal(size=8)*.1,'c':np.array(0.)}
        x,y=data['train']; sx,sy=data['score']; exx,ey=data['eval']
        previous = 0
        for step in (40,160):
            start=time.perf_counter(); train(p,x,y,step-previous)
            timers['pretrain']+=time.perf_counter()-start; previous=step
            gname=prefix+f'_s{step}'
            for key,value in p.items(): arrays[gname+'_checkpoint_'+key]=value.copy()
            gen,seed=rng_for(task,rep,f'donor_{step}'); seeds.append(seed)
            donor=gen.normal(size=5); donor/=np.linalg.norm(donor)
            arrays[gname+'_donor']=donor
            start=time.perf_counter()
            # Cheap computation is timed independently; shared forward is charged here.
            sf,sh=predict(p,sx); sr=sf-sy; contribution=sh*p['v'][None,:]
            damage=np.mean(-sr[:,None]*contribution+.5*contribution**2,axis=0)
            donor_h=np.tanh(sx@donor)
            corr=np.mean((sr[:,None]-contribution)*donor_h[:,None],axis=0); q=np.mean(donor_h**2)
            _,grad=loss_grad(p,sx,sy)
            g2=np.sum(grad['w']**2,axis=0)+grad['b']**2+grad['v']**2
            cheap=np.column_stack([-damage,corr**2/(q+1e-12),g2,np.mean(contribution**2,axis=0)])
            one_step=-damage+ETA*corr**2-.5*ETA**2*corr**2*q
            timers['cheap_scoring']+=time.perf_counter()-start
            start=time.perf_counter()
            # Helper recomputes cheap features for an internal consistency check; cost is retained as sensitivity.
            cheap2,info,one2,sensitivity,info_time=score_features(p,sx,sy,donor)
            timers['information_scoring']+=info_time
            timers['sensitivity']+=time.perf_counter()-start-info_time
            assert np.allclose(cheap,cheap2,atol=1e-14) and np.allclose(one_step,one2,atol=1e-14)
            start=time.perf_counter()
            noop=train(clone(p),x,y,40); noop_loss=loss(noop,exx,ey)
            for key,value in noop.items(): arrays[gname+'_noop_final_'+key]=value
            full_loss=loss(p,exx,ey); full_score_loss=loss(p,sx,sy)
            utility=[]; action_losses=[]; immediate=[]
            for j in range(8):
                branch=clone(p); branch['w'][:,j]=donor; branch['b'][j]=0.; branch['v'][j]=0.
                observed_damage=loss(branch,sx,sy)-full_score_loss
                checks['max_damage_identity_error']=max(checks['max_damage_identity_error'],abs(observed_damage-damage[j]))
                immediate.append(loss(branch,exx,ey)-full_loss)
                train(branch,x,y,40); final=loss(branch,exx,ey)
                action_losses.append(final); utility.append(noop_loss-final)
                for key,value in branch.items(): arrays[gname+f'_action{j}_final_'+key]=value
            timers['continuation_and_eval']+=time.perf_counter()-start
            preds={'random_expectation':None,'low_fixed_entropy':(-info[:,0]).tolist(),
                   'low_standardized_entropy':(-info[:,1]).tolist(),'low_label_mi':(-info[:,2]).tolist(),
                   'low_residual_mi':(-info[:,3]).tolist(),'negative_instant_damage':cheap[:,0].tolist(),
                   'damage_plus_donor_step':one_step.tolist()}
            groups.append({'group':gname,'task':task,'replicate':rep,'checkpoint':step,
                           'split':'development' if rep<4 else 'evaluation','noop_loss':noop_loss,
                           'checkpoint_loss':full_loss,'action_losses':action_losses,'utility':utility,
                           'immediate_eval_damage':immediate,'features':np.column_stack([cheap,info]).tolist(),
                           'sensitivity':sensitivity,'predictions':preds})
    assert checks['max_damage_identity_error']<1e-12
    summary=summarize(groups)
    return {'groups':groups,'summary':summary,'seeds':seeds,'timers_seconds':timers,
            'checks':checks,'counterexample':ex,'feature_names':CHEAP+INFO},arrays

def main():
    global DEADLINE
    parser=argparse.ArgumentParser(); parser.add_argument('--output',default='pilot_v1'); parser.add_argument('--max-seconds',type=float,default=30)
    args=parser.parse_args()
    if not 0<args.max_seconds<=30: raise ValueError('First pilot budget must be <=30s')
    out=HERE/args.output
    if out.parent!=HERE or out.exists(): raise ValueError('Use a fresh direct child output directory')
    initial_control=check_control()
    boot=time.perf_counter(); lock=open(PIVOT/'TRAINING.lock','a+')
    try:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:
        print(json.dumps({'status':'lock_busy','compute_started':False})); return 75
    out.mkdir()
    start=time.perf_counter(); DEADLINE=start+args.max_seconds
    result={}; arrays={}; failed=None
    def alarm_handler(*_): raise TimeoutError('Hard numerical wall-clock deadline')
    signal.signal(signal.SIGALRM,alarm_handler); signal.setitimer(signal.ITIMER_REAL,args.max_seconds)
    try:
        check_control(); result,arrays=run_experiment()
    except BaseException as exc:
        failed={'type':type(exc).__name__,'message':str(exc)}
        result, arrays = LIVE_RESULT, LIVE_ARRAYS
    finally:
        signal.setitimer(signal.ITIMER_REAL,0)
        numeric_elapsed=time.perf_counter()-start
        fcntl.flock(lock,fcntl.LOCK_UN); lock.close()
    config=io.StringIO()
    with contextlib.redirect_stdout(config): np.show_config()
    result['metadata']={'status':'failed' if failed else 'completed','failure':failed,
      'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
      'command':sys.argv,'executable':sys.executable,'python':sys.version,'numpy':np.__version__,
      'platform':platform.platform(),'numpy_configuration':config.getvalue(),
      'thread_env':{k:os.environ[k] for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS')},
      'numerical_elapsed_seconds':numeric_elapsed,'wall_before_serialization_seconds':time.perf_counter()-boot,
      'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024),
      'code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
      'protocol_sha256':hashlib.sha256((HERE/'protocol.md').read_bytes()).hexdigest(),
      'initial_threads_state':initial_control,'budget_seconds':args.max_seconds}
    (out/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    if arrays: np.savez_compressed(out/'snapshots.npz',**arrays)
    elapsed=time.perf_counter()-boot
    sizes={p.name:p.stat().st_size for p in out.iterdir() if p.is_file()}
    (out/'execution.json').write_text(json.dumps({'numerical_seconds':numeric_elapsed,'wall_including_serialization_seconds':elapsed,'file_sizes_before_execution_record':sizes,'failure':failed},indent=2)+'\n')
    print(json.dumps({'status':result['metadata']['status'],'numerical_seconds':numeric_elapsed,'output':str(out),'failure':failed}))
    return 1 if failed else 0

if __name__=='__main__': sys.exit(main())
