"""One bounded Lean build, with shared-stop checks and immutable invocation receipt."""
from pathlib import Path
import sys, os, subprocess, json, datetime, hashlib, time
root=Path(__file__).resolve().parents[1]; project=root.parent
control=project/'research/continuous_20261012/CONTROL.json'
if (project/'research/continuous_20261012/STOP.json').exists() or json.loads(control.read_text())['mode']!='active':
    raise SystemExit('Research is stopped; no build launched.')
module=sys.argv[1]
assert module.startswith('Project.') and module[8:].replace('_','').isalnum()
source=root/'lean'/Path(*module.split('.')).with_suffix('.lean')
stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
out=root/'round4/builds';out.mkdir(parents=True,exist_ok=True)
log=out/f'{stamp}_{module}.log'
cmd=['lake','--wfail','build',module]
env=os.environ.copy();env.update(PATH=str(root/'toolchain/lean-4.34.1-darwin_aarch64/bin')+os.pathsep+env['PATH'],LEAN_NUM_THREADS='2',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MATHLIB_CACHE_DIR=str(root/'toolchain/mathlib-cache'))
digest=hashlib.sha256(source.read_bytes()).hexdigest();start=time.monotonic()
with log.open('w') as f:
    r=subprocess.run(cmd,cwd=root/'lean',env=env,stdout=f,stderr=subprocess.STDOUT)
receipt={'command':cmd,'mode':'incremental','cwd':str(root/'lean'),'module':module,'source_sha256':digest,'started_utc':stamp,'elapsed_seconds':time.monotonic()-start,'exit_code':r.returncode,'log':str(log.relative_to(root)),'source_unchanged_during_build':digest==hashlib.sha256(source.read_bytes()).hexdigest()}
log.with_suffix('.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2));print(log.read_text()[-16000:])
raise SystemExit(r.returncode)
