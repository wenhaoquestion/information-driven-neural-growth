"""Audit the mask-specific exports and sharp bounds by substituting each possible latent state."""
import csv
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np

from analysis_common import CLOCKS,HERE,LAWS,MODES,OUT,SCENARIOS,SCHEDULES,SEEDS,WINDOWS,estimate


def group_rows(file,cols):
    with file.open() as f:return {tuple(r[k] for k in cols):r for r in csv.DictReader(f)}


def main():
    err=0.;checked=0
    def close(a,b,eps=2e-8):
        nonlocal err,checked
        diff=abs(float(a)-float(b));err=max(err,diff);checked+=1
        assert diff<=eps,(a,b,diff)
    bounds=group_rows(OUT/'feedback_bounds.csv',('law','scenario','seed','delay','window','metric','support'))
    scores=group_rows(OUT/'seed_scores.csv',('law','scenario','seed','delay','window','policy'))
    hits=group_rows(OUT/'seed_decisions.csv',('law','scenario','seed','delay','window','policy','schedule'))
    # Independent sums must reconcile masked strips to the common latent scores, utilities and actual releases.
    agg=defaultdict(lambda:defaultdict(float));strata=0
    with gzip.open(OUT/'mask_strata.csv.gz','rt') as f:
        for r in csv.DictReader(f):
            k=tuple(r[c] for c in ('law','scenario','seed','delay','window','policy'));strata+=1
            for col in ('hours','joint','expected_joint','conditional','marginal','coarsened','selected','exclusive_hits','expected_exclusive_hits','released_zeros','released_ones','withheld_bits'):
                agg[k][col]+=float(r[col])
            close(sum(int(r[c]) for c in ('latent_quiet','latent_north_only','latent_south_only','latent_both')),r['hours'])
            close(int(r['released_zeros'])+int(r['released_ones'])+int(r['withheld_bits']),2*int(r['hours']))
    for k,row in agg.items():
        for col in ('hours','joint','expected_joint','conditional','marginal','coarsened'):close(row[col],scores[k][col])
        for a,b in [('selected','slots'),('exclusive_hits','hits'),('expected_exclusive_hits','expected_hits')]:close(row[a],hits[(*k,'exclusive')][b])
    observed=0
    with np.load(OUT/'issued_schedules.npz') as schedules:
        for law in LAWS:
            for scenario in SCENARIOS:
                with np.load(OUT/f'{law}_{scenario}.npz') as f:
                    for seed in SEEDS:
                        get=lambda name:f[f'seed_{seed}_{name}']
                        actual=get('label_states')[24:];read=get('released_labels')[24:];theta=get('true_probabilities')[24:]
                        p=get('probabilities')[:,[6,3],24:]
                        choice=schedules[f'{law}_{scenario}_{seed}_assignments'][:,[6,3]]
                        stop=None
                        if scenario=='hidden_south':
                            hh=[int.from_bytes(hashlib.sha256(f'R20-mask|{seed}|{t}|{i}'.encode()).digest()[:8],'big') for t in range(24,216) for i in range(64)]
                            u=np.array(hh,dtype=np.uint64).reshape(actual.shape);stop=np.stack((u<2**61,u<7*2**61))
                        state_ok=[];rule_ok=[];diffs=defaultdict(list)
                        for z in range(4):
                            n=z in (1,3);s=z in (2,3);ok=((read[...,0]<0)|(read[...,0]==n))&((read[...,1]<0)|(read[...,1]==s));state_ok.append(ok)
                            rule_ok.append(ok if stop is None else ok&((read[...,1]>=0)==stop[int(s)]))
                            jointly=-np.log(p[...,z]);diffs['joint'].append(jointly[:,0]-jointly[:,1])
                            cond=jointly+np.log(p[...,1]+p[...,2]) if n!=s else np.zeros_like(jointly)
                            diffs['conditional'].append(cond[:,0]-cond[:,1])
                            marg=(-np.log((p[...,1]+p[...,3]) if n else (p[...,0]+p[...,2]))-np.log((p[...,2]+p[...,3]) if s else (p[...,0]+p[...,1])))/2
                            diffs['marginal'].append(marg[:,0]-marg[:,1])
                            for j,which in enumerate(SCHEDULES):
                                directed=choice[:,:,j];succ=np.where(directed%2==0,n,s) if which=='busy' else np.where(directed%2==0,n and not s,s and not n)
                                vals=np.zeros((2,2,192,64),np.int8)
                                np.put_along_axis(vals,directed//2,succ.astype(np.int8),axis=-1)
                                diffs[which+'_hits'].append(vals[:,0]-vals[:,1])
                        for lab,sup in [('released_bits',state_ok),('known_mask_rule',rule_ok)]:
                            feasible=np.stack(sup,axis=-1);ambiguity=feasible.sum(axis=-1)>1
                            assert np.take_along_axis(feasible,actual[...,None],axis=-1).all()
                            for met,values in diffs.items():
                                v=np.stack(values,axis=-1);mn=np.where(feasible,v,np.inf).min(axis=-1);mx=np.where(feasible,v,-np.inf).max(axis=-1)
                                latent=np.take_along_axis(v,np.broadcast_to(actual,(2,*actual.shape))[...,None],axis=-1)[...,0]
                                exp=(v*theta).sum(axis=-1)
                                for ci,d in enumerate(CLOCKS):
                                    for w,(lo,hi) in WINDOWS.items():
                                        sl=slice(lo-24,hi-24);r=bounds.pop((law,scenario,str(seed),str(d),w,met,lab))
                                        for k,a in [('low',mn),('high',mx),('latent',latent),('expected',exp)]:close(r[k],a[ci,sl].sum())
                                        close(r['ambiguous_hours'],ambiguity[sl].sum());observed+=1
    assert not bounds
    def utility(law,z,seed,d,w,m,metric):
        key=(law,z,str(seed),d,w,m)
        if metric.endswith('hits'):
            schedule=next(v for v in SCHEDULES if metric.startswith(v+'_'));return float(hits[(*key,schedule)]['expected_hits' if 'expected' in metric else 'hits'])
        return float(scores[key][metric])
    counts={}
    for src in ('availability_comparisons','factorial_intervals'):
        total=0
        with (OUT/(src+'.csv')).open() as doc:
            for row in csv.DictReader(doc):
                l,z,d,w,met=(row[k] for k in ('law','scenario','delay','window','metric'))
                def values(m,mask=z):return np.array([utility(l,mask,s,d,w,m,met) for s in SEEDS])
                if src=='availability_comparisons':v=values(row['policy'])-values(row['policy'],'complete')
                else:
                    oo,cc,oc,co=(values(m) for m in ('oo','cc','oc','co'))
                    v={'observed_rank_complete_gate':oc-cc,'observed_rank_observed_gate':oo-co,'observed_gate_complete_rank':co-cc,
                       'observed_gate_observed_rank':oo-oc,'average_rank_effect':(oo+oc-cc-co)/2,'average_gate_effect':(oo+co-oc-cc)/2,'interaction':oo-oc-co+cc}[row['contrast']]
                for k,vv in estimate(v).items():close(row[k],vv)
                total+=1
        counts[src]=total
    r=dict(status='PASS',compared_values=checked,mask_strata=strata,sharp_bound_rows=observed,paired_intervals=counts,
           max_abs_error=err,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (OUT/'mechanism_audit.json').write_text(json.dumps(r,indent=2)+'\n')


if __name__=='__main__':main()
