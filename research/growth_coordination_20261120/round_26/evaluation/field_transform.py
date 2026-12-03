"""Apply the frozen stateless protection rules to a single original calendar issue."""
import argparse
from collections import Counter
from contextlib import contextmanager
import csv
import gc
import gzip
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
from statistics import median
import sys
from time import perf_counter_ns, process_time_ns
import tracemalloc
import numpy as np
from cohorts import ARMS, STATES

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'prototype'))
from transform import issue_arm, EPSILON

MODES={'casewise':'casewise','uniform':'uniform','subset_common':'common_subset','hourly_common':'common_hour'}
KEYS=('scenario','clock','phase','block','month','issue_time','timestamp','cell')
INPUT=(*KEYS,'q','g',*('b_'+s for s in STATES))
OUTPUT=(*KEYS,*(f'p_{a}_{s}' for a in ARMS for s in STATES),*(f'm_{a}' for a in ARMS),
        *(f'u_{a}' for a in ARMS),*(f'c_{a}' for a in ARMS))

@contextmanager
def gzwrite(path):
    with path.open('xb') as f, gzip.GzipFile(fileobj=f,filename='',mode='wb',mtime=0,compresslevel=5) as z, io.TextIOWrapper(z,encoding='utf-8',newline='') as text:
        yield text

def sig(joint,marginal):
    hashobj=hashlib.sha256()
    for array in (joint,marginal):
        hashobj.update(np.ascontiguousarray(array,dtype='>f8').tobytes())
    return hashobj.hexdigest()

def convert(value):
    if isinstance(value,np.generic):return value.item()
    if isinstance(value,np.ndarray):return value.tolist()
    return dict(value)

def tojson(z):return json.dumps(z,default=convert,sort_keys=True,separators=(',',':'),allow_nan=False)

def read_issues(path):
    with gzip.open(path,'rt',newline='') as f:
        source=csv.DictReader(f)
        assert tuple(source.fieldnames)==INPUT
        order=iter((c,t) for c in ('delayed','prompt') for t in range(48))
        for index,items in itertools.groupby(source,lambda r:(r['clock'],int(r['block']))):
            assert index==next(order)
            rows=list(items)
            keys=[tuple(r[k] for k in KEYS) for r in rows]
            numbers=np.array([[float(r[k]) for k in INPUT[len(KEYS):]] for r in rows],dtype=float)
            yield index,keys,numbers[:,0].copy(),numbers[:,1].copy(),numbers[:,2:].copy()
        assert next(order,None) is None

def certificate(arm,r,c,t,keys,q,g):
    p=r.a_probabilities
    assert np.all(p[q==g]==q[q==g])
    return dict(clock=c,block=t,phase=keys[0][2],month=keys[0][4],arm=arm,N=len(p),K=r.k,allowance=float(EPSILON),
       lower=r.lower,upper=r.upper,common_weight=r.common_weight,binding=r.binding,residual=r.residual,
       max_c=float(np.max(r.worst_cost,initial=0)),sum_c=math.fsum(r.worst_cost),top_k_sum_c=r.top_k_cost,
       projected_maximum_budget_residual=(r.max_cost-EPSILON if arm!='subset_common' else r.top_k_cost-r.k*EPSILON),
       order_sha256=r.order_sha256,work=dict(r.work),sha256=sig(r.probabilities,p),guards=int(np.sum(r.guard_steps)),
       equal=int(np.sum(q==g)),full=int(np.sum((q!=g)&(p==g))),partial=int(np.sum((q!=g)&(p!=g)&(p!=q))),
       no_move=int(np.sum((q!=g)&(p==q))))

def operational(source,out):
    work=Counter()
    with gzwrite(out/'transformed.csv.gz') as data, gzwrite(out/'transform_issues.jsonl.gz') as ledger:
        table=csv.writer(data,lineterminator='\n');table.writerow(OUTPUT)
        for (c,t),keys,q,g,b in read_issues(source):
            results={a:issue_arm(MODES[a],q,g,joint=b) for a in ARMS}
            for a,r in results.items():
                ledger.write(tojson(certificate(a,r,c,t,keys,q,g))+'\n')
            vals=np.column_stack([*(r.probabilities for r in results.values()),*(r.a_probabilities for r in results.values()),
                                  *(r.weights for r in results.values()),*(r.worst_cost for r in results.values())])
            for key,value in zip(keys,vals.tolist(),strict=True):table.writerow((*key,*value))
            work[c]+=len(keys)
    assert all(v==35056 for v in work.values()) and len(work)==2

def prices(source,out,expected):
    result={c:{a:{} for a in ARMS} for c in ('delayed','prompt')}
    for (c,t),keys,q,g,b in read_issues(source):
        for i,a in enumerate(ARMS):
            rec=result[c][a]
            entry=rec.setdefault('warm' if t<24 else 'scored',dict(rows=0,issues=0,wall_ns=[0]*3,cpu_ns=[0]*3,peak_traced_bytes=0))
            entry['rows']+=len(q);entry['issues']+=1
            for rep in range(4):
                if rep==3:tracemalloc.start()
                wall=perf_counter_ns();cpu=process_time_ns()
                try:
                    r=issue_arm(MODES[a],q,g,joint=b)
                    elapsed=perf_counter_ns()-wall;process=process_time_ns()-cpu
                    if rep==3:peak=tracemalloc.get_traced_memory()[1]
                finally:
                    if rep==3:tracemalloc.stop()
                assert sig(r.probabilities,r.a_probabilities)==expected[c][t][a]
                if rep<3:
                    entry['wall_ns'][rep]+=elapsed;entry['cpu_ns'][rep]+=process
                else:entry['peak_traced_bytes']=max(peak,entry['peak_traced_bytes'])
                del r
    for arms in result.values():
        for rec in arms.values():
            for period in rec.values():
                period['median_us_per_hour']=median(period['wall_ns'])/period['rows']/1000
                period['median_cpu_us_per_hour']=median(period['cpu_ns'])/period['rows']/1000
    (out/'incremental_costs.json').write_text(tojson(dict(clocks=result,scope='Three timed issue calls on the native issue vectors and one independently traced allocation pass. Each call includes validation, selecting the weight, joint lifting, signed binary excess, and certificate calculations. File I/O and historical evaluation are excluded.'))+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--output-dir',type=Path,required=True);p.add_argument('--expectations',type=Path);args=p.parse_args()
    if args.expectations:prices(args.source,args.output_dir,json.loads(args.expectations.read_bytes()))
    else:operational(args.source,args.output_dir)
