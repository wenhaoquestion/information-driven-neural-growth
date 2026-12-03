#!/usr/bin/env python3
"""Finite-Adam deletion certificates and order-of-operations diagnostics.
Reads original DEVELOPMENT states and training-side rows only. All writes
stay in round2/results. No old runner is imported and no test file is read.
"""
import os
for key in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[key]='1'
from pathlib import Path
import copy,csv,hashlib,json,time,resource
import numpy as np
from scipy.special import logsumexp
import reference_adaptive as a

ROOT=Path(__file__).resolve().parents[1]
PROJECT=ROOT.parents[1]
EXPERIMENT=PROJECT/'experiment_line_20261011'
OUT=ROOT/'results'
OUT.mkdir(exist_ok=True)
KEYS=('w','b','v','c')
KS=(0,1,5,21,42)


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def load_state(p):
    with np.load(p) as f:
        s={g:{k:f[f'{g}_{k}'].copy() for k in KEYS} for g in ('p','m','v','age')}
        for k in ('ids','born'):s[k]=f[k].copy()
        for k in ('next_id','step'):s[k]=int(f[k])
    return s


def load_train_side():
    folder=EXPERIMENT/'data'
    raw=np.loadtxt(folder/'optdigits.tra',delimiter=',')
    split=json.loads((folder/'split.json').read_text())
    return [(raw[split[key],:64]/16,raw[split[key],64].astype(int))
            for key in ('fit_ids','structure_ids')]


def radii(s,K,lr,clip=5.,eps=1e-8,b1=.9,b2=.999):
    """Rigorous real-arithmetic enclosure; NumPy evaluation is not interval certified."""
    out={}
    r=b1*b1/b2;c=(1-b1)**2/(1-b2)
    for key in KEYS:
        m0=s['m'][key];v0=s['v'][key];age=s['age'][key]
        assert np.all(v0>=0) and np.all(age>=0)
        assert np.all((v0>0)|(m0==0))
        q=np.divide(m0*m0,v0,out=np.zeros_like(m0),where=v0>0)
        total=np.zeros_like(m0)
        for t in range(1,K+1):
            q=r*q+c
            c1=1-b1**(age+t);c2=1-b2**(age+t)
            cs=lr*np.sqrt(c2*q)/c1
            numerator=b1**t*np.abs(m0)+clip*(1-b1**t)
            denominator=np.sqrt(b2**t*v0/c2)+eps
            clipped=lr*numerator/(c1*denominator)
            total+=np.minimum(cs,clipped)
        out[key]=total
    return out


def ce_intervals(s,rad,x,y):
    p=s['p'];z=x@p['w']+p['b'];zrad=np.abs(x)@rad['w']+rad['b']
    hlo=np.tanh(z-zrad);hhi=np.tanh(z+zrad)
    vlo=p['v']-rad['v'];vhi=p['v']+rad['v']
    # Per-class vectorization avoids allocating all four n*h*c tensors at once.
    lo=np.empty((len(y),len(p['c'])));hi=np.empty_like(lo)
    for c in range(len(p['c'])):
        p1=hlo*vlo[:,c];p2=hlo*vhi[:,c];p3=hhi*vlo[:,c];p4=hhi*vhi[:,c]
        lo[:,c]=np.minimum(np.minimum(p1,p2),np.minimum(p3,p4)).sum(1)+p['c'][c]-rad['c'][c]
        hi[:,c]=np.maximum(np.maximum(p1,p2),np.maximum(p3,p4)).sum(1)+p['c'][c]+rad['c'][c]
    idx=np.arange(len(y))
    lower_gap=lo-hi[idx,y,None];upper_gap=hi-lo[idx,y,None]
    lower_gap[idx,y]=0;upper_gap[idx,y]=0
    return logsumexp(lower_gap,axis=1),logsumexp(upper_gap,axis=1)


def ablation_losses(s,x,y,idx):
    logits,h,_=a.forward(s,x)
    zz=logits-h[:,idx]@s['p']['v'][idx,:]
    return logsumexp(zz,axis=1)-zz[np.arange(len(y)),y]


def bound_work(s,n,K):
    """Declared elementary-operation proxy; exp/tanh/div counted as one each.
    Deliberately separate from inherited training proxy, not hardware FLOPs.
    """
    d,h=s['p']['w'].shape;c=len(s['p']['c'])
    return int(35*K*a.params(s)+4*n*d*h+14*n*h*c+6*n*c+4*n*h)


def proxy_cached_work(s,n,q):
    # After shared continuation logits/hidden already cached: deleted contribution + CE.
    c=len(s['p']['c'])
    return int(2*n*q*c+6*n*c)


def summary_pred(rows,pred_key,real_key='difference'):
    pred=np.array([r[pred_key] for r in rows]);real=np.array([r[real_key] for r in rows])
    th=np.array([r['competitive_threshold'] for r in rows])
    reject=pred>th;useful=real<=th
    return dict(mean_abs_error=float(np.mean(abs(pred-real))),max_abs_error=float(np.max(abs(pred-real))),
        correlation=float(np.corrcoef(pred,real)[0,1]),rejected=int(reject.sum()),
        actually_competitive=int(useful.sum()),false_rejections=int((reject&useful).sum()),
        false_retentions=int((~reject&~useful).sum()),
        deletion_eligibility_disagreements=int(((pred<=.002)!=(real<=.002)).sum()))


def run():
    t0=time.perf_counter();(x,y),(xg,yg)=load_train_side()
    cases=[(method,seed) for method in ('adaptive_full','fixed32') for seed in (10111000,10111001)]
    protocol_hash=sha(ROOT/'PROTOCOL.md')
    rows=[];case_rows=[];read_files=[EXPERIMENT/'data'/'optdigits.tra',EXPERIMENT/'data'/'split.json']
    for method,seed in cases:
        stem=f'{method}_{seed}_lr0.003';path=EXPERIMENT/'results'/'development'/(stem+'.npz')
        read_files.append(path);s=load_state(path);lr=.003
        batch=[ids for epoch in (60,61) for ids in a.batches(seed,epoch,len(y),128)]
        assert len(batch)==42
        stream=hashlib.sha256(np.concatenate(batch).tobytes()).hexdigest()
        fitbase=a.losses(s,x,y)
        scores=[float((ablation_losses(s,x,y,[j])-fitbase).mean()) for j in range(a.width(s))]
        four=sorted(range(a.width(s)),key=lambda j:(scores[j],j))[:4]
        candidates=[[j] for j in range(a.width(s))]+[four]
        cont=copy.deepcopy(s);cont_states={0:copy.deepcopy(cont)};cont_losses={0:a.losses(cont,xg,yg)}
        continuation_ledger=a.Ledger();tic=time.perf_counter()
        for step,ids in enumerate(batch,1):
            a.train(cont,x,y,[ids],lr,a.DEFAULT,continuation_ledger,'continuation')
            if step in KS:
                cont_states[step]=copy.deepcopy(cont);cont_losses[step]=a.losses(cont,xg,yg)
        continuation_seconds=time.perf_counter()-tic
        total_refit_work=0;total_bound_work=0;total_proxy_work=a.forward_work(cont,len(yg))
        all_bound_secs=0.;all_refit_secs=0.;all_proxy_secs=0.
        final_z,final_h,_=a.forward(cont,xg)
        for candidate_index,idx in enumerate(candidates):
            initial=a.remove(s,idx);t=copy.deepcopy(initial);q=len(idx)
            threshold=min(.002,.001*q)
            branch_ledger=a.Ledger();states={0:copy.deepcopy(t)};branch_losses={0:a.losses(t,xg,yg)}
            tic=time.perf_counter()
            for step,ids in enumerate(batch,1):
                a.train(t,x,y,[ids],lr,a.DEFAULT,branch_ledger,'candidate_refit')
                if step in KS:
                    states[step]=copy.deepcopy(t);branch_losses[step]=a.losses(t,xg,yg)
            refit_seconds=time.perf_counter()-tic;all_refit_secs+=refit_seconds
            total_refit_work+=branch_ledger.total
            tic=time.perf_counter()
            zproxy=final_z-final_h[:,idx]@cont['p']['v'][idx,:]
            proxy_losses=logsumexp(zproxy,axis=1)-zproxy[np.arange(len(yg)),yg]
            proxy_diff=float((proxy_losses-cont_losses[42]).mean())
            all_proxy_secs+=time.perf_counter()-tic
            total_proxy_work+=proxy_cached_work(cont,len(yg),q)
            for K in KS:
                tic=time.perf_counter();rad=radii(initial,K,lr);low,high=ce_intervals(initial,rad,xg,yg)
                seconds=time.perf_counter()-tic
                if K==42:
                    all_bound_secs+=seconds;total_bound_work+=bound_work(initial,len(yg),K)
                actual=branch_losses[K]
                # Floats have a small non-directed arithmetic tolerance. No formal interval certification.
                assert np.all(actual>=low-2e-12) and np.all(actual<=high+2e-12)
                for key in KEYS:
                    assert np.all(abs(states[K]['p'][key]-initial['p'][key])<=rad[key]+2e-12)
                base=cont_losses[K]
                lower=float((low-base).mean());upper=float((high-base).mean())
                rows.append(dict(case=stem,candidate=candidate_index,removed=q,removed_indices=json.dumps(idx),
                    width=a.width(s),K=K,difference=float((actual-base).mean()),lower=lower,upper=upper,
                    interval_width=upper-lower,safe_reject=lower>threshold,competitive_threshold=threshold,
                    immediate_difference=float((branch_losses[0]-cont_losses[0]).mean()),
                    one_step_difference=float((branch_losses[1]-cont_losses[1]).mean()),
                    five_step_difference=float((branch_losses[5]-cont_losses[5]).mean()),
                    train_then_delete_difference=proxy_diff,
                    max_coordinate_radius=max(float(v.max()) for v in rad.values()),
                    bound_seconds=seconds,refit_seconds=refit_seconds,refit_work=branch_ledger.total,
                    declared_bound_work=bound_work(initial,len(yg),K),
                    minibatch_sha256=stream))
        case_rows.append(dict(case=stem,width=a.width(s),candidates=len(candidates),updates=42,
            continuation_seconds=continuation_seconds,continuation_work=continuation_ledger.total,
            candidates_refit_seconds=all_refit_secs,candidates_refit_work=total_refit_work,
            all_K42_bound_seconds=all_bound_secs,all_K42_bound_work=total_bound_work,
            cached_proxy_scoring_seconds=all_proxy_secs,cached_proxy_work_including_shared_forward=total_proxy_work))
    with (OUT/'finite_refit_rows.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    endpoint=[r for r in rows if r['K']==42]
    summary=dict(scope='Retrospective development snapshots; fit and structure data only; no official test access.',
        protocol_sha256=protocol_hash,cases=case_rows,candidates=len(endpoint),K=42,
        row_checks=len(rows),per_example_interval_checks=len(rows)*len(yg),safe_rejections=sum(r['safe_reject'] for r in endpoint),
        median_interval_width=float(np.median([r['interval_width'] for r in endpoint])),
        min_interval_width=min(r['interval_width'] for r in endpoint),
        predictors={key:summary_pred(endpoint,key) for key in ('immediate_difference','one_step_difference','five_step_difference','train_then_delete_difference')},
        sha256={str(p.relative_to(PROJECT)):sha(p) for p in read_files},
        copied_learner_sha256=sha(ROOT/'code'/'reference_adaptive.py'),
        script_sha256=sha(Path(__file__)),elapsed_seconds=time.perf_counter()-t0,
        peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        numerics='Bounds are proved in real arithmetic. Float comparisons with 2e-12 tolerance are checks, not directed-rounding certificates.')
    (OUT/'finite_refit_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':run()
