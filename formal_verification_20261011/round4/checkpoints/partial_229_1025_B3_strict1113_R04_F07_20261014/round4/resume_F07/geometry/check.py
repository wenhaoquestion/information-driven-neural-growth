import fcntl
import os,sys,time,json,hashlib,subprocess,datetime,shutil
from pathlib import Path
root=Path(__file__).resolve().parents[3]
work=root/'lean'
out=Path(__file__).resolve().parent
lock=(out/'compiler.lock').open('w')
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
receipts=list(out.glob('attempt_*/receipt.json'))
used=sum(json.loads(p.read_text())['elapsed_seconds'] for p in receipts)
if used>=360: raise SystemExit(f'BUDGET EXHAUSTED {used}')
control=root.parent/'research/continuous_20261012'
assert not list(control.glob('*STOP*')), 'STOP found'
assert json.loads((control/'CONTROL.json').read_text())['mode']=='active'
module=sys.argv[1]
src=(out/(module+'.lean')) if module in ['Audit','Definitions'] else work/(module.replace('.','/')+'.lean')
attempt=out/('attempt_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
attempt.mkdir()
shutil.copy2(src,attempt/src.name)
sha=hashlib.sha256(src.read_bytes()).hexdigest()
env=dict(os.environ);env['PATH']=str(root/'toolchain/lean-4.34.1-darwin_aarch64/bin')+':'+env['PATH'];env['LEAN_NUM_THREADS']='1'
cmd=['lake','env','lean','-j1','-DwarningAsError=true','-o',str(work/'.lake/build/lib/lean'/Path(*module.split('.')).with_suffix('.olean')),str(src)]
if module in ['Audit','Definitions']: cmd=['lake','env','lean','-j1','-DwarningAsError=true',str(src)]
(attempt/'command.json').write_text(json.dumps({'argv':cmd,'cwd':str(work),'source_sha256':sha,'budget_used_before':used},indent=2)+'\n')
t=time.monotonic()
with (attempt/'compiler.log').open('w') as f:
 try:
  result=subprocess.run(cmd,cwd=work,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=max(1,360-used));code=result.returncode
 except subprocess.TimeoutExpired: code=124
elapsed=time.monotonic()-t
receipt={'module':module,'source_sha256':sha,'exit_code':code,'elapsed_seconds':elapsed,'cumulative_compiler_command_wall_seconds':used+elapsed,'argv':cmd,'cwd':str(work),'source_unchanged_during_check':hashlib.sha256(src.read_bytes()).hexdigest()==sha}
(attempt/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt));print((attempt/'compiler.log').read_text());sys.exit(code)
