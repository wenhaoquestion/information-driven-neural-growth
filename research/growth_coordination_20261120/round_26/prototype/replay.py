"""Replay the complete issue and assessment stages in a clean, isolated project tree."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from time import perf_counter
from release import HERE,ROOT,OLD,doc,dump,sha


def inventory(out):
    # Timings and interpreter memory are observations of each separate execution.
    return {p.name for p in out.iterdir() if p.is_file() and 'runtime' not in p.name and not p.name.startswith('.')}


def verify_files(target, original, names):
    hashes={}
    for n in sorted(names):
        a=sha(target/n);b=sha(original/n)
        if a!=b:raise ValueError(f'Clean reconstruction differed for {n}: {a} vs {b}')
        hashes[n]=a
    return hashes


def main(workers):
    tic=perf_counter()
    frozen=HERE/'freeze.json';pins=doc(frozen)['sha256']
    out=HERE/'results'
    issuer=doc(out/'issuance.json')
    assert issuer['freeze_sha256']==sha(frozen)
    repro={};runtime={};sources=0;links=0
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp).resolve();stage=base/HERE.relative_to(ROOT)
        for name,h in {**pins,frozen.relative_to(ROOT).as_posix():sha(frozen)}.items():
            src=ROOT/name;dest=base/name
            assert sha(src)==h,name
            dest.parent.mkdir(parents=True,exist_ok=True)
            if src.is_relative_to(OLD):
                dest.symlink_to(src);links+=1
            else:
                shutil.copy2(src,dest);sources+=1
        target=stage/'results'
        env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1')
        for label,command in [('issue',['study.py','issue']),('assessment',['assess.py'])]:
            start=perf_counter()
            subprocess.run([sys.executable,'-B',*command,str(workers),'--output-dir',str(target)],cwd=stage,env=env,check=True)
            runtime[label]={'wall_seconds':perf_counter()-start}
            if label=='issue':
                names={v['file'] for v in issuer['stems'].values()}|{'issuance.json'}
                assert inventory(target)==names,inventory(target)^names
                repro.update(verify_files(target,out,names))
        repro.update(verify_files(target,out,inventory(target)))
        for required in ('controlled.json','assessment.json','seed_scores.csv.gz','seed_contrasts.csv.gz','issue_bounds.csv.gz','paired_intervals.csv.gz'):
            assert required in repro,required
    for n in ('assessment_runtime.json','issue_runtime.json'):
        assert (out/n).exists()
    receipt=dict(status='PASS',freeze_sha256=sha(frozen),driver_sha256=sha(Path(__file__)),
                 controlled_sha256=sha(out/'controlled.json'),elapsed_seconds=perf_counter()-tic,
                 files_staged=sources,prior_files_referenced_in_place=links,workers=workers,stage_cost=runtime,
                 original_training_or_forecast_archives_copied=0,new_training_runs=0,
                 original_forecast_arrays_reused=True,reproduced_files=repro)
    dump(HERE/'reproduction.json',receipt)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--workers',type=int,default=6,choices=range(1,7))
    main(parser.parse_args().workers)
