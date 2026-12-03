"""Two cooperative project command slots; target holds the exclusive phase gate.

This bounds participating commands, not arbitrary OS processes or hidden native
threads. All participants must use this wrapper and numerical thread caps.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import signal
import select
import stat
import subprocess
import sys
import time
import uuid

BASE = Path(__file__).resolve().parent
COORD = BASE.parent / 'real_fair_execution_v2' / 'coordination'
PROJECT = BASE.parents[2]
RESEARCH = PROJECT / 'research/continuous_20261012'
TASK = 'R04-E19-CANDIDATE-INTEGRATION01'
SLOT = 'FAIR01/main/20114300/candidate/attempt01'
GRANT = BASE / 'admissions/RUNTIME_ADMISSION.json'
SPEC = BASE / 'admissions/RUNTIME_SPEC.json'
RECEIPT = BASE / 'outer_runs/FAIR01_main_20114300_candidate_attempt01/RECEIPT.json'
HISTORICAL_PHASE_SHA256 = 'c4985e0a6702f0e907ee143c4d1a21b02b93461f73328decd54260818ce79b91'
ACTIVE_PATH = COORD / 'ACTIVE_CANDIDATE_20114300.json'
ONCE = COORD / 'CANDIDATE_20114300_ONCE'
DISPATCH_PATH = ONCE / 'DISPATCH.json'
COMMITMENT_PATH = ONCE / 'COMMITMENT.json'
LOCK_PATHS = [str(COORD/name) for name in ('phase.lock','slot0.lock','slot1.lock')]
DISPATCH_KEYS = {'schema','id','task','slot','dispatch_owner_pid','lease_pid',
    'original_slot_entered_no_retry','commitment_sha256','admission_sha256','spec_sha256',
    'gate_sha256','dispatcher_sha256','historical_phase_sha256','start_monotonic_ns',
    'deadline_monotonic_ns','inner_deadline_monotonic_ns','lock_fds','lock_paths','outer_argv'}
POLL_LIMIT = 262144
READ_CAPS = {'control':2097152,'phase':65536,'record':65536,
             'grant':16384,'spec':131072,'receipt':32768,'source':2097152}
ENV_KEYS = ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS',
            'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
            'OMP_THREAD_LIMIT', 'NUMBA_NUM_THREADS')

def bounded_read(path, cap):
    """Trusted entry primitive; no project import before admission validation.

Initial interpreter/wrapper/CLI are cooperative immutable startup assumptions,
not self-attestation. File hash validation below authenticates subsequent bytes.
"""
    p=Path(path)
    if type(cap) is not int or not 0<=cap<=2097152 or len(str(p))>4096 or p.is_symlink():
        raise RuntimeError('lease read path/cap')
    fd=os.open(p,os.O_RDONLY|getattr(os,'O_NOFOLLOW',0))
    try:
        before=os.fstat(fd)
        if not stat.S_ISREG(before.st_mode) or before.st_nlink!=1 or not 0<=before.st_size<=cap:
            raise RuntimeError('lease pre-read envelope')
        handle=os.fdopen(fd,'rb',closefd=False)
        try:raw=handle.read(cap+1)
        finally:
            primary=sys.exc_info()[1]
            try:handle.close()
            except BaseException:
                if primary is None:raise
                primary.add_note('secondary lease read handle-close failure')
        after=os.fstat(fd)
        fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
        if len(raw)>cap or len(raw)!=before.st_size or fields(before)!=fields(after):
            raise RuntimeError('lease read changed/grew')
        return raw
    finally:
        primary=sys.exc_info()[1]
        try:os.close(fd)
        except BaseException:
            if primary is None:raise
            primary.add_note('secondary lease read descriptor-close failure')

def _parse(raw):
    def pairs(items):
        out={}
        for key,value in items:
            if key in out:raise ValueError('duplicate lease input key')
            out[key]=value
        return out
    def constant(value):raise ValueError('nonfinite lease input')
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)

def live():
    if any((RESEARCH / x).exists() for x in ('STOP', 'STOP.json')):
        raise RuntimeError('live STOP')
    c = _parse(bounded_read(RESEARCH / 'CONTROL.json', READ_CAPS['control']))
    if c['mode'] != 'active':
        raise RuntimeError('CONTROL is not active')

def target_bindings(argv, seconds):
    """Consistency checks only; real formal/entry approval remains outer-owned."""
    if len(argv)<7 or argv[-3:]!=[str(BASE/'outer.py'),str(GRANT),argv[-1]]:
        raise RuntimeError('exact E19 target entry/grant path')
    expected=argv[-1]
    if len(expected)!=64 or any(c not in '0123456789abcdef' for c in expected):
        raise RuntimeError('grant digest syntax')
    raw=bounded_read(GRANT,READ_CAPS['grant'])
    if hashlib.sha256(raw).hexdigest()!=expected:raise RuntimeError('grant binding')
    grant=_parse(raw)
    if (grant.get('schema')!='E15-runtime-admission-v1' or grant.get('decision')!='approved_once'
            or grant.get('task')!=TASK or grant.get('slot')!=SLOT
            or grant.get('spec',{}).get('path')!=str(SPEC)):
        raise RuntimeError('exact E19 target admission identity')
    spec_raw=bounded_read(SPEC,READ_CAPS['spec'])
    if hashlib.sha256(spec_raw).hexdigest()!=grant['spec']['sha256']:raise RuntimeError('spec binding')
    spec=_parse(spec_raw)
    if (spec.get('schema')!='E15-runtime-spec-v1' or spec.get('task')!=TASK or spec.get('slot')!=SLOT
            or spec.get('seed')!=20114300 or spec.get('arm')!='candidate'
            or spec['paths'].get('cwd')!=str(BASE)
            or spec['paths'].get('outer_root')!=str(RECEIPT.parent)
            or spec['resources'].get('outer_seconds')!=seconds or seconds!=895
            or spec['resources'].get('work_seconds')!=840
            or spec['resources'].get('cleanup_seconds')!=40
            or spec['resources'].get('receipt_seconds')!=15):
        raise RuntimeError('exact E19 target spec/root/deadline')
    environment=spec['environment']
    if type(environment) is not dict or not 0<len(environment)<=32:
        raise RuntimeError('target environment envelope')
    for key,value in environment.items():
        if type(key) is not str or not 0<len(key)<=128 or type(value) is not str or len(value)>4096:
            raise RuntimeError('target environment row envelope')
    command=['/usr/bin/env','-i']+[key+'='+value for key,value in sorted(environment.items())]+[
        spec['runtime']['path'],'-I','-S','-B',str(BASE/'outer.py'),str(GRANT),expected]
    if type(spec['commands']['outer_launch']) is not list or len(spec['commands']['outer_launch'])>128:
        raise RuntimeError('target command template envelope')
    template=[str(GRANT) if x=='{admission_path}' else expected if x=='{admission_sha256}' else x
              for x in spec['commands']['outer_launch']]
    if argv!=command or template!=command:raise RuntimeError('exact E19 target command')
    for source in (BASE/'command_lease.py',BASE/'outer.py',BASE/'entry_dispatch.py'):
        actual=hashlib.sha256(bounded_read(source,READ_CAPS['source'])).hexdigest()
        if spec['source_files'].get(str(source))!=actual:raise RuntimeError('target entry source differs')
    return {'grant_sha256':expected,'spec_sha256':hashlib.sha256(spec_raw).hexdigest(),
            'receipt_path':str(RECEIPT),
            'gate_sha256':spec['source_files'][str(BASE/'command_lease.py')],
            'dispatcher_sha256':spec['source_files'][str(BASE/'entry_dispatch.py')]}

def publish(path, obj):
    raw = (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    if len(raw) > 65536:
        raise ValueError('coordination record cap')
    tmp = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    with tmp.open('xb') as f:
        written=f.write(raw)
        if written!=len(raw):raise OSError('short lease publication')
        f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)
    fd = os.open(path.parent, os.O_RDONLY)
    try: os.fsync(fd)
    finally: os.close(fd)

def error_summary(exc, limit=2048):
    """Bound an existing text argument without invoking exception __str__/repr."""
    limit=max(0,min(6144,limit))
    try:
        label=type.__getattribute__(type(exc),'__name__')[:96]
        args=BaseException.args.__get__(exc,type(exc))
        detail=args[0][:limit] if type(args) is tuple and args and type(args[0]) is str else ''
        return (label+(': '+detail if detail else ''))[:limit]
    except BaseException:
        return 'Exception'[:limit]


def cleanup_child(proc, deadline, record):
    """No new interval, no unbounded wait, no descendant-clearance inference."""
    record['cleanup_deadline_monotonic_ns']=int(deadline*1000000000)
    record['cleanup_signals']=[]
    if proc is None:
        record['child_cleanup_unknown']=bool(record.get('child_spawn_attempted'))
        record['child_handle_unavailable']=bool(record.get('child_spawn_attempted'))
        return
    try:
        if proc.poll() is None:
            try:os.killpg(proc.pid,signal.SIGTERM);record['cleanup_signals'].append('TERM')
            except ProcessLookupError:pass
            try:proc.wait(timeout=max(0,min(1,deadline-time.monotonic())))
            except subprocess.TimeoutExpired:
                # The unreaped child anchors its process-group ID until this
                # final group signal. No group action after a successful wait.
                try:os.killpg(proc.pid,signal.SIGKILL);record['cleanup_signals'].append('KILL')
                except ProcessLookupError:pass
                proc.wait(timeout=max(0,deadline-time.monotonic()))
    except BaseException as exc:
        record['child_cleanup_error']=error_summary(exc,512)
    record['child_cleanup_unknown']=proc.returncode is None
    record['unreaped_at_absolute_deadline']=proc.returncode is None
    record['cleanup_is_not_descendant_session_clearance']=True


def dispatch_handshake(fd):
    """Only a bounded pipe hash is read before the final DISPATCH exists."""
    if type(fd) is not int or not 3<=fd<=1048576 or not stat.S_ISFIFO(os.fstat(fd).st_mode):
        raise RuntimeError('dispatch handshake descriptor')
    raw=bytearray();limit=time.monotonic()+30;polls=0
    os.set_blocking(fd,False)
    try:
        while True:
            if polls>=8192 or time.monotonic()>=limit:
                raise RuntimeError('dispatch handshake cutoff')
            polls+=1
            ready,_,_=select.select([fd],[],[],min(.05,max(0,limit-time.monotonic())))
            if not ready:continue
            try:part=os.read(fd,65-len(raw))
            except BlockingIOError:continue
            if not part:break
            raw.extend(part)
            if len(raw)>64:raise RuntimeError('dispatch handshake overflow')
        if len(raw)!=64 or any(c not in b'0123456789abcdef' for c in raw):
            raise RuntimeError('dispatch handshake digest')
        return bytes(raw).decode('ascii')
    finally:os.close(fd)


def check_dispatch_parent(dispatch):
    if (os.getppid()!=dispatch['dispatch_owner_pid'] or
            time.monotonic_ns()>=dispatch['deadline_monotonic_ns']):
        raise RuntimeError('dispatch parent absent or whole deadline reached')


def dispatch_publish(path, obj, dispatch):
    # D/S supervise any blocked native I/O; these checks do not guarantee fsync speed.
    check_dispatch_parent(dispatch)
    publish(path,obj)
    check_dispatch_parent(dispatch)


def validate_dispatch(args, argv):
    token=args.dispatch_token
    if type(token) is not str or len(token)!=32 or any(c not in '0123456789abcdef' for c in token):
        raise RuntimeError('dispatch token syntax')
    fds=args.lock_fds
    if (len(fds)!=3 or len(set(fds))!=3 or any(type(fd) is not int or not 3<=fd<=1048576 for fd in fds)
            or args.dispatch_read_fd in fds):
        raise RuntimeError('inherited lock descriptor schema')
    expected=dispatch_handshake(args.dispatch_read_fd)
    raw=bounded_read(DISPATCH_PATH,READ_CAPS['record'])
    if hashlib.sha256(raw).hexdigest()!=expected:raise RuntimeError('dispatch pipe/file binding')
    d=_parse(raw)
    if type(d) is not dict or set(d)!=DISPATCH_KEYS:raise RuntimeError('exact dispatch fields')
    if (d['schema']!='E20-once-dispatch-v1' or d['id']!=token or d['task']!=TASK or d['slot']!=SLOT
            or d['original_slot_entered_no_retry'] is not True):
        raise RuntimeError('dispatch one-slot identity')
    for key in ('dispatch_owner_pid','lease_pid','start_monotonic_ns','deadline_monotonic_ns','inner_deadline_monotonic_ns'):
        if type(d[key]) is not int or not 0<d[key]<2**63:raise RuntimeError('dispatch integer envelope')
    if d['dispatch_owner_pid']!=os.getppid() or d['lease_pid']!=os.getpid():raise RuntimeError('dispatch process identity')
    for key in ('commitment_sha256','admission_sha256','spec_sha256','gate_sha256','dispatcher_sha256','historical_phase_sha256'):
        if type(d[key]) is not str or len(d[key])!=64 or any(c not in '0123456789abcdef' for c in d[key]):
            raise RuntimeError('dispatch digest envelope')
    if (d['deadline_monotonic_ns']!=d['start_monotonic_ns']+900000000000 or
            d['inner_deadline_monotonic_ns']!=d['start_monotonic_ns']+895000000000 or
            not d['start_monotonic_ns']<=time.monotonic_ns()<d['inner_deadline_monotonic_ns']):
        raise RuntimeError('dispatch absolute clock')
    if (type(d['lock_fds']) is not list or any(type(x) is not int for x in d['lock_fds']) or
            d['lock_fds']!=fds or d['lock_paths']!=LOCK_PATHS or d['outer_argv']!=argv):
        raise RuntimeError('dispatch inherited descriptors/command')
    for fd,path in zip(fds,LOCK_PATHS):
        actual=os.fstat(fd);named=os.stat(path,follow_symlinks=False)
        if (not stat.S_ISREG(actual.st_mode) or not stat.S_ISREG(named.st_mode) or
                actual.st_nlink!=1 or named.st_nlink!=1 or
                (actual.st_dev,actual.st_ino)!=(named.st_dev,named.st_ino)):
            raise RuntimeError('inherited lock file identity')
        os.set_inheritable(fd,False)
    # Descriptor identity is not an OS flock proof. D is the authenticated
    # cooperative owner; L never acquires or LOCK_UNs this shared lock domain.
    if ONCE.is_symlink() or not ONCE.is_dir():raise RuntimeError('permanent commitment directory')
    committed_raw=bounded_read(COMMITMENT_PATH,READ_CAPS['record'])
    if hashlib.sha256(committed_raw).hexdigest()!=d['commitment_sha256']:raise RuntimeError('commitment binding')
    committed=_parse(committed_raw)
    if (type(committed) is not dict or committed.get('schema')!='E20-once-commitment-v1' or
            committed.get('id')!=token or committed.get('task')!=TASK or committed.get('slot')!=SLOT or
            committed.get('original_slot_entered_no_retry') is not True or
            type(committed.get('start_monotonic_ns')) is not int or
            committed['start_monotonic_ns']!=d['start_monotonic_ns']):
        raise RuntimeError('commitment identity/clock')
    historical_raw=bounded_read(COORD/'PHASE.json',READ_CAPS['phase'])
    if (d['historical_phase_sha256']!=HISTORICAL_PHASE_SHA256 or
            hashlib.sha256(historical_raw).hexdigest()!=HISTORICAL_PHASE_SHA256 or
            _parse(historical_raw).get('phase')!='target_failed_unknown'):
        raise RuntimeError('historical failed phase changed')
    state=_parse(bounded_read(ACTIVE_PATH,READ_CAPS['phase']))
    if (state.get('schema')!='E19-candidate-activity-v1' or state.get('phase')!='dispatch_committed' or
            state.get('task')!=TASK or state.get('slot')!=SLOT or state.get('dispatch_id')!=token or
            state.get('dispatch_sha256')!=expected or state.get('dispatch_owner_pid')!=d['dispatch_owner_pid'] or
            state.get('original_slot_entered_no_retry') is not True or
            state.get('preparation_commands_blocked') is not True or
            state.get('historical_phase_sha256')!=HISTORICAL_PHASE_SHA256):
        raise RuntimeError('consumed dispatch activity binding')
    live();check_dispatch_parent(d)
    binding=target_bindings(argv,args.seconds)
    if any(d[key]!=binding[key] for key in ('spec_sha256','gate_sha256','dispatcher_sha256')) or d['admission_sha256']!=binding['grant_sha256']:
        raise RuntimeError('dispatch grant/spec/source binding')
    check_dispatch_parent(d)
    return d,expected,state,binding


def run_dispatched(args,argv,d,dispatch_sha,state,target_pin):
    token=d['id'];start_ns=d['start_monotonic_ns'];start=start_ns/1000000000
    deadline=d['inner_deadline_monotonic_ns']/1000000000;work_deadline=deadline-2
    record={'schema':'E15-cooperative-command-lease-v1','id':token,'task':TASK,'slot':SLOT,
        'wrapper_path':str(BASE/'command_lease.py'),'shared_coordination_root':str(COORD),
        'work_poll_limit':POLL_LIMIT,'work_polls':0,'poll_overflow':False,
        'role':args.role,'phase':args.phase,'wrapper_pid':os.getpid(),'slots':[0,1],
        'start_unix':time.time(),'start_unix_scope':'lease record creation, not whole invocation start',
        'start_monotonic_ns':start_ns,'deadline_monotonic_ns':d['deadline_monotonic_ns'],
        'inner_deadline_monotonic_ns':d['inner_deadline_monotonic_ns'],
        'dispatch_owner_pid':d['dispatch_owner_pid'],'dispatch_id':token,'dispatch_sha256':dispatch_sha,
        'dispatch_path':str(DISPATCH_PATH),'commitment_sha256':d['commitment_sha256'],
        'original_slot_entered_no_retry':True,'lock_owner':'dispatch','inherited_lock_paths':LOCK_PATHS,
        'argv':argv,'argv_sha256':hashlib.sha256(json.dumps(argv).encode()).hexdigest(),
        'seconds_cap':args.seconds,'whole_invocation_cap_seconds':900,
        'thread_environment':{k:'1' for k in ENV_KEYS},'target_admission_granted_by_lease':False,
        'historical_phase_sha256':HISTORICAL_PHASE_SHA256,'target_bindings':target_pin}
    record_path=COORD/'records'/(token+'.json')
    if record_path.exists():raise RuntimeError('dispatch lease record already exists')
    dispatch_publish(record_path,record,d)
    active=dict(state,phase='target',lease_id=token,wrapper_pid=os.getpid(),start_monotonic_ns=start_ns,
                deadline_monotonic_ns=d['deadline_monotonic_ns'],inner_deadline_monotonic_ns=d['inner_deadline_monotonic_ns'])
    dispatch_publish(ACTIVE_PATH,active,d)
    proc=None;code=125;interrupted=[None];previous={}
    try:
        try:
            for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):
                previous[sig]=signal.signal(sig,lambda n,f:interrupted.__setitem__(0,n))
            live();check_dispatch_parent(d)
            if target_bindings(argv,args.seconds)!=target_pin:raise RuntimeError('target binding changed before launch')
            if time.monotonic()>=work_deadline:raise RuntimeError('lease startup exhausted interval')
            env=dict(os.environ);env.update({k:'1' for k in ENV_KEYS});env['E15_COMMAND_LEASE_ID']=token
            record['outer_launch_monotonic_ns']=time.monotonic_ns()
            record['child_spawn_attempted']=True
            dispatch_publish(record_path,record,d)
            proc=subprocess.Popen(argv,env=env,start_new_session=True,close_fds=True)
            record['child_pid']=proc.pid;dispatch_publish(record_path,record,d)
            while True:
                if record['work_polls']>=POLL_LIMIT:
                    record['poll_overflow']=True;record['rejected_work_poll_attempt']=1
                    raise RuntimeError('command lease work poll ceiling')
                record['work_polls']+=1;live();check_dispatch_parent(d)
                if interrupted[0] is not None:raise InterruptedError('command lease interrupted')
                remaining=work_deadline-time.monotonic()
                if remaining<=0:record['timeout']=True;code=124;break
                try:code=proc.wait(timeout=min(.1,remaining));break
                except subprocess.TimeoutExpired:pass
        except BaseException as exc:
            record['command_exception']=error_summary(exc,512);record['interrupted_signal']=interrupted[0];code=125
        finally:
            cleanup_child(proc,deadline,record)
        if record.get('poll_overflow'):
            record['cleanup_after_counter_failure']=True;record['counter_failure_unknown_residual']=True
        checkpoint=time.monotonic_ns()
        record.update(returncode=code,elapsed_seconds=(checkpoint-start_ns)/1000000000,
            elapsed_scope='checkpoint before final readbacks/publications; external D/S/host receipt required',
            checkpoint_monotonic_ns=checkpoint,end_unix=time.time(),
            child_reaped=(not record.get('child_spawn_attempted',False)) if proc is None else proc.returncode is not None)
        record['checkpoint_charge_seconds']=math.ceil(record['elapsed_seconds'])+1
        dispatch_publish(record_path,record,d)
        cleared=False
        try:
            if target_bindings(argv,args.seconds)!=target_pin:raise RuntimeError('target bindings changed')
            saved_raw=bounded_read(record_path,READ_CAPS['record'])
            if _parse(saved_raw)!=record:raise RuntimeError('retained lease record differs')
            record['retained_lease_record_sha256']=hashlib.sha256(saved_raw).hexdigest()
            receipt_raw=bounded_read(RECEIPT,READ_CAPS['receipt']);receipt=_parse(receipt_raw)
            cleared=(receipt.get('schema')=='E15-outer-receipt-v1' and receipt.get('lease_id')==token
                and receipt.get('admission_sha256')==target_pin['grant_sha256'] and receipt.get('slot')==SLOT
                and receipt.get('outer_pid')==record.get('child_pid') and receipt.get('lease_start_ns')==start_ns
                and record['poll_overflow'] is False and receipt.get('direct_child_reaped') is True
                and receipt.get('exit_notification_seen') is True and receipt.get('session_clear_before_reap') is True
                and receipt.get('unknown_residual') is False and record['child_reaped'] is True
                and record['child_cleanup_unknown'] is False)
            record['outer_cleanup_receipt_sha256']=hashlib.sha256(receipt_raw).hexdigest()
        except BaseException as exc:record['cleanup_evidence_error']=error_summary(exc,512)
        record['outer_session_clearance_observed']=cleared
        record['finalization_checkpoint_monotonic_ns']=time.monotonic_ns()
        record['whole_invocation_receipt_owner']='external D/S/host'
        dispatch_publish(record_path,record,d)
        terminal=dict(active,phase='target_closed' if cleared else 'target_failed_unknown',returncode=code,
            at_unix=time.time(),session_clearance=cleared,
            unknown_process_residual_requires_safe_reconciliation=not cleared)
        dispatch_publish(ACTIVE_PATH,terminal,d)
        return code
    finally:
        for sig,handler in previous.items():signal.signal(sig,handler)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--role',required=True,choices=('experiments',))
    ap.add_argument('--phase',required=True,choices=('target',))
    ap.add_argument('--seconds',required=True,type=float)
    ap.add_argument('--dispatch-token',required=True)
    ap.add_argument('--dispatch-read-fd',required=True,type=int)
    ap.add_argument('--lock-fds',required=True,type=int,nargs=3)
    ap.add_argument('command',nargs=argparse.REMAINDER)
    args=ap.parse_args();argv=args.command[1:] if args.command[:1]==['--'] else args.command
    try:
        if (args.seconds!=895 or not argv or len(argv)>128 or any(len(x)>4096 for x in argv)
                or len(json.dumps(argv).encode())>24576):raise RuntimeError('exact dispatch command envelope')
        d,digest,state,binding=validate_dispatch(args,argv)
        return run_dispatched(args,argv,d,digest,state,binding)
    finally:
        # Close L copies only. D retains ownership; never LOCK_UN shared descriptors.
        for fd in set(args.lock_fds):
            if type(fd) is int and fd>=3:
                try:os.close(fd)
                except OSError:pass


if __name__=='__main__':sys.exit(main())
