"""Price every Round 25 original issue, including the three possible threshold cells."""
from collections import defaultdict
from itertools import combinations
import csv
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/'results'
STRATA=(('band',2),('band',1),('threshold',2),('stationary',2))
SEEDS=tuple(range(92500,92524))
WINDOWS=dict(full=(24,216),stable=(24,56),changed=(56,216),early_changed=(56,72),post_early=(72,216),late=(120,216))
ORDER=('domain_direct','direct','domain_staged','domain_pair','band','staged','bank','global','fixed_pair','fixed_stump','guarded','unguarded','immediate','root','base','pooled','rolling','truth')
LABELS=dict(direct='Original direct',staged='Original staged',bank='Bare bank',global_='Global refit',fixed_pair='Original immediate pair',fixed_stump='Immediate fixed stump',
            guarded='Prior guarded tree',unguarded='Prior unguarded tree',immediate='Prior immediate tree',root='Prior refitted root',base='Constant calendar',
            pooled='Pooled A rate',rolling='Four-release A rate',truth='Generating law')
LABELS['global']=LABELS.pop('global_')
LABELS.update(domain_direct='Certified direct',domain_staged='Certified staged',domain_pair='Certified immediate pair',band='Informed immediate band')
METRICS=('a_loss','zero_loss','one_loss','expected_a_loss','expected_zero_loss','expected_one_loss','joint_loss','expected_joint_loss',
         'mean_loss','brier','expected_brier','binned_absolute_error','true_binned_absolute_error','absolute_probability_error')
BLOCK=('a_loss','zero_loss','one_loss','expected_a_loss','joint_loss','sum_predicted','sum_true','brier_sum')
BIN_EDGES=np.arange(1,10)/10


def rows(path):
    with (gzip.open if path.suffix=='.gz' else open)(path,'rt',newline='') as f:yield from csv.DictReader(f)


def write(path, data):
    it=iter(data);first=next(it)
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(first));writer.writeheader();writer.writerow(first);writer.writerows(it)


def estimate(x):
    v=np.asarray(x,float);assert v.shape==(24,) and np.isfinite(v).all()
    m=v.mean();ci=1.96*v.std(ddof=1)/np.sqrt(len(v))
    return dict(seeds=len(v),mean=float(m),low=float(m-ci),high=float(m+ci),wins=int((v>1e-8).sum()),
                ties=int((abs(v)<=1e-8).sum()),losses=int((v< -1e-8).sum()))


def writerow(handle,fields):
    row=csv.DictWriter(handle,fieldnames=list(fields));row.writeheader();return row


def bins(a,y,theta):
    bucket=np.searchsorted(BIN_EDGES,a,side='right')
    return tuple(np.bincount(bucket,weights=weights,minlength=10) for weights in (None,a,y,theta))


def summarize():
    man=json.loads((OUT/'controlled.json').read_text());modes=man['policies'];assert set(modes)==set(ORDER)
    summaries=[];cells=[]
    with gzip.open(OUT/'block_scores.csv.gz','wt',newline='') as bf,gzip.open(OUT/'calibration_bins.csv.gz','wt',newline='') as cf:
        bwrite=cwrite=None
        for law,delay in STRATA:
            zpath=OUT/f'{law}_d{delay}.npz'
            with np.load(zpath) as z:
                for seed in SEEDS:
                    get=lambda name:z[f'seed_{seed}_'+name]
                    y=get('labels')[24:,:,0].astype(bool);state=y.astype(int)+2*get('labels')[24:,:,1].astype(int)
                    theta=get('true_a')[24:];joint_truth=get('true_probabilities')[24:]
                    held=get('assessment_mask')[24:].astype(bool);mask=get('feature_masks')[24:];fb=get('released_labels')[24:]
                    assert np.array_equal(held,fb[:,:,0]<0) and np.all(fb[:,:,1]<0) and get('native_valid').all()
                    assert np.array_equal(get('bank_a'),get('a_probabilities')[modes.index('bank')])
                    ap=get('a_probabilities')[:,24:];joint=get('probabilities')[:,24:]
                    assert np.all((ap>0)&(ap<1)) and np.allclose(ap,joint[...,1]+joint[...,3],rtol=0,atol=4e-15)
                    strata=dict(law=law,delay=delay,seed=seed)
                    for mi,mode in enumerate(modes):
                        a=ap[mi];one=-np.log(a);zero=-np.log1p(-a)
                        score0=(~y)*zero;score1=y*one;e0=(1-theta)*zero;e1=theta*one;jn=-np.log(joint[mi])
                        terms=dict(zero_loss=score0,one_loss=score1,a_loss=score0+score1,expected_zero_loss=e0,expected_one_loss=e1,
                                   expected_a_loss=e0+e1,joint_loss=np.take_along_axis(jn,state[...,None],axis=-1)[...,0],
                                   expected_joint_loss=(jn*joint_truth).sum(axis=-1),sum_predicted=a,sum_true=theta,brier_sum=(a-y)**2,
                                   expected_brier_sum=(a-theta)**2+theta*(1-theta),sum_abs_true=np.abs(a-theta))
                        for frame,sel in [('held',held),('all',np.ones_like(held)),('released_a',~held)]:
                            block={k:(v*sel).sum(1) for k,v in terms.items()};n_by=sel.sum(1);busy=(sel&y).sum(1)
                            if frame=='held':
                                for j in range(192):
                                    r=dict(**strata,policy=mode,issue=j+24,n=int(n_by[j]),busy=int(busy[j]),quiet=int(n_by[j]-busy[j]),
                                           **{k:float(block[k][j]) for k in BLOCK})
                                    if bwrite is None:bwrite=writerow(bf,r)
                                    bwrite.writerow(r)
                            for win,(start,stop) in WINDOWS.items():
                                window=slice(start-24,stop-24);take=sel[window];n=int(n_by[window].sum());assert n
                                v={k:float(vv[window].sum()) for k,vv in block.items()}
                                bs=bins(a[window][take],y[window][take],theta[window][take])
                                nn,pp,yy,tt=bs
                                key=dict(**strata,policy=mode,frame=frame,window=win)
                                predictions=v['sum_predicted']/n;obs=float(yy.sum())/n;gen=v['sum_true']/n
                                summaries.append(dict(**key,n=n,busy=int(yy.sum()),quiet=n-int(yy.sum()),**v,
                                    mean_loss=v['a_loss']/n,brier=v['brier_sum']/n,expected_brier=v['expected_brier_sum']/n,
                                    mean_prediction=predictions,observed_rate=obs,generating_rate=gen,signed_calibration=obs-predictions,
                                    binned_absolute_error=float(np.abs(yy-pp).sum())/n,true_binned_absolute_error=float(np.abs(tt-pp).sum())/n,
                                    absolute_probability_error=v['sum_abs_true']/n))
                                if frame=='held':
                                    for b,den in enumerate(nn):
                                        r=dict(**key,bin=b,lower=b/10,upper=(b+1)/10,n=int(den),ones=int(yy[b]),
                                               predicted_sum=pp[b],generating_sum=tt[b],mean_prediction=pp[b]/den if den else None,
                                               observed_rate=yy[b]/den if den else None,generating_rate=tt[b]/den if den else None)
                                        if cwrite is None:cwrite=writerow(cf,r)
                                        cwrite.writerow(r)
                                if frame=='held' and win in ('changed','late'):
                                    for xb in (0,1):
                                        for zb in (0,1):
                                            if (xb,zb)==(0,1):
                                                assert not np.any(((mask[window]&1)==0)&(((mask[window]>>1)&1)==1))
                                                continue
                                            ix=take&((mask[window]&1)==xb)&(((mask[window]>>1)&1)==zb)
                                            count=int(ix.sum());assert count
                                            cells.append(dict(**key,x=xb,z=zb,n=count,busy=int(y[window][ix].sum()),
                                                predicted_sum=float(a[window][ix].sum()),true_sum=float(theta[window][ix].sum()),
                                                a_loss=float(terms['a_loss'][window][ix].sum())))
    write(OUT/'seed_scores.csv',summaries);write(OUT/'cell_calibration.csv',cells)
    return summaries


def intervals(summaries):
    records={(r['law'],r['delay'],r['policy'],r['frame'],r['window'],r['seed']):r for r in summaries}
    pairs=[]
    for l,d in STRATA:
        for frame in ('held','all','released_a'):
            for win in WINDOWS:
                by={m:np.array([[records[l,d,m,frame,win,s][metric] for metric in METRICS] for s in SEEDS]) for m in ORDER}
                for m,ref in combinations(ORDER,2):
                    diff=by[ref]-by[m]
                    for j,metric in enumerate(METRICS):
                        pairs.append(dict(law=l,delay=d,frame=frame,window=win,policy=m,reference=ref,metric=metric,**estimate(diff[:,j])))
    write(OUT/'paired_intervals.csv',pairs)


if __name__=='__main__':intervals(summarize())
