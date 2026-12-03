"""Reconcile masked-versus-latent outcomes, same-hour completion bounds and factorial effects."""
import csv
from collections import defaultdict
import gzip
import hashlib
from itertools import product
import json

import numpy as np

from analysis_common import *
from scores import coarsened_loss, losses

STATES=np.array([[0,0],[1,0],[0,1],[1,1]],dtype=np.int8)
MASK_NAMES=('neither','north_only','south_only','both')
LIVE=('oo','oc','co','cc')


def state_scores(prob):
    conditional=prob[...,1:3]/prob[...,1:3].sum(axis=-1,keepdims=True)
    score=np.zeros_like(prob);score[...,1:3]=-np.log(conditional)
    ns=marginals(prob)
    m=np.stack([-np.log(np.where(bits,ns,1-ns)).mean(axis=-1) for bits in STATES],axis=-1)
    return {'joint':-np.log(prob),'conditional':score,'marginal':m}


def action_state_values(directed,busy):
    n=len(directed)
    values=np.zeros((n,64,4),dtype=np.int8)
    direction=directed%2
    ok=np.stack((np.zeros_like(direction),direction==0,direction==1,np.full_like(direction,busy)),axis=-1)
    values[np.arange(n)[:,None],directed//2]=ok
    return values


def compatible(readings):
    return ((readings[...,None,:]<0)|(readings[...,None,:]==STATES)).all(axis=-1)


def mechanism_support(seed,scenario,visible,support):
    result=support.copy()
    if scenario!='hidden_south':return result
    # In the middle band this deterministic mask releases South iff latent South is busy.
    for t in range(192):
        for hour in np.flatnonzero(~visible[t,:,1]):
            token=f'R20-mask|{seed}|{24+t}|{hour}'.encode()
            u=int.from_bytes(hashlib.sha256(token).digest()[:8],'big')
            if 2**61<=u<7*2**61:result[t,hour]&=(STATES[:,1]==0)
    return result


def budget_bounds(rows,law,scenario,seed,probs,theta,state,read,mask,assign,success,expected):
    support=compatible(read);known=mechanism_support(seed,scenario,mask,support)
    assert np.take_along_axis(known,state[...,None],axis=-1).all()
    a,b=MODES.index('oo'),MODES.index('cc')
    for ci,d in enumerate(CLOCKS):
        aa,bb=state_scores(probs[ci,a]),state_scores(probs[ci,b])
        deltas={k:aa[k]-bb[k] for k in aa}
        for j,name in enumerate(SCHEDULES):
            deltas[name+'_hits']=action_state_values(assign[ci,a,j],j==2)-action_state_values(assign[ci,b,j],j==2)
        for metric,diff in deltas.items():
            realized=np.take_along_axis(diff,state[...,None],axis=-1)[...,0]
            risk=(diff*theta).sum(axis=-1)
            for sname,sup in [('released_bits',support),('known_mask_rule',known)]:
                low=np.where(sup,diff,np.inf).min(axis=-1);hi=np.where(sup,diff,-np.inf).max(axis=-1)
                assert np.all((realized>=low-1e-13)&(realized<=hi+1e-13))
                if scenario=='complete':assert np.array_equal(low,realized) and np.array_equal(hi,realized)
                for w,(lo,end) in WINDOWS.items():
                    sl=slice(lo-24,end-24);actual=float(realized[sl].sum());prob=float(risk[sl].sum())
                    if metric.endswith('_hits'):
                        j=SCHEDULES.index(metric[:-5]);assert actual==int(success[ci,a,j,sl].sum())-int(success[ci,b,j,sl].sum())
                        assert abs(prob-(expected[ci,a,j,sl].sum()-expected[ci,b,j,sl].sum()))<1e-9
                    rows.append(dict(law=law,scenario=scenario,seed=seed,delay=d,window=w,metric=metric,support=sname,
                        low=float(low[sl].sum()),latent=actual,high=float(hi[sl].sum()),expected=prob,ambiguous_hours=int((sup[sl].sum(axis=-1)>1).sum())))


def main():
    bounds=[];strata=0;scores={};seen={}
    with gzip.open(OUT/'mask_strata.csv.gz','wt',newline='') as out,np.load(OUT/'issued_schedules.npz') as picks:
        writer=None
        for law,scenario in product(LAWS,SCENARIOS):
            with np.load(OUT/f'{law}_{scenario}.npz') as f:
                for seed in SEEDS:
                    get=lambda k:f[f'seed_{seed}_{k}'][24:]
                    pr=f[f'seed_{seed}_probabilities'][:,:,24:];theta,y,state,read,visible,native=(get(k) for k in ('true_probabilities','labels','label_states','released_labels','visible_mask','native_valid'))
                    assert native.all() and np.array_equal(np.where(visible,y.astype(np.int8),-1),read)
                    shared=hashlib.sha256(theta.tobytes()+state.tobytes()).hexdigest();assert shared==seen.setdefault((law,seed),shared)
                    code=visible[...,0].astype(int)+2*visible[...,1].astype(int)
                    key=f'{law}_{scenario}_{seed}_';ids,hits,ex=(picks[key+k] for k in ('assignments','hits','expected_hits'))
                    budget_bounds(bounds,law,scenario,seed,pr,theta,state,read,visible,ids,hits,ex)
                    ll,_,_=losses(pr,theta,state);ll['coarsened']=coarsened_loss(pr,read,state)
                    selected_code=np.take_along_axis(np.broadcast_to(code,ids[:,:,0].shape[:-1]+(64,)),ids[:,:,0]//2,axis=-1)
                    for w,(lo,hi) in WINDOWS.items():
                        sl=slice(lo-24,hi-24)
                        for number,mask_name in enumerate(MASK_NAMES):
                            keep=code[sl]==number;n=keep.sum();freq=np.bincount(state[sl][keep],minlength=4);nzero=int((read[sl][keep]==0).sum());none=int((read[sl][keep]<0).sum())
                            sel=selected_code[:,:,sl]==number
                            totals={k:(v[:,:,sl]*keep).sum(axis=(-1,-2)) for k,v in ll.items()}
                            for ci,d in enumerate(CLOCKS):
                                for mi,m in enumerate(MODES):
                                    row=dict(law=law,scenario=scenario,seed=seed,delay=d,window=w,policy=m,mask=mask_name,hours=int(n),
                                        latent_quiet=int(freq[0]),latent_north_only=int(freq[1]),latent_south_only=int(freq[2]),latent_both=int(freq[3]),
                                        released_zeros=nzero,released_ones=int(2*n-nzero-none),withheld_bits=none,
                                        latent_withheld_ones=int((y[sl][keep]*(read[sl][keep]<0)).sum()),
                                        selected=int(sel[ci,mi].sum()),exclusive_hits=int(hits[ci,mi,0,sl][sel[ci,mi]].sum()),
                                        expected_exclusive_hits=float(ex[ci,mi,0,sl][sel[ci,mi]].sum()),
                                        **{k:float(v[ci,mi]) for k,v in totals.items()})
                                    if writer is None:writer=csv.DictWriter(out,fieldnames=list(row));writer.writeheader()
                                    writer.writerow(row);strata+=1
    write(OUT/'feedback_bounds.csv',bounds)
    for name in ('seed_scores.csv','seed_decisions.csv'):
        with (OUT/name).open() as f:
            for row in csv.DictReader(f):
                k=tuple(row[t] for t in ('law','scenario','seed','delay','window','policy'));z=scores.setdefault(k,{})
                if 'schedule' in row:
                    for t in ('hits','expected_hits'):z[row['schedule']+'_'+t]=float(row[t])
                else:
                    for t in ('joint','conditional','marginal','expected_joint','coarsened'):z[t]=float(row[t])
    factorial=[];availability=[]
    for law,d,w,scenario in product(LAWS,map(str,CLOCKS),WINDOWS,SCENARIOS):
        for m in MODES:
            vs=[scores[law,scenario,str(s),d,w,m] for s in SEEDS]
            for met in vs[0]:
                if met!='coarsened' and scenario!='complete':
                    dif=[v[met]-scores[law,'complete',str(s),d,w,m][met] for s,v in zip(SEEDS,vs)]
                    availability.append(dict(law=law,scenario=scenario,delay=d,window=w,policy=m,metric=met,**estimate(dif)))
        for met in vs[0]:
            x={m:np.array([scores[law,scenario,str(s),d,w,m][met] for s in SEEDS]) for m in LIVE}
            fit0=x['oc']-x['cc'];fit1=x['oo']-x['co'];gate0=x['co']-x['cc'];gate1=x['oo']-x['oc']
            for label,values in [('observed_rank_complete_gate',fit0),('observed_rank_observed_gate',fit1),
                        ('observed_gate_complete_rank',gate0),('observed_gate_observed_rank',gate1),
                        ('average_rank_effect',(fit0+fit1)/2),('average_gate_effect',(gate0+gate1)/2),('interaction',gate1-gate0)]:
                factorial.append(dict(law=law,scenario=scenario,delay=d,window=w,contrast=label,metric=met,**estimate(values)))
    write(OUT/'availability_comparisons.csv',availability);write(OUT/'factorial_intervals.csv',factorial)
    receipt=dict(status='PASS',stratum_rows=strata,bound_rows=len(bounds),latent_stream_hashes={f'{k[0]}_{k[1]}':v for k,v in seen.items()},
            note='Released-only bounds use direct bits. Known-mask-rule bounds also use the public hash and deterministic reporting map. No such mechanism constraint enters the fitted likelihood.',
            sha256={k:hashlib.sha256((OUT/k).read_bytes()).hexdigest() for k in ('mask_strata.csv.gz','feedback_bounds.csv','availability_comparisons.csv','factorial_intervals.csv')})
    (OUT/'mechanism_verification.json').write_text(json.dumps(receipt,indent=2)+'\n')


if __name__=='__main__':main()
