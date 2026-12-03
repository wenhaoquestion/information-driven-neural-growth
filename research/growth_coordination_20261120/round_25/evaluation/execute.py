"""Stage and issue a single frozen feedback-only historical site, or price its arms separately."""
import argparse
from datetime import datetime,timezone
import fcntl
import gzip
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.append(str(HERE.parents[1]/'round_18/evaluation'))
from storage import sha,write_json

def read(f):return json.loads(f.read_bytes())

def expectations(directory):
    rows={'delayed':[],'prompt':[]}
    with gzip.open(directory/'commitments.jsonl.gz','rt') as f:
        for line in f:
            z=json.loads(line)
            if z['kind']=='issue':
                assert z['block']==len(rows[z['clock']]);rows[z['clock']].append(z['sha256'])
    return dict(issued=rows,work=read(directory/'work.json')['clocks'])

def execute(site,out,pricing=False):
    from transfer_check import compare
    out=out.resolve();out.mkdir(parents=True,exist_ok=True)
    lock=read(HERE/'implementation_lock.json');package=HERE/'execution_files.zip'
    assert sha(package)==lock['package_sha256']
    for name,wanted in lock['sha256'].items():
        assert sha(ROOT/name)==wanted,name
    target='standalone_costs.json' if pricing else 'execution_receipt.json'
    if (out/target).exists():raise FileExistsError(out/target)
    start=datetime.now(timezone.utc).isoformat()
    with tempfile.TemporaryDirectory() as temp,(ROOT/'research/pivot_20261024/TRAINING.lock').open('rb') as mutex:
        fcntl.flock(mutex,fcntl.LOCK_EX)
        directory=Path(temp);names=list(lock['runtime_modules'])
        with zipfile.ZipFile(package) as z:
            for k in names:
                f=directory/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z.read(k))
                assert sha(f)==lock['sha256'][k]
        src=directory/'site_inputs';src.mkdir()
        for n in ('feedback.csv.gz',):
            orig=HERE/'source'/site/n;dest=src/n;shutil.copyfile(orig,dest)
            assert sha(dest)==lock['sha256'][str(orig.relative_to(ROOT))]
            names.append(str(dest.relative_to(directory)))
        cli=['--site',site,'--source',str(src),'--output-dir',str(directory/'output')]
        if pricing:
            assert read(out/'execution_receipt.json')['site']==site
            write_json(directory/'expectations.json',expectations(out))
            names.append('expectations.json');cli+=['--expectations',str(directory/'expectations.json')]
        entry=HERE.relative_to(ROOT)
        write_json(directory/'boundary_config.json',dict(module=str(entry/'public_worker.py'),inputs=names,
            arguments=cli,scenario=site,action='price' if pricing else 'issue'))
        env={k:os.environ[k] for k in ('LANG','LC_ALL','PATH','SYSTEMROOT') if k in os.environ}
        env.update({k:'1' for k in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS')})
        subprocess.run([sys.executable,'-B','-I',str(directory/entry/'isolate.py')],cwd=directory,env=env,check=True)
        result=directory/'output'
        if pricing:
            costs=read(result/target);costs['boundary']=read(result/'boundary.json')
            costs['execution_receipt_sha256']=sha(out/'execution_receipt.json')
            write_json(out/target,costs)
        else:
            rec=read(result/'worker_receipt.json');checks=rec['sha256']
            for n,h in checks.items():assert sha(result/n)==h
            for n in [*checks,'boundary.json','timing.json']:
                shutil.copyfile(result/n,out/n)
            extra=[]
            if site=='fremont':
                write_json(out/'transfer_check.json',compare(out/'panels.csv.gz'));extra.append('transfer_check.json')
            data=dict(status='passed',site=site,started_utc=start,finished_utc=datetime.now(timezone.utc).isoformat(),
                implementation_lock_sha256=sha(HERE/'implementation_lock.json'),protocol_lock_sha256=sha(HERE/'protocol_lock.json'),
                deterministic=[*checks,'boundary.json',*extra],sha256={**checks,**{n:sha(out/n) for n in ('boundary.json','timing.json',*extra)}},
                platform=platform.platform(),python=platform.python_version(),intended_warm_hours=(17540 if site=='broadway' else 17516),
                intended_scored_hours=(17516 if site=='broadway' else 17540))
            write_json(out/target,data)
    print(site,target,sha(out/target),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--site',required=True,choices=('broadway','fremont'))
    p.add_argument('--output-dir',type=Path);p.add_argument('--prices-only',action='store_true');a=p.parse_args()
    execute(a.site,a.output_dir or HERE/a.site,a.prices_only)
