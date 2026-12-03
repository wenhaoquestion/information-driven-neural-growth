"""Standalone allocation costs on invented technical prices, independent of any deployment."""
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
from statistics import median
import subprocess
import sys
from time import perf_counter_ns,process_time_ns
import tracemalloc

import numpy as np
import allocator

HERE=Path(__file__).resolve().parent
MODES=('menu','allocator','forced_general','oracle','all')
PROFILES=('neutral','full_feasible','equal_cap','rare','unique')
NROWS=(64,720)
SEED=791356
REPEATS=3


def tape(n,profile):
    rng=np.random.default_rng(SEED+n)
    group=np.arange(n)%8
    if profile=='unique':
        q=rng.uniform(.19,.81,n);g=rng.uniform(.02,.98,n);truth=rng.uniform(.01,.99,n)
    else:
        q=np.linspace(.43,.57,8)[group]
        if profile=='neutral':g=q.copy();truth=q.copy()
        elif profile=='full_feasible':g=q+np.where(group%2==1,.003,-.005);truth=g.copy()
        elif profile=='equal_cap':g=q+np.where(group%2==1,.24,-.24);truth=g.copy()
        else:
            q[:]=.5;g=np.full(n,.504);g[:max(1,n//60)]=.99
            truth=g.copy();truth[::2]=1-g[::2]
    p0,p1=rng.uniform(.15,.85,(2,n))
    j=np.stack(((1-q)*p0,q*p1,(1-q)*(1-p0),q*(1-p1)),axis=1)
    return q,g,truth,j


def call(mode,q,g,t,j):
    if mode=='menu':return [allocator.menu(q,g,joint=j)]
    if mode=='allocator':return [allocator.allocate(q,g,joint=j)]
    if mode=='forced_general':return [allocator.allocate(q,g,joint=j,force_general=True)]
    if mode=='oracle':return [allocator.oracle(q,g,t,joint=j)]
    return list(allocator.issue(q,g,joint=j).values())


def digest(v):
    h=hashlib.sha256()
    for a in (v.a_probabilities,v.probabilities,v.excess_zero,v.excess_one,v.worst_order):
        h.update(a.tobytes())
    h.update(json.dumps(v.certificate,sort_keys=True,allow_nan=False).encode())
    return h.hexdigest()


def one(n,profile,mode):
    data=tape(n,profile);samples=[];cpu=[]
    reference=None
    for _ in range(REPEATS):
        w,c=perf_counter_ns(),process_time_ns()
        result=call(mode,*data)
        cpu.append(process_time_ns()-c);samples.append(perf_counter_ns()-w)
        signed={r.mode:digest(r) for r in result}
        if reference is None:reference=signed
        else:assert reference==signed
    parts={r.mode:dict(path=r.path,objective=r.objective,gap_bound=r.gap_bound,work=r.work,
                       fallback=r.certificate.get('fallback_reason'),repair_steps=r.certificate['repair_steps']) for r in result}
    old=sum(v.work['returned_array_bytes'] for v in result);del result
    rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024)
    tracemalloc.start()
    result=call(mode,*data)
    _,peak=tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert {r.mode:digest(r) for r in result}==reference
    return dict(mode=mode,profile=profile,n=n,samples_ns=samples,samples_cpu_ns=cpu,median_us=median(samples)/1e3,
                median_cpu_us=median(cpu)/1e3,peak_traced_bytes=peak,untraced_process_rss_bytes=rss,
                returned_numeric_payload_bytes=old,persistent_learning_bytes=0,
                requires_upstream_bank_and_growth=1,upstream_predictor_calls_timed=0,components=parts,signed=reference)


def main():
    if len(sys.argv)==4:
        print(json.dumps(one(int(sys.argv[1]),sys.argv[2],sys.argv[3]),allow_nan=False));return
    cells=[]
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',OMP_NUM_THREADS='1')
    start=perf_counter_ns()
    for n in NROWS:
        for profile in PROFILES:
            group={}
            for m in MODES:
                r=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),str(n),profile,m],env=env,capture_output=True,text=True,check=True)
                v=json.loads(r.stdout);cells.append(v);group[m]=v
            for m in ('menu','allocator'):assert group[m]['signed'][m]==group['all']['signed'][m]
            p,u=(group[k]['components']['allocator'] for k in ('allocator','forced_general'))
            assert abs(p['objective']-u['objective'])<p['gap_bound']+u['gap_bound']+1e-10
            print(f'{n} rows, {profile}: matched standalone and combined issues',flush=True)
    def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
    data=dict(status='PASS',profiles=PROFILES,modes=MODES,rows=NROWS,repeats=REPEATS,technical_seed=SEED,
              elapsed_ns=perf_counter_ns()-start,machine=platform.machine(),numpy=np.__version__,python=platform.python_version(),
              sha256={p.name:sha(p) for p in (Path(__file__),Path(allocator.__file__),Path(allocator.prior.__file__))},
              cells=cells,scope='One independent process per size/profile/invocation, three untraced timings and one separate allocation-traced original issue. Inputs created before measurement; each call includes its actual feasibility, primal and dual checks, original joint and signed risk vectors, and any incumbent/menu calls the numerical method used. External digest and generation excluded. Source costs are one original bank plus one certified-growth path, shared across all outputs if co-served. The allocation trace captures transient allocation and returned arrays, RSS includes interpreter and prior fixture. The assessor-only oracle is separate. Hardware and active machine load affect times.')
    (HERE/'timing.json').write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
    by={(r['n'],r['profile'],r['mode']):r for r in cells}
    lines=['# Incremental solver timing','',
           'Median milliseconds per complete issue, including native feasibility, objective certification, signed binary prices and joint lift. The technical tape uses eight bank levels for neutral, feasible and equal-cap cases, one rare strong correction for each full group of sixty hours, and independent continuous prices for the unique case. The oracle uses separate generating probabilities.','',
           '| Rows | Profile | Menu | Allocator | Forced general | Assessor oracle | Menu + allocator | Default path |',
           '|---:|---|---:|---:|---:|---:|---:|---|']
    for n in NROWS:
        for p in PROFILES:
            lines.append('| '+' | '.join([str(n),p]+[f"{by[n,p,m]['median_us']/1000:.3f}" for m in MODES]+[by[n,p,'allocator']['components']['allocator']['path']])+' |')
    lines+=['','## Peak allocations on the unique-price panel','',
            '| Method | 64 traced bytes | 720 traced bytes | Persistent learner bytes |','|---|---:|---:|---:|']
    for m in MODES:
        lines.append(f"| {m} | {by[64,'unique',m]['peak_traced_bytes']:,} | {by[720,'unique',m]['peak_traced_bytes']:,} | 0 |")
    lines+=['','Three untraced passes and a separate allocation trace produced identical forecast, risk and certificate commitments. Forcing the general method preserves the exact all-neutral and feasible endpoint reductions. A standalone protected forecast requires one original bare bank and one certified-growth path in addition to these costs. The pair can supply both deployable outputs. Separate underlying predictors, post-issue evaluation and archive I/O are priced in their own receipts. [Technical timing, stage counters and memory](timing.json)']
    (HERE/'timing.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':main()
