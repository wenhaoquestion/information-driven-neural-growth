"""Price the original issued marginals and the attainable risks of their served partitions."""
import argparse
import csv
from functools import lru_cache
import gzip
import hashlib
from itertools import product
import json
import math
from pathlib import Path
import statistics

import numpy as np

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent/'prototype/results'
STEMS = [('interaction',2),('interaction',1),('main_effect',2),('stationary',2)]
SEEDS = range(92400,92424)
WARM, SHIFT, STOP = 24,56,216
GRID = np.array([-1.5,-1,-.5,-.25,-.125,0,.125,.25,.5,1,1.5])
WINDOWS = {'full':slice(None),'stable':slice(0,32),'early_shift':slice(32,48),'later_shift':slice(48,None)}
PARTS = ('expected_native_gain','attainable_topology_gain','offset_fit_gain','topology_minus_fit',
         'staged_excess','direct_excess','staged_oracle_minus_planted','direct_oracle_minus_planted')


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def check(a,b,tol=1e-10):
    np.testing.assert_allclose(a,b,rtol=0,atol=tol)


def routing(mask,features):
    cell = np.zeros_like(mask,dtype=int)
    for feat in features:
        cell = cell*2 + ((mask>>feat)&1)
    return cell


def predict(b,d):
    b = np.asarray(b)
    return np.where(d==0.,b,b/(b+(1.-b)*np.exp(-d)))


def grid_loss(b,theta):
    p = predict(b[:,None],GRID)
    return -(theta[:,None]*np.log(p)+(1-theta[:,None])*np.log1p(-p))


def oracle(mask,features,cost):
    """A separate realisable grid coefficient for each leaf on this issue's design."""
    cell = routing(mask,features)
    return sum(float(cost[cell==j].sum(axis=0).min()) for j in range(2**len(features)))


def fixture():
    mask = np.array([0,2,1,3,0,3,1,2])
    b = np.array([.19,.55,.48,.61,.68,.39,.51,.76])
    t = np.array([.7,.3,.1,.85,.5,.64,.35,.77])
    def literal(b, theta, bits, features):
        chosen = None
        cells = routing(bits,features)
        for offsets in product(GRID,repeat=2**len(features)):
            p = predict(b,np.asarray(offsets)[cells])
            loss = float((-theta*np.log(p)-(1-theta)*np.log1p(-p)).sum())
            if chosen is None or loss < chosen:
                chosen = loss
        return chosen
    errors = []
    for keep in (np.ones(len(mask),bool),mask==2,np.zeros(len(mask),bool)):
        cost = grid_loss(b[keep],t[keep])
        values = []
        for features in ((),(0,),(0,1)):
            exact = oracle(mask[keep],features,cost)
            brute = literal(b[keep],t[keep],mask[keep],features)
            check(exact,brute)
            values.append(exact)
            errors.append(abs(exact-brute))
        assert values[0]+1e-12>=values[1]>=values[2]-1e-12
    return dict(designs=3,topologies=3,grid_cardinality=len(GRID),maximum_discrepancy=max(errors))


@lru_cache(maxsize=24)
def prescribed(seed):
    return np.array([[hashlib.sha256(f'R24-A|{seed}|{t}|{h}'.encode()).digest()[0]<64
                      for h in range(64)] for t in range(WARM,STOP)])


def estimate(values,n=None):
    avg = statistics.fmean(values)
    radius = 1.96*statistics.stdev(values)/math.sqrt(len(values))
    out = dict(mean=avg,interval=[avg-radius,avg+radius],wins=sum(x>1e-8 for x in values),
               ties=sum(abs(x)<=1e-8 for x in values))
    if n is not None:
        out['per_original_held_reading'] = float(sum(values)/n)
    return out


def case(source,event,registry,law,delay,seed):
    def data(k):
        v = source[f'seed_{seed}_{k}']
        assert hashlib.sha256(v.tobytes()).hexdigest()==event['array_sha256'][k]
        return v
    modes = registry['policies']
    held = prescribed(seed)
    mask = data('feature_masks')[WARM:]
    truth = data('true_a')[WARM:]
    labels = data('labels')[WARM:,:,0].astype(float)
    x,z = (((mask>>i)&1).astype(float)*2-1 for i in (0,1))
    logit = np.zeros_like(x)
    if law != 'stationary':
        logit[SHIFT-WARM:] = (.5*x+(x*z if law=='interaction' else 0))[SHIFT-WARM:]
    check(truth,1/(1+np.exp(-logit)),2e-16)
    assert np.array_equal(labels,data('a_uniforms')[WARM:]<truth)
    assert np.array_equal(held,data('assessment_mask')[WARM:])
    feedback = data('released_labels')[WARM:]
    assert np.array_equal(feedback[:,:,0],np.where(held,-1,labels)) and (feedback[:,:,1]==-1).all()
    assert event['assessed']==held.sum()
    p = data('a_probabilities')[:,WARM:]
    b = data('bank_a')[WARM:]
    assert np.array_equal(p[modes.index('bank')],b)
    axis = registry['residual_policies']
    states = event['residual_states']
    ids = data('residual_state_ids')[:,WARM:]
    losses, gains = {}, {}
    ref = p[modes.index('direct')]
    for name,probs in zip(modes,p,strict=True):
        loss1,loss0 = -np.log(probs), -np.log1p(-probs)
        e = ((truth*loss1+(1-truth)*loss0)*held).sum(axis=1)
        h0 = ((1-labels)*loss0*held).sum(axis=1)
        h1 = (labels*loss1*held).sum(axis=1)
        losses[name] = dict(expected=e,busy=h1,quiet=h0,observed=h1+h0)
        # The signed ratio is a separate way of checking the difference of absolute losses.
        high = np.log(ref/probs)
        low = np.log((1-ref)/(1-probs))
        gains[name] = dict(busy=(labels*high*held).sum(axis=1),quiet=((1-labels)*low*held).sum(axis=1),
                           expected=((truth*high+(1-truth)*low)*held).sum(axis=1))
        gains[name]['observed'] = gains[name]['busy'] + gains[name]['quiet']
    for name in modes:
        for k in gains[name]:
            check(losses[name][k]-losses['direct'][k],gains[name][k])
    rr = np.empty((len(held),len(PARTS)))
    peak_error = 0.
    for j,h in enumerate(held):
        cost = grid_loss(b[j,h],truth[j,h])
        optimum = {(0,1):oracle(mask[j,h],(0,1),cost)}
        partitions = {}
        for name in axis:
            key = int(ids[axis.index(name),j])
            assert key>=0
            features,indices = states[key]
            features = tuple(features)
            assert sorted(features)==list(features) and len(indices)==2**len(features)
            estimated = predict(b[j], GRID[indices][routing(mask[j],features)])
            original = p[modes.index(name),j]
            diff = float(np.abs(estimated-original).max())
            assert diff<1e-14
            peak_error=max(peak_error,diff)
            if name not in ('staged','direct'):
                continue
            if features not in optimum:
                optimum[features]=oracle(mask[j,h],features,cost)
            partitions[name]=features
        st,di = (optimum[partitions[m]] for m in ('staged','direct'))
        planted = optimum[0,1]
        d_oracle = st-di
        ex_s = float(losses['staged']['expected'][j])-st
        ex_d = float(losses['direct']['expected'][j])-di
        native = float(gains['staged']['expected'][j])
        assert min(ex_s,ex_d)>-1e-10 and max(st,di,planted)<losses['bank']['expected'][j]+1e-10
        if set(partitions['staged']).issubset(partitions['direct']):
            assert d_oracle>=-1e-10
        if set(partitions['direct']).issubset(partitions['staged']):
            assert d_oracle<=1e-10
        check(native,d_oracle+ex_s-ex_d)
        fit = ex_s-ex_d
        rr[j] = (native,d_oracle,fit,d_oracle-fit,ex_s,ex_d,st-planted,di-planted)
    windows = {}
    for name,w in WINDOWS.items():
        windows[name] = dict(readings=int(held[w].sum()),busy=int(labels[w][held[w]].sum()),
            partition=dict(zip(PARTS,rr[w].sum(axis=0).tolist())),
            gain={m:{k:float(v[w].sum()) for k,v in g.items()} for m,g in gains.items()},
            absolute={m:float(v['observed'][w].sum()) for m,v in losses.items()})
    return dict(seed=seed,windows=windows,max_projection_error=peak_error)


def main():
    registration = json.loads((RESULTS/'controlled.json').read_bytes())
    assert registration['seeds']==list(SEEDS) and np.array_equal(registration['grid'],GRID)
    results={}
    for law,delay in STEMS:
        name = f'{law}_d{delay}'
        desc=registration['conditions'][name]
        archive,events=(RESULTS/desc[key] for key in ('archive','events'))
        for path,group in ((archive,'ledgers'),(events,'event_ledgers')):
            assert digest(path)==registration[group][path.name]
        with np.load(archive,allow_pickle=False) as source, gzip.open(events,'rt') as f:
            rows = []
            for seed,line in zip(SEEDS,f,strict=True):
                event=json.loads(line)
                assert (event['law'],event['delay'],event['seed'])==(law,delay,seed)
                rows.append(case(source,event,registration,law,delay,seed))
        windows={}
        for w in WINDOWS:
            records=[r['windows'][w] for r in rows]
            n=sum(r['readings'] for r in records)
            windows[w] = dict(readings=n,busy=sum(r['busy'] for r in records),
                partition={k:estimate([r['partition'][k] for r in records],n) for k in PARTS},
                gains_over={m:{k:estimate([r['gain'][m][k] for r in records],n) for k in ('busy','quiet','observed','expected')}
                        for m in registration['policies']})
        results[name]=dict(archive_sha256=registration['ledgers'][archive.name],
                           events_sha256=registration['event_ledgers'][events.name],windows=windows,seeds=rows)
    return dict(registered_sha256=digest(HERE/'topology_regret_protocol.md'),fixture=fixture(),
                controlled_sha256=digest(RESULTS/'controlled.json'),strata=results)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fixture',action='store_true')
    args=parser.parse_args()
    out=fixture() if args.fixture else main()
    path=HERE/('topology_regret_fixture.json' if args.fixture else 'primary_controlled.json')
    path.write_text(json.dumps(out,separators=(',',':'),allow_nan=False)+'\n')
    print(path.name)
