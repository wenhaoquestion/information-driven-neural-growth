"""E09 independent macOS observer; one fixed fake slot and one Stage2 slot.

Cooperative pinned source, observed deadlines, no OS hard-real-time claim.
C is a direct child/session identity anchor, unreaped until all census/signals end.
"""
from pathlib import Path
import ctypes
import errno
import hashlib
import json
import os
import select
import signal
import stat
import sys
import time

BASE = Path(__file__).absolute().parent
CONTROL = BASE.parents[2] / 'research/continuous_20261012'
SLOTS = {'metadata': ('R04-E10-METADATA01', 'R04_E10_METADATA01', 'METADATA_PLAN.json'),
         'fake': ('R04-E10-FAKE01', 'R04_E10_FAKE01', 'NEXT_BATCH_PLAN.json'),
         'stage2': ('R04-E10-STAGE2-01', 'R04_E10_STAGE2_01', 'STAGE2_PLAN.json')}
NS = 1_000_000_000

def encode(v):
    return (json.dumps(v, sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()

def safe_path(path, missing=False):
    path = Path(path)
    if not path.is_absolute() or '..' in path.parts:
        raise RuntimeError('absolute normalized path required')
    current = Path(path.anchor)
    for i, part in enumerate(path.parts[1:]):
        current /= part
        try: info = current.lstat()
        except FileNotFoundError:
            if missing and i == len(path.parts)-2: return path
            raise
        if stat.S_ISLNK(info.st_mode): raise RuntimeError('symlink component')
        if i < len(path.parts)-2 and not stat.S_ISDIR(info.st_mode):
            raise RuntimeError('non-directory ancestor')
    return path

def read(path, cap=262144):
    safe_path(path)
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        info=os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink!=1 or info.st_size>cap:
            raise RuntimeError('read size/type/link bound')
        raw=bytearray()
        while len(raw)<=cap:
            chunk=os.read(fd,min(65536,cap+1-len(raw)))
            if not chunk: break
            raw.extend(chunk)
        if len(raw)!=info.st_size or len(raw)>cap: raise RuntimeError('changed/overflowing read')
        return bytes(raw)
    finally: os.close(fd)

def check_control():
    if any(os.path.lexists(CONTROL/n) for n in ('STOP','STOP.json')):
        raise RuntimeError('live STOP')
    c=json.loads(read(CONTROL/'CONTROL.json',1048576))
    if c.get('mode')!='active' or not any(w.get('role')=='experiments' and
          w.get('thread_id')=='01a162e0-7b20-7833-96d1-9d90d0579895' for w in c.get('workers',[])):
        raise RuntimeError('inactive CONTROL or ownership changed')

class Partition:
    # 8 KiB claim + 8 KiB console + 24 KiB receipt + 8 KiB failure;
    # remaining 16 KiB reserves post-write tool capture/closure metadata.
    CAPS={'CLAIM.json':8192,'CONSOLE.log':8192,'RECEIPT.json':24576,'FAILURE.json':8192}
    def __init__(self,root): self.root=root; self.debited=0
    def write(self,name,raw):
        if name not in self.CAPS or len(raw)>self.CAPS[name] or self.debited+len(raw)>49152:
            raise RuntimeError('outer pre-write byte bound')
        self.debited+=len(raw)  # never refunded on failure
        p=safe_path(self.root/name,missing=True)
        fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        try:
            view=memoryview(raw)
            while view:
                n=os.write(fd,view)
                if n<=0: raise RuntimeError('outer short write')
                view=view[n:]
            os.fsync(fd)
        finally: os.close(fd)
        fd=os.open(self.root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try: os.fsync(fd)
        finally: os.close(fd)
        if read(p,self.CAPS[name])!=raw: raise RuntimeError('outer readback mismatch')

def session_members(sid):
    """Bounded ALL_PIDS + getsid census; permission/overflow/unknown fails."""
    lib=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True)
    f=lib.proc_listpids
    f.argtypes=[ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_int]
    f.restype=ctypes.c_int
    buf=(ctypes.c_int*32768)()
    ctypes.set_errno(0)
    n=f(1,0,buf,ctypes.sizeof(buf))
    if n<0 or (n==0 and ctypes.get_errno()) or n>=ctypes.sizeof(buf) or n%ctypes.sizeof(ctypes.c_int):
        raise RuntimeError('uncertain/truncated all-process census')
    members=[]
    for pid in buf[:n//ctypes.sizeof(ctypes.c_int)]:
        if pid<=0: continue
        try: actual=os.getsid(pid)
        except ProcessLookupError: continue  # exited between enumeration and lookup
        if actual==sid: members.append(pid)
    if len(members)>5: raise RuntimeError('unexpected session cardinality')
    return sorted(set(members))

def run(mode,expected_admission_hash):
    if mode not in SLOTS or sys.platform!='darwin' or not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise RuntimeError('fixed mode / isolated macOS runtime required')
    attempt,stem,plan_name=SLOTS[mode]
    safe_path(BASE/'outer_runs'); safe_path(BASE/'check_runs'); safe_path(BASE/'admissions')
    root=BASE/'outer_runs'/stem
    # Consumption before admission preflight; even empty/partial slot prevents reuse.
    start=time.monotonic_ns(); deadline=start+135*NS
    safe_path(root,missing=True);root.mkdir(mode=0o700,exist_ok=False)
    partition=Partition(root)
    partition.write('CLAIM.json',encode(dict(schema='E10-outer-consumption-v1',attempt_id=attempt,
        mode=mode,started_ns=start,outer_pid=os.getpid(),admission_sha256=expected_admission_hash,
        consumed=True,never_retry=True)))
    pid=None;reaped=False;exit_code=None;exit_seen=False;session_clear=False
    pipe=None;writefd=None;pipe_open=False;queue=None;console=bytearray();truncated=False
    failure=None;term_at=None;killed=False;seen=set();stopped=False
    inner=None;terminal=None;events=[];signals=[];previous={};interrupted=[None]
    admission=None;plan=None
    try:
        check_control()
        ap=BASE/'admissions'/(attempt+'.json');raw=read(ap)
        if hashlib.sha256(raw).hexdigest()!=expected_admission_hash:
            raise RuntimeError('admission SHA256 mismatch')
        admission=json.loads(raw); plan=json.loads(read(BASE/plan_name))
        if admission['decision']!='approved_once' or admission['attempt_id']!=attempt or admission['mode']!=mode:
            raise RuntimeError('admission fixed slot mismatch')
        if str(Path(sys.executable).absolute())!=plan['runtime']['path']:
            raise RuntimeError('outer runtime path differs')
        if hashlib.sha256(read(plan['runtime']['path'],134217728)).hexdigest()!=plan['runtime']['sha256']:
            raise RuntimeError('runtime pin differs')
        if admission['runtime']!=plan['runtime'] or admission['environment']!=plan['environment']:
            raise RuntimeError('runtime/environment plan differs')
        for key in ('worker_argv','numeric_argv','import_paths','cwd','output_root','overhead_root','claim_path','expected_report','supervised_call'):
            if admission[key]!=plan[key]: raise RuntimeError('plan differs: '+key)
        if plan['admission_path']!=str(ap):raise RuntimeError('admission path differs')
        freeze=json.loads(read(BASE/'SOURCE_FREEZE.json'))
        for path,sha in freeze['sources'].items():
            if admission['source_files'].get(path)!=sha:raise RuntimeError('missing frozen source')
        required=[BASE/'outer.py',BASE/'launcher.py',BASE/'SOURCE_FREEZE.json',BASE/'NEXT_BATCH_PLAN.json',
                  BASE/'STAGE2_PLAN.json',BASE/'METADATA_PLAN.json',BASE/'FINAL_REVIEW.json',BASE/'FINAL_REVIEW.md']
        if any(str(p) not in admission['source_files'] for p in required):raise RuntimeError('unbound observer/plan/review')
        for path,sha in admission['source_files'].items():
            if hashlib.sha256(read(path,16*1024**2)).hexdigest()!=sha:raise RuntimeError('source pin differs: '+path)
        review=json.loads(read(BASE/'FINAL_REVIEW.json'))
        if review.get('execution_source_decision')!='accepted_for_exact_e10_slots':
            raise RuntimeError('independent source acceptance absent')
        if mode in ('fake','stage2'):
            p=str(BASE/'review/METADATA_EVIDENCE_REVIEW.json')
            intake=json.loads(read(p))
            if intake.get('decision')!='accepted_startup_metadata':raise RuntimeError('metadata evidence intake absent')
            if admission['source_files'].get(p)!=hashlib.sha256(read(p)).hexdigest():raise RuntimeError('metadata intake pin missing')
        if mode=='stage2':
            intake=json.loads(read(BASE/'review/FAKE_EVIDENCE_REVIEW.json'))
            if intake.get('decision')!='accepted_engineering_fake':raise RuntimeError('fake evidence intake absent')
            p=str(BASE/'review/FAKE_EVIDENCE_REVIEW.json')
            if admission['source_files'].get(p)!=hashlib.sha256(read(p)).hexdigest():raise RuntimeError('fake intake pin missing')
        argv=plan['coordinator_argv_template'][:]
        if argv[-1]!='COORDINATOR_ISSUED_ADMISSION_SHA256':raise RuntimeError('unexpected argv template')
        argv[-1]=expected_admission_hash
        if argv[:4]!=[plan['runtime']['path'],'-I','-S','-B']:raise RuntimeError('C startup flags')
        for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):
            previous[sig]=signal.signal(sig,lambda s,f:interrupted.__setitem__(0,s))
        readfd,writefd=os.pipe();pipe=readfd
        os.set_blocking(readfd,False);pipe_open=True
        pid=os.fork()
        if pid==0:
            try:
                os.close(readfd);os.setsid()
                for sig in previous:signal.signal(sig,signal.SIG_DFL)
                null=os.open('/dev/null',os.O_RDONLY);os.dup2(null,0);os.close(null)
                os.dup2(writefd,1);os.dup2(writefd,2);os.close(writefd)
                os.chdir(plan['cwd'])
                os.kill(os.getpid(),signal.SIGSTOP)
                os.execve(argv[0],argv,plan['environment'])
            except BaseException:
                os._exit(126)
        os.close(writefd);writefd=None
        # No child-side target execution/fork before this handshake.
        while time.monotonic_ns()<min(start+5*NS,deadline):
            found,status=os.waitpid(pid,os.WNOHANG|os.WUNTRACED)
            if found:
                if os.WIFSTOPPED(status) and os.WSTOPSIG(status)==signal.SIGSTOP:
                    stopped=True;break
                if os.WIFEXITED(status) or os.WIFSIGNALED(status):
                    reaped=True;exit_code=os.waitstatus_to_exitcode(status)
                    raise RuntimeError('C exited before stop handshake')
                raise RuntimeError('unexpected child stop; identity remains unreaped')
            if interrupted[0] is not None:raise RuntimeError('outer signal during handshake')
            check_control();time.sleep(.01)
        if not stopped or os.getsid(pid)!=pid or os.getpgid(pid)!=pid:
            raise RuntimeError('C session/stop handshake failed')
        queue=select.kqueue()
        event=select.kevent(pid,filter=select.KQ_FILTER_PROC,flags=select.KQ_EV_ADD|select.KQ_EV_ENABLE,
                            fflags=select.KQ_NOTE_EXIT)
        queue.control([event],0,0)  # registered while exact child is stopped
        os.kill(pid,signal.SIGCONT)
        events.append({'event':'registered_before_continue','at_ns':time.monotonic_ns(),'pid':pid})
        while time.monotonic_ns()<start+134*NS:
            now=time.monotonic_ns()
            if interrupted[0] is not None and failure is None:failure='outer signal '+str(interrupted[0])
            try:check_control()
            except BaseException as exc:
                if failure is None:failure=str(exc)
            if now>=start+122*NS and failure is None:failure='external work cutoff'
            if failure is not None and term_at is None and not exit_seen:
                os.kill(pid,signal.SIGTERM);signals.append({'signal':'TERM','at_ns':now});term_at=now
            if term_at is not None and now>=min(term_at+2*NS,start+124*NS) and not killed and not exit_seen:
                os.kill(pid,signal.SIGKILL);signals.append({'signal':'KILL','at_ns':now});killed=True
            if not exit_seen:
                for e in queue.control(None,1,0):
                    if e.ident!=pid or e.filter!=select.KQ_FILTER_PROC or not (e.fflags&select.KQ_NOTE_EXIT):
                        raise RuntimeError('unexpected C event')
                    exit_seen=True;events.append({'event':'C_exit_notification','at_ns':time.monotonic_ns()})
            if pipe_open:
                try:chunk=os.read(pipe,4096)
                except BlockingIOError:chunk=None
                if chunk==b'':pipe_open=False
                elif chunk:
                    room=8192-len(console);console.extend(chunk[:max(room,0)])
                    if len(chunk)>room:truncated=True;failure=failure or 'C console overflow'
            if exit_seen:
                members=session_members(pid);seen.update(members)
                if set(members).issubset({pid}) and not pipe_open:
                    # C cannot fork after NOTE_EXIT. Once no descendants remain,
                    # cooperating descendants cannot reappear; repeat for evidence.
                    second=session_members(pid)
                    if set(second).issubset({pid}):session_clear=True;break
            time.sleep(.02)
        if not exit_seen or not session_clear:raise RuntimeError('unknown C exit/session cleanup at external cutoff')
        # No signals or identity-scoped census after this reap.
        found,status=os.waitpid(pid,os.WNOHANG)
        if found!=pid:raise RuntimeError('C exit notified but reap unavailable')
        reaped=True;exit_code=os.waitstatus_to_exitcode(status)
        if exit_code!=0:raise RuntimeError('C nonzero exit '+str(exit_code))
        terminal=json.loads(read(Path(plan['overhead_root'])/'COORDINATOR_TERMINAL.json'))
        inner=terminal['observed_command_seconds']
        if (terminal['coordinator_pid']!=pid or terminal['admission_sha256']!=expected_admission_hash or
            terminal['engineering_observation_complete'] is not True or terminal['owned_group_clear'] is not True or
            terminal['controller_exit']!=0 or terminal['guardian_exit']!=0 or terminal['failure'] is not None or
            type(inner) not in (int,float) or not 0<=inner<=120 or
            terminal['observed_command_seconds']!=(terminal['observed_command_end_ns']-terminal['started_monotonic_ns'])/NS or
            not start<=terminal['started_monotonic_ns']<=terminal['observed_command_end_ns']<=time.monotonic_ns()):
            raise RuntimeError('terminal identity/interval/closure differs')
    except BaseException as exc:
        failure=failure or type(exc).__name__+': '+str(exc)[:2048]
    finally:
        # Exception cleanup signals only our STILL-UNREAPED direct child.
        # C owns G, which cleans its group on C death; never claim to reap G/A/W/N here.
        if pid is not None and not reaped:
            try:
                if not killed:
                    os.kill(pid,signal.SIGKILL);killed=True
                    signals.append({'signal':'KILL_exception','at_ns':time.monotonic_ns()})
                while time.monotonic_ns()<start+134*NS:
                    members=session_members(pid);seen.update(members)
                    if set(members).issubset({pid}):
                        found,status=os.waitpid(pid,os.WNOHANG)
                        if found:
                            reaped=True;exit_code=os.waitstatus_to_exitcode(status)
                            session_clear=True;break
                    time.sleep(.02)
            except BaseException as exc:
                failure=(failure or '')+'; unknown cleanup: '+type(exc).__name__+': '+str(exc)[:256]
        if queue is not None:queue.close()
        if pipe is not None:os.close(pipe)
        if writefd is not None:os.close(writefd)
        for sig,handler in previous.items():signal.signal(sig,handler)
    if console:partition.write('CONSOLE.log',bytes(console))
    prewrite=time.monotonic_ns()
    provisional=(failure is None and reaped and exit_code==0 and session_clear and inner is not None and
                 prewrite-start<=135*NS and (prewrite-start)/NS-inner<=15)
    receipt=dict(schema='E10-outer-receipt-v1',attempt_id=attempt,admission_sha256=expected_admission_hash,
        start_ns=start,receipt_prewrite_ns=prewrite,prewrite_seconds=(prewrite-start)/NS,
        inner_seconds=inner,coordinator_pid=pid,coordinator_exit=exit_code,direct_child_reaped=reaped,
        exit_notification_seen=exit_seen,session_clear_before_reap=session_clear,observed_session_pids=sorted(seen),
        events=events,signals=signals,failure=failure,console_truncated=truncated,
        provisional_success_requires_postwrite_summary=provisional,
        exact_final_duration_in_external_summary=True,outer_partition_debited_before_receipt=partition.debited,
        grandchildren_reaped_by_outer=False,scientific_acceptance=False,validated_trial_roots=[])
    partition.write('RECEIPT.json',encode(receipt))
    end=time.monotonic_ns()  # AFTER receipt fsync, directory fsync and exact byte readback
    complete=provisional and end-start<=135*NS and (end-start)/NS-inner<=15
    summary=dict(schema='E10-postwrite-summary-v1',attempt_id=attempt,receipt_sha256=hashlib.sha256(encode(receipt)).hexdigest(),
        complete=complete,start_ns=start,postwrite_ns=end,total_seconds=(end-start)/NS,
        inner_seconds=inner,external_overhead_seconds=None if inner is None else (end-start)/NS-inner,
        outer_file_bytes=partition.debited,outer_cap_bytes=65536,summary_capture_reserve_bytes=16384,
        direct_child_reaped=reaped,session_clear=session_clear,scientific_acceptance=False)
    raw=encode(summary)
    if len(raw)>4096:raise RuntimeError('postwrite summary bound')
    view=memoryview(raw)
    while view:
        n=os.write(1,view)
        if n<=0:raise RuntimeError('postwrite summary short write')
        view=view[n:]
    return 0 if complete else 1

if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('outer.py MODE ADMISSION_SHA256')
    raise SystemExit(run(sys.argv[1],sys.argv[2]))
