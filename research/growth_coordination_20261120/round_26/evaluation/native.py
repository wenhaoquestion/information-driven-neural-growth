"""Issue or price the original R25 heads on the fresh two-clock Broadway window."""
import argparse
from datetime import datetime, timezone
import fcntl
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile
from cohorts import HERE, PREVIOUS, paths

ROOT = HERE.parents[3]
SITE = 'broadway_2019'


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def write(path, data):
    with path.open('x') as f:
        json.dump(data, f, indent=2, allow_nan=False)
        f.write('\n')


def expectations(directory):
    issues = {'delayed': [], 'prompt': []}
    with gzip.open(directory/'commitments.jsonl.gz', 'rt') as f:
        for line in f:
            row = json.loads(line)
            if row['kind'] == 'issue':
                assert row['block'] == len(issues[row['clock']])
                issues[row['clock']].append(row['sha256'])
    return dict(issued=issues, work=read(directory/'work.json')['clocks'])


def invoke(directory, definition):
    write(directory/'boundary_config.json', definition)
    env = {k: os.environ[k] for k in ('LANG','LC_ALL','PATH','SYSTEMROOT') if k in os.environ}
    env.update({k: '1' for k in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS')})
    interpreter = directory/PREVIOUS.relative_to(ROOT)/'isolate.py'
    subprocess.run([sys.executable,'-B','-I',str(interpreter)], cwd=directory, env=env, check=True)


def stage(directory, lock):
    archive = PREVIOUS/'execution_files.zip'
    previous = read(PREVIOUS/'implementation_lock.json')
    assert sha(archive) == previous['package_sha256'] == lock['r25_package_sha256']
    names = list(previous['runtime_modules'])
    with zipfile.ZipFile(archive) as z:
        for name in names:
            dest = directory/name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(z.read(name))
            assert sha(dest) == previous['sha256'][name]
    name = str((HERE/'native_worker.py').relative_to(ROOT))
    dest = directory/name
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT/name, dest)
    assert sha(dest) == lock['sha256'][name]
    inp = directory/'site_inputs/feedback.csv.gz'
    inp.parent.mkdir(); shutil.copyfile(paths(SITE)['source']/'feedback.csv.gz', inp)
    assert sha(inp) == lock['feedback_sha256']
    return [*names, name, 'site_inputs/feedback.csv.gz'], name


def execute(out, pricing=False):
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    target = out/('standalone_costs.json' if pricing else 'execution_receipt.json')
    if target.exists():
        raise FileExistsError(target)
    lock = read(HERE/'native_lock.json')
    for name, h in lock['sha256'].items():
        assert sha(ROOT/name) == h, name
    start = datetime.now(timezone.utc).isoformat()
    with tempfile.TemporaryDirectory() as folder, (ROOT/'research/pivot_20261024/TRAINING.lock').open('rb') as mutex:
        fcntl.flock(mutex, fcntl.LOCK_EX)
        work = Path(folder)
        names, module = stage(work, lock)
        args = ['--source', str(work/'site_inputs'), '--output-dir', str(work/'output')]
        if pricing:
            assert read(out/'execution_receipt.json')['site'] == SITE
            write(work/'expectations.json', expectations(out))
            names.append('expectations.json'); args.extend(['--expectations', str(work/'expectations.json')])
        invoke(work, dict(module=module, inputs=names, arguments=args, scenario=SITE, action='price' if pricing else 'issue'))
        result = work/'output'
        if pricing:
            costs = read(result/'standalone_costs.json')
            costs['boundary'] = read(result/'boundary.json')
            costs['execution_receipt_sha256'] = sha(out/'execution_receipt.json')
            write(target, costs)
        else:
            hashes = read(result/'worker_receipt.json')['sha256']
            for name, h in hashes.items():
                assert sha(result/name) == h, name
            for name in (*hashes,'boundary.json','timing.json'):
                shutil.copyfile(result/name,out/name)
            write(target, dict(status='passed',site=SITE,started_utc=start,finished_utc=datetime.now(timezone.utc).isoformat(),
                   protocol_lock_sha256=sha(HERE/'protocol_lock.json'),native_lock_sha256=sha(HERE/'native_lock.json'),
                   deterministic=[*hashes,'boundary.json'],sha256={**hashes,**{n:sha(out/n) for n in ('boundary.json','timing.json')}},
                   intended_warm_hours=17516,intended_scored_hours=17540,scope='Frozen R25 worker and original native module bytes, new period and released feedback only.'))
    print(SITE,target.name,sha(target),flush=True)

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output-dir',type=Path,default=paths(SITE)['native']);p.add_argument('--prices-only',action='store_true')
    a=p.parse_args();execute(a.output_dir,a.prices_only)
