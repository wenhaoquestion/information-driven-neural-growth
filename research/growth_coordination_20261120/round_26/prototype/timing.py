"""Incremental issue-only timing on invented technical prices; never opens prior ledgers."""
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
import transform

HERE=Path(__file__).resolve().parent
SEED=391018
PANELS=4
REPEATS=3
PROFILES=('neutral','repeated','unique')
SIZES=(64,720)
MODES=(*transform.MODES,'all')


def tape(n,profile):
    rng=np.random.default_rng(SEED+n)
    out=[]
    for i in range(PANELS):
        if profile=='repeated':
            q0=rng.uniform(.04,.96,16)
            g0=1/(1+np.exp(-np.log(q0/(1-q0))-rng.choice([-1.,0.,.5,1.5],len(q0))))
            idx=rng.integers(len(q0),size=n)
            q,g=q0[idx],g0[idx]
        else:
            q=rng.uniform(.04,.96,n)
            g=q.copy() if profile=='neutral' else rng.uniform(.005,.995,n)
        u,v=rng.uniform(.1,.9,(2,n))
        j=np.stack(((1-q)*u,q*v,(1-q)*(1-u),q*(1-v)),axis=1)
        out.append((q,g,j))
    return out


def wmerge(total, update):
    for k,v in update.items():
        if k.startswith('peak_') or k in ('returned_array_bytes','shared_input_array_bytes','exact_input_group_estimate_bytes','post_issue_state_bytes'):
            total[k]=max(total[k],v)
        else:
            total[k]+=v


def run(mode,data,collect=True):
    ar=transform.MODES if mode=='all' else (mode,)
    hashes={m:hashlib.sha256() for m in ar};work={m:Counter() for m in ar}
    wall=cpu=0
    for q,g,j in data:
        w0,c0=perf_counter_ns(),process_time_ns()
        if mode=='all':
            result=transform.issue(q,g,joint=j)
        else:
            result={mode:transform.issue_arm(mode,q,g,joint=j)}
        cpu+=process_time_ns()-c0;wall+=perf_counter_ns()-w0
        for m,r in result.items():
            if collect:
                for a in (r.a_probabilities,r.probabilities,r.weights,r.effective_weights,r.excess_zero,r.excess_one,
                          r.severity_order,r.worst_order,r.guard_steps):
                    hashes[m].update(a.tobytes())
                wmerge(work[m],r.work)
        del result,r
    return {k:v.hexdigest() for k,v in hashes.items()},work,wall,cpu


def cell(n,profile,mode):
    data=tape(n,profile)
    raws=[run(mode,data) for _ in range(REPEATS)]
    for z in raws[1:]:assert z[:2]==raws[0][:2]
    rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024)
    tracemalloc.start()
    run(mode,data,False)
    _,peak=tracemalloc.get_traced_memory()
    tracemalloc.stop()
    _,work,_,_=raws[0]
    return dict(size=n,profile=profile,mode=mode,panels=PANELS,commitments=raws[0][0],work=work,
                wall_pass_ns=[z[2] for z in raws],cpu_pass_ns=[z[3] for z in raws],
                median_us_per_issue=median(z[2] for z in raws)/1e3/PANELS,
                median_cpu_us_per_issue=median(z[3] for z in raws)/1e3/PANELS,
                post_issue_persistent_bytes=sum(v['post_issue_state_bytes'] for v in work.values()),
                peak_returned_array_bytes_sum_of_policy_maxima=sum(v['returned_array_bytes'] for v in work.values()),
                peak_traced_deployment_bytes=peak,untraced_process_peak_rss_bytes=rss,
                upstream_banks=1,upstream_domain_direct_heads=1,upstream_deployments_timed=0)


def main():
    if len(sys.argv)==4:
        print(json.dumps(cell(int(sys.argv[1]),sys.argv[2],sys.argv[3])))
        return
    cells=[];start=perf_counter_ns()
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',OMP_NUM_THREADS='1')
    for n in SIZES:
        for profile in PROFILES:
            strata=[]
            for mode in MODES:
                p=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),str(n),profile,mode],check=True,
                                 capture_output=True,text=True,env=env)
                strata.append(json.loads(p.stdout))
            for r in strata[:-1]:
                m=r['mode']
                assert strata[-1]['commitments'][m]==r['commitments'][m] and strata[-1]['work'][m]==r['work'][m]
            cells.extend(strata)
            print(f'{n} rows, {profile}: 5 paths matched',flush=True)
    rec=dict(status='PASS',cases=len(cells),panels_per_pass=PANELS,timed_repetitions=REPEATS,
             technical_seed=SEED,sizes=SIZES,profiles=PROFILES,python=platform.python_version(),numpy=np.__version__,
             machine=platform.machine(),platform=platform.platform(),elapsed_ns=perf_counter_ns()-start,
             sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__),HERE/'transform.py')},
             scope='Unregistered declared price-fixtures only. Three timed serial passes on four original synthetic issues and one separate traced pass per isolated process. Each cell includes construction of all returned forecast, risk, ranking and work arrays. Timed wall/CPU excludes source tape creation, external digest and aggregation, observer memory tracing, prior R25 bank/growth learning, serialization and tool startup. Joint lift enabled. The traced pass covers native issue and lightweight observer dispatch, excludes prebuilt tape and result hashing, and discards each result before the next call. Process RSS includes runtime and fixture. Logical work accumulates each pass; peak, input, returned and exact group bytes are per-policy maxima. Full-call commitments and work coincide with the four standalone requests. Upstream bank and growth each count once per separately deployed output or shared four-arm service. Field and registered synthetic pricing resources are additional.',cells=cells)
    (HERE/'timing.json').write_text(json.dumps(rec,indent=2)+'\n')
    by={(r['size'],r['profile'],r['mode']):r for r in cells}
    names=dict(uniform='Uniform',casewise='Casewise',common_hour='Common hourly',common_subset='Common subset',all='All four')
    md=['# Incremental transform costs','',
        'Median microseconds per issue, including original joint lift, signed prices for both labels and ordered risk receipts. Each isolated process timed three passes over four technical issues. The repeated-price fixture draws from sixteen input pairs per panel. The unique-price fixture gives every hour independently drawn prices. Neutral issues have identical original bank and growth forecasts.','',
        '| Method | 64 neutral | 64 repeated | 64 unique | 720 neutral | 720 repeated | 720 unique |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for m in MODES:
        md.append('| '+' | '.join([names[m]]+[f"{by[n,p,m]['median_us_per_issue']:,.1f}" for n in SIZES for p in PROFILES])+' |')
    md+=['','## Memory and source costs','',
         'Each transform retains zero bytes across issues. The table gives separate allocation-trace high-water marks in bytes over the four unique-price technical issues, followed by deduplicated returned array payload maxima. For the four-arm output the returned column sums the four component maxima. Process RSS, CPU samples, exact product checks, sort sizes, guard counts and price exposures are in the receipt.','',
         '| Method | 64 traced | 64 returned | 720 traced | 720 returned |',
         '|---|---:|---:|---:|---:|']
    for m in MODES:
        md.append('| '+' | '.join([names[m]]+[f'{by[n,"unique",m][k]:,}' for n in SIZES for k in ('peak_traced_deployment_bytes','peak_returned_array_bytes_sum_of_policy_maxima')])+' |')
    md+=['','A standalone protected service also pays for one bare bank and one certified direct growth head. The four-arm service shares that single upstream pair. Each component attribution includes its own issue-time transforms; the original Round 25 ledger supplies the upstream work, release costs, memory and runtime. These technical measurements begin with already-issued q, g and bank joint values. Machine load and the distribution of distinct price pairs affect elapsed time. [Timing receipt](timing.json)']
    (HERE/'timing.md').write_text('\n'.join(md)+'\n')


if __name__=='__main__':main()
