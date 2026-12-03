#!/usr/bin/env python3
"""G1: bounded, time-matched action-headroom experiment. No legacy imports."""
import os
for _k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[_k]='1'
import argparse
import copy
import datetime
import fcntl
import hashlib
import json
import platform
import resource
import signal
import sys
import time
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
PIVOT=HERE.parent
ROOT=HERE.parents[2]
LR_GRID=[.003,.01]
ACTIONS=['continue4','reset4','grow8_reset','fixed8']
SIZES={'train':512,'validation':512,'selection':1024,'eval':4096}
DEADLINE=float('inf')

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def controls(full=False):
    for p in (ROOT/'STOP.json',ROOT/'research/STOP.json',PIVOT/'STOP.json',ROOT/'research/continuous_20261012/STOP.json'):
        if p.exists(): raise RuntimeError('STOP present: '+str(p))
    if time.perf_counter()>DEADLINE: raise TimeoutError('Batch numerical deadline')
    if full:
        d=json.loads((PIVOT/'THREADS.json').read_text())
        if d.get('current_plan')!='CONTINUE02_ACTION_HEADROOM_ZH.md': raise RuntimeError('Current plan changed')
        for w in d.get('workers',[]):
            if w.get('role')=='D_information_value':
                if w.get('task_id')!='P09-G1-ACTION-HEADROOM': raise RuntimeError('Current task changed')
                if w.get('state') in ('paused','stopped','stop_requested','pause_requested'): raise RuntimeError('Worker paused/stopped')
        if d.get('state') in ('paused','stopped','stop_requested','pause_requested'): raise RuntimeError('Coordinator paused/stopped')
        return d

def seed(rep,width,purpose):
    name=f'P09-G1/v1/{rep}/{width}/{purpose}'
    return int.from_bytes(hashlib.sha256(name.encode()).digest()[:8],'big')
def rng(rep,width,purpose): return np.random.default_rng(seed(rep,width,purpose))
def clone(s):
    return {'p':{k:a.copy() for k,a in s['p'].items()},'m':{k:a.copy() for k,a in s['m'].items()},
            'q':{k:a.copy() for k,a in s['q'].items()},'t':s['t']}
def fresh(rep,width,h,purpose):
    gen=rng(rep,width,purpose)
    p={'w':gen.normal(size=(6,h))/np.sqrt(6),'b':np.zeros(h),'v':.2*gen.normal(size=h)/np.sqrt(h),'c':np.array(0.)}
    return {'p':p,'m':{k:np.zeros_like(v) for k,v in p.items()},'q':{k:np.zeros_like(v) for k,v in p.items()},'t':0}
def forward(p,x):
    h=np.tanh(x@p['w']+p['b'])
    return h@p['v']+p['c'],h
def gradient(p,x,y):
    f,h=forward(p,x); r=f-y
    d=r[:,None]*p['v'][None,:]*(1-h*h)/len(x)
    return {'w':x.T@d,'b':d.sum(0),'v':h.T@r/len(x),'c':np.array(r.mean())}
def update(s,x,y,lr):
    g=gradient(s['p'],x,y); s['t']+=1; t=s['t']
    for k in s['p']:
        s['m'][k]*=.9; s['m'][k]+=.1*g[k]
        s['q'][k]*=.999; s['q'][k]+=.001*g[k]*g[k]
        s['p'][k]-=lr*(s['m'][k]/(1-.9**t))/(np.sqrt(s['q'][k]/(1-.999**t))+1e-8)

class Experiment:
    def __init__(self,mode):
        self.mode=mode; self.arrays={}; self.records=[]; self.groups=[]; self.teacher={}; self.data={}
        self.result={'mode':mode,'records':self.records,'groups':self.groups,'seeds':{},'development_search':{},'checks':{}}
        self.serial=0

    def dataset(self,rep,width,noise):
        key=f'b{rep}_w{width}_n{noise}'
        if key in self.data:return self.data[key]
        tkey=f'b{rep}_w{width}'
        if tkey not in self.teacher:
            gen=rng(rep,width,'teacher')
            tw=gen.normal(size=(6,width))/np.sqrt(6); tb=.2*gen.normal(size=width); tv=gen.normal(size=width)/np.sqrt(width)
            cx=rng(rep,width,'normalization').normal(size=(8192,6)); cy=np.tanh(cx@tw+tb)@tv
            center=float(cy.mean()); scale=float(cy.std()); assert scale>1e-6
            self.teacher[tkey]=(tw,tb,tv,center,scale)
            for n,a in [('w',tw),('b',tb),('v',tv),('calibration_x',cx),('normalization',np.array([center,scale]))]:self.arrays[tkey+'_teacher_'+n]=a
        tw,tb,tv,center,scale=self.teacher[tkey]
        d={}
        for split,n in SIZES.items():
            gen=rng(rep,width,'data_'+split); x=gen.normal(size=(n,6)); eps=gen.normal(size=n)
            mean=(np.tanh(x@tw+tb)@tv-center)/scale; y=mean+noise*eps
            d[split]=(x,y,mean)
            for suffix,a in [('x',x),('y',y),('mean',mean)]: self.arrays[key+'_'+split+'_'+suffix]=a
        self.result['seeds'][key]={purpose:seed(rep,width,purpose) for purpose in ('teacher','normalization','data_train','data_validation','data_selection','data_eval','parent_init','batch_stream','fixed8_init','donor_80','donor_1200','order_80','order_1200')}
        self.data[key]=d
        return d

    def metrics(self,s,d,scope):
        start=time.perf_counter(); out={}
        for split in scope:
            x,y,mean=d[split]; f,_=forward(s['p'],x)
            out[split]={'mse':float(np.mean((f-y)**2)),'mean_mse_diagnostic':float(np.mean((f-mean)**2))}
        return out,time.perf_counter()-start

    def store_state(self,s,prefix):
        for group in ('p','m','q'):
            for k,v in s[group].items():self.arrays[prefix+'_'+group+'_'+k]=v.copy()

    def fit(self,world,action,lr,factory,*,steps=None,budget=None,prefix_seconds=0.,parent_id=None):
        controls(); rep,width,noise=world; d=self.dataset(*world)
        self.serial+=1; ident=f'fit{self.serial:04d}'
        record={'id':ident,'world':[rep,width,noise],'action':action,'lr':lr,'fixed_steps':steps,'time_budget_seconds':budget,
                'parent_id':parent_id,'parent_prefix_seconds':prefix_seconds,'status':'running'}
        self.records.append(record)
        start=time.perf_counter(); s,gen=factory(); setup=time.perf_counter()-start
        rng_start=copy.deepcopy(gen.bit_generator.state); initial_t=s['t']; initial_p={k:v.copy() for k,v in s['p'].items()}
        x,y,_=d['train']; count=0; seen=np.zeros(len(x),bool)
        try:
            while (count<steps if steps is not None else time.perf_counter()-start<budget):
                if count%64==0: controls()
                if count>=100000: raise RuntimeError('100000-step protection')
                idx=gen.integers(0,len(x),size=128); seen[idx]=True
                update(s,x[idx],y[idx],lr); count+=1
            if not all(np.all(np.isfinite(v)) for v in s['p'].values()): raise FloatingPointError('Non-finite parameters')
        except BaseException as exc:
            record['status']='failed'; record['failure']=repr(exc)
            raise
        finally:
            elapsed=time.perf_counter()-start
            record.update({'setup_seconds':setup,'complete_fit_seconds':elapsed,'post_setup_seconds':elapsed-setup,
              'updates':count,'row_accesses':count*128,'unique_rows_this_fit':int(seen.sum()),
              'overshoot_seconds':max(0.,elapsed-budget) if budget is not None else 0.,
              'rng_start':rng_start,'rng_end':copy.deepcopy(gen.bit_generator.state),'initial_adam_t':initial_t,'final_adam_t':s['t'],
              'parameters':sum(v.size for v in s['p'].values()),'snapshot_prefix':ident,
              'counterfactual_program_fit_seconds':prefix_seconds+elapsed if action!='fixed8' else elapsed})
            for k,v in initial_p.items():self.arrays[ident+'_initial_p_'+k]=v
            self.store_state(s,ident)
        scope=['validation'] if self.mode=='dev' else ['validation','selection','eval']
        m,mt=self.metrics(s,d,scope); record['metrics']=m; record['evaluation_seconds']=mt
        init={'p':initial_p}
        im,it=self.metrics(init,d,scope);record['initial_metrics']=im;record['initial_evaluation_seconds']=it
        record['status']='completed'
        return s,gen,record

    def parents(self,world,lr):
        rep,width,noise=world
        def start():return fresh(rep,width,4,'parent_init'),rng(rep,width,'batch_stream')
        s,gen,early=self.fit(world,'parent4_initial',lr,start,steps=80)
        early['checkpoint']=80
        out={80:{'s':clone(s),'rng':copy.deepcopy(gen.bit_generator.state),'record':early,'prefix_seconds':early['complete_fit_seconds']}}
        s,gen,late=self.fit(world,'parent4_later',lr,lambda:(s,gen),steps=1120,prefix_seconds=early['complete_fit_seconds'],parent_id=early['id'])
        late['checkpoint']=1200
        out[1200]={'s':clone(s),'rng':copy.deepcopy(gen.bit_generator.state),'record':late,'prefix_seconds':early['complete_fit_seconds']+late['complete_fit_seconds']}
        return out

    def branch(self,world,stage,parent,action,lr,budget=None):
        rep,width,noise=world
        def factory():
            if action=='fixed8':return fresh(rep,width,8,'fixed8_init'),rng(rep,width,'batch_stream')
            s=clone(parent['s'])
            gen=np.random.default_rng(0);gen.bit_generator.state=copy.deepcopy(parent['rng'])
            if action=='grow8_reset':
                donor=rng(rep,width,f'donor_{stage}').normal(size=(6,4))/np.sqrt(6)
                s['p']['w']=np.concatenate([s['p']['w'],donor],axis=1)
                s['p']['b']=np.r_[s['p']['b'],np.zeros(4)];s['p']['v']=np.r_[s['p']['v'],np.zeros(4)]
            if action in ('grow8_reset','reset4'):
                s['m']={k:np.zeros_like(v) for k,v in s['p'].items()};s['q']={k:np.zeros_like(v) for k,v in s['p'].items()};s['t']=0
            return s,gen
        s,gen,record=self.fit(world,action,lr,factory,steps=400 if action=='grow8_reset' else None,
                 budget=budget,prefix_seconds=parent['prefix_seconds'],parent_id=parent['record']['id'])
        record['checkpoint']=stage
        d=self.dataset(*world); x=d['train'][0]
        initial={k:self.arrays[record['id']+'_initial_p_'+k] for k in ('w','b','v','c')}
        pf,_=forward(parent['s']['p'],x); bf,_=forward(initial,x)
        record['initial_parent_max_prediction_change']=float(np.max(np.abs(pf-bf)))
        record['initial_damage']={split:record['initial_metrics'][split]['mse']-parent['record']['metrics'][split]['mse'] for split in record['metrics']}
        if action!='fixed8':assert record['initial_parent_max_prediction_change']<1e-12
        if action in ('reset4','grow8_reset'):assert record['initial_adam_t']==0
        if action=='continue4':assert record['initial_adam_t']==stage
        return record

    def implementation_checks(self):
        s=fresh(99,2,4,'gradient_check');gen=rng(99,2,'gradient_check_data');x=gen.normal(size=(13,6));y=gen.normal(size=13)
        g=gradient(s['p'],x,y);errors={}
        for key in s['p']:
            idx=() if s['p'][key].ndim==0 else (0,)*s['p'][key].ndim
            pp=clone(s)['p'];pm=clone(s)['p'];pp[key][idx]+=1e-6;pm[key][idx]-=1e-6
            a=forward(pp,x)[0]-y;b=forward(pm,x)[0]-y
            numeric=(np.mean(a*a)-np.mean(b*b))/(4e-6);errors[key]=abs(float(numeric-g[key][idx]))
        assert max(errors.values())<1e-7
        before=clone(s);update(s,x,y,.003)
        adam_error=max(float(np.max(np.abs(s['p'][k]-(before['p'][k]-.003*g[k]/(np.abs(g[k])+1e-8))))) for k in g)
        assert adam_error<1e-12
        self.result['checks']={'gradient_max_error':max(errors.values()),'first_adam_update_max_error':adam_error}

    def dev(self):
        worlds=[(r,w,n) for r in (0,1) for w in (2,12) for n in (.05,.5)]
        parents={}
        for lr in LR_GRID:
            for world in worlds: parents[(world,lr)]=self.parents(world,lr)
        parent_scores={str(lr):float(np.mean([parents[(w,lr)][stage]['record']['metrics']['validation']['mse'] for w in worlds for stage in (80,1200)])) for lr in LR_GRID}
        plr=min(LR_GRID,key=lambda lr:parent_scores[str(lr)])
        growth={}
        for world in worlds:
            for stage in (80,1200):
                for lr in LR_GRID:growth[(world,stage,lr)]=self.branch(world,stage,parents[(world,plr)][stage],'grow8_reset',lr)
        grow_scores={str(lr):float(np.mean([growth[(w,stage,lr)]['metrics']['validation']['mse'] for w in worlds for stage in (80,1200)])) for lr in LR_GRID}
        glr=min(LR_GRID,key=lambda lr:grow_scores[str(lr)])
        others={}
        for world in worlds:
            for stage in (80,1200):
                parent=parents[(world,plr)][stage]; anchor=growth[(world,stage,glr)]['complete_fit_seconds']
                for action in ('continue4','reset4','fixed8'):
                    for lr in LR_GRID:
                        budget=anchor+(parent['prefix_seconds'] if action=='fixed8' else 0.)
                        others[(world,stage,action,lr)]=self.branch(world,stage,parent,action,lr,budget)
        chosen={'grow8_reset':glr};scores={'grow8_reset':grow_scores}
        for action in ('continue4','reset4','fixed8'):
            scores[action]={str(lr):float(np.mean([others[(w,stage,action,lr)]['metrics']['validation']['mse'] for w in worlds for stage in (80,1200)])) for lr in LR_GRID}
            chosen[action]=min(LR_GRID,key=lambda lr:scores[action][str(lr)])
        const_scores={a:scores[a][str(chosen[a])] for a in ACTIONS}
        constant=min(ACTIONS,key=lambda a:const_scores[a])
        self.result['development_search']={'parent_validation_mse':parent_scores,'branch_validation_mse':scores,'constant_validation_mse':const_scores}
        for world in worlds:
            for stage in (80,1200):
                actions={a:(growth[(world,stage,glr)] if a=='grow8_reset' else others[(world,stage,a,chosen[a])])['id'] for a in ACTIONS}
                self.groups.append({'world':list(world),'checkpoint':stage,'actions':actions,'parent':parents[(world,plr)][stage]['record']['id']})
        self.result['frozen']={'parent_lr':plr,'action_lrs':chosen,'constant_action':constant,'lr_grid':LR_GRID,
                               'dev_blocks':[0,1],'eval_blocks':[2,3,4,5],'code_sha256':sha(__file__),'protocol_sha256':sha(HERE/'protocol.md')}

    def evaluate(self,smoke=False):
        if smoke:
            frozen={'parent_lr':.003,'action_lrs':{a:.003 for a in ACTIONS},'constant_action':'continue4'}
            worlds=[(99,2,.5),(99,12,.05)]
        else:
            frozen=json.loads((HERE/'dev/frozen.json').read_text())
            assert frozen['code_sha256']==sha(__file__) and frozen['protocol_sha256']==sha(HERE/'protocol.md')
            worlds=[(r,w,n) for r in (2,3,4,5) for w in (2,12) for n in (.05,.5)]
        self.result['frozen']=frozen
        for world in worlds:
            parent_states=self.parents(world,frozen['parent_lr'])
            for stage in (80,1200):
                parent=parent_states[stage]
                growth=self.branch(world,stage,parent,'grow8_reset',frozen['action_lrs']['grow8_reset'])
                anchor=growth['complete_fit_seconds'];actions={'grow8_reset':growth['id']}
                order=rng(world[0],world[1],f'order_{stage}').permutation(['continue4','reset4','fixed8']).tolist()
                for action in order:
                    budget=anchor+(parent['prefix_seconds'] if action=='fixed8' else 0.)
                    rec=self.branch(world,stage,parent,action,frozen['action_lrs'][action],budget)
                    actions[action]=rec['id']
                self.groups.append({'world':list(world),'checkpoint':stage,'actions':actions,'parent':parent['record']['id'],
                                    'branch_execution_order':['grow8_reset']+order,'growth_time_anchor_seconds':anchor})

def main():
    global DEADLINE
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['smoke','dev','eval']);parser.add_argument('--max-seconds',type=float,required=True)
    args=parser.parse_args();out=HERE/args.mode
    if out.exists():raise RuntimeError('Refuse to overwrite '+str(out))
    if args.mode=='smoke' and args.max_seconds>30:raise ValueError('Smoke max30s')
    prior=0.
    for p in HERE.glob('*/execution.json'):prior+=json.loads(p.read_text())['wall_including_serialization_seconds']
    if args.max_seconds+prior>300:raise ValueError('Exceeds cumulative300s reservation')
    state=controls(full=True)
    lock=open(PIVOT/'TRAINING.lock','a+')
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:print('lock_busy; compute not started');return 75
    out.mkdir();exp=Experiment(args.mode);start=time.perf_counter();DEADLINE=start+args.max_seconds;failure=None
    def alarm(*_):raise TimeoutError('Hard batch timeout')
    signal.signal(signal.SIGALRM,alarm);signal.setitimer(signal.ITIMER_REAL,args.max_seconds)
    try:
        exp.implementation_checks()
        if args.mode=='dev':exp.dev()
        else:exp.evaluate(args.mode=='smoke')
    except BaseException as exc:failure={'type':type(exc).__name__,'message':str(exc)}
    finally:
        signal.setitimer(signal.ITIMER_REAL,0);numeric=time.perf_counter()-start
        fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
    exp.result['metadata']={'status':'failed' if failure else 'completed','failure':failure,'command':sys.argv,'executable':sys.executable,
      'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python':sys.version,'numpy':np.__version__,'platform':platform.platform(),
      'code_sha256':sha(__file__),'protocol_sha256':sha(HERE/'protocol.md'),'numerical_seconds':numeric,'prior_wall_seconds':prior,
      'thread_env':{k:os.environ[k] for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS')},
      'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024),'initial_control':state}
    exp.result['cost']={'actual_fit_seconds_no_prefix_double_count':sum(r.get('complete_fit_seconds',0.) for r in exp.records),
      'endpoint_evaluation_seconds':sum(r.get('evaluation_seconds',0.)+r.get('initial_evaluation_seconds',0.) for r in exp.records),
      'all_updates':sum(r.get('updates',0) for r in exp.records),'all_training_row_accesses':sum(r.get('row_accesses',0) for r in exp.records),
      'fits_started':len(exp.records),'fits_completed':sum(r['status']=='completed' for r in exp.records)}
    (out/'results.json').write_text(json.dumps(exp.result,indent=2,allow_nan=False)+'\n')
    np.savez_compressed(out/'snapshots.npz',**exp.arrays)
    if args.mode=='dev' and not failure:(out/'frozen.json').write_text(json.dumps(exp.result['frozen'],indent=2)+'\n')
    wall=time.perf_counter()-start
    (out/'execution.json').write_text(json.dumps({'numerical_seconds':numeric,'wall_including_serialization_seconds':wall,'prior_wall_seconds':prior,
      'cumulative_wall_seconds':prior+wall,'failure':failure,'sizes_before_execution_record':{p.name:p.stat().st_size for p in out.iterdir()}},indent=2)+'\n')
    print(json.dumps({'mode':args.mode,'status':exp.result['metadata']['status'],'numerical_seconds':numeric,'wall_seconds':wall,
                      'fits':len(exp.records),'failure':failure,'frozen':exp.result.get('frozen') if args.mode=='dev' else None}))
    return 1 if failure else 0

if __name__=='__main__':sys.exit(main())
