"""Score original held-out A probabilities, joint forecasts and fixed-budget decisions."""
import csv
import gzip
import json
import zipfile
from collections import defaultdict
from itertools import combinations,product

import numpy as np
from analysis_common import *


def selected(values,hours):
    return np.take_along_axis(np.broadcast_to(values,hours.shape[:-1]+(64,)),hours,axis=-1)


def score_schedule(p,a,theta,m,state,held,ranks):
    ids,cutoff=decisions(a,p,ranks)
    actual_a=(state&1)!=0
    takes=[];risks=[];prices=[];audit=[]
    for j,label in enumerate(SCHEDULES):
        idx=ids[:,:,j]//2;side=ids[:,:,j]%2
        st=selected(state,idx)
        if label=='a_busy':
            obs=selected(actual_a,idx);risk=selected(m,idx);quote=selected(a,idx)
        else:
            obs=st==1+side
            risk=np.where(side,selected(theta[...,2],idx),selected(theta[...,1],idx))
            quote=np.where(side,selected(p[...,2],idx),selected(p[...,1],idx))
        takes.append(obs);risks.append(risk);prices.append(quote);audit.append(selected(held,idx))
    data=dict(assignments=ids,hits=np.stack(takes,2),expected_hits=np.stack(risks,2),
              issued_probability=np.stack(prices,2),withheld_a=np.stack(audit,2))
    ref=MODES.index('unguarded')
    same_hour=(ids[...,None,:]//2==ids[:,ref:ref+1,...,None]//2)
    exact=(ids[...,None,:]==ids[:,ref:ref+1,...,None])
    common=same_hour.any(axis=-2);reference_common=same_hour.any(axis=-1)
    details=dict(hits=data['hits'],expected_hits=data['expected_hits'],withheld_slots=data['withheld_a'],
                 withheld_hits=data['hits']&data['withheld_a'],same_assignments=exact.any(axis=-2),
                 flipped_directions=common&~exact.any(axis=-2),different_hours=~common,selected_b=ids%2)
    for field in ['hits','expected_hits']:
        v=data[field].astype(float);rv=v[:,ref:ref+1]
        switch=np.where(common,v-(same_hour*rv[...,None]).sum(axis=-2),0)
        gain=np.where(common,0,v);lost=np.where(reference_common,0,rv)
        assert np.allclose((v-rv).sum(axis=-1),(switch+gain-lost).sum(axis=-1),atol=2e-12)
        details.update({field+'_shared_switch':switch,field+'_new_hours':gain,field+'_lost_hours':lost})
    return data,details,cutoff


def loss_fields(a,p,true_a,theta,state,held):
    y=(state&1)!=0;pos=-np.log(a);neg=-np.log1p(-a)
    joint_ll=-np.log(p)
    joint=np.take_along_axis(joint_ll,np.broadcast_to(state,p.shape[:-1])[...,None],axis=-1)[...,0]
    jexp=(theta*joint_ll).sum(axis=-1)
    out={}
    for tag,mask in [('held',held),('all',np.ones_like(held))]:
        out[tag+'_positive_loss']=mask*y*pos
        out[tag+'_negative_loss']=mask*(~y)*neg
        out[tag+'_a_loss']=out[tag+'_positive_loss']+out[tag+'_negative_loss']
        out[tag+'_expected_positive_loss']=mask*true_a*pos
        out[tag+'_expected_negative_loss']=mask*(1-true_a)*neg
        out[tag+'_expected_a_loss']=out[tag+'_expected_positive_loss']+out[tag+'_expected_negative_loss']
        out[tag+'_joint_loss']=mask*joint
        out[tag+'_expected_joint_loss']=mask*jexp
    return out


def feedback_bounds(p,a,state,read,held,ids,ci,sl):
    ai,li=MODES.index('guarded'),MODES.index('unguarded')
    pa,pl=p[ci,ai,sl],p[ci,li,sl]
    aa,al=a[ci,ai,sl],a[ci,li,sl]
    y=state[sl];seen=read[sl]
    valid=[];potential=defaultdict(list)
    for st in range(4):
        first=st%2;other=st//2
        valid.append(((seen[...,0]<0)|(seen[...,0]==first))&((seen[...,1]<0)|(seen[...,1]==other)))
        potential['joint_gain'].append(np.log(pa[...,st]/pl[...,st]))
        aval=np.log(aa/al) if first else np.log((1-aa)/(1-al))
        potential['held_a_gain'].append(aval*held[sl])
        for j,s in enumerate(SCHEDULES):
            vals=[]
            for mi in (ai,li):
                choice=ids[ci,mi,j,sl];success=np.full(choice.shape,first) if j==0 else (st==1+choice%2)
                tmp=np.zeros(y.shape,dtype=np.int8)
                np.put_along_axis(tmp,choice//2,success.astype(np.int8),axis=-1)
                vals.append(tmp)
            potential[s+'_hit_gain'].append(vals[0]-vals[1])
    sup=np.stack(valid,axis=-1)
    assert np.take_along_axis(sup,y[...,None],axis=-1).all()
    for metric,states in potential.items():
        v=np.stack(states,axis=-1);lo=np.where(sup,v,np.inf).min(axis=-1).sum()
        hi=np.where(sup,v,-np.inf).max(axis=-1).sum()
        actual=np.take_along_axis(v,y[...,None],axis=-1).sum()
        assert lo-1e-9<=actual<=hi+1e-9
        yield dict(metric=metric,low=float(lo),latent=float(actual),high=float(hi))


def one(law,scenario,seed,z,ranks,out,scores,actions,bounds,blocks):
    get=lambda k:z[f'seed_{seed}_{k}']
    p=get('probabilities')[:,:,24:];a=get('a_probabilities')[:,:,24:]
    state=get('label_states')[24:].astype(int);theta=get('true_probabilities')[24:];m=get('true_a')[24:]
    held=get('assessment_mask')[24:].astype(bool);read=get('released_labels')[24:];y=(state&1)!=0
    assert np.array_equal(held,read[...,0]<0) and np.all(get('native_valid'))
    assert np.allclose(a,p[...,1]+p[...,3],atol=3e-15,rtol=0) and np.allclose(m,theta[...,1]+theta[...,3],atol=3e-15,rtol=0)
    loss=loss_fields(a,p,m,theta,state,held);data,decision,cutoff=score_schedule(p,a,theta,m,state,held,ranks)
    for k,value in data.items():
        with out.open(f'{law}_{scenario}_{seed}_{k}.npy','w',force_zip64=True) as f:np.lib.format.write_array(f,value,allow_pickle=False)
    per_block={k:v.sum(axis=-1) for k,v in loss.items()}
    for ci,d in enumerate(CLOCKS):
        for mi,mode in enumerate(MODES):
            for j in range(192):
                mask=held[j]
                blocks.writerow((law,scenario,seed,d,mode,j+24,int(mask.sum()),int((mask&y[j]).sum()),
                                 int((mask&~y[j]).sum()),*(per_block[k][ci,mi,j] for k in BLOCK_KEYS),
                                 *(decision['hits'][ci,mi,h,j].sum() for h in range(2))))
    for window,(lo,hi) in WINDOWS.items():
        sl=slice(lo-24,hi-24);hours=(hi-lo)*64;mask=held[sl];n=int(mask.sum())
        fields={k:v[:,:,sl].sum(axis=(-2,-1)) for k,v in loss.items()}
        acts={k:v[:,:,:,sl].sum(axis=(-2,-1)) for k,v in decision.items()}
        for ci,d in enumerate(CLOCKS):
            key=dict(law=law,scenario=scenario,seed=seed,delay=d,window=window)
            for rr in feedback_bounds(p,a,state,read,held,data['assignments'],ci,sl):bounds.append(dict(**key,**rr))
            for mi,mode in enumerate(MODES):
                value={k:float(v[ci,mi]) for k,v in fields.items()}
                scores.append(dict(**key,policy=mode,hours=hours,held_n=n,held_positive=int((mask&y[sl]).sum()),
                    held_negative=int((mask&~y[sl]).sum()),held_expected_positive=float((m[sl]*mask).sum()),
                    known_a=int((read[sl,...,0]>=0).sum()),known_b=int((read[sl,...,1]>=0).sum()),
                    known_pairs=int((read[sl]>=0).all(axis=-1).sum()),all_positive=int(y[sl].sum()),**value,
                    held_per_reading=value['held_a_loss']/n if n else None,
                    held_expected_per_reading=value['held_expected_a_loss']/n if n else None))
                for j,name in enumerate(SCHEDULES):
                    col={k:v[ci,mi,j].item() for k,v in acts.items()}
                    actions.append(dict(**key,policy=mode,schedule=name,slots=(hi-lo)*6,
                                        cutoff_tied_panels=int(cutoff[ci,mi,j,sl].sum()),**col))


def summarize(scores,actions):
    f=['law','scenario','seed','delay','window','policy']
    rows={tuple(r[k] for k in f):{t:r[t] for t in r if t.endswith('_loss') or t in ('held_per_reading','held_expected_per_reading')} for r in scores}
    for r in actions:
        x=rows[tuple(r[k] for k in f)];name=r['schedule']
        for k in ('hits','expected_hits'):x[name+'_'+k]=r[k]
    names=list(next(iter(rows.values())))
    order=ORDER
    pairs=list(combinations(order,2))
    dest=[];cross=[]
    def emit(z,key,one,two):
        # First preferred over second: second loss minus first loss, first utility minus second utility.
        v=np.asarray(one)-np.asarray(two)
        for j,name in enumerate(names):
            signed=v[:,j] if name.endswith('hits') else -v[:,j]
            z.append(dict(**key,metric=name,**estimate(signed)))
    def values(l,s,d,w,m):
        return [[rows[l,s,k,d,w,m][n] for n in names] for k in SEEDS]
    for l,z,d,w in product(LAWS,SCENARIOS,CLOCKS,WINDOWS):
        paths={m:values(l,z,d,w,m) for m in MODES}
        for first,second in pairs:
            emit(dest,dict(law=l,scenario=z,delay=d,window=w,policy=first,reference=second),paths[first],paths[second])
        for metric in names:
            vals={m:np.array([rows[l,z,s,d,w,m][metric] for s in SEEDS]) for m in order[:4]}
            sign=1 if metric.endswith('hits') else -1
            def effect(left,right):return sign*(vals[left]-vals[right])
            g=effect('guarded','unguarded');gn=effect('guarded_no_fallback','unguarded_no_fallback')
            f=effect('guarded','guarded_no_fallback');fn=effect('unguarded','unguarded_no_fallback')
            for label,val in [('guard_with_fallback',g),('guard_without_fallback',gn),('fallback_with_guard',f),
                              ('fallback_without_guard',fn),('interaction',g-gn)]:
                cross.append(dict(law=l,scenario=z,delay=d,window=w,contrast=label,metric=metric,**estimate(val)))
    write(OUT/'paired_intervals.csv',dest);write(OUT/'factorial_intervals.csv',cross)



BLOCK_KEYS=('held_a_loss','held_positive_loss','held_negative_loss','held_expected_a_loss','all_a_loss','all_joint_loss')

def main():
    ranks=tie_ranks();scores=[];actions=[];bounds=[]
    with zipfile.ZipFile(OUT/'issued_schedules.npz','w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as out,gzip.open(OUT/'block_scores.csv.gz','wt',newline='') as blockfile:
        blocks=csv.writer(blockfile);blocks.writerow(('law','scenario','seed','delay','policy','issue','held_n','held_positive','held_negative',*BLOCK_KEYS,'a_busy_hits','exclusive_hits'))
        for law,scenario in product(LAWS,SCENARIOS):
            with np.load(OUT/f'{law}_{scenario}.npz',allow_pickle=False) as z:
                for seed in SEEDS:one(law,scenario,seed,z,ranks,out,scores,actions,bounds,blocks)
            print('scored',law,scenario,flush=True)
    write(OUT/'seed_scores.csv',scores);write(OUT/'seed_decisions.csv',actions);write(OUT/'feedback_bounds.csv',bounds)
    summarize(scores,actions)
    (OUT/'score_counts.json').write_text(json.dumps(dict(seed_score_rows=len(scores),decision_rows=len(actions),bound_rows=len(bounds)),indent=2)+'\n')


if __name__=='__main__':main()
