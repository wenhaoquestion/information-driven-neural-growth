"""Bound and record each preparation/finalization subprocess including cleanup."""
import argparse, datetime, json, os, signal, subprocess, time
from pathlib import Path
W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent
p=argparse.ArgumentParser();p.add_argument('--id',required=True);p.add_argument('--timeout',type=float,default=60);p.add_argument('--cwd',default=str(B/'lean'));p.add_argument('command',nargs=argparse.REMAINDER);a=p.parse_args()
command=a.command[1:] if a.command[:1]==['--'] else a.command
assert command
assert json.loads((R/'research/continuous_20261012/CONTROL.json').read_text())['mode']=='active'
assert not any((R/'research/continuous_20261012'/n).exists() for n in ['STOP','STOP.json'])
D=W/'helpers'/a.id;D.mkdir(parents=True,exist_ok=False)
env=dict(os.environ,PATH=str(B/'toolchain/lean-4.34.1-darwin_aarch64/bin')+':'+os.environ['PATH'],LEAN_NUM_THREADS='2')
started=datetime.datetime.now(datetime.timezone.utc).isoformat();t=time.monotonic();terminated=None
with (D/'stdout.log').open('w') as out,(D/'stderr.log').open('w') as err:
    proc=subprocess.Popen(command,cwd=a.cwd,env=env,stdout=out,stderr=err,start_new_session=True)
    while proc.poll() is None:
        if any((R/'research/continuous_20261012'/n).exists() for n in ['STOP','STOP.json']):terminated='STOP';break
        if time.monotonic()-t>=a.timeout:terminated='timeout';break
        time.sleep(.05)
    if terminated:
        os.killpg(proc.pid,signal.SIGKILL)
    code=proc.wait();elapsed=time.monotonic()-t
receipt={'id':a.id,'command':command,'cwd':a.cwd,'started_utc':started,'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds_including_reap':elapsed,'returncode':code,'normal_exit_zero':code==0 and terminated is None,'terminated':terminated,'pid':proc.pid,'process_reaped':True,'thread_environment':{'LEAN_NUM_THREADS':'2'},'stdout':str((D/'stdout.log').relative_to(B)),'stderr':str((D/'stderr.log').relative_to(B))}
(D/'RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
if code or terminated: print((D/'stderr.log').read_text()[-6000:]);raise SystemExit(code if code>0 else 124)
