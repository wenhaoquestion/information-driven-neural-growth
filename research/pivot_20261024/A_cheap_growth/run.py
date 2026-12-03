#!/usr/bin/env python3
"""PIVOT09 A: one-candidate births, no branch refits. See protocol.md."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS',
            'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key] = '1'
import argparse
import fcntl
import hashlib
import json
import platform
import resource
import sys
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PIVOT = ROOT.parent
PROJECT = ROOT.parents[2]
NS = 'PIVOT09_A_CHEAP_GROWTH_v1'
METHODS = ('residual_growth', 'random_growth', 'fixed16', 'fixed4')
LRS = (.003, .01, .03)

def seed(index, component):
    return int.from_bytes(hashlib.sha256(f'{NS}/{index}/{component}'.encode()).digest()[:8], 'little')

def check_control():
    for p in (PIVOT/'STOP.json', PROJECT/'research/continuous_20261012/STOP.json', PROJECT/'STOP.json'):
        if p.exists():
            raise RuntimeError(f'STOP file exists: {p}')
    state = json.loads((PIVOT/'THREADS.json').read_text())
    if state.get('resume') != 'RESUME09' or any(s in state.get('state','').lower() for s in ('stop','paus')):
        raise RuntimeError('Current round not active')
    worker = next(w for w in state['workers'] if w['role'] == 'A_cheap_growth')
    if any(s in worker.get('state','').lower() for s in ('stop','paus')):
        raise RuntimeError('A route paused')
    return state

def save_json(path, value):
    tmp = path.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)+'\n')
    tmp.replace(path)

def data(index):
    r = np.random.default_rng(seed(index, 'data'))
    w = r.normal(size=(12,16)); w *= 2/np.linalg.norm(w,axis=0)
    b = r.normal(scale=.3,size=16); a = r.normal(scale=.25,size=16)
    x = r.normal(size=(2816,12))
    y = np.tanh(x@w+b)@a+r.normal(scale=.05,size=2816)
    scale = float(y[:512].std()); center = float(y[:512].mean()); y=(y-center)/scale
    z = np.column_stack([x,np.ones(len(x))])
    return {'train_x':z[:512], 'train_y':y[:512], 'val_x':z[512:768],
            'val_y':y[512:768], 'test_x':z[768:], 'test_y':y[768:],
            'scale':scale,'center':center,'teacher_w':w,'teacher_b':b,'teacher_a':a}

class Net:
    def __init__(self, index, width):
        r = np.random.default_rng(seed(index,'initial_w'))
        self.w = r.normal(scale=1/np.sqrt(12),size=(width,13)).T.copy()
        self.w[-1] = 0
        self.a = np.random.default_rng(seed(index,'initial_a')).normal(scale=1/np.sqrt(width),size=width)
        self.c = np.zeros(1)
        self.m = [np.zeros_like(p) for p in self.params()]
        self.v = [np.zeros_like(p) for p in self.params()]
        self.age = np.zeros(width,dtype=np.int64)
        self.step = 0

    def params(self): return (self.w,self.a,self.c)
    def predict(self,x): return np.tanh(x@self.w)@self.a+self.c[0]
    def gradients(self,x,y):
        h=np.tanh(x@self.w); e=h@self.a+self.c[0]-y; g=2*e/len(y)
        return (x.T@((g[:,None]*self.a)*(1-h*h)), h.T@g, np.array([g.sum()]))
    def update(self,x,y,lr):
        gs=self.gradients(x,y); self.step+=1; self.age+=1
        for i,(p,g) in enumerate(zip(self.params(),gs)):
            self.m[i]*=.9; self.m[i]+=.1*g
            self.v[i]*=.999; self.v[i]+=.001*g*g
            ages=self.age if i<2 else self.step
            p-=lr*(self.m[i]/(1-.9**ages))/(np.sqrt(self.v[i]/(1-.999**ages))+1e-8)
    def birth(self,direction):
        self.w=np.column_stack([self.w,np.r_[direction,0.]])
        self.a=np.r_[self.a,0.]; self.age=np.r_[self.age,0]
        for states in (self.m,self.v):
            states[0]=np.column_stack([states[0],np.zeros(13)])
            states[1]=np.r_[states[1],0.]
    def snapshot(self): return [p.copy() for p in self.params()]

def mse(net,x,y): return float(np.mean((net.predict(x)-y)**2))
def snap_mse(s,x,y): return float(np.mean((np.tanh(x@s[0])@s[1]+s[2][0]-y)**2))

def numerical_checks(d):
    n=Net(0,4); x=d['train_x'][:11]; y=d['train_y'][:11]
    gs=n.gradients(x,y); errs=[]
    for i,coord in ((0,(3,1)),(0,(12,2)),(1,(2,)),(2,(0,))):
        p=n.params()[i]; old=p[coord]; eps=1e-6
        p[coord]=old+eps; plus=mse(n,x,y); p[coord]=old-eps; minus=mse(n,x,y); p[coord]=old
        errs.append(abs((plus-minus)/(2*eps)-gs[i][coord]))
    before=n.predict(x); n.birth(np.ones(12)/np.sqrt(12)); after=n.predict(x)
    delta=float(np.max(np.abs(after-before)))
    gs=n.gradients(x,y)
    out={'max_gradient_abs_error':max(errs), 'birth_function_max_abs_delta':delta,
         'new_incoming_first_gradient_norm':float(np.linalg.norm(gs[0][:,-1]))}
    assert max(errs)<1e-6 and delta<1e-12 and out['new_incoming_first_gradient_norm']==0
    return out

def fit(index, method, lr, steps, d, run_id, deadline, birth_every=100, time_budget=None):
    t0=time.perf_counter(); net=Net(index,16 if method.startswith('fixed16') else 4)
    rng=np.random.default_rng(seed(index,'birth_random')); init_seconds=time.perf_counter()-t0
    trace=[]; births=[]; controller_seconds=0.; eval_seconds=0.; best=float('inf'); best_snap=None; best_step=0
    done=0
    def checkpoint(step):
        nonlocal eval_seconds,best,best_snap,best_step
        q=time.perf_counter(); vl=mse(net,d['val_x'],d['val_y']); tr=mse(net,d['train_x'],d['train_y'])
        if vl<best:
            best=vl; best_snap=net.snapshot(); best_step=step
        trace.append({'step':step,'width':len(net.a),'fit_seconds':time.perf_counter()-t0,
                      'train_mse':tr,'val_mse':vl})
        eval_seconds+=time.perf_counter()-q
    checkpoint(0)
    while done<steps:
        if time.perf_counter()>=deadline: raise TimeoutError('numerical budget reached')
        if time_budget is not None and time.perf_counter()-t0>=time_budget: break
        net.update(d['train_x'],d['train_y'],lr); done+=1
        if method.endswith('growth') and done%birth_every==0 and len(net.a)<16:
            q=time.perf_counter(); fallback=False
            if method=='residual_growth':
                residual=d['train_y']-net.predict(d['train_x'])
                direction=d['train_x'][:,:12].T@residual/len(residual)
                norm=float(np.linalg.norm(direction))
                if norm<1e-12: direction=rng.normal(size=12); fallback=True
            else:
                direction=rng.normal(size=12); norm=None
            direction/=np.linalg.norm(direction); net.birth(direction)
            secs=time.perf_counter()-q; controller_seconds+=secs
            births.append({'step':done,'width':len(net.a),'seconds':secs,'linear_residual_norm':norm,'fallback':fallback})
        if done%200==0: checkpoint(done)
        if done%50==0: check_control()
    if not trace or trace[-1]['step']!=done: checkpoint(done)
    fit_seconds=time.perf_counter()-t0
    q=time.perf_counter(); test=mse(net,d['test_x'],d['test_y']); best_test=snap_mse(best_snap,d['test_x'],d['test_y'])
    terminal_train=mse(net,d['train_x'],d['train_y']); terminal_val=mse(net,d['val_x'],d['val_y'])
    scoring_seconds=time.perf_counter()-q
    if not np.isfinite(test): raise FloatingPointError('nonfinite model')
    q=time.perf_counter(); model_path=ROOT/'models'/f'{run_id}.npz'; model_path.parent.mkdir(exist_ok=True)
    np.savez_compressed(model_path,w=net.w,a=net.a,c=net.c,best_w=best_snap[0],best_a=best_snap[1],best_c=best_snap[2],
                        age=net.age,m_w=net.m[0],m_a=net.m[1],m_c=net.m[2],v_w=net.v[0],v_a=net.v[1],v_c=net.v[2])
    storage_seconds=time.perf_counter()-q
    row={'run_id':run_id,'index':index,'method':method,'lr':lr,'steps':done,'width':len(net.a),'parameters':14*len(net.a)+1,
         'test_mse':test,'train_mse':terminal_train,'val_mse':terminal_val,'fit_seconds':fit_seconds,
         'init_seconds':init_seconds,'controller_seconds':controller_seconds,'checkpoint_seconds':eval_seconds,
         'training_loop_other_seconds':fit_seconds-init_seconds-controller_seconds-eval_seconds,
         'scoring_seconds':scoring_seconds,'storage_seconds':storage_seconds,'time_budget':time_budget,
         'budget_overshoot_seconds':None if time_budget is None else fit_seconds-time_budget,
         'update_training_rows':512*done,'controller_training_rows':512*len(births) if method=='residual_growth' else 0,
         'checkpoint_train_rows':512*len(trace),'checkpoint_val_rows':256*len(trace),
         'best_val_step':best_step,'best_val_mse':best,'best_val_test_mse':best_test,'trace':trace,'births':births,
         'model_path':str(model_path.relative_to(ROOT)),'model_sha256':hashlib.sha256(model_path.read_bytes()).hexdigest()}
    save_json(ROOT/'runs'/f'{run_id}.json',row)
    print(json.dumps({k:row[k] for k in ('run_id','test_mse','steps','fit_seconds')},ensure_ascii=False),flush=True)
    return row

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('stage',choices=['pilot','tune','evaluate']); ap.add_argument('--index',type=int)
    args=ap.parse_args(); check_control()
    (ROOT/'runs').mkdir(exist_ok=True); (ROOT/'batches').mkdir(exist_ok=True)
    done=list((ROOT/'batches').glob('*.json'))
    consumed=sum(json.loads(p.read_text()).get('numeric_seconds',0) for p in done)
    limit=min(29.0 if args.stage=='pilot' else 300.,300.-consumed-1.)
    if limit<=0: raise RuntimeError('Cumulative numerical budget exhausted')
    lock=open(PIVOT/'TRAINING.lock','a+')
    try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:
        print('LOCK_BUSY: no numerical work started',flush=True); return 75
    start=time.perf_counter(); check_control()
    global np
    import numpy as np
    try:
        from threadpoolctl import threadpool_limits,threadpool_info
        threadpool_limits(1); pools=threadpool_info()
    except ImportError: pools='threadpoolctl unavailable; env thread limits set before import'
    batch_id=f'{args.stage}_{args.index if args.index is not None else "all"}_{time.time_ns()}'
    batch={'batch_id':batch_id,'stage':args.stage,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           'command':sys.argv,'consumed_before_seconds':consumed,'allowed_seconds':limit,
           'python':sys.version,'executable':sys.executable,'numpy':np.__version__,'platform':platform.platform(),
           'threadpools':pools,'seed_namespace':NS,'rows':[],'state':'running'}
    deadline=start+limit
    try:
        if args.stage=='pilot':
            d=data(0); batch['checks']=numerical_checks(d)
            for m in METHODS: batch['rows'].append(fit(0,m,.01,200,d,f'pilot_{m}',deadline,birth_every=20)['run_id'])
        elif args.stage=='tune':
            allrows=[]
            for i in (100,101):
                d=data(i)
                for m in (*METHODS,'fixed16_long'):
                    for lr in LRS:
                        row=fit(i,m,lr,9600 if m=='fixed16_long' else 2400,d,f'tune_{i}_{m}_{lr}',deadline)
                        allrows.append(row); batch['rows'].append(row['run_id'])
            selected={}
            for m in (*METHODS,'fixed16_long'):
                scores={str(lr):sum(r['val_mse'] for r in allrows if r['method']==m and r['lr']==lr)/2 for lr in LRS}
                selected[m]={'lr':float(min(scores,key=scores.get)),'mean_terminal_val_mse':scores}
            save_json(ROOT/'selection.json',selected)
        else:
            if args.index not in range(200,206): raise ValueError('evaluation seed must be 200..205')
            i=args.index; d=data(i); np.savez_compressed(ROOT/f'data_{i}.npz',**d)
            selected=json.loads((ROOT/'selection.json').read_text()); rows={}
            order=list(METHODS); np.random.default_rng(seed(i,'run_order')).shuffle(order)
            batch['base_run_order']=order
            for m in order:
                row=fit(i,m,selected[m]['lr'],2400,d,f'eval_{i}_{m}',deadline)
                rows[m]=row; batch['rows'].append(row['run_id'])
            for target in ('residual_growth','random_growth'):
                m=f'fixed16_time_{target}'
                row=fit(i,m,selected['fixed16']['lr'],1000000,d,f'eval_{i}_{m}',deadline,time_budget=rows[target]['fit_seconds'])
                batch['rows'].append(row['run_id'])
            row=fit(i,'fixed16_long',selected['fixed16_long']['lr'],9600,d,f'eval_{i}_fixed16_long',deadline)
            batch['rows'].append(row['run_id'])
        batch['state']='complete'
    except BaseException as exc:
        batch['state']='failed'; batch['error']=repr(exc); batch['traceback']=traceback.format_exc()
        raise
    finally:
        batch['numeric_seconds']=time.perf_counter()-start
        batch['peak_rss_bytes']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        save_json(ROOT/'batches'/f'{batch_id}.json',batch)
        fcntl.flock(lock,fcntl.LOCK_UN); lock.close()
        print(json.dumps({'batch_id':batch_id,'state':batch['state'],'numeric_seconds':batch['numeric_seconds']},ensure_ascii=False),flush=True)
    return 0

if __name__=='__main__': sys.exit(main())
