"""Retrospective R17 protection of the issued fixed fitted forecast, with no model refit."""
from collections import defaultdict
import csv
import gzip
import hashlib
from itertools import groupby
import json
import math
from pathlib import Path
from time import perf_counter

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent/'evaluation'
BUDGET = .05*1488
CLOCKS = {'delayed':2,'prompt':1}
ARMS = ('reference','uncapped','half','protected')


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def mix(r,p,lam):
    return np.add(r, np.multiply(np.float64(lam), np.subtract(p,r)))


def loss(p,y):
    return np.where(y == 1, -np.log(p), -np.log1p(-p))


def regret(r,m):
    # Actual binary64 issued m is compared with r under either possible label.
    delta = m-r
    return -np.log1p(-delta/(1-r)), -np.log1p(delta/r)


def select(r,p,allowance):
    """Rank grouped forecast pairs before receiving any labels or visibility mask."""
    cells,n = np.unique(np.column_stack((r,p)), axis=0, return_counts=True)
    reference, proposal = cells.T
    calls = 0
    def charge(x):
        nonlocal calls
        calls += 1
        w0,w1 = regret(reference,mix(reference,proposal,x))
        return math.fsum(n * np.maximum(w0,w1))
    max_charge = charge(1.)
    if max_charge <= allowance:
        return 1., max_charge, max_charge, len(n), calls
    lo, hi = 0., 1.
    while True:
        middle = (lo+hi)*.5
        if middle == lo or middle == hi:
            break
        if charge(middle) <= allowance:
            lo = middle
        else:
            hi = middle
    reserved = charge(lo)
    assert reserved<=allowance<charge(hi)
    return lo, reserved, max_charge, len(n), calls


def evaluate(r,p,y):
    ok = y>=0
    d0,d1 = regret(r,p)
    known = math.fsum(np.where(y[ok],d1[ok],d0[ok]))
    low = math.fsum(np.minimum(d0,d1)[~ok])
    high = math.fsum(np.maximum(d0,d1)[~ok])
    return dict(known_loss=math.fsum(loss(p[ok],y[ok])), known_excess=known, known_gain=-known,
                lower_excess=known+low, upper_excess=known+high, pessimistic_gain=-known-high,
                unresolved_charge=high, issued=len(y),valid=int(ok.sum()),missing=int((~ok).sum()))


def simulate(panels, delay, budget):
    capital = budget
    past_gain = []
    open_reserves = {}
    months, events = [], []
    policy = defaultdict(list)
    costs = defaultdict(float)
    footprint = []
    def snapshot(kind, event_index, panel_index):
        escrow = math.fsum(u[0] for u in open_reserves.values())
        available = capital-escrow
        assert available >= -1e-10
        events.append(dict(kind=kind,event_index=event_index,panel=panel_index,
                           capital=capital,pending_charge=escrow,free_capital=available,
                           worst_prefix_excess=budget-available))
    def release(t,at):
        nonlocal capital
        reservation, forecasts = open_reserves.pop(t)
        issue,r,p,y = panels[t]
        scores = {a:evaluate(r,f,y) for a,f in forecasts.items()}
        v = scores['protected']
        assert v['upper_excess']<=reservation+1e-10
        past_gain.append(v['pessimistic_gain'])
        capital = math.fsum([budget,*past_gain])
        months[t].update(release_index=at,released_terminal=at>=len(panels),
                         realized=scores,capital_after_release=capital)
        for a,b in scores.items(): policy[a].append(b)
        snapshot('release',at,t)
    for t,(stamp,r,p,y) in enumerate(panels):
        if t>=delay:
            release(t-delay,t)
        escrow = math.fsum(v[0] for v in open_reserves.values())
        free = capital-escrow
        tic = perf_counter()
        lam,w,full,groups,calls = select(r,p,free/2)
        m = mix(r,p,lam)
        runtime=perf_counter()-tic
        different = int(np.sum(r!=p))
        charged = np.maximum(*regret(r,m))
        assert abs(math.fsum(charged)-w) < 1.e-10
        months.append(dict(month=stamp,block=24+t,**{'lambda':lam},lambda_hex=lam.hex(),
                           different_raw_probabilities=different, changed_issued_vs_reference=int((r!=m).sum()),
                           candidate_weighted_exposure=len(r)*lam, reservation=w, uncapped_worst=full,
                           free_before=free, allowance=free/2, grouped_pairs=groups, charge_calls=calls,
                           charge_group_evaluations=groups*calls, grouped_core_seconds=runtime,
                           probability_digest=hashlib.sha256(m.astype('>f8').tobytes()).hexdigest()))
        open_reserves[t] = w,dict(reference=r, uncapped=p, half=mix(r,p,.5), protected=m)
        footprint.append(sum(v[1]['protected'].nbytes for v in open_reserves.values()))
        costs['group_evaluations']+=groups*calls
        costs['dense_equivalent_row_evaluations']+=len(r)*calls
        costs['charge_calls']+=calls
        costs['grouped_search_and_mix_seconds']+=runtime
        snapshot('issue',t,t)
    for at in range(len(panels),len(panels)+delay):
        release(at-delay,at)
    assert not open_reserves
    sums={a:{k:math.fsum(row[k] for row in values) for k in values[0]} for a,values in policy.items()}
    weights=[m['lambda'] for m in months]
    worst=max(events,key=lambda x:x['worst_prefix_excess'])
    return dict(months=months,events=events,policy_totals=sums,
                initial_capital=budget,final_capital=capital,minimum_free_capital=min(x['free_capital'] for x in events),
                maximum_prequential_liability=max(0.,worst['worst_prefix_excess']),maximum_liability_event=worst,
                maximum_outstanding_reservation=max(e['pending_charge'] for e in events),
                mean_month_lambda=math.fsum(weights)/len(weights),
                issued_row_weighted_mean_lambda=math.fsum(m['candidate_weighted_exposure'] for m in months)/sums['reference']['issued'],
                full_lambda_months=sum(v==1 for v in weights),fractional_lambda_months=sum(0<v<1 for v in weights),
                mean_reserved_loss=math.fsum(m['reservation'] for m in months)/len(months),
                total_reserved_loss=math.fsum(m['reservation'] for m in months),
                maximum_protected_forecast_cache_bytes=max(footprint),cost=dict(costs))


def main():
    receipt = json.loads((DATA/'execution_receipt.json').read_bytes())
    assert receipt['identical_passes']==3
    file = DATA/'panels.csv.gz'
    assert sha(file)==receipt['sha256'][file.name]
    panels = defaultdict(list)
    target_hash={c:hashlib.sha256() for c in CLOCKS}
    with gzip.open(file,'rt',newline='') as f:
        for (c,t),block in groupby(csv.DictReader(f),lambda r:(r['clock'],int(r['block']))):
            if t<24: continue
            rows=list(block)
            assert t==len(panels[c])+24
            assert all(x['direction']==('northbound','southbound')[i%2] for i,x in enumerate(rows))
            for i,x in enumerate(rows):
                if i%2: assert x['timestamp']==rows[i-1]['timestamp']
                target_hash[c].update(f"{x['timestamp']}|{x['direction']}|{x['y']}\n".encode())
            r=np.array([float(x['p_fixed_fit']) for x in rows])
            p=np.array([float(x['p_fit8']) for x in rows])
            assert np.all((r>0)&(r<1)&(p>0)&(p<1))
            y=np.array([int(x['y']) if x['y'] else -1 for x in rows])
            panels[c].append((rows[0]['month'],r,p,y))
    assert target_hash['prompt'].digest()==target_hash['delayed'].digest() and all(len(panels[c])==24 for c in CLOCKS)
    r=dict(scope="Exploratory protection of archived R17 forecasts. Same issued p_fixed_fit and p_fit8; no parameter refit.",
           inputs={file.name:sha(file),'execution_receipt.json':sha(DATA/'execution_receipt.json'),'protected_mix.py':sha(Path(__file__))},
           paired_target_digest=target_hash['prompt'].hexdigest(),budget= BUDGET,spend_fraction=.5,
           mixed_probability_operation="np.add(r,np.multiply(np.float64(lam),np.subtract(p,r))) on float64",
           clocks={c:simulate(panels[c],d,BUDGET) for c,d in CLOCKS.items()})
    HERE.joinpath('protected_mix.json').write_text(json.dumps(r,indent=2,allow_nan=False)+'\n')
    for c,x in r['clocks'].items():
        print(c, x['mean_month_lambda'], x['maximum_prequential_liability'],{a:v['known_excess'] for a,v in x['policy_totals'].items()})


if __name__=='__main__':
    main()
