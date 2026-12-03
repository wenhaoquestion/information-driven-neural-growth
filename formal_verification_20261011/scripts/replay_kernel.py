"""Fresh replay using the checker shipped with the pinned Lean toolchain."""
from pathlib import Path
import subprocess, os, json, datetime, hashlib, re, argparse, time

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--log-dir', default='logs')
parser.add_argument('--timeout-seconds', type=float)
args = parser.parse_args()
log_dir = root / args.log_dir
log_dir.mkdir(parents=True, exist_ok=True)
assert not any((root.parent/'research/continuous_20261012'/s).exists() for s in ['STOP','STOP.json'])
assert json.loads((root.parent/'research/continuous_20261012/CONTROL.json').read_text())['mode']=='active'
checked={}
def collect(path):
    checked[str(path.relative_to(root))]=hashlib.sha256(path.read_bytes()).hexdigest()
    for module in re.findall(r'^import (Project\.\w+)',path.read_text(),re.M):
        p=root/'lean'/Path(*module.split('.')).with_suffix('.lean')
        if str(p.relative_to(root)) not in checked:collect(p)
collect(root/'lean/VerifyAll.lean')
env = os.environ.copy()
env.update(PATH=str(root/'toolchain/lean-4.34.1-darwin_aarch64/bin')+os.pathsep+env['PATH'],
           LEAN_NUM_THREADS='2')
cmd = ['lake', 'env', 'leanchecker', '--fresh', 'VerifyAll']
start = datetime.datetime.now(datetime.timezone.utc).isoformat()
clock_start = time.monotonic()
with (log_dir/'kernel_replay.log').open('w') as log:
    try:
        result = subprocess.run(cmd, cwd=root/'lean', env=env, stdout=log, stderr=subprocess.STDOUT, timeout=args.timeout_seconds)
    except subprocess.TimeoutExpired:
        result = subprocess.CompletedProcess(cmd, 124)
manifest = {
    'command': cmd, 'cwd': str(root/'lean'), 'started_utc': start,
    'finished_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'exit_code': result.returncode, 'log': str((log_dir/'kernel_replay.log').relative_to(root)),
    'elapsed_seconds': time.monotonic() - clock_start,
    'assurance': 'Fresh replay by the same Lean kernel; not an independently implemented checker.',
    'mode': 'fresh_same_kernel',
    'project_source_sha256': checked,
    'source_unchanged':all(hashlib.sha256((root/p).read_bytes()).hexdigest()==h for p,h in checked.items())
}
(root/'technical/kernel_replay.json').write_text(json.dumps(manifest, indent=2)+'\n')
print(json.dumps({k:v for k,v in manifest.items() if k!='project_source_sha256'}, indent=2))
raise SystemExit(result.returncode if manifest['source_unchanged'] else 1)
