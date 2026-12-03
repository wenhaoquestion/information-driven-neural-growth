"""Bounded incremental commands only; no dependency builds or checker admission here."""
import argparse,datetime,json,os,pathlib,signal,subprocess,time
W=pathlib.Path(__file__).resolve().parent; B=W.parents[1]; R=B.parent
def read(p): return json.loads(p.read_text())
def control():
 c=R/'research/continuous_20261012'
 assert read(c/'CONTROL.json')['mode']=='active'
 assert not any((c/n).exists() for n in ('STOP','STOP.json'))
p=argparse.ArgumentParser();p.add_argument('owner');p.add_argument('tag');p.add_argument('cap',type=float);p.add_argument('command',nargs=argparse.REMAINDER);a=p.parse_args()
caps={'deletion':250,'endpoints':250,'root':250,'semantic':45,'review':65}
used=sum(read(q)['elapsed_seconds'] for q in (W/'runs').glob(a.owner+'-*/RECEIPT.json'))
assert a.cap>=2 and used+a.cap<=caps[a.owner],(used,a.cap,caps[a.owner])
control(); d=W/'runs'/f'{a.owner}-{a.tag}';d.mkdir();t=time.monotonic()
policy=read(B/'round4/replay_F08/env_recovery03/ENVIRONMENT_POLICY.json');env=policy['effective_environment'].copy();env['LEAN_NUM_THREADS']='1'
cmd=a.command[1:] if a.command[0]=='--' else a.command
assert not any('leanchecker' in x for x in cmd),'Fresh replay requires separate root admission'
cmd=[str(B/'toolchain/lean-4.34.1-darwin_aarch64/bin/lean') if x=='LEAN' else x for x in cmd]
proc=None;code=None;reason=None
try:
 with (d/'stdout.log').open('w') as out,(d/'stderr.log').open('w') as err:
  proc=subprocess.Popen(cmd,cwd=B/'lean',env=env,stdout=out,stderr=err,start_new_session=True)
  (d/'RUNNING.json').write_text(json.dumps({'pid':proc.pid,'command':cmd,'cap':a.cap}))
  while proc.poll() is None:
   control()
   if time.monotonic()-t>a.cap-1: reason='timeout';break
   if sum((d/n).stat().st_size for n in ('stdout.log','stderr.log'))>4*1024**2: reason='log_limit';break
   time.sleep(.05)
except BaseException as e: reason=repr(e)
finally:
 if proc is not None:
  if proc.poll() is None:
   try: os.killpg(proc.pid,signal.SIGKILL)
   except ProcessLookupError: pass
  try: code=proc.wait(timeout=.7)
  except subprocess.TimeoutExpired: reason='cleanup_unknown'
  try: os.killpg(proc.pid,0);absent=False
  except ProcessLookupError: absent=True
 else: absent=True
 elapsed=time.monotonic()-t
 x={'owner':a.owner,'tag':a.tag,'command':cmd,'elapsed_seconds':elapsed,'cap_seconds':a.cap,'returncode':code,'reason':reason,'process_reaped':code is not None,'group_absent':absent,'success':code==0 and reason is None and absent,'environment_policy_reference':'../replay_F08/env_recovery03/ENVIRONMENT_POLICY.json','override':{'LEAN_NUM_THREADS':'1'},'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 (d/'RECEIPT.json').write_text(json.dumps(x,indent=2)+'\n');print(json.dumps(x))
 if (d/'stdout.log').exists(): print((d/'stdout.log').read_text()[-16000:])
 if (d/'stderr.log').exists(): print((d/'stderr.log').read_text()[-4000:])
raise SystemExit(0 if x['success'] else 1)
