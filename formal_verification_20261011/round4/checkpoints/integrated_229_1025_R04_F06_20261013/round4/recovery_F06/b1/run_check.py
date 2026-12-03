from pathlib import Path
import os,subprocess,time,datetime,json,hashlib,sys
root=Path(__file__).resolve().parents[3]
base=Path(__file__).resolve().parent
stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
env=os.environ.copy();env['PATH']=str(root/'toolchain/lean-4.34.1-darwin_aarch64/bin')+os.pathsep+env['PATH'];env['LEAN_NUM_THREADS']='1';env['OMP_NUM_THREADS']='1';env['OPENBLAS_NUM_THREADS']='1'
assert not (root.parent/'research/continuous_20261012/STOP.json').exists()
assert json.loads((root.parent/'research/continuous_20261012/CONTROL.json').read_text())['mode']=='active'
args=sys.argv[1:]
if args and args[0]=='--checker':
 dep_path=subprocess.check_output(['lake','env','printenv','LEAN_PATH'],cwd=root/'lean',env=env,text=True).strip()
 env['LEAN_PATH']=str(base/'artifacts')+os.pathsep+dep_path;cmd=[str(root/'toolchain/lean-4.34.1-darwin_aarch64/bin/leanchecker')]+args[1:]
else:cmd=['lake','env','lean']+args
(base/(stamp+'.source.lean')).write_bytes((root/'lean/Project/BirthSGDSpectral.lean').read_bytes())
log=base/(stamp+'.log'); start=time.monotonic()
with log.open('w') as f:r=subprocess.run(cmd,cwd=root/'lean',env=env,stdout=f,stderr=subprocess.STDOUT)
receipt={'command':cmd,'cwd':str(root/'lean'),'exit_code':r.returncode,'elapsed_seconds':time.monotonic()-start,'utc':stamp,'lean_threads':1,'log':log.name,'source_hashes':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [root/'lean/Project/BirthSGDSpectral.lean',root/'lean/Project/BirthStep.lean',root.parent/'theory_line_20261011/round4/research/BIRTH_STEP_GEOMETRY.md'] if p.exists() and p.is_relative_to(root)}}
(base/(stamp+'.json')).write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2));print(log.read_text());sys.exit(r.returncode)
