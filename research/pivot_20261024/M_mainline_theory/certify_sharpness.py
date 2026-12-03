import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
import fcntl, hashlib, itertools, json, pathlib, time
from fractions import Fraction as F
ROOT=pathlib.Path(__file__).resolve().parents[3]
OUT=pathlib.Path(__file__).resolve().parent

def guard():
    for file in ('STOP.json','research/continuous_20261012/STOP.json','research/pivot_20261024/STOP.json'):
        if (ROOT/file).exists(): raise RuntimeError('STOP '+file)
    assert 'P09-M1-LOWER-CAPACITY-CONFLICT' in json.loads((ROOT/'research/pivot_20261024/THREADS.json').read_text())['active_task_ids']

def partitions(seq):
    if not seq:
        yield (); return
    head=seq[0]
    for part in partitions(seq[1:]):
        yield ((head,),)+part
        for j in range(len(part)):
            yield part[:j]+((head,)+part[j],)+part[j+1:]

def encode(p): return [list(c) for c in p]
def refines(fine,coarse): return all(any(set(c)<=set(d) for d in coarse) for c in fine)

def main():
    guard(); lock=open(ROOT/'research/pivot_20261024/TRAINING.lock','a')
    try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError: print('LOCK_BUSY'); return
    start=time.perf_counter(); path=OUT/'sharpness_certificate.json'
    assert not path.exists(), 'refuse overwrite'
    result={'status':'running','subsets':[]}
    try:
        z=[F(0),F(1),F(37,20),F(57,20),F(37,10),F(47,10)]
        t=[F(1,2)+(x-F(47,20))/100 for x in z]
        costs={}
        for size in range(1,7):
            for ids in itertools.combinations(range(6),size):
                mu=sum(z[i] for i in ids)/size
                costs[ids]=sum((z[i]-mu)**2 for i in ids)
        for size in (4,5,6):
            for ids in itertools.combinations(range(6),size):
                guard(); assert time.perf_counter()-start<30
                allp=list(partitions(ids))
                coarse=[p for p in allp if len(p)==size-3]
                fine=[p for p in allp if len(p)==size-2]
                def cost(p): return sum((costs[tuple(sorted(c))] for c in p),F(0))
                A=min(map(cost,coarse)); B=min(map(cost,fine))
                rows=[]
                for p in coarse:
                    for q in fine:
                        if refines(q,p):
                            a=cost(p); b=cost(q); score=max(a/A,b/B)
                            rows.append({'coarse':encode(p),'fine':encode(q),'D3':str(a),'D2':str(b),'score':str(score)})
                rho=min(F(row['score']) for row in rows)
                result['subsets'].append({'ids':list(ids),'F3':str(A),'F2':str(B),'rho':str(rho),'hierarchies':rows})
        full=result['subsets'][-1]
        max5=max(F(s['rho']) for s in result['subsets'] if len(s['ids'])<=5)
        kappa=F(1000000,997791)
        lower=F(full['rho'])/kappa; upper=kappa*max5
        result.update(z=list(map(str,z)),t=list(map(str,t)),masses=['1']*6,
                      quadratic_full_rho=full['rho'],quadratic_proper_subset_max=str(max5),kappa=str(kappa),
                      shannon_full_lower=str(lower),shannon_proper_subset_upper=str(upper),
                      strict_gap=str(lower-upper),covered_hierarchies=sum(len(s['hierarchies']) for s in result['subsets']))
        assert F(full['F3'])==F(3,2)
        assert F(full['F2'])==F(289,400)
        assert F(full['rho'])==F(400,289)
        assert max5<=F(3538,2741)
        assert lower>upper
        result['status']='certified'
    except Exception as e:
        result['status']='failed'; result['error']=repr(e); raise
    finally:
        elapsed=time.perf_counter()-start
        result['elapsed_seconds']=elapsed
        result['source_sha256']=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
        result['protocol_sha256']=hashlib.sha256((OUT/'sharpness_protocol.md').read_bytes()).hexdigest()
        path.write_text(json.dumps(result,indent=2)+'\n')
        print(json.dumps({k:v for k,v in result.items() if k!='subsets'}))
        fcntl.flock(lock,fcntl.LOCK_UN);lock.close()

if __name__=='__main__': main()
