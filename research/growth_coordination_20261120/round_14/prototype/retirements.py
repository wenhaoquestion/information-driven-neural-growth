"""Hindsight diagnostic for the exact final state on the registered primary stream."""
import csv
from itertools import combinations
import json
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/'results'
PAIRS=list(combinations(range(12),2))


def main():
    trials={}
    with (OUT/'reviews.csv').open() as f:
        for r in csv.DictReader(f):
            if r['law']=='add_retire_old' and r['arm']=='mutable_two':
                trials[int(r['delay']),int(r['seed']),int(r['issue'])]=r
    results={}
    with np.load(OUT/'add_retire_old.npz') as pack:
        for k,d in enumerate((2,1)):
            seeds=[]
            for seed in range(91400,91424):
                def get(name):return pack[f'seed_{seed}_{name}']
                truth=get('true_entry_ids'); U=int(truth[0,0]); V=int(truth[-1,0])
                bits=get('feature_masks'); q=get('bases'); y=get('labels'); ok=get('valid')
                eta=np.log(q)-np.log1p(-q)
                states=[tuple(int(v) for v in a if v>0) for a in get('active_ids')[k,7]]
                scans=get('neighbor_counts')[k,7]>0
                features={pair:(2*((bits.astype(int)>>pair[0])&1)-1)*(2*((bits.astype(int)>>pair[1])&1)-1) for pair in PAIRS}
                def costs(state):
                    g=eta.copy()
                    for e in state:
                        g+=(-1.,-.5,.5,1.)[(e-1)%4]*features[PAIRS[(e-1)//4]]
                    return np.where(ok,np.logaddexp(0.,(1.-2.*y)*g),0.).sum(axis=1)
                labels={'V alone':0,'V and exact U':0,'V and another coefficient on AB':0,'V and an unrelated term':0}
                sums=dict(ready=0,historically_better=0,nominated_V=0,nominated_direct_retirement=0,
                          better_but_another_nominee=0,qualified_V=0,installed_V=0)
                exact_cost=costs((V,)); cache={}
                for t in range(120,216):
                    s=states[t]; assert V in s
                    others=[e for e in s if e!=V]
                    which='V alone' if not others else 'V and exact U' if U in others else 'V and another coefficient on AB' if (others[0]-1)//4==(U-1)//4 else 'V and an unrelated term'
                    labels[which]+=1
                    if not scans[t]:continue
                    sums['ready']+=1
                    if s not in cache:cache[s]=costs(s)
                    sl=slice(t-d-3,t-d+1)
                    improved=round(float(exact_cost[sl].sum()),10)<round(float(cache[s][sl].sum()),10)
                    sums['historically_better']+=int(improved)
                    r=trials.get((d,seed,t))
                    nominated=bool(r and r['challenger']==str(V))
                    if nominated:
                        assert improved
                        sums['nominated_V']+=1
                        sums['nominated_direct_retirement']+=int(set(s)=={U,V})
                        sums['qualified_V']+=int(r['qualified']=='True')
                        sums['installed_V']+=int(r['installed']=='True')
                    if improved and not nominated:
                        assert r is not None
                        sums['better_but_another_nominee']+=1
                assert sum(labels.values())==96
                def first(predicate):
                    return next((t-120 for t in range(120,216) if predicate(states[t])),None)
                seeds.append(dict(seed=seed,U=U,V=V,final_state=states[-1],occupancy=labels,
                    eligible_search=sums,first_omits_exact_U=first(lambda s:U not in s),
                    first_omits_AB_pair=first(lambda s:all((e-1)//4!=(U-1)//4 for e in s)),
                    first_exact=first(lambda s:s==(V,))))
            group={}
            for field in ('occupancy','eligible_search'):
                group[field]={key:sum(row[field][key] for row in seeds) for key in seeds[0][field]}
            group['exact_at_end']=sum(r['final_state']==(r['V'],) for r in seeds)
            group['unrelated_at_end']=sum(any((e-1)//4 not in [(r['U']-1)//4,(r['V']-1)//4] for e in r['final_state']) for r in seeds)
            group['seeds']=seeds;results[str(d)]=group
    doc=dict(scope='Hindsight check on final-phase primary mutable-two issues; use actual four released blocks on each eligible search and the exact V-only state from the registered generating law. No forecasts are changed.',delays=results)
    (OUT/'retirements.json').write_text(json.dumps(doc,allow_nan=False,indent=2)+'\n')
    for d,r in results.items():print(d,r['occupancy'],r['eligible_search'],r['unrelated_at_end'])


if __name__=='__main__':main()
