"""Candidate-optimal row allocation at each original controlled panel's uniform charge."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
from time import perf_counter

import numpy as np

from row_allocation import optimal_rows, row_charges

HERE = Path(__file__).resolve().parent
DATA = HERE.parent/'prototype/results'
LAWS = ('replace','persist','reverse','pulse','weak')
CLOCKS = ('delayed','prompt')
METRICS = ('realized','truth','proposal','reference')
T23 = 2.0686576104190406


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def arr_hash(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def direct_sums(a):
    return np.fromiter((math.fsum(v) for v in a), dtype=float, count=len(a))


def offer(r,p,positive,price):
    d = (1.+price)[:,None]
    return np.clip(np.where(positive,np.maximum(r,p/d),np.minimum(r,(p+price[:,None])/d)),
                   np.minimum(r,p),np.maximum(r,p))


def allocate(r,p,target):
    """Batch all active issues along axis 0. Keep exact endpoint branches."""
    assert r.shape==p.shape and r.ndim==2 and target.shape==(len(r),)
    assert np.all((r>0)&(r<1)&(p>0)&(p<1)) and np.all(np.isfinite(target)&(target>=0))
    full = direct_sums(row_charges(r,p))
    saturated = target>=full
    active = (~saturated)&(target>0)
    out = r.copy()
    out[saturated]=p[saturated]
    a,b = r[active],p[active]
    upper = np.zeros(len(a))
    work=0
    if len(a):
        t=target[active]
        direction=b>=a
        neutral=np.where(direction,a,1-a)
        moved=np.where(direction,b,1-b)
        lower=np.zeros(len(a))
        upper=np.max((moved-neutral)/neutral,axis=1)
        for _ in range(64):
            mid=(lower+upper)*.5
            if np.all((mid==lower)|(mid==upper)):break
            candidate=offer(a,b,direction,mid)
            cost=row_charges(a,candidate).sum(axis=1)
            feasible=cost<=t
            upper=np.where(feasible,mid,upper)
            lower=np.where(feasible,lower,mid)
            work+=len(a)*a.shape[1]
        chosen=offer(a,b,direction,upper)
        # The pairwise NumPy sum above and scalar exact-sum rounding may differ by
        # one ulp. Increase the multiplier only for panels still over the limit.
        cost=direct_sums(row_charges(a,chosen))
        too_much=cost>t
        if np.any(too_much):
            safer=upper[too_much]+8*np.finfo(float).eps*np.maximum(1.,abs(upper[too_much]))
            chosen[too_much]=offer(a[too_much],b[too_much],direction[too_much],safer)
            upper[too_much]=safer
            assert np.all(direct_sums(row_charges(a,chosen))<=t)
        out[active]=chosen
    spent=direct_sums(row_charges(r,out))
    assert np.all(spent<=target+1e-14)
    return out,dict(identical=full==0, full=(full>0)&saturated, zero=(full>0)&(target==0),
                    interior=active, charge=spent, full_charge=full,
                    bisection_row_evaluations=work)


def differences(m,u):
    return np.log1p(-u)-np.log1p(-m),np.log(u)-np.log(m)


def sample_check(r,p,target,out,categories):
    count=0
    records=[]
    for name in ('identical','zero','full','interior'):
        hits=np.flatnonzero(categories[name])
        if len(hits)==0:continue
        i=int(hits[len(hits)//2])
        original,t=optimal_rows(r[i],p[i],float(target[i]))
        err=float(np.max(abs(original-out[i])))
        assert err<2e-13,(name,err)
        count+=1
        records.append(dict(type=name,index=i,max_probability_error=err,reference_multiplier=t))
    return count,records


def fixture():
    r=np.array([[.3,.7,.25,.8,.45,.11]]*5)
    p=np.array([r[0],[.54,.76,.82,.52,.45,.15],[.4,.75,.32,.72,.45,.47],
                [.86,.2,.78,.45,.45,.3],[.38,.61,.54,.71,.45,.32]])
    weights=np.array([1.,0.,1.,.37,.003])[:,None]
    uniform=r+(p-r)*weights
    t=direct_sums(row_charges(r,uniform))
    out,data=allocate(r,p,t)
    count,verified=sample_check(r,p,t,out,data)
    assert count==4
    d0,d1=differences(out,uniform)
    gain=(p*d1+(1-p)*d0).sum(axis=1)
    assert np.all(gain<1e-13) and np.any(gain<-.001)
    # A direct 2D grid on the interpolation weights gives an independent optimality check.
    base=np.array([.25,.65])
    alt=np.array([.8,.3])
    budget=.32
    opt,_=allocate(base[None,:],alt[None,:],np.array([budget]))
    grid=np.linspace(0.,1.,501)[:,None]
    trial=base+(alt-base)*grid
    objectives=-alt*np.log(trial)-(1-alt)*np.log1p(-trial)
    charges=row_charges(base,trial)
    feasible=charges[:,0,None]+charges[:,1]<=budget
    brute=float(np.min((objectives[:,0,None]+objectives[:,1])[feasible]))
    optimum=float(np.sum(-alt*np.log(opt)-(1-alt)*np.log1p(-opt)))
    assert optimum<=brute+2e-14 and brute-optimum<.003
    return dict(scope="Five deterministic panels with no experimental ledgers or outcomes.",
                limits=t.tolist(), charges=data['charge'].tolist(),reference_checks=verified,
                proposal_expected_excess=gain.tolist(), max_charge_error=float(abs(data['charge']-t).max()),
                independent_2d_grid=dict(points=501**2,feasible=int(feasible.sum()),
                                         best_grid_objective=brute,batched_continuous_objective=optimum))


def summary(values):
    a=np.array(values,dtype=float)
    mean=float(a.mean())
    assert len(a)==24
    half=T23*float(a.std(ddof=1))/math.sqrt(len(a))
    return dict(mean=mean,paired_t95=[mean-half,mean+half],lower_loss_seeds=int((a < -1e-9).sum()),
                equal_seeds=int((abs(a)<=1e-9).sum()),higher_loss_seeds=int((a>1e-9).sum()))


def one(a,manifest,meta,samples):
    ids=manifest['policies']
    pi=manifest['protected_policies'].index('protected')
    fields={}
    for name in ('probabilities','labels','valid','true_probabilities','issue_reservations'):
        x=a[f"seed_{meta['seed']}_{name}"]
        assert arr_hash(x)==meta['array_sha256'][name],(meta['seed'],name)
        fields[name]=x
    start,end=manifest['phase_ranges']['all']
    pr=fields['probabilities'][:,:,start:end,:]
    y=fields['labels'][start:end]
    true=fields['true_probabilities'][start:end]
    assert y.shape==true.shape==(192,64) and fields['valid'][start:end].all()
    results={}
    for c,clock in enumerate(CLOCKS):
        r,p,u=[pr[c,ids.index(k)] for k in ('reference','proposal','protected')]
        booked=fields['issue_reservations'][c,pi,start:end]
        charge=direct_sums(row_charges(r,u))
        uniform_charge_error=float(np.max(abs(charge-booked)))
        assert uniform_charge_error<4e-13
        begin=perf_counter()
        m,data=allocate(r,p,charge)
        elapsed=perf_counter()-begin
        n,checks=sample_check(r,p,charge,m,data) if samples else (0,[])
        d0,d1=differences(m,u)
        seed_values={k:v*d1+(1-v)*d0 for k,v in zip(METRICS,(y,true,p,r),strict=True)}
        # Verify candidate-assumed expected loss weakly improves on the common feasible uniform.
        assert np.max(seed_values['proposal'].sum(axis=1))<2e-11
        diff = p!=r
        retained = m==r
        scores={k:math.fsum(v.ravel()) for k,v in seed_values.items()}
        ranges=manifest['phase_ranges']
        sub={w:{k:math.fsum(v[lo-start:hi-start].ravel()) for k,v in seed_values.items()}
             for w,(lo,hi) in ranges.items() if w in ('stable','changed','pulse','late')}
        results[clock]=dict(scores=scores,phase_scores=sub,indices=dict(
            panels=len(r),rows=r.size, retained=int(retained.sum()),uniform_retained=int((u==r).sum()),
            divergent_rows=int(diff.sum()), retained_among_divergent=int((retained&diff).sum()),
            fixed_identical_rows=int((~diff).sum()), materially_changed_vs_uniform=int((abs(m-u)>1e-12).sum()),
            bisection_row_evaluations=data['bisection_row_evaluations'],
            **{k:int(data[k].sum()) for k in ('identical','full','zero','interior')}),
            worst_charge_error=float(abs(data['charge']-charge).max()),largest_excess_charge=float(max(0.,(data['charge']-charge).max())),
            uniform_charge_error=uniform_charge_error, allocation_seconds=elapsed,
            forecast_sha256=arr_hash(m.astype('>f8')),original_charge_sum=math.fsum(charge),reference_checks=checks)
    return results


def main():
    manifest=DATA/'controlled.json';completion=DATA/'runtime.json'
    if not manifest.exists() or not completion.exists():
        raise SystemExit('Awaiting completed sealed controlled manifest and runtime receipt.')
    m=json.loads(manifest.read_bytes());receipt=json.loads(completion.read_bytes())
    assert receipt['exit_code']==0 and receipt['controlled_sha256']==sha(manifest) and receipt['streams']==120
    assert receipt['freeze_sha256']==m['freeze_sha256']==sha(DATA.parent/'freeze.json')
    assert m['delays']==[2,1] and m['laws']==list(LAWS) and m['seeds']==list(range(91800,91824))
    inputs={f:sha(g) for f,g in [('controlled.json',manifest),('runtime.json',completion),
                                 ('freeze.json',DATA.parent/'freeze.json'),('row_allocation.py',HERE/'row_allocation.py'),
                                 ('row_allocation_controlled.py',Path(__file__)),('row_allocation_protocol.md',HERE/'row_allocation_protocol.md')]}
    results={}
    for law in LAWS:
        block=m['conditions'][law]
        path=DATA/block['archive']
        assert sha(path)==m['ledgers'][path.name]
        inputs[path.name]=m['ledgers'][path.name]
        seeds={}
        with np.load(path,allow_pickle=False) as a:
            for j,meta in enumerate(block['seeds']):
                assert meta['seed']==91800+j
                seeds[meta['seed']]=one(a,m,meta,j in (0,11,23))
        aggregate={}
        for c in CLOCKS:
            ss=[v[c] for v in seeds.values()]
            idx=Counter()
            for s in ss: idx.update(s['indices'])
            aggregate[c]=dict(scores={k:summary([x['scores'][k] for x in ss]) for k in METRICS},
                              phases={w:{k:summary([x['phase_scores'][w][k] for x in ss]) for k in METRICS}
                                      for w in ss[0]['phase_scores']},indices=idx,
                              proportion_retain_reference=idx['retained']/idx['rows'],
                              proportion_retain_among_divergent=idx['retained_among_divergent']/idx['divergent_rows'] if idx['divergent_rows'] else None,
                              allocation_seconds=sum(x['allocation_seconds'] for x in ss),
                              maximum_charge_discrepancy=max(x['worst_charge_error'] for x in ss),
                              maximum_excess_charge=max(x['largest_excess_charge'] for x in ss),
                              maximum_original_uniform_charge_discrepancy=max(x['uniform_charge_error'] for x in ss))
        results[law]=dict(paired_seeds=seeds,aggregate=aggregate)
        print(law,{c:round(aggregate[c]['scores']['truth']['mean'],4) for c in CLOCKS},flush=True)
    value=dict(scope="Matched original uniform primary panel charges, no alternative capital or deployment.",
               sign="row allocation loss minus uniform loss; negative favors row allocation",
               inputs=inputs,results=results)
    (HERE/'row_allocation_controlled.json').write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fixture',action='store_true')
    if parser.parse_args().fixture:
        v=fixture()
        (HERE/'row_allocation_controlled.fixture.json').write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')
        print(v)
    else:
        main()
