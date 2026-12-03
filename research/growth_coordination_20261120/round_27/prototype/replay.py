"""Reproduce the allocator study from frozen sources with all historical arrays referenced in place."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from time import perf_counter
from release import HERE,ROOT,R25,R26,doc,dump,sha


def deterministic(out):
    return {p.name for p in out.iterdir() if p.is_file() and 'runtime' not in p.name and not p.name.startswith('.')}


def compare(stage,original,names):
    result={}
    for n in sorted(names):
        a=sha(stage/n);b=sha(original/n)
        if a!=b:raise ValueError(f'Clean reconstruction differed: {n} {a} vs {b}')
        result[n]=a
    return result


def main(workers):
    start=perf_counter();frozen=HERE/'freeze.json';pins=doc(frozen)['sha256'];out=HERE/'results'
    issuance=doc(out/'issuance.json');assert issuance['freeze_sha256']==sha(frozen)
    clocks={};sources=0;links=0
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp).resolve();stage=base/HERE.relative_to(ROOT)
        for n,h in {**pins,frozen.relative_to(ROOT).as_posix():sha(frozen)}.items():
            src=ROOT/n;dest=base/n;dest.parent.mkdir(parents=True,exist_ok=True)
            assert sha(src)==h,n
            if (src.is_relative_to(R25) or src.is_relative_to(R26)) and src.suffix!='.py':
                dest.symlink_to(src);links+=1
            else:
                shutil.copyfile(src,dest);sources+=1
        target=stage/'results'
        env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1')
        for label,command in [('issue',['study.py','issue']),('assessment',['assess.py'])]:
            tick=perf_counter()
            subprocess.run([sys.executable,'-B',*command,str(workers),'--output-dir',str(target)],cwd=stage,env=env,check=True)
            clocks[label]=perf_counter()-tick
            if label=='issue':
                names={v['file'] for v in issuance['stems'].values()}|{'issuance.json'}
                assert deterministic(target)==names,deterministic(target)^names
                compare(target,out,names)
        reproduced=compare(target,out,deterministic(target))
        required={'controlled.json','assessment.json','seed_scores.csv.gz','seed_contrasts.csv.gz','paired_intervals.csv.gz','schedules.csv.gz','issue_bounds.csv.gz'}
        assert required<=set(reproduced)
    dump(HERE/'reproduction.json',dict(status='PASS',freeze_sha256=sha(frozen),controlled_sha256=sha(out/'controlled.json'),
                    driver_sha256=sha(Path(__file__)),workers=workers,files_staged=sources,prior_files_referenced_in_place=links,
                    elapsed_seconds=perf_counter()-start,wall_seconds=clocks,original_training_runs=0,
                    baseline_archives_copied=0,reproduced_files=reproduced))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--workers',type=int,default=4,choices=range(1,7))
    main(parser.parse_args().workers)
