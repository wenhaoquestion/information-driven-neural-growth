#!/usr/bin/env python3
"""Frozen-source replay, paired forecasts and conditional local allocation.
All scientific inputs are training-side. Only round3 is written. No test API.
"""
import os
for name in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'
from pathlib import Path
import sys,copy,json,csv,hashlib,time,signal,resource
import numpy as np
from scipy.special import logsumexp
ROOT=Path(__file__).resolve().parents[1]
PROJECT=ROOT.parents[1]
EX=PROJECT/'experiment_line_20261011/round2'
sys.path.insert(0,str(ROOT/'reference/code'))
import controller as a
KEYS=('w','b','v','c')
OUT=ROOT/'results';OUT.mkdir(exist_ok=True)
(OUT/'replayed_states').mkdir(exist_ok=True)
METHODS=('coupled_universal','coupled_oracle','coupled_point','paired_curvature','paired_secant_point')


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,v):Path(p).write_text(json.dumps(v,indent=2)+'\n')
def clip(g):
    norm=np.sqrt(sum(np.sum(v*v) for v in g.values()))
    mult=min(1.,5./max(float(norm),1e-300))
    return {k:g[k]*mult for k in KEYS}
def se(v):return float(np.std(v,ddof=1)/np.sqrt(len(v)))
def full_state_digest(s):
    blobs=[np.ascontiguousarray(s[g][k]).tobytes() for g in ('p','m','v','age') for k in KEYS]
    blobs.extend(np.ascontiguousarray(s[k]).tobytes() for k in ('ids','born'))
    blobs.append(str((s['step'],s['next_id'])).encode())
    return hashlib.sha256(b''.join(blobs)).hexdigest()

def map_gradient(g,cont,cand):
    idx={int(v):i for i,v in enumerate(cont['ids'])}
    out={k:np.zeros_like(cand['p'][k]) for k in KEYS};out['c']=g['c'].copy()
    for j,uid in enumerate(cand['ids']):
        if int(uid) in idx:
            i=idx[int(uid)];out['w'][:,j]=g['w'][:,i];out['b'][j]=g['b'][i];out['v'][j,:]=g['v'][i,:]
    return out


def coupled_intervals(s,err,x,y):
    """Bound CE contrasts directly, using candidate-vs-surrogate parameter error."""
    p=s['p'];z=x@p['w']+p['b'];h=np.tanh(z);ez=np.abs(x)@err['w']+err['b']
    hlo=np.tanh(z-ez);hhi=np.tanh(z+ez)
    eh=np.maximum(h-hlo,hhi-h);hmax=np.maximum(abs(hlo),abs(hhi))
    logits=h@p['v']+p['c'];gaps=logits-logits[np.arange(len(y)),y,None]
    vlabel=p['v'][:,y].T;evlabel=err['v'][:,y].T
    rad=np.empty_like(logits)
    for k in range(logits.shape[1]):
        rad[:,k]=(eh*abs(p['v'][:,k][None,:]-vlabel)).sum(1)+(hmax*(err['v'][:,k][None,:]+evlabel)).sum(1)+err['c'][k]+err['c'][y]
    rad[np.arange(len(y)),y]=0
    pred=logsumexp(gaps,axis=1)
    return pred,logsumexp(gaps-rad,axis=1),logsumexp(gaps+rad,axis=1)


def error_step(acc,initial,sur,rho,t,lr):
    for k in KEYS:
        acc['m'][k]=.9*acc['m'][k]+.1*rho[k]
        acc['u'][k]=np.sqrt(.999*acc['u'][k]**2+.001*rho[k]**2)
        c1=1-.9**sur['age'][k];c2=1-.999**sur['age'][k]
        b=acc['u'][k]/np.sqrt(c2)
        dt=np.sqrt(sur['v'][k]/c2)+1e-8
        floor=np.sqrt(.999**t*initial['v'][k]/c2)+1e-8
        lower=np.maximum(floor,dt-b)
        acc['p'][k]+=lr/c1*(acc['m'][k]/lower+abs(sur['m'][k])*b/(lower*dt))


def coupled_forecast(branch,cont,second,x,y,xg,yg,lr):
    start=time.perf_counter();mid=branch['mid'];s=copy.deepcopy(mid)
    ids=second[0]
    anchor_raw=a.gradients(mid,x[ids],y[ids]);anchor=clip(anchor_raw)
    mapped0=map_gradient(cont['g'][0],cont['mid'],mid)
    defect={k:anchor[k]-mapped0[k] for k in KEYS}
    accum={name:{g:{k:np.zeros_like(mid['p'][k]) for k in KEYS} for g in ('p','m','u')} for name in ('universal','oracle')}
    max_residual=0.;sur_g=[]
    for ti,g0 in enumerate(cont['g'],1):
        mapped=map_gradient(g0,cont['mid'],mid)
        raw=anchor_raw if ti==1 else clip({k:mapped[k]+defect[k] for k in KEYS})
        g=clip(raw)
        # Use the uncluttered original Adam function, outside replay hooks.
        ORIGINAL_ADAM(s,raw,lr,5.)
        actual_g=branch['g'][ti-1]
        residual={k:abs(actual_g[k]-g[k]) for k in KEYS}
        max_residual=max(max_residual,max(float(v.max()) for v in residual.values()))
        if ti==1:
            assert max(float(v.max()) for v in residual.values())<1e-12
        for name in accum:
            rho={k:(np.zeros_like(v) if ti==1 else (5.+abs(g[k]) if name=='universal' else residual[k])) for k,v in residual.items()}
            error_step(accum[name],mid,s,rho,ti,lr)
        sur_g.append(g)
    elapsed=time.perf_counter()-start
    forecasts={}
    for name in accum:
        for k in KEYS:
            assert np.all(abs(branch['final']['p'][k]-s['p'][k])<=accum[name]['p'][k]+1e-9)
        pred,lo,hi=coupled_intervals(s,accum[name]['p'],xg,yg)
        actual=branch['final_loss']
        assert np.all(actual>=lo-1e-9) and np.all(actual<=hi+1e-9)
        forecasts['coupled_'+name]=(pred,lo,hi)
    forecasts['coupled_point']=(pred,pred,pred)
    d,h=mid['p']['w'].shape;c=len(mid['p']['c']);n=len(yg);K=len(second);P=a.params(mid)
    # Explicit conservative analytical work proxies, not hardware traces.
    basic=3*a.forward_work(mid,len(ids))+55*K*P+a.loss_work(mid,n)+a.copy_work(mid,mid)
    bounding=140*K*P+4*n*d*h+18*n*h*c+10*n*c
    work={'coupled_point':basic,'coupled_universal':basic+bounding,'coupled_oracle':basic+bounding}
    return forecasts,work,dict(coupled_kernel_seconds=elapsed,max_realized_gradient_residual=max_residual,
        universal_max_parameter_error=max(float(v.max()) for v in accum['universal']['p'].values()),
        oracle_max_parameter_error=max(float(v.max()) for v in accum['oracle']['p'].values()))


def eligible(kind,loss,base):
    diff=loss-base
    if kind=='continue':return True
    if kind=='delete':return float(diff.mean())<=.002
    return float((-diff).mean())>.002+.5*se(diff)

def choose(indices,branches,base):
    good=[i for i in indices if eligible(branches[i]['kind'],branches[i]['final_loss'],base)]
    return min(good,key=lambda i:(float(branches[i]['final_loss'].mean())+.001*branches[i]['width'],branches[i]['width'],i))

def interval_flags(branch,interval,base):
    pred,lo,hi=interval;n=len(base)
    radius=np.maximum(abs(pred-lo),abs(hi-pred))
    kappa=float(np.linalg.norm(radius)/np.sqrt(n*(n-1)))
    if branch['kind']=='delete':impossible=float((lo-base).mean())>.002
    else:
        fupper=float((base-lo).mean())-.5*max(0.,se(base-pred)-kappa)
        impossible=fupper<=.002
    lower=float(np.maximum(lo,0).mean())+.001*branch['width']
    return bool(impossible),lower


def allocate(branches,forecasts,method,eps,overhead,common_overhead=0):
    base=branches[0]['final_loss'];allidx=list(range(len(branches)))
    winner=choose(allidx,branches,base);inc=0;evaluated=[0];dropped=[];reasons={}
    flags={i:interval_flags(branches[i],forecasts[i][method],base) for i in allidx[1:]}
    rank=sorted(allidx[1:],key=lambda i:(flags[i][1],branches[i]['width'],i))
    for i in rank:
        impossible,lower=flags[i]
        incscore=float(branches[inc]['final_loss'].mean())+.001*branches[inc]['width']
        if impossible or lower>incscore-eps:
            dropped.append(i);reasons[i]='eligibility' if impossible else 'score_gap'
        else:
            evaluated.append(i);inc=choose([inc,i],branches,base)
    score=lambda i:float(branches[i]['final_loss'].mean())+.001*branches[i]['width']
    full_work=sum(b['second_work'] for b in branches[1:])
    refit_work=sum(branches[i]['second_work'] for i in evaluated if i)
    overhead_work=common_overhead+sum(overhead[i][method] for i in allidx[1:])+80*len(base)*len(allidx)
    local_regret=score(inc)-score(winner)
    excluded_eligible=[i for i in dropped if eligible(branches[i]['kind'],branches[i]['final_loss'],base)]
    excluded_beneficial=[i for i in excluded_eligible if score(i)<score(0)]
    invalid=[i for i in allidx[1:] if np.any(branches[i]['final_loss']<forecasts[i][method][1]-1e-9) or np.any(branches[i]['final_loss']>forecasts[i][method][2]+1e-9)]
    if method in ('coupled_universal','coupled_oracle'):
        assert local_regret<=eps+1e-10
    return dict(method=method,epsilon=eps,candidates=len(allidx)-1,refitted=len(evaluated)-1,discarded=len(dropped),
        winner=winner,selected=inc,missed_winner=winner not in evaluated,local_regret=local_regret,
        regret_over_epsilon=local_regret>eps+1e-10,excluded_eligible=len(excluded_eligible),excluded_beneficial=len(excluded_beneficial),
        evaluated_orders=json.dumps(evaluated),discarded_orders=json.dumps(dropped),drop_reasons=json.dumps(reasons),
        invalid_enclosure_candidates=len(invalid),full_remaining_work=full_work,used_remaining_refit_work=refit_work,
        diagnostic_overhead_work=overhead_work,net_remaining_work_saved=full_work-refit_work-overhead_work,
        oracle_not_operational=method=='coupled_oracle')

ORIGINAL_TRAIN=a.train;ORIGINAL_ADAM=a.adam;ORIGINAL_SELECT=a.select_candidate

class Replay:
    def __init__(self,task,seed,record,x,y,xg,yg):
        self.task=task;self.seed=seed;self.record=record;self.x=x;self.y=y;self.xg=xg;self.yg=yg
        self.current=None;self.event_index=-1;self.context=None;self.eventrows=[];self.candrows=[]
        self.capture_work=0;self.provenance=[];self.extra_visits=0
    def adam(self,s,g,lr,cap):
        if self.context:
            b,phase=self.context
            if phase=='second':
                b['g'].append(clip(g));self.capture_work+=6*a.params(s)
        result=ORIGINAL_ADAM(s,g,lr,cap)
        if self.context:
            b,phase=self.context;b['hook_step']+=1
            if phase=='first' and b['hook_step']==b['half_at']:
                b['half_loss']=a.losses(s,self.xg,self.yg)
                self.capture_work+=a.loss_work(s,len(self.yg));self.extra_visits+=len(self.yg)
        return result
    def train(self,s,x,y,batches,lr,cfg,ledger,key='fit',cap=None):
        if not key.startswith('branch_'):return ORIGINAL_TRAIN(s,x,y,batches,lr,cfg,ledger,key,cap)
        batches=list(batches)
        if key=='branch_continue':
            if self.current is None or self.current['processed']:
                self.event_index+=1;self.current={'processed':False,'phase':'first','branches':[],'second_index':0,'first':batches,'lr':lr}
            else:self.current['phase']='second';self.current['second']=batches
        cur=self.current;phase=cur['phase'];idx=len(cur['branches']) if phase=='first' else cur['second_index']
        expected=self.record['events'][self.event_index]
        if phase=='first':
            b=dict(kind=key[7:],width=a.width(s),half_at=len(batches)//2,hook_step=0,g=[],initial_loss=a.losses(s,self.xg,self.yg))
            cur['branches'].append(b)
            if idx==0:assert a.model_digest(s)==expected['start_model_sha256']
            self.capture_work+=a.loss_work(s,len(self.yg));self.extra_visits+=len(self.yg)
        else:
            b=cur['branches'][idx];b['hook_step']=0;cur['second_index']+=1
        self.context=(b,phase);work0=ledger.total
        result=ORIGINAL_TRAIN(s,x,y,batches,lr,cfg,ledger,key,cap)
        self.context=None
        snap=copy.deepcopy(s);loss=a.losses(s,self.xg,self.yg)
        self.capture_work+=a.copy_work(s,s)+a.loss_work(s,len(self.yg));self.extra_visits+=len(self.yg)
        if phase=='first':b.update(mid=snap,mid_loss=loss,first_work=ledger.total-work0)
        else:b.update(final=snap,final_loss=loss,second_work=ledger.total-work0+a.loss_work(s,len(self.yg))+a.copy_work(b['mid'],b['mid']))
        return result
    def select(self,rows,cfg):
        result=ORIGINAL_SELECT(rows,cfg)
        if self.current and self.current['phase']=='second' and not self.current['processed']:
            self.current['processed']=True;self.process_event(rows,result)
        return result
    def process_event(self,rows,winner):
        cur=self.current;bs=cur['branches'];expected=self.record['events'][self.event_index];screen=expected['screen'];N=len(self.yg)
        assert len(bs)==len(rows)==len(screen['midpoint'])
        assert a.digest(np.concatenate(cur['first']))==screen['first_minibatch_sha256']
        assert a.digest(np.concatenate(cur['second']))==screen['second_minibatch_sha256']
        assert winner['order']==screen['shadow_full_winner_order']
        snap={};verified=[]
        for i,b in enumerate(bs):
            oldmid=screen['midpoint'][i];oldfinal=screen['shadow_all_final'][i]
            assert b['kind']==oldmid['kind']==oldfinal['kind']
            assert b['width']==oldmid['width']==oldfinal['width']
            assert a.model_digest(b['mid'])==oldmid['model_sha256']
            assert a.model_digest(b['final'])==oldfinal['model_sha256']
            assert np.array_equal(b['mid_loss'],np.asarray(oldmid['losses']))
            assert np.array_equal(b['final_loss'],np.asarray(oldfinal['losses']))
            for g in ('p','m','v','age'):
                for k in KEYS:snap[f'candidate{i}_{g}_{k}']=b['mid'][g][k]
            for k in ('ids','born','step','next_id'):snap[f'candidate{i}_{k}']=np.asarray(b['mid'][k])
            for k in ('initial_loss','half_loss','mid_loss','final_loss'):snap[f'candidate{i}_{k}']=b[k]
            verified.append(dict(order=i,midpoint_full_state_sha256=full_state_digest(b['mid']),final_full_state_sha256=full_state_digest(b['final']),parameter_hash_matched=True))
        forecasts={};overhead={}
        for i,b in enumerate(bs[1:],1):
            fore,cost,stats=coupled_forecast(b,bs[0],cur['second'],self.x,self.y,self.xg,self.yg,cur['lr'])
            M=len(cur['first']);K=len(cur['second']);h1=b['half_at'];h2=M-h1
            d0=b['initial_loss']-bs[0]['initial_loss'];dh=b['half_loss']-bs[0]['half_loss'];dm=b['mid_loss']-bs[0]['mid_loss']
            v1=(dh-d0)/h1;v2=(dm-dh)/h2;mhat=2*abs(v2-v1)/M
            predicted=bs[0]['final_loss']+dm+K*v2;rad=K*(K+h2)*mhat/2
            fore['paired_curvature']=(predicted,predicted-rad,predicted+rad)
            fore['paired_secant_point']=(predicted,predicted,predicted)
            cost['paired_curvature']=a.loss_work(b['mid'],N)+45*N
            cost['paired_secant_point']=a.loss_work(b['mid'],N)+20*N
            forecasts[i]=fore;overhead[i]=cost
            for method,(pred,lo,hi) in fore.items():
                actual=b['final_loss'];r=np.maximum(pred-lo,hi-pred)
                snap[f'candidate{i}_{method}_pred']=pred;snap[f'candidate{i}_{method}_lower']=lo;snap[f'candidate{i}_{method}_upper']=hi
                self.candrows.append(dict(task=self.task,seed=self.seed,event=self.event_index+1,order=i,kind=b['kind'],width=b['width'],method=method,
                    mean_prediction_error=float((pred-actual).mean()),mean_abs_example_error=float(abs(pred-actual).mean()),max_abs_example_error=float(abs(pred-actual).max()),
                    mean_interval_width=float((hi-lo).mean()),max_radius=float(r.max()),
                    violated_examples=int(((actual<lo-1e-9)|(actual>hi+1e-9)).sum()),N=N,
                    actual_eligible=eligible(b['kind'],actual,bs[0]['final_loss']),actual_score=float(actual.mean())+.001*b['width'],
                    predicted_score=float(pred.mean())+.001*b['width'],diagnostic_work=cost[method],**stats))
        for method in METHODS:
            common=a.loss_work(bs[0]['mid'],N) if method.startswith('paired_') else 6*len(cur['second'])*a.params(bs[0]['mid'])
            for eps in (0.,.001):
                policy=allocate(bs,forecasts,method,eps,overhead,common)
                policy.update(task=self.task,seed=self.seed,event=self.event_index+1,paid_first_stage_training_work=sum(b['first_work'] for b in bs),paid_continuation_second_work=bs[0]['second_work'])
                self.eventrows.append(policy)
        allidx=list(range(len(bs)));selected=expected['selected_order'];true=choose(allidx,bs,bs[0]['final_loss'])
        score=lambda j:float(bs[j]['final_loss'].mean())+.001*bs[j]['width']
        self.provenance.append(dict(event=self.event_index+1,menus=len(bs),source_start_parameter_sha256=expected['start_model_sha256'],
            first_stream_sha256=screen['first_minibatch_sha256'],second_stream_sha256=screen['second_minibatch_sha256'],states=verified,
            original_q1_missed_winner=bool(screen['missed_full_winner']),original_q1_local_regret=score(selected)-score(true)))
        np.savez_compressed(OUT/'replayed_states'/f'{self.task}_{self.seed}_event{self.event_index+1}.npz',**snap)


def data(task):
    split=EX/'configs'/f'{task}_split.json';info=json.loads(split.read_text())
    path=EX.parent/'data/optdigits.tra' if task=='optical' else EX/'data_provenance/pendigits.tra'
    assert sha(path)==info['source_sha256']
    raw=np.loadtxt(path,delimiter=',');parts=info['parts'][:2]
    assert not set(parts[0])&set(parts[1])
    arrays=[(raw[ids,:-1]/info['scale'],raw[ids,-1].astype(int)) for ids in parts]
    return arrays,{str(p.relative_to(PROJECT)):sha(p) for p in (path,split)}


def writecsv(p,rows):
    with Path(p).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    signal.signal(signal.SIGALRM,lambda *args:(_ for _ in ()).throw(TimeoutError('600s diagnostic guard')));signal.alarm(600)
    start=time.perf_counter();events=[];candidates=[];runs=[];hashes={}
    for task,seeds,folder,prefix,rate in [('optical',(20111000,20111001),'shadows','q1',.003),('pendigits',range(20112200,20112208),'transfer_shadows','screened',.01)]:
        arrays,input_hashes=data(task);(x,y),(xg,yg)=arrays;hashes.update(input_hashes)
        freeze=EX/'results'/folder/'freeze.json';f=json.loads(freeze.read_text());hashes[str(freeze.relative_to(PROJECT))]=sha(freeze)
        assert sha(EX/'configs'/f'{task}_split.json')==f['split_sha256']
        for rel in ('code/controller.py','stage_a/code/cached_rank.py','stage_a/code/adaptive_original.py'):
            assert sha(ROOT/'reference'/rel)==f['source_sha256'][rel]
        for seed in seeds:
            source=EX/'results'/folder/f'{prefix}_{seed}_lr{rate}.json';record=json.loads(source.read_text());hashes[str(source.relative_to(PROJECT))]=sha(source)
            assert record['config']['screen_keep']==1 and record['config']['shadows']
            rep=Replay(task,seed,record,x,y,xg,yg);a.train=rep.train;a.adam=rep.adam;a.select_candidate=rep.select
            tic=time.perf_counter()
            result,s,_=a.run(seed,record['method'],record['lr'],x,y,xg,yg,record['config'])
            elapsed=time.perf_counter()-tic
            a.train=ORIGINAL_TRAIN;a.adam=ORIGINAL_ADAM;a.select_candidate=ORIGINAL_SELECT
            assert a.model_digest(s)==record['final_model_sha256']
            assert result['cost']==record['cost'];assert result['shadow_cost']==record['shadow_cost']
            assert [e['selected_order'] for e in result['events']]==[e['selected_order'] for e in record['events']]
            with np.load(source.with_suffix('.npz')) as saved:
                for g in ('p','m','v','age'):
                    for k in KEYS:assert np.array_equal(s[g][k],saved[f'{g}_{k}'])
            hashes[str(source.with_suffix('.npz').relative_to(PROJECT))]=sha(source.with_suffix('.npz'))
            events.extend(rep.eventrows);candidates.extend(rep.candrows)
            runs.append(dict(task=task,seed=seed,events=len(rep.provenance),replay_seconds=elapsed,
                original_production_work=result['cost']['total_work'],original_shadow_work=result['shadow_cost']['total_work'],
                extra_capture_work=rep.capture_work,extra_capture_example_visits=rep.extra_visits,provenance=rep.provenance,
                full_final_optimizer_state_matched=True,all_midpoint_and_endpoint_parameter_hashes_and_losses_matched=True))
            print(task,seed,'events',len(rep.provenance),'seconds',round(elapsed,3),flush=True)
    writecsv(OUT/'candidate_diagnostics.csv',candidates);writecsv(OUT/'allocation_events.csv',events)
    summary=[]
    for task in ('optical','pendigits'):
        for method in METHODS:
            for eps in (0.,.001):
                rr=[e for e in events if e['task']==task and e['method']==method and e['epsilon']==eps]
                cc=[c for c in candidates if c['task']==task and c['method']==method]
                summary.append(dict(task=task,method=method,epsilon=eps,events=len(rr),structural_candidates=sum(r['candidates'] for r in rr),
                    refitted=sum(r['refitted'] for r in rr),discarded=sum(r['discarded'] for r in rr),missed_winners=sum(r['missed_winner'] for r in rr),
                    regret_violations=sum(r['regret_over_epsilon'] for r in rr),max_local_regret=max(r['local_regret'] for r in rr),sum_local_regret=sum(r['local_regret'] for r in rr),
                    excluded_eligible=sum(r['excluded_eligible'] for r in rr),excluded_beneficial=sum(r['excluded_beneficial'] for r in rr),
                    candidate_enclosure_failures=sum(c['violated_examples']>0 for c in cc),example_enclosure_failures=sum(c['violated_examples'] for c in cc),
                    mean_abs_score_error=float(np.mean([abs(c['mean_prediction_error']) for c in cc])),
                    median_interval_width=float(np.median([c['mean_interval_width'] for c in cc])),
                    full_remaining_work=sum(r['full_remaining_work'] for r in rr),used_remaining_refit_work=sum(r['used_remaining_refit_work'] for r in rr),
                    diagnostic_overhead_work=sum(r['diagnostic_overhead_work'] for r in rr),net_remaining_work_saved=sum(r['net_remaining_work_saved'] for r in rr)))
    result=dict(status='passed',protocol_sha256=sha(ROOT/'PROTOCOL.md'),script_sha256=sha(Path(__file__)),inputs_sha256=hashes,
        runs=runs,summary=summary,elapsed_seconds=time.perf_counter()-start,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        scope='Retrospective training-side local decisions on original selected paths; no new policy trajectories or test metrics.',
        numerics='Real-arithmetic conditional theorems; ordinary floating-point checks, no formal rounding certificate.',
        cost_scope='Declared work proxies. Initial/prefix/continued work already paid; remaining-refit work includes final evaluation and state copy. Oracle residual construction consumes full candidate refits and cannot generate production savings.',
        reconstruction_scope='All event parameter hashes/losses and final p/m/v/age match saved originals. Per-event optimizer state follows deterministic replay; no independent original per-event optimizer snapshot exists.')
    dump(OUT/'diagnostic_summary.json',result)
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
