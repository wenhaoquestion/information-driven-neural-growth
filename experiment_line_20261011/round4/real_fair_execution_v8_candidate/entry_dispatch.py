"""Frozen prospective H -> S -> D -> L entry; importing grants nothing.

H has consumed the coordinator launch intent before S starts. S authenticates
the bounded host handoff and genuine approvals, then commits its D dispatch.
D owns shared locks; L inherits descriptors and never reacquires those locks.
The coordinator retains the actual external request/receipt. Neither S nor H
claims its own internal checkpoint measures every trusted bootstrap/exit cost.
No missing file after uncertain invocation authorizes another attempt.
"""
import time
BOOTSTRAP_ANCHOR_NS = time.monotonic_ns()  # after trusted interpreter/time bootstrap
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import select
import signal
import stat
import subprocess
import sys
import types
import uuid

BASE = Path(__file__).absolute().parent
PROJECT = BASE.parents[2]
COORD = BASE.parent / 'real_fair_execution_v2/coordination'
CONTROL_ROOT = PROJECT / 'research/continuous_20261012'
TASK = 'R04-E19-CANDIDATE-INTEGRATION01'
PREPARATION_TASK = 'R04-E21-CANDIDATE-HOST-BOUNDARY01'
SLOT = 'FAIR01/main/20114300/candidate/attempt01'
HISTORY_SHA = 'c4985e0a6702f0e907ee143c4d1a21b02b93461f73328decd54260818ce79b91'
ONCE = COORD / 'CANDIDATE_20114300_ONCE'
HOST_ROOT = COORD / 'CANDIDATE_20114300_HOST_ONCE'
ACTIVE = COORD / 'ACTIVE_CANDIDATE_20114300.json'
LOCK_PATHS = [str(COORD/n) for n in ('phase.lock','slot0.lock','slot1.lock')]
DOCS = {'grant':BASE/'admissions/RUNTIME_ADMISSION.json',
        'spec':BASE/'admissions/RUNTIME_SPEC.json',
        'review':BASE/'review/CANDIDATE_EXECUTABLE_RESOURCE_REVIEW.json',
        'entry':BASE/'admissions/ENTRY_APPROVAL.json',
        'coordinator':BASE/'review/COORDINATOR_ACCEPTANCE.json'}
DOC_CAPS = {'grant':16384,'spec':131072,'review':1048576,'entry':131072,'coordinator':131072}
ENV = {'LC_ALL':'C','MKL_NUM_THREADS':'1','NUMEXPR_NUM_THREADS':'1','OMP_NUM_THREADS':'1',
       'OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1','VECLIB_MAXIMUM_THREADS':'1',
       '__CF_USER_TEXT_ENCODING':'0x1F5:0x0:0x0'}
RECORD_CAP=65536
READ_CALL_CAP=131072
PUBLISH_CALL_CAP=16  # per S or D process, rejected calls included
POLL_CAP=32768      # per S or D monitor, not a speed guarantee
CAPTURE_CAP=16384
SOURCE_CAP=16777216
RUNTIME_CAP=134217728
NS=1000000000


def need(ok, message):
    if not ok: raise RuntimeError(message)


def digest(raw): return hashlib.sha256(raw).hexdigest()


def error(exc):
    args=BaseException.args.__get__(exc,type(exc))
    return type(exc).__name__[:96]+(':'+args[0][:512] if args and type(args[0]) is str else '')


def parse(raw):
    def pairs(rows):
        result={}
        for k,v in rows:
            need(k not in result,'duplicate JSON key');result[k]=v
        return result
    value=json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('nonfinite JSON')))
    need(type(value) is dict,'JSON object required')
    return value


def checked_record(value):
    # Reject before serialization. Limits apply to producer objects, not just bytes.
    left=[1024]
    def visit(x,depth):
        left[0]-=1;need(left[0]>=0 and depth<=8,'record shape cap')
        if type(x) is dict:
            need(len(x)<=64,'record member cap')
            for k,v in x.items():
                need(type(k) is str and len(k)<=128,'record key cap');visit(v,depth+1)
        elif type(x) is list:
            need(len(x)<=128,'record list cap')
            for v in x:visit(v,depth+1)
        elif type(x) is str:need(len(x.encode())<=4096,'record string cap')
        elif type(x) is int:need(abs(x)<2**127,'record integer cap')
        else:need(x is None or type(x) is bool,'record scalar kind')
    visit(value,0)
    raw=(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n').encode()
    need(len(raw)<=RECORD_CAP,'record byte cap');return raw


class Budget:
    def __init__(self,start_ns,seconds=900):
        need(type(start_ns) is int and start_ns>0 and type(seconds) is int and 1<=seconds<=900,'clock envelope')
        self.start_ns=start_ns;self.deadline_ns=start_ns+seconds*NS
        self.reads=0;self.read_bytes=0;self.hash_bytes=0;self.parses=0
        self.publications=0;self.write_bytes=0;self.fsyncs=0
        self.read_bytes_unknown=False;self.write_bytes_unknown=False
        self.pipe_polls=0;self.pipe_reads=0;self.pipe_read_bytes=0;self.pipe_read_bytes_unknown=False
    def check(self,cutoff=None):
        need(time.monotonic_ns()<(self.deadline_ns if cutoff is None else min(cutoff,self.deadline_ns)),'absolute invocation deadline')
    def read(self,path,cap):
        self.check();self.reads+=1;need(self.reads<=READ_CALL_CAP,'read call cap')
        p=Path(path);need(p.is_absolute() and '..' not in p.parts and len(str(p).encode())<=4096,'read path')
        need(type(cap) is int and 0<cap<=RUNTIME_CAP,'read cap')
        fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
        try:
            before=os.fstat(fd);need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and before.st_size<=cap,'read file envelope')
            try:
                with os.fdopen(fd,'rb',closefd=False) as f:raw=f.read(cap+1)
            except BaseException:
                self.read_bytes_unknown=True;raise
            self.read_bytes+=len(raw)
            after=os.fstat(fd);key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
            need(len(raw)<=cap and len(raw)==before.st_size and key(before)==key(after),'source changed during read')
            self.check();return raw
        finally:os.close(fd)
    def hashed(self,path,cap,expected=None):
        raw=self.read(path,cap);self.hash_bytes+=len(raw);actual=digest(raw)
        need(expected is None or actual==expected,'frozen hash mismatch');self.check();return raw
    def obj(self,path,cap,expected=None):
        raw=self.hashed(path,cap,expected);self.parses+=1;value=parse(raw);self.check();return value,raw
    def sync(self,fd):
        self.check();self.fsyncs+=1;os.fsync(fd);self.check()
    def publish(self,path,value,exclusive=False):
        self.check();self.publications+=1;need(self.publications<=PUBLISH_CALL_CAP,'publication call cap')
        raw=checked_record(value);p=Path(path)
        # A failed temp is retained. Sequence cannot be reused within this process.
        tmp=p if exclusive else p.with_name(p.name+'.tmp.'+str(os.getpid())+'.'+str(self.publications))
        fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        try:
            try:n=os.write(fd,raw)
            except BaseException:
                self.write_bytes_unknown=True;raise
            self.write_bytes+=max(n,0);need(n==len(raw),'short publication; retained no-retry failure')
            self.sync(fd)
        finally:os.close(fd)
        if not exclusive:self.check();os.replace(tmp,p)
        parent=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:self.sync(parent)
        finally:os.close(parent)
        saved=self.hashed(p,RECORD_CAP,digest(raw));need(saved==raw,'publication readback')
        return digest(raw)
    def snapshot(self):
        return {k:getattr(self,k) for k in ('reads','read_bytes','hash_bytes','parses','publications','write_bytes','fsyncs','read_bytes_unknown','write_bytes_unknown',
            'pipe_polls','pipe_reads','pipe_read_bytes','pipe_read_bytes_unknown')}


def live(budget):
    need(not any((CONTROL_ROOT/n).exists() for n in ('STOP','STOP.json')),'live STOP')
    c,_=budget.obj(CONTROL_ROOT/'CONTROL.json',2097152)
    need(c.get('mode')=='active' and any(w.get('role')=='experiments' and w.get('task_id')==TASK for w in c.get('workers',[])),'future logical execution allocation not active')


def history(budget):
    value,_=budget.obj(COORD/'PHASE.json',65536,HISTORY_SHA)
    need(value.get('phase')=='target_failed_unknown','historical failed phase changed')


def authority(budget,grant_sha):
    """Actual fixed-path approval chain; no template predicate grants authority."""
    need(type(grant_sha) is str and len(grant_sha)==64 and all(c in '0123456789abcdef' for c in grant_sha),'grant digest')
    live(budget);history(budget)
    grant,_=budget.obj(DOCS['grant'],DOC_CAPS['grant'],grant_sha)
    need(set(grant)=={'schema','decision','task','slot','spec','review','entry_approval','coordinator_acceptance'},'grant schema')
    need(grant['schema']=='E15-runtime-admission-v1' and grant['decision']=='approved_once' and grant['task']==TASK and grant['slot']==SLOT,'genuine one-use grant')
    names={'spec':'spec','review':'review','entry':'entry_approval','coordinator':'coordinator_acceptance'};objects={};pins={}
    for name,key in names.items():
        p=grant[key];need(type(p) is dict and set(p)=={'path','sha256'} and p['path']==str(DOCS[name]),'fixed authority path')
        objects[name],_=budget.obj(DOCS[name],DOC_CAPS[name],p['sha256']);pins[name]=p
    spec=objects['spec'];review=objects['review'];entry=objects['entry'];coord=objects['coordinator']
    need(spec.get('schema')=='E15-runtime-spec-v1' and spec.get('task')==TASK and spec.get('slot')==SLOT and spec.get('arm')=='candidate' and spec.get('seed')==20114300,'candidate spec')
    need(spec['environment']==ENV and spec['paths']['cwd']==str(BASE),'fixed runtime context')
    need(spec['resources']['outer_seconds']==895 and spec['resources']['work_seconds']==840 and spec['resources']['cleanup_seconds']==40 and spec['resources']['receipt_seconds']==15,'frozen inner timing')
    sources=spec['source_files'];need(type(sources) is dict and 1<=len(sources)<=123,'sources reserve five future documents')
    need(len(json.dumps(sources,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode())<=65536,'source-map envelope')
    source_bytes=0
    for p,h in sources.items():
        need(type(h) is str and len(h)==64 and all(c in '0123456789abcdef' for c in h),'source digest')
        raw=budget.hashed(p,2097152,h);source_bytes+=len(raw);need(source_bytes<=SOURCE_CAP-sum(DOC_CAPS.values()),'effective source byte reserve')
        need(review.get('bindings',{}).get(p)==h,'formal source binding')
    need(review.get('bindings',{}).get(str(DOCS['spec']))==pins['spec']['sha256'],'formal exact spec binding')
    need(all(str(BASE/name) in sources for name in ('entry_dispatch.py','command_lease.py','host_boundary.py')),
         'entry and finite host source inventory')
    policy_path=BASE/'admission_policy.py';raw=budget.hashed(policy_path,2097152,sources[str(policy_path)])
    policy=types.ModuleType('_e20_checked_policy');policy.__file__=str(policy_path)
    exec(compile(raw,str(policy_path),'exec',dont_inherit=True),policy.__dict__)
    policy.validate_review(review);policy.validate_entry(entry);policy.validate_coordinator(coord,pins['spec'],pins['review'])
    need(entry['source_bindings']==sources and entry['runtime_spec']==pins['spec'] and entry['execution_review']==pins['review'],'entry exact source/spec/review')
    need(entry['conditions']==review['conditions'] and entry['reviewer']==review['reviewer'] and entry['acceptance_id']==review['acceptance_id'],'independent decision identity')
    for key,value in spec['entry_policy']['requires'].items():need(entry.get(key)==value,'entry future predicate remains open')
    for key,rkey in [('design_manifest','design_manifest_sha256'),('design_approval','F19_approval_sha256'),('theory_addendum','operational_addendum_sha256')]:
        need(entry[key]==spec[key] and entry[key]['sha256']==review[rkey],'scientific authority binding')
    need(review['resource_envelope_sha256']==spec['resource_contract']['sha256'],'resource review binding')
    need(spec['runtime']['path']==sys.executable and spec['runtime']['version']==list(sys.version_info[:3]) and spec['runtime']['platform']==sys.platform=='darwin','pinned interpreter')
    budget.hashed(spec['runtime']['path'],RUNTIME_CAP,spec['runtime']['sha256'])
    need(dict(os.environ)==ENV and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'clean scheduler environment')
    expected=['/usr/bin/env','-i']+[k+'='+v for k,v in sorted(ENV.items())]+[sys.executable,'-I','-S','-B',str(BASE/'outer.py'),'{admission_path}','{admission_sha256}']
    need(spec['commands']['outer_launch']==expected,'exact outer command')
    outer=[str(DOCS['grant']) if a=='{admission_path}' else grant_sha if a=='{admission_sha256}' else a for a in expected]
    budget.check();return {'spec':spec,'pins':pins,'grant_sha':grant_sha,'outer':outer,'source_bytes':source_bytes}


def consume_once(budget,root,commitment,ownership):
    """Atomic marker is never removed, even if initial write/fsync fails."""
    budget.check();os.mkdir(root,0o700)
    st=root.lstat();ownership.update(created=True,device=st.st_dev,inode=st.st_ino)
    parent=os.open(root.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:budget.sync(parent)
    finally:os.close(parent)
    return budget.publish(root/'COMMITMENT.json',commitment,exclusive=True)


def pipe_hash(fd,budget):
    need(type(fd) is int and 3<=fd<=1048576 and stat.S_ISFIFO(os.fstat(fd).st_mode),'pipe descriptor')
    raw=bytearray();os.set_blocking(fd,False)
    try:
        for _ in range(8192):
            budget.pipe_polls+=1;budget.check();ready,_,_=select.select([fd],[],[],min(.05,max(0,(budget.deadline_ns-time.monotonic_ns())/NS)))
            if not ready:continue
            budget.pipe_reads+=1
            try:chunk=os.read(fd,65-len(raw))
            except BlockingIOError:continue
            except BaseException:
                budget.pipe_read_bytes_unknown=True;raise
            budget.pipe_read_bytes+=len(chunk)
            if not chunk:
                need(len(raw)==64 and all(c in b'0123456789abcdef' for c in raw),'pipe hash envelope');return raw.decode('ascii')
            raw.extend(chunk);need(len(raw)<=64,'pipe overflow')
        raise RuntimeError('pipe poll cap')
    finally:os.close(fd)


def release(fd,sha):
    try:need(os.write(fd,sha.encode('ascii'))==64,'short release pipe write')
    finally:os.close(fd)


def cleanup(proc,deadline_ns):
    result={'direct_child_reaped':False,'unknown_residual':True,'signals':[]}
    if proc is None:return result
    # No group signal after successful poll/wait reaps the anchor child.
    try:
        if proc.returncode is None:
            try:proc.wait(timeout=0)
            except subprocess.TimeoutExpired:
                try:os.killpg(proc.pid,signal.SIGTERM);result['signals'].append('TERM')
                except ProcessLookupError:pass
                try:proc.wait(timeout=max(0,min(.25,(deadline_ns-time.monotonic_ns())/NS)))
                except subprocess.TimeoutExpired:
                    try:os.killpg(proc.pid,signal.SIGKILL);result['signals'].append('KILL')
                    except ProcessLookupError:pass
                    try:proc.wait(timeout=max(0,(deadline_ns-time.monotonic_ns())/NS))
                    except subprocess.TimeoutExpired:pass
        result['direct_child_reaped']=proc.returncode is not None
        result['returncode']=proc.returncode
    except BaseException as exc:result['cleanup_error']=error(exc)
    # A reaped direct child alone never proves its descendant sessions cleared.
    return result


def monitor(proc,budget,until_ns,check_live=True,progress=None):
    captured=bytearray();eof=False;polls=0;fd=proc.stdout.fileno();os.set_blocking(fd,False)
    if progress is None:progress={}
    try:
        while True:
            budget.check(until_ns);polls+=1;need(polls<=POLL_CAP,'monitor poll cap')
            if check_live:live(budget)
            try:chunk=os.read(fd,4096)
            except BlockingIOError:chunk=None
            if chunk==b'':eof=True
            elif chunk:
                room=CAPTURE_CAP-len(captured);captured.extend(chunk[:max(0,room)]);need(len(chunk)<=room,'capture cap')
            code=proc.poll()
            if code is not None:
                # Bounded drain; an inherited open pipe remains unknown, not an unbounded wait.
                for _ in range(17):
                    try:chunk=os.read(fd,4096)
                    except BlockingIOError:break
                    if not chunk:eof=True;break
                    room=CAPTURE_CAP-len(captured);captured.extend(chunk[:max(0,room)]);need(len(chunk)<=room,'capture cap')
                progress.update(returncode=code,child_reaped=True,eof_seen=eof,polls=polls,
                                observed_child_exit_ns=time.monotonic_ns(),captured_hex=bytes(captured).hex())
                return progress
            time.sleep(min(.05,max(0,(until_ns-time.monotonic_ns())/NS)))
    finally:
        progress.update(captured_hex=bytes(captured).hex(),polls=polls,eof_seen=eof)
        proc.stdout.close()


def hold_locks(budget):
    held=[]
    try:
        for path in LOCK_PATHS:
            budget.check();fd=os.open(path,os.O_RDWR|os.O_NOFOLLOW)
            try:
                s=os.fstat(fd);need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,'lock file type')
                fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BaseException:os.close(fd);raise
            held.append(fd)
        return held
    except BaseException:
        for fd in reversed(held):os.close(fd)
        raise


def install_signals():
    old={}
    def interrupted(n,_):raise InterruptedError('entry signal '+str(n))
    for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):old[sig]=signal.signal(sig,interrupted)
    return old


def restore_signals(old):
    for sig,handler in old.items():signal.signal(sig,handler)


def host_handoff(grant_sha,launch_id,read_fd,preliminary):
    """Read only bounded host evidence; H already consumed HOST_STARTED."""
    need(type(launch_id) is str and len(launch_id)==32 and all(c in '0123456789abcdef' for c in launch_id),
         'host launch ID syntax')
    need(type(grant_sha) is str and len(grant_sha)==64 and all(c in '0123456789abcdef' for c in grant_sha),
         'host grant digest syntax')
    expected=pipe_hash(read_fd,preliminary)
    root_stat=HOST_ROOT.lstat();need(stat.S_ISDIR(root_stat.st_mode),'fixed host directory')
    handoff,_=preliminary.obj(HOST_ROOT/'HANDOFF.json',RECORD_CAP,expected)
    keys={'schema','id','host_pid','scheduler_pid','intent_sha256','admission_sha256',
          'entry_source_sha256','start_monotonic_ns','deadline_monotonic_ns'}
    need(set(handoff)==keys and handoff['schema']=='E21-host-handoff-v1' and handoff['id']==launch_id,
         'exact host handoff schema/ID')
    for key in ('host_pid','scheduler_pid','start_monotonic_ns','deadline_monotonic_ns'):
        need(type(handoff[key]) is int and 0<handoff[key]<2**63,'host handoff integer')
    for key in ('intent_sha256','admission_sha256','entry_source_sha256'):
        need(type(handoff[key]) is str and len(handoff[key])==64 and
             all(c in '0123456789abcdef' for c in handoff[key]),'host handoff digest')
    need(handoff['host_pid']==os.getppid() and handoff['scheduler_pid']==os.getpid() and
         handoff['admission_sha256']==grant_sha,'host/scheduler/grant identity')
    need(handoff['deadline_monotonic_ns']==handoff['start_monotonic_ns']+900*NS and
         handoff['start_monotonic_ns']<=BOOTSTRAP_ANCHOR_NS and
         time.monotonic_ns()<handoff['deadline_monotonic_ns'],'host whole-invocation clock')
    intent,_=preliminary.obj(HOST_ROOT/'INTENT.json',RECORD_CAP,handoff['intent_sha256'])
    need(intent.get('schema')=='E21-host-intent-v1' and intent.get('id')==launch_id and
         intent.get('task')==TASK and intent.get('slot')==SLOT and
         intent.get('original_slot_entered_no_retry') is True and
         intent.get('admission_sha256')==grant_sha and
         intent.get('entry_source_sha256')==handoff['entry_source_sha256'],'consumed host intent identity')
    for key in ('start_monotonic_ns','deadline_monotonic_ns'):
        need(type(intent.get(key)) is int and intent[key]==handoff[key],'intent/handoff absolute clock')
    started,_=preliminary.obj(HOST_ROOT/'HOST_STARTED',RECORD_CAP)
    need(started.get('schema')=='E21-host-started-v1' and started.get('id')==launch_id and
         type(started.get('host_pid')) is int and started['host_pid']==handoff['host_pid'] and
         started.get('intent_sha256')==handoff['intent_sha256'],'host exclusive arrival identity')
    preliminary.check();need(os.getppid()==handoff['host_pid'],'host parent disappeared during handoff')
    return handoff


def scheduler(grant_sha,launch_id,read_fd):
    preliminary=Budget(BOOTSTRAP_ANCHOR_NS,30);budget=None
    try:
        host=host_handoff(grant_sha,launch_id,read_fd,preliminary)
        budget=Budget(host['start_monotonic_ns'])
        need(budget.deadline_ns==host['deadline_monotonic_ns'],'host inherited whole deadline')
        bundle=authority(budget,grant_sha)
        need(host['entry_source_sha256']==bundle['spec']['source_files'][str(BASE/'entry_dispatch.py')],
             'host handoff reviewed entry source')
        need(os.getppid()==host['host_pid'],'host parent disappeared before dispatch')
        # H already permanently consumed the authorized launch. An administrative
        # or source rejection here does not restore it, even before S mkdir.
        need(not ONCE.exists() and not ACTIVE.exists(),'prior physical dispatch forbids retry')
    except BaseException as exc:
        diagnostic={'schema':'E21-scheduler-pre-dispatch-failure-v1','failure':error(exc),
            'preliminary_budget_checkpoint':preliminary.snapshot(),
            'budget_checkpoint':None if budget is None else budget.snapshot(),
            'host_receipt_required':True,'local_dispatch_started':False}
        print('S_PRE_DISPATCH_FAILURE '+checked_record(diagnostic).decode('utf-8').rstrip(),file=sys.stderr)
        raise
    token=uuid.uuid4().hex
    commitment={'schema':'E20-once-commitment-v1','id':token,'task':TASK,'slot':SLOT,
        'scheduler_pid':os.getpid(),'original_slot_entered_no_retry':True,
        'start_monotonic_ns':budget.start_ns,'deadline_monotonic_ns':budget.deadline_ns,
        'admission_sha256':grant_sha,'spec_sha256':bundle['pins']['spec']['sha256'],
        'dispatcher_sha256':bundle['spec']['source_files'][str(BASE/'entry_dispatch.py')],
        'historical_phase_sha256':HISTORY_SHA,'coordinator_pin':bundle['pins']['coordinator'],
        'host_launch_id':launch_id,'host_intent_sha256':host['intent_sha256'],
        'host_parent_pid':host['host_pid'],'preliminary_budget_checkpoint':preliminary.snapshot(),
        'bootstrap_time_scope':'t0 inherited from coordinator intent; H observes S bootstrap/exit; actual external receipt still required',
        'recovery_policy':'Any prior launch or uncertain persistence prohibits another physical invocation, even if files disappear.'}
    proc=None;fds=[];spawn_attempted=False;result={};failure=None;old=install_signals();ownership={}
    try:
        commitment_sha=consume_once(budget,ONCE,commitment,ownership)
        rfd,wfd=os.pipe();fds=[rfd,wfd]
        argv=[sys.executable,'-I','-S','-B',str(BASE/'entry_dispatch.py'),'--invoke',grant_sha,token,str(rfd)]
        budget.check(budget.start_ns+840*NS);spawn_attempted=True
        proc=subprocess.Popen(argv,env=ENV,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
            close_fds=True,pass_fds=(rfd,),start_new_session=True)
        os.close(rfd);fds.remove(rfd)
        schedule={'schema':'E20-scheduler-handoff-v1','id':token,'task':TASK,'slot':SLOT,
            'scheduler_pid':os.getpid(),'dispatcher_pid':proc.pid,'commitment_sha256':commitment_sha,
            'start_monotonic_ns':budget.start_ns,'deadline_monotonic_ns':budget.deadline_ns,'admission_sha256':grant_sha,
            'dispatcher_sha256':commitment['dispatcher_sha256'],'argv':argv}
        handoff_sha=budget.publish(ONCE/'SCHEDULE.json',schedule,exclusive=True)
        release(wfd,handoff_sha);fds.remove(wfd)
        result=monitor(proc,budget,budget.start_ns+897*NS,progress=result)
        terminal,raw=budget.obj(ONCE/'DISPATCH_TERMINAL.json',RECORD_CAP)
        need(terminal.get('id')==token and terminal.get('dispatch_owner_pid')==proc.pid and terminal.get('original_slot_entered_no_retry') is True,'observed dispatcher terminal binding')
        result['dispatch_terminal_sha256']=digest(raw)
        result['reported_outer_session_clearance']=terminal.get('result',{}).get('outer_session_clearance_observed',False)
    except BaseException as exc:failure=error(exc)
    finally:
        for fd in fds:
            try:os.close(fd)
            except OSError:pass
        child=cleanup(proc,budget.start_ns+898*NS)
        terminal={'schema':'E20-host-observed-terminal-v1','id':token,'task':TASK,'slot':SLOT,
            'original_slot_entered_no_retry':True,'spawn_attempted':spawn_attempted,'failure':failure,
            'start_monotonic_ns':budget.start_ns,'deadline_monotonic_ns':budget.deadline_ns,
            'observed_after_D_exit_cleanup_ns':time.monotonic_ns(),'child':child,
            'result':{k:v for k,v in result.items() if k!='captured_hex'},
            'elapsed_scope':'Through observed D exit/reap/cleanup; includes D final I/O. This record publication and S exit require external receipt.',
            'external_whole_receipt_required':True,'full_success':False,'budget_checkpoint':budget.snapshot(),
            'preliminary_budget_checkpoint':preliminary.snapshot(),'host_launch_id':launch_id,
            'host_intent_sha256':host['intent_sha256'],'host_parent_pid':host['host_pid']}
        try:
            if ownership.get('created'):
                st=ONCE.lstat()
                need(stat.S_ISDIR(st.st_mode) and (st.st_dev,st.st_ino)==(ownership['device'],ownership['inode']),'owned commitment directory replaced')
                if result.get('captured_hex'):budget.publish(ONCE/'S_CAPTURE.json',{'hex_chunks':[result['captured_hex'][i:i+4096] for i in range(0,len(result['captured_hex']),4096)]})
                budget.publish(ONCE/'HOST_TERMINAL.json',terminal,exclusive=True)
        except BaseException as exc:
            # The external host receipt must retain this bounded failure; never retry.
            failure='terminal_publication_uncertain: '+error(exc)
            print('TERMINAL_UNCERTAIN '+failure,file=sys.stderr)
        restore_signals(old)
    return 0 if failure is None and child.get('direct_child_reaped') and result.get('returncode')==0 else 125


def dispatcher(grant_sha,token,read_fd):
    # The scheduler has consumed the actual invocation before this process loads.
    preliminary=Budget(BOOTSTRAP_ANCHOR_NS,30)
    expected=pipe_hash(read_fd,preliminary)
    schedule,_=preliminary.obj(ONCE/'SCHEDULE.json',RECORD_CAP,expected)
    need(schedule.get('schema')=='E20-scheduler-handoff-v1' and schedule.get('id')==token and schedule.get('task')==TASK and schedule.get('slot')==SLOT,'scheduler handoff identity')
    need(schedule.get('scheduler_pid')==os.getppid() and schedule.get('dispatcher_pid')==os.getpid() and schedule.get('admission_sha256')==grant_sha,'scheduler process binding')
    budget=Budget(schedule['start_monotonic_ns']);need(schedule['deadline_monotonic_ns']==budget.deadline_ns,'common deadline')
    committed,_=budget.obj(ONCE/'COMMITMENT.json',RECORD_CAP,schedule['commitment_sha256'])
    need(committed.get('id')==token and committed.get('original_slot_entered_no_retry') is True and committed.get('scheduler_pid')==os.getppid(),'immutable consumed commitment')
    proc=None;locks=[];fds=[];failure=None;result={};spawn_attempted=False;old=install_signals()
    try:
        bundle=authority(budget,grant_sha)
        need(schedule['dispatcher_sha256']==bundle['spec']['source_files'][str(BASE/'entry_dispatch.py')],'scheduler source binding')
        locks=hold_locks(budget)
        # Revalidate after the nonblocking lock boundary; never reopen the slot.
        bundle=authority(budget,grant_sha)
        need(not ACTIVE.exists(),'activity already exists')
        rfd,wfd=os.pipe();fds=[rfd,wfd]
        argv=[sys.executable,'-I','-S','-B',str(BASE/'command_lease.py'),'--role','experiments','--phase','target','--seconds','895',
              '--dispatch-token',token,'--dispatch-read-fd',str(rfd),'--lock-fds',*[str(x) for x in locks],'--',*bundle['outer']]
        budget.check(budget.start_ns+840*NS);spawn_attempted=True
        proc=subprocess.Popen(argv,env=ENV,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
            close_fds=True,pass_fds=tuple(locks+[rfd]),start_new_session=True)
        os.close(rfd);fds.remove(rfd)
        dispatch={'schema':'E20-once-dispatch-v1','id':token,'task':TASK,'slot':SLOT,'dispatch_owner_pid':os.getpid(),
            'lease_pid':proc.pid,'original_slot_entered_no_retry':True,'commitment_sha256':schedule['commitment_sha256'],
            'admission_sha256':grant_sha,'spec_sha256':bundle['pins']['spec']['sha256'],
            'gate_sha256':bundle['spec']['source_files'][str(BASE/'command_lease.py')],
            'dispatcher_sha256':bundle['spec']['source_files'][str(BASE/'entry_dispatch.py')],
            'historical_phase_sha256':HISTORY_SHA,'start_monotonic_ns':budget.start_ns,
            'deadline_monotonic_ns':budget.deadline_ns,'inner_deadline_monotonic_ns':budget.start_ns+895*NS,
            'lock_fds':locks,'lock_paths':LOCK_PATHS,'outer_argv':bundle['outer']}
        dispatch_sha=budget.publish(ONCE/'DISPATCH.json',dispatch,exclusive=True)
        active={'schema':'E19-candidate-activity-v1','phase':'dispatch_committed','task':TASK,'slot':SLOT,
            'dispatch_id':token,'dispatch_sha256':dispatch_sha,'dispatch_owner_pid':os.getpid(),
            'original_slot_entered_no_retry':True,'historical_phase_sha256':HISTORY_SHA,'preparation_commands_blocked':True}
        budget.publish(ACTIVE,active,exclusive=True)
        release(wfd,dispatch_sha);fds.remove(wfd)
        result=monitor(proc,budget,budget.start_ns+895*NS,progress=result)
        saved,raw=budget.obj(COORD/'records'/(token+'.json'),RECORD_CAP)
        need(saved.get('id')==token and saved.get('wrapper_pid')==proc.pid and saved.get('dispatch_id')==token and saved.get('commitment_sha256')==schedule['commitment_sha256'],'final lease identity')
        result['lease_final_record_sha256']=digest(raw)
        result['outer_session_clearance_observed']=saved.get('outer_session_clearance_observed') is True
        active_final,active_raw=budget.obj(ACTIVE,RECORD_CAP)
        need(active_final.get('original_slot_entered_no_retry') is True and active_final.get('lease_id')==token and active_final.get('phase') in ('target_closed','target_failed_unknown'),'final consumed activity')
        result['active_final_sha256']=digest(active_raw)
    except BaseException as exc:failure=error(exc)
    finally:
        for fd in fds:
            try:os.close(fd)
            except OSError:pass
        child=cleanup(proc,budget.start_ns+896*NS)
        terminal={'schema':'E20-dispatch-terminal-v1','id':token,'task':TASK,'slot':SLOT,
            'original_slot_entered_no_retry':True,'dispatch_owner_pid':os.getpid(),'spawn_attempted':spawn_attempted,
            'child':child,'failure':failure,'result':{k:v for k,v in result.items() if k!='captured_hex'},
            'start_monotonic_ns':budget.start_ns,'deadline_monotonic_ns':budget.deadline_ns,
            'through_child_cleanup_ns':time.monotonic_ns(),'complete_invocation_measured_by_scheduler':True,
            'historical_session_clearance':'unknown, explicitly acknowledged; never inferred from this child',
            'budget_checkpoint':budget.snapshot(),'preliminary_budget_checkpoint':preliminary.snapshot()}
        try:
            if result.get('captured_hex'):budget.publish(ONCE/'D_CAPTURE.json',{'hex_chunks':[result['captured_hex'][i:i+4096] for i in range(0,len(result['captured_hex']),4096)]})
            budget.publish(ONCE/'DISPATCH_TERMINAL.json',terminal,exclusive=True)
        except BaseException as exc:
            failure='terminal_publication_uncertain: '+error(exc)
            print('DISPATCH_TERMINAL_UNCERTAIN '+failure,file=sys.stderr)
        # No LOCK_UN: closing these copies never explicitly unlocks L's inherited
        # open-file descriptions while an unreaped/unknown L might still hold them.
        for fd in reversed(locks):os.close(fd)
        restore_signals(old)
    return 0 if failure is None and child.get('direct_child_reaped') and result.get('returncode')==0 else 125


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    modes=ap.add_mutually_exclusive_group(required=True);modes.add_argument('--schedule',action='store_true');modes.add_argument('--invoke',action='store_true')
    ap.add_argument('grant_sha256');ap.add_argument('invocation_id',nargs='?');ap.add_argument('read_fd',nargs='?',type=int)
    args=ap.parse_args()
    need(type(args.invocation_id) is str and len(args.invocation_id)==32 and all(c in '0123456789abcdef' for c in args.invocation_id) and type(args.read_fd) is int,'exact host/invoke arguments')
    if args.schedule:return scheduler(args.grant_sha256,args.invocation_id,args.read_fd)
    return dispatcher(args.grant_sha256,args.invocation_id,args.read_fd)


if __name__=='__main__':
    try:sys.exit(main())
    except Exception as exc:
        print('ENTRY_REJECTED_OR_COMMITTED_FAILURE '+error(exc),file=sys.stderr);sys.exit(125)
