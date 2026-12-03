"""M1 exhaustive hierarchy diagnostic. Numerical work requires shared lock."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
import argparse, fcntl, hashlib, itertools, json, math, pathlib, time
ROOT=pathlib.Path(__file__).resolve().parents[3]
OUT=pathlib.Path(__file__).resolve().parent

def guard():
    for p in ('STOP.json','research/continuous_20261012/STOP.json','research/pivot_20261024/STOP.json'):
        if (ROOT/p).exists(): raise RuntimeError('STOP exists: '+p)
    state=json.loads((ROOT/'research/pivot_20261024/THREADS.json').read_text())
    assert 'P09-M1-LOWER-CAPACITY-CONFLICT' in state['active_task_ids']

def mask(a): return sum(1<<i for i in a)
def is_interval(m):
    m=int(m)
    return m==0 or m==(((1<<m.bit_length())-1)^((m&-m)-1))
def coarse_parts(ids):
    ids=tuple(ids)
    for a in itertools.combinations(ids,4): yield (mask(a),0,0)
    for a in itertools.combinations(ids,3):
        for b in itertools.combinations([i for i in ids if i not in a],2): yield (mask(a),mask(b),0)
    for a in itertools.combinations(ids,6):
        i=a[0]
        for j in a[1:]:
            r=[x for x in a if x not in (i,j)]
            for k in r[1:]:
                rest=[x for x in r if x not in (r[0],k)]
                yield (mask((i,j)),mask((r[0],k)),mask(rest))

def bell(ids):
    if not ids: yield (); return
    i,*rest=ids
    for p in bell(rest):
        yield ((i,),)+p
        for j in range(len(p)):
            yield p[:j]+((i,)+p[j],)+p[j+1:]

def topologies(n,np):
    records=[]
    for s in range(4,min(n,6)+1):
        for ids in itertools.combinations(range(n),s):
            records.append((ids,np.array(list(coarse_parts(ids)),dtype=np.int64)))
    ids=tuple(range(n))
    full=np.array(list(coarse_parts(ids)),dtype=np.int64)
    splits={}
    for s in range(2,5):
        for a in itertools.combinations(ids,s):
            m=mask(a); pairs=[]
            for bits in range(1,1<<(s-1)):
                left=mask(a[k] for k in range(1,s) if bits & (1<<(k-1)))
                pairs.append((left,m^left))
            splits[m]=pairs
    contig=np.array([all(is_interval(m) for m in row) for row in full])
    return full,records,splits,contig

def solve(t,p,top,np):
    n=len(t); full,records,splits,contig=top
    costs=np.zeros(1<<n); gain=np.zeros(1<<n)
    for m in splits:
        ids=[i for i in range(n) if m>>i&1]; w=p[ids]; x=t[ids]
        mu=np.dot(w,x)/w.sum()
        # Bernoulli KL form avoids subtracting two entropy-sized terms.
        costs[m]=np.sum(w*(x*np.log(x/mu)+(1-x)*np.log((1-x)/(1-mu))))
    for m,pairs in splits.items(): gain[m]=costs[m]-min(costs[a]+costs[b] for a,b in pairs)
    def calc(rows):
        c=costs[rows].sum(axis=1); f=c-gain[rows].max(axis=1)
        A=float(c.min()); B=float(f.min())
        vals=np.maximum(c/A,f/B); j=int(vals.argmin())
        return {'rho':float(vals[j]),'F3':A,'F2':B,'coarse':rows[j].tolist()},c,f
    result,c,f=calc(full)
    assert abs(float(c[contig].min())-result['F3']) <= 1e-9*max(1,result['F3'])
    # A contiguous coarse optimum need not have the best fine optimum; enumerate exact fine partitions independently.
    fine=[]
    for a in itertools.combinations(range(n),3): fine.append((mask(a),0))
    for a in itertools.combinations(range(n),4):
        for j in a[1:]: fine.append((mask((a[0],j)),mask(x for x in a if x not in (a[0],j))))
    finec=[sum(costs[m] for m in row) for row in fine if all(is_interval(m) for m in row)]
    assert abs(min(finec)-result['F2']) <= 1e-9*max(1,result['F2'])
    subs=[]
    for ids,rows in records:
        r,_,_=calc(rows); subs.append({'ids':list(ids),**r})
    best=max(subs,key=lambda r:r['rho']); best5=max((r for r in subs if len(r['ids'])<=5),key=lambda r:r['rho'])
    result.update(t=t.tolist(),p=p.tolist(),subset_max=best,five_subset_max=best5,
                  six_difference=result['rho']-best['rho'],five_difference=result['rho']-best5['rho'],
                  coarse_count=len(full),covered_hierarchies=sum(sum(len(splits[m]) for m in row if m) for row in full))
    if n==6: result['all_subsets']=subs
    return result

def run(mode):
    guard()
    lock=open(ROOT/'research/pivot_20261024/TRAINING.lock','a')
    try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError: print('LOCK_BUSY'); return
    started=time.perf_counter()
    import numpy as np
    budget=29 if mode=='smoke' else 180
    out=OUT/(mode+'.jsonl'); assert not out.exists(), 'refuse rerun overwrite'
    cache={}; count=0; status='running'; failures=[]
    try:
        if mode=='smoke':
            for n in (4,5,6):
                expected={tuple(sorted(mask(b) for b in part if len(b)>1)) for part in bell(list(range(n))) if len(part)==n-3}
                actual={tuple(sorted(m for m in row if m)) for row in coarse_parts(range(n))}
                assert actual==expected
        rng=np.random.default_rng(2610253101 if mode=='smoke' else 2610253102)
        cases=9 if mode=='smoke' else 256
        with out.open('w') as stream:
            for j in range(cases):
                guard()
                if time.perf_counter()-started>budget: status='budget_stop'; break
                if mode=='smoke' and j==0:
                    t=np.array([87,93,97,103,107,113],dtype=float)/200; p=np.ones(6)
                else:
                    n=7+(j-(mode=='smoke'))%4
                    t=np.sort(rng.choice(np.arange(1,1000),n,replace=False)).astype(float)/1000
                    p=rng.integers(1,101,n).astype(float) if mode=='smoke' or j%2==0 else 10.**rng.integers(0,6,n)
                n=len(t)
                if n not in cache: cache[n]=topologies(n,np)
                r=solve(t,p,cache[n],np); r['index']=j
                stream.write(json.dumps(r)+'\n'); stream.flush(); count+=1
                if r['six_difference']>1e-9: failures.append(j)
            else: status='passed' if not failures else 'six_domination_failed'
    except Exception as e:
        status='error'; failures.append(repr(e)); raise
    finally:
        elapsed=time.perf_counter()-started
        report={'mode':mode,'status':status,'cases':count,'failures':failures,'elapsed_seconds':elapsed,
                'python':os.sys.version,'numpy':np.__version__,
                'source_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
                'protocol_sha256':hashlib.sha256((OUT/'protocol.md').read_bytes()).hexdigest()}
        (OUT/(mode+'_cost.json')).write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps(report)); fcntl.flock(lock,fcntl.LOCK_UN);lock.close()

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['smoke','main']);run(parser.parse_args().mode)
