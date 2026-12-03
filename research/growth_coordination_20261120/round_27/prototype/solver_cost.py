"""Matched default versus forced-general allocation on a fixed sample of original issues."""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
import gzip
import hashlib
import io
import json
import math
import os
from pathlib import Path
import statistics
import struct
import sys
import time
import numpy as np
from release import HERE,R25,R26,doc,dump,sha

OUT=HERE/'results'
BLOCKS=(12,40,60,90,150,215)


def measure(function,q,g,j,force):
    start=time.perf_counter_ns();cpu=time.process_time_ns()
    v=function(q,g,joint=j,force_general=force)
    cpu=time.process_time_ns()-cpu
    return v,time.perf_counter_ns()-start,cpu


def seed(job):
    stem,s,si,original_digest=job
    import importlib.util
    spec=importlib.util.spec_from_file_location('round26_issue_reader',R26/'study.py')
    source=importlib.util.module_from_spec(spec);spec.loader.exec_module(source)
    from allocator import allocate
    law,delay=stem.rsplit('_d',1)
    (q,g),(j,_),_=source.original_forecasts(s,law,int(delay))
    records=[]
    for pos,t in enumerate(BLOCKS):
        times={}
        reverse=(si+pos)%2
        for f in ((True,False) if reverse else (False,True)):
            times[f]=measure(allocate,q[t],g[t],j[t],f)
        a,aw,ac=times[False];b,bw,bc=times[True]
        got=source.commit('forecast',t,a.probabilities,a.a_probabilities)
        assert bytes(got)==original_digest[pos],(stem,s,t)
        dev=float(np.max(np.abs(a.a_probabilities-b.a_probabilities),initial=0))
        h=b.a_probabilities;v=a.a_probabilities
        # Signed CE_g(forced) minus CE_g(default); same unchanged rows contribute exactly zero.
        delta=math.fsum(g[t]*np.log1p((v-h)/h)+(1-g[t])*np.log1p((h-v)/(1-h)))
        assert -a.gap_bound-1e-11<=delta<=b.gap_bound+1e-11,(stem,s,t,a.gap_bound,b.gap_bound,delta)
        records.append(dict(stem=stem,seed=s,issue=t,warm=int(t<24),default_path=a.path,forced_path=b.path,
            forced_first=reverse,default_wall_ns=aw,forced_wall_ns=bw,default_cpu_ns=ac,forced_cpu_ns=bc,
            max_direct_difference=dev,changed_rows=int((v!=h).sum()),forced_minus_default_value_loss=delta,
            default_gap_bound=a.gap_bound,forced_gap_bound=b.gap_bound,default_iterations=a.certificate.get('iterations'),
            forced_iterations=b.certificate.get('iterations'),default_repair_steps=a.certificate.get('repair_steps'),
            forced_repair_steps=b.certificate.get('repair_steps')))
    return records


def main(workers):
    manifest=doc(OUT/'issuance.json');assert manifest['status']=='ISSUED'
    jobs=[];start=time.perf_counter()
    for stem,m in manifest['stems'].items():
        path=OUT/m['file'];assert sha(path)==m['sha256']
        with np.load(path) as data:
            h=data['forecast_hash'][:,1]
            for si,s in enumerate(manifest['seeds']):
                jobs.append((stem,s,si,[bytes(h[si,t]) for t in BLOCKS]))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results=[row for chunk in pool.map(seed,jobs) for row in chunk]
    assert len(results)==576
    with (OUT/'paired_solver_cost.csv.gz').open('wb') as raw, gzip.GzipFile(fileobj=raw,filename='',mode='wb',mtime=0) as z, io.TextIOWrapper(z,newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(results[0]));writer.writeheader();writer.writerows(results)
    report={}
    for path in sorted({r['default_path'] for r in results}):
        grp=[r for r in results if r['default_path']==path]
        totals={n:sum(r[n] for r in grp) for n in ('default_wall_ns','forced_wall_ns','default_cpu_ns','forced_cpu_ns')}
        report[path]=dict(issues=len(grp),total_timing_ns=totals,ratio_of_cpu_totals=totals['forced_cpu_ns']/totals['default_cpu_ns'],
                          medians_ns={n:statistics.median(r[n] for r in grp) for n in totals},
                          max_value_difference=max(abs(r['forced_minus_default_value_loss']) for r in grp),
                          max_probability_difference=max(r['max_direct_difference'] for r in grp))
    dump(OUT/'paired_solver_cost.json',dict(status='PASS',registered_blocks=BLOCKS,streams=len(jobs),issues=len(results),by_default_path=report,
                    issue_seal=sha(OUT/'issuance.json'),csv_sha256=sha(OUT/'paired_solver_cost.csv.gz'),driver_sha256=sha(Path(__file__)),
                    workers=workers,elapsed_seconds=time.perf_counter()-start))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--workers',type=int,default=4)
    main(parser.parse_args().workers)
