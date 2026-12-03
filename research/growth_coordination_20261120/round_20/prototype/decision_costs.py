"""Time the fixed-budget decision rules on original panels and compare their row IDs to publication."""
from collections import defaultdict
import hashlib
import json
from statistics import median
from time import perf_counter_ns

import numpy as np
from analysis_common import HERE,MODES,OUT,tie_ranks


def best(v,ranks):
    side=(v[:,1]>v[:,0])|((v[:,1]==v[:,0])&(ranks[:,1]<ranks[:,0]))
    indices=np.arange(64)
    direct=2*indices+side
    ordered=np.lexsort((ranks[indices,side.astype(np.intp)],-v[indices,side.astype(np.intp)]))
    return direct,ordered[:6]


def main():
    seed=92000;setup=[]
    for _ in range(3):
        before=perf_counter_ns();rank=tie_ranks();setup.append(perf_counter_ns()-before)
    with np.load(OUT/'hetero_random.npz') as orig,np.load(OUT/'issued_schedules.npz') as choice:
        p=orig[f'seed_{seed}_probabilities'][:,:,24:];assigned=choice[f'hetero_random_{seed}_assignments']
    samples=defaultdict(list)
    for rotation in (0,4,8):
        ordered=list(range(len(MODES)));ordered=ordered[rotation:]+ordered[:rotation]
        elapsed=defaultdict(int)
        for ci in range(2):
            for t in range(192):
                _,hours=best(p[ci,0,t,:,1:3],rank[t])
                for m in ordered:
                    joint=p[ci,m,t];sortkey=rank[t]
                    tic=perf_counter_ns();dirs,order=best(joint[:,1:3],sortkey);primary=dirs[order];elapsed['exclusive']+=perf_counter_ns()-tic
                    tic=perf_counter_ns();frozen=dirs[hours];elapsed['base_hours_increment_after_directions']+=perf_counter_ns()-tic
                    tic=perf_counter_ns();busy=joint[:,[1,2]]+joint[:,3,None];dirs,order=best(busy,sortkey);secondary=dirs[order];elapsed['busy']+=perf_counter_ns()-tic
                    assert np.array_equal(np.stack((primary,frozen,secondary)),assigned[ci,m,:,t])
        for k,x in elapsed.items():samples[k].append(x)
    n=2*len(MODES)*192
    report=dict(status='PASS',sample='Original first masked heterogeneous seed, both clocks, all methods, 192 scored issues, three rotated runs.',
        seed=seed,panels_per_pass=n,hours_per_panel=64,shifts_per_panel=6,hash_keys_precomputed=192*64*2,
        precomputed_tie_rank_bytes=rank.nbytes,hash_setup_ns=setup,samples_ns=dict(samples),
        median_us_per_panel={k:median(v)/n/1000 for k,v in samples.items()},
        scope='Exclusive and busy each compare two probabilities on 64 hours, sort 64 winning directed hours and keep six. Base-hours timing is the incremental six-row lookup using the previously computed base slots and policy direction. Output comparison, forecast computation and I/O excluded.',
        source_sha256=hashlib.sha256(open(__file__,'rb').read()).hexdigest())
    (OUT/'decision_costs.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':main()
