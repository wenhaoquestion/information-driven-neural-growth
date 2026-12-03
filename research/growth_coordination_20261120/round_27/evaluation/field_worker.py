"""Issue the two R27 policies or independently price their complete computations from q and g."""
import argparse
from collections import Counter
import csv
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
from statistics import median
import sys
from time import perf_counter_ns,process_time_ns
import tracemalloc
import numpy as np
from cohorts import ARMS,KEYS,STATES
from field_io import compressed,packed,read,sig,write

HERE=Path(__file__).resolve().parent
for sub in ('round_26/prototype','round_27/prototype'):
    sys.path.insert(0,str(HERE.parents[1]/sub))
from allocator import allocate,menu

PRICE={'allocator':allocate,'menu':menu}
EPS=math.log1p(1/20)
INPUT=(*KEYS,'q','g',*('b_'+s for s in STATES))
OUTPUT=(*KEYS,*(f'p_{a}_{s}' for a in ARMS for s in STATES),*(f'm_{a}' for a in ARMS),*(f'c_{a}' for a in ARMS))


def read_issues(path):
    order=iter((c,t) for c in ('delayed','prompt') for t in range(48))
    with gzip.open(path,'rt',newline='') as f:
        r=csv.DictReader(f)
        if tuple(r.fieldnames)!=INPUT:raise ValueError('Unexpected forecast projection header')
        for index,rows in itertools.groupby(r,lambda row:(row['clock'],int(row['block']))):
            assert next(order)==index
            rows=list(rows);keys=[tuple(z[k] for k in KEYS) for z in rows]
            x=np.asarray([[float(z[k]) for k in INPUT[len(KEYS):]] for z in rows])
            yield index,keys,x[:,0].copy(),x[:,1].copy(),x[:,2:].copy()
    assert next(order,None) is None


def cert(a,r,choice,index,keys,q,g):
    c,t=index;p=r.a_probabilities;assert np.array_equal(p[q==g],q[q==g])
    assert np.all((p>=np.minimum(q,g)) & (p<=np.maximum(q,g)))
    assert r.k==max(1,len(q)//10) and r.top_k_cost<=r.k*EPS+3e-11
    return dict(clock=c,block=t,phase=keys[0][2],month=keys[0][4],arm=a,N=len(q),K=r.k,allowance=EPS,
        menu_choice=choice,path=r.path,objective=r.objective,gap_bound=r.gap_bound,certificate=dict(r.certificate),work=dict(r.work),
        sum_c=math.fsum(r.worst_cost),max_c=r.max_cost,top_k_sum_c=r.top_k_cost,sha256=sig(r.probabilities,p),
        order_sha256=hashlib.sha256(np.ascontiguousarray(r.worst_order,dtype='<i8').tobytes()).hexdigest(),
        equal_to_bank=int(np.sum(p==q)),equal_to_growth=int(np.sum(p==g)),growth_disagreement=int(np.sum(g!=q)),
        fully_retained=int(np.sum((g!=q)&(p==g))),partially_retained=int(np.sum((p!=q)&(p!=g))))


def operational(source,references,out):
    pins=read(references)
    with compressed(out/'allocated.csv.gz') as data,compressed(out/'allocation_issues.jsonl.gz') as ledger:
        writer=csv.writer(data,lineterminator='\n');writer.writerow(OUTPUT)
        for index,keys,q,g,b in read_issues(source):
            c,t=index;models={a:PRICE[a](q,g,joint=b) for a in ARMS};m=models['menu'];alloc=models['allocator']
            choice={'casewise':'casewise','common_subset':'subset_common'}[m.menu_choice]
            delta=alloc.a_probabilities-m.a_probabilities
            objective_gain=math.fsum(g*np.log1p(delta/m.a_probabilities)
                                     +(1-g)*np.log1p(-delta/(1-m.a_probabilities)))
            assert sig(m.probabilities,m.a_probabilities)==pins[c][t][choice],(c,t,choice)
            for a,r in models.items():
                row=cert(a,r,choice,index,keys,q,g)
                row.update(menu_and_allocator_identical=bool(np.array_equal(alloc.a_probabilities,m.a_probabilities)),
                           menu_and_allocator_joint_identical=bool(np.array_equal(alloc.probabilities,m.probabilities)),
                           menu_minus_allocator_objective_nats=objective_gain,
                           objective_difference_by_absolute_sums=float(m.objective-alloc.objective))
                ledger.write(packed(row)+'\n')
            values=np.column_stack([*(r.probabilities for r in models.values()),*(r.a_probabilities for r in models.values()),*(r.worst_cost for r in models.values())])
            for key,z in zip(keys,values.tolist(),strict=True):writer.writerow((*key,*z))


def prices(source,references,out):
    expected=read(references);prices={c:{a:{} for a in ARMS} for c in ('delayed','prompt')}
    for (c,t),_,q,g,b in read_issues(source):
        for a in ARMS:
            node=prices[c][a].setdefault('warm' if t<24 else 'scored',dict(issues=0,rows=0,wall_ns=[0]*3,cpu_ns=[0]*3,peak_traced_bytes=0))
            node['rows']+=len(q);node['issues']+=1
            for rep in range(4):
                if rep==3:tracemalloc.start()
                w=perf_counter_ns();v=process_time_ns()
                try:
                    r=PRICE[a](q,g,joint=b);wall=perf_counter_ns()-w;cpu=process_time_ns()-v
                    if rep==3:peak=tracemalloc.get_traced_memory()[1]
                finally:
                    if rep==3:tracemalloc.stop()
                assert sig(r.probabilities,r.a_probabilities)==expected[c][t][a],(c,t,a)
                if rep<3:node['wall_ns'][rep]+=wall;node['cpu_ns'][rep]+=cpu
                else:node['peak_traced_bytes']=max(node['peak_traced_bytes'],peak)
                del r
    for cc in prices.values():
        for hh in cc.values():
            for period in hh.values():
                period['median_us_per_hour']=median(period['wall_ns'])/period['rows']/1000
                period['median_cpu_us_per_hour']=median(period['cpu_ns'])/period['rows']/1000
    write(out/'incremental_costs.json',dict(clocks=prices,scope='Three isolated issue-only measured passes plus one traced allocation pass. Each menu generates both protected options, values them and selects an original output. Each allocator computes its certified solution. Includes joint lift, risk evidence and numerical work. Excludes archive I/O and settlement.'))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',required=True,type=Path);p.add_argument('--references',required=True,type=Path);p.add_argument('--output-dir',required=True,type=Path);p.add_argument('--prices-only',action='store_true');a=p.parse_args()
    if a.prices_only:prices(a.source,a.references,a.output_dir)
    else:operational(a.source,a.references,a.output_dir)
