from pathlib import Path
import os, subprocess, json, hashlib, time, datetime, sys
r=Path(__file__).resolve().parents[3]; c=r.parent/'research/continuous_20261012'
assert not (c/'STOP.json').exists() and json.loads((c/'CONTROL.json').read_text())['mode']=='active'
p=r/'lean/Project/BirthGeneralRemainder.lean'; out=Path(__file__).resolve().parent; stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'); log=out/(stamp+'.log')
env=os.environ.copy();env.update(PATH=str(r/'toolchain/lean-4.34.1-darwin_aarch64/bin')+os.pathsep+env['PATH'],LEAN_NUM_THREADS='1')
cmd=['lake','env','lean','-DwarningAsError=true','-o','.lake/build/lib/lean/Project/BirthGeneralRemainder.olean','Project/BirthGeneralRemainder.lean']
if len(sys.argv)>1: cmd=['lake','env','lean','-DwarningAsError=true',sys.argv[1]];p=r/'lean'/sys.argv[1]
h=hashlib.sha256(p.read_bytes()).hexdigest(); (out/(stamp+'.source.lean')).write_bytes(p.read_bytes()); start=time.monotonic()
with log.open('w') as f: q=subprocess.run(cmd,cwd=r/'lean',env=env,stdout=f,stderr=subprocess.STDOUT)
receipt=dict(command=cmd,started_utc=stamp,elapsed_seconds=time.monotonic()-start,exit_code=q.returncode,source_sha256=h,unchanged=h==hashlib.sha256(p.read_bytes()).hexdigest(),log=str(log.relative_to(r)))
log.with_suffix('.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt));print(log.read_text())
sys.exit(q.returncode)
