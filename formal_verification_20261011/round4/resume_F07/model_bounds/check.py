import os,sys,time,json,hashlib,subprocess,datetime,shutil
from pathlib import Path
root=Path(__file__).resolve().parents[3]
repo=root.parent
out=Path(__file__).resolve().parent
control=json.loads((repo/'research/continuous_20261012/CONTROL.json').read_text())
assert control['mode']=='active'
assert not (repo/'research/continuous_20261012/STOP.json').exists()
prior=list(out.glob('attempt_*/RECEIPT.json'))
used=sum(json.loads(p.read_text())['elapsed_seconds'] for p in prior)
remaining=350-used
assert remaining>2,(used,remaining)
n=len(prior)+1
attempt=out/f'attempt_{n:02d}'
attempt.mkdir()
module=sys.argv[1]
source=root/'lean'/module
for name in ['BirthWitnessGeometry','BirthWitnessModel','BirthWitnessBounds']:
 p=root/'lean/Project'/f'{name}.lean'
 shutil.copy2(p,attempt/p.name)
if not str(source).endswith(tuple(n+'.lean' for n in ['BirthWitnessGeometry','BirthWitnessModel','BirthWitnessBounds'])):
 shutil.copy2(source,attempt/source.name)
hashfn=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before=hashfn(source)
bin=root/'toolchain/lean-4.34.1-darwin_aarch64/bin'
env=dict(os.environ,PATH=str(bin)+':'+os.environ['PATH'],LEAN_NUM_THREADS='1')
cmd=[str(bin/'lake'),'env','lean','-j1','-DwarningAsError=true']
if module.startswith('Project/'):
 cmd+=['-o',str(root/'lean/.lake/build/lib/lean'/Path(module).with_suffix('.olean'))]
cmd+=[module]
started=datetime.datetime.now(datetime.timezone.utc).isoformat()
t=time.perf_counter()
with (attempt/'build.log').open('w') as log:
 try:
  result=subprocess.run(cmd,cwd=root/'lean',env=env,stdout=log,stderr=subprocess.STDOUT,timeout=min(remaining-1,90))
  status=result.returncode
 except subprocess.TimeoutExpired:
  status='timeout'
elapsed=time.perf_counter()-t
receipt=dict(attempt=n,module=module,command=cmd,cwd=str(root/'lean'),started_utc=started,elapsed_seconds=elapsed,cumulative_seconds=used+elapsed,budget_seconds=350,exit_code=status,source_sha256=before,source_unchanged=before==hashfn(source),threads=1,dependencies_rebuilt=False,source_snapshots={p.name:hashfn(p) for p in attempt.glob('*.lean')})
(attempt/'RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
print((attempt/'build.log').read_text())
