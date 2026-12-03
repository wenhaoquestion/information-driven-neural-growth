from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,time
base=Path(__file__).resolve().parent;root=base.parents[3]
assert not (root.parent/'research/continuous_20261012/STOP.json').exists()
assert json.loads((root.parent/'research/continuous_20261012/CONTROL.json').read_text())['mode']=='active'
env=os.environ.copy();env.update(PATH=str(root/'toolchain/lean-4.34.1-darwin_aarch64/bin')+os.pathsep+env['PATH'],LEAN_NUM_THREADS='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
cmd=['lake','env','lean','-DwarningAsError=true']+sys.argv[1:];p=(root/'lean'/sys.argv[-1]).resolve();h=hashlib.sha256(p.read_bytes()).hexdigest();stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');(base/(stamp+'.source.lean')).write_bytes(p.read_bytes());start=time.monotonic();log=base/(stamp+'.log')
with log.open('w') as f:r=subprocess.run(cmd,cwd=root/'lean',env=env,stdout=f,stderr=subprocess.STDOUT)
receipt={'command':cmd,'cwd':str(root/'lean'),'exit_code':r.returncode,'elapsed_seconds':time.monotonic()-start,'utc':stamp,'lean_threads':1,'assigned_compiler_slot':2,'log':log.name,'input_source':str(p),'input_sha256':h,'input_unchanged':hashlib.sha256(p.read_bytes()).hexdigest()==h}
(base/(stamp+'.json')).write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2));print(log.read_text());sys.exit(r.returncode)
