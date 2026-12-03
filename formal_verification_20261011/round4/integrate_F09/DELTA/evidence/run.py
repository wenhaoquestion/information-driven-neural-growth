"""Bounded metadata/paper-only supervisor; no theorem or experiment commands."""
from pathlib import Path
import sys,time,json,subprocess,os,signal,datetime
w=Path(__file__).resolve().parent
name=sys.argv[1]; cap=float(sys.argv[2]); cmd=sys.argv[3:]
assert name and not (w/'receipts'/f'{name}.json').exists()
used=sum(json.loads(p.read_text())['elapsed_seconds'] for p in (w/'receipts').glob('*.json') if 'elapsed_seconds' in json.loads(p.read_text()))
assert used+cap<=235,(used,cap)
env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
start=time.monotonic();now=datetime.datetime.now(datetime.timezone.utc).isoformat();timed=False
with (w/'receipts'/f'{name}.stdout').open('wb') as out,(w/'receipts'/f'{name}.stderr').open('wb') as err:
 p=subprocess.Popen(cmd,stdout=out,stderr=err,env=env,start_new_session=True)
 try: code=p.wait(timeout=cap)
 except subprocess.TimeoutExpired:
  timed=True;os.killpg(p.pid,signal.SIGKILL);code=p.wait()
try:os.killpg(p.pid,0);absent=False
except ProcessLookupError:absent=True
r={'name':name,'command':cmd,'started_utc':now,'elapsed_seconds':time.monotonic()-start,'cap_seconds':cap,'returncode':code,'timed_out':timed,'process_reaped':True,'group_absent':absent,'max_threads_environment':1}
(w/'receipts'/f'{name}.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r));print((w/'receipts'/f'{name}.stdout').read_text()[-4000:]);print((w/'receipts'/f'{name}.stderr').read_text()[-1000:]);sys.exit(code)
