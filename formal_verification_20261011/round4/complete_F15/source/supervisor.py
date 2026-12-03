"""Bounded F14 process supervisor. Unknown observations never imply absence/success."""
import datetime, hashlib, json, os, selectors, signal, subprocess, time
from pathlib import Path

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,x):
 p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
 raw=(json.dumps(x,indent=2)+'\n').encode(); assert len(raw)<1024*1024
 with p.open('xb') as f: f.write(raw); f.flush(); os.fsync(f.fileno())
def snapshot():
 p=subprocess.run(['/bin/ps','-axo','pid=,ppid=,pgid=,uid=,stat=,lstart=,comm='],capture_output=True,text=True,timeout=1,env={'PATH':'/usr/bin:/bin','LC_ALL':'C'})
 if p.returncode: raise RuntimeError('ps observation unavailable: '+p.stderr[:200])
 rows=[]
 for line in p.stdout.splitlines():
  s=line.split(None,10)
  if len(s)!=11: raise RuntimeError('unparseable ps row')
  rows.append(dict(pid=int(s[0]),ppid=int(s[1]),pgid=int(s[2]),uid=int(s[3]),state=s[4],start=' '.join(s[5:10]),command=s[10]))
 return rows

def execute(directory,command,cwd,env,control,cap=900,execution_timeout=894):
 d=Path(directory); d.mkdir(exist_ok=False,parents=True)
 t=time.monotonic(); proc=None; reaped=False; code=None; usage=None; error=None; termination=None
 wait_ownership_lost=False
 group_state='unknown'; observations=[]; errors=[]; streams=selectors.DefaultSelector(); written=0; limit=8*1024*1024
 def record_error(kind,e):
  v=kind+':'+repr(e)
  if v not in errors and len(errors)<32: errors.append(v)
 def reap():
  nonlocal reaped,code,usage,wait_ownership_lost
  if proc is None or reaped:return
  try:
   pid,status,u=os.wait4(proc.pid,os.WNOHANG)
   if pid:
    code=os.waitstatus_to_exitcode(status);proc.returncode=code;reaped=True
    usage={'user_seconds':u.ru_utime,'system_seconds':u.ru_stime,'max_rss_bytes_macos':u.ru_maxrss}
  except (OSError,ChildProcessError) as e:
   if isinstance(e,ChildProcessError):wait_ownership_lost=True
   record_error('reap_unknown',e)
 def group():
  nonlocal group_state
  try:
   rows=[r for r in snapshot() if r['pgid']==proc.pid]
   group_state='absent' if not rows else 'present'
   observations.append({'elapsed':time.monotonic()-t,'members':rows})
   if len(observations)>12: observations.pop(1)
   return rows
  except (OSError,RuntimeError,subprocess.SubprocessError) as e:
   group_state='unknown';record_error('group_observation_unknown',e);return None
 def drain():
  nonlocal written,termination
  for key,_ in streams.select(0):
   b=os.read(key.fd,65536)
   if not b:streams.unregister(key.fileobj);key.fileobj.close();continue
   if written+len(b)>limit:
    termination='log_limit';b=b[:max(0,limit-written)]
   key.data.write(b);written+=len(b)
 def kill_owned():
  # An unreaped direct child PID cannot be reused. Never signal a historical/reaped PID.
  if proc is None or reaped or wait_ownership_lost:return
  rows=group()
  leader=next((r for r in (rows or []) if r['pid']==proc.pid),None)
  try:
   if leader and leader['ppid']==os.getpid() and leader['uid']==os.getuid() and leader['pgid']==proc.pid:
    os.killpg(proc.pid,signal.SIGKILL)
   elif rows is None and os.getpgid(proc.pid)==proc.pid: os.killpg(proc.pid,signal.SIGKILL)
   else: os.kill(proc.pid,signal.SIGKILL)
  except ProcessLookupError:pass
  except OSError as e:record_error('owned_signal_failed',e)
 out=err=None
 try:
  control();snapshot() # fail before spawn when process observation is unavailable
  assert cap<=900 and execution_timeout<=cap-5
  assert env['LEAN_NUM_THREADS']=='2' and not any(k.startswith(('DYLD_','LD_')) for k in env)
  out=(d/'stdout.log').open('xb');err=(d/'stderr.log').open('xb')
  proc=subprocess.Popen(command,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
  write(d/'RUNNING.json',{'pid':proc.pid,'pgid':proc.pid,'parent':os.getpid(),'argv':command,'cwd':cwd,'environment_sha256':hashlib.sha256(json.dumps(env,sort_keys=True).encode()).hexdigest(),'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cap':cap})
  for s,f in [(proc.stdout,out),(proc.stderr,err)]:os.set_blocking(s.fileno(),False);streams.register(s,selectors.EVENT_READ,f)
  while True:
   drain();control();elapsed=time.monotonic()-t
   rows=group()
   if rows is None:termination='observation_unknown';break
   leader=next((r for r in rows if r['pid']==proc.pid),None)
   if leader is None:
    reap();termination='leader_identity_missing';break
   if leader['state'].startswith('Z'):
    if len(rows)>1:
     termination='remaining_owned_group';kill_owned()
    reap();break
   if elapsed>=execution_timeout:termination='timeout';break
   if termination:break
   time.sleep(.2)
 except BaseException as e:error=repr(e)
 finally:
  if proc is not None:
   if not reaped:kill_owned()
   while time.monotonic()-t<cap-1.3:
    # Probe errors cannot prevent independent wait4 calls or log draining.
    reap()
    try:drain()
    except OSError as e:record_error('log_read',e)
    group()
    if reaped and group_state=='absent' and not streams.get_map():break
    time.sleep(.05)
   if group_state!='absent':record_error('cleanup_unresolved',RuntimeError(group_state))
  for key in list(streams.get_map().values()):key.fileobj.close()
  streams.close()
  for f in [out,err]:
   if f:f.flush();os.fsync(f.fileno());f.close()
  elapsed=time.monotonic()-t
  success=proc is not None and code==0 and reaped and group_state=='absent' and not errors and not error and not termination and elapsed<=cap
  result={'success':success,'returncode':code,'process_reaped':reaped,'wait_ownership_lost':wait_ownership_lost,'group_state':group_state,'group_absent':group_state=='absent','cleanup_known':reaped and group_state=='absent','error':error,'termination':termination,'observation_errors':errors,'process_observations':observations,'pid':proc.pid if proc else None,'command':command,'cwd':cwd,'environment':env,'cap_seconds':cap,'execution_timeout_seconds':execution_timeout,'elapsed_seconds_including_cleanup':elapsed,'within_cap':elapsed<=cap,'usage':usage,'output_bytes':written,'supervisor_sha256':sha(__file__),'observed_budget_not_OS_hard_realtime':True}
  write(d/'RECEIPT.json',result)
 return result
