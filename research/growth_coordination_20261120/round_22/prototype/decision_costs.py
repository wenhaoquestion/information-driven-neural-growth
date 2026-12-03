"""Time physical-hour rankings and compare them with the saved original selected IDs."""
from collections import defaultdict
import json
from statistics import median
from time import perf_counter_ns
from analysis_common import *


def main():
    setup=[]
    for _ in range(3):
        start=perf_counter_ns();ranks=tie_ranks();setup.append(perf_counter_ns()-start)
    with np.load(OUT/'common_subgroup_permanent.npz') as f,np.load(OUT/'issued_schedules.npz') as g:
        a=f['seed_92200_a_probabilities'][:,:,24:];p=f['seed_92200_probabilities'][:,:,24:]
        saved=g['common_subgroup_permanent_92200_assignments']
    samples=defaultdict(list);h=np.arange(64)
    for offset in (0,3,6):
        elapsed=defaultdict(int);sequence=list(range(len(MODES)))
        for ci in range(2):
            for mi in sequence[offset:]+sequence[:offset]:
                for t,rank in enumerate(ranks):
                    vec=a[ci,mi,t];joint=p[ci,mi,t];n,s=rank.T
                    tic=perf_counter_ns();ap=2*np.lexsort((n,-vec))[:6];elapsed['a_busy']+=perf_counter_ns()-tic
                    tic=perf_counter_ns();b=(joint[:,2]>joint[:,1])|((joint[:,2]==joint[:,1])&(s<n))
                    ix=np.lexsort((np.where(b,s,n),-np.where(b,joint[:,2],joint[:,1])))[:6]
                    ex=(2*h+b)[ix];elapsed['exclusive']+=perf_counter_ns()-tic
                    assert np.array_equal(ap,saved[ci,mi,0,t]) and np.array_equal(ex,saved[ci,mi,1,t])
        for k,v in elapsed.items():samples[k].append(v)
    n=2*len(MODES)*192
    doc=dict(status='PASS',seed=92200,law='common_subgroup',scenario='permanent',panels_per_pass=n,hours_each=64,slots_each=6,
             setup_ns=setup,tie_rank_bytes=ranks.nbytes,elapsed_ns=dict(samples),median_us_per_panel={k:median(v)/n/1000 for k,v in samples.items()})
    (OUT/'decision_costs.json').write_text(json.dumps(doc,indent=2)+'\n')


if __name__=='__main__':main()
