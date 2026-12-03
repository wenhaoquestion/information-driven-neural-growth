"""Two cooperative project command slots; target holds the exclusive phase gate.

This bounds participating commands, not arbitrary OS processes or hidden native
threads. All participants must use this wrapper and numerical thread caps.
"""
import argparse
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import signal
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
    for source in (BASE/'command_lease.py',BASE/'outer.py'):
        actual=hashlib.sha256(bounded_read(source,READ_CAPS['source'])).hexdigest()
        if spec['source_files'].get(str(source))!=actual:raise RuntimeError('target entry source differs')
    return {'grant_sha256':expected,'spec_sha256':hashlib.sha256(spec_raw).hexdigest(),
            'receipt_path':str(RECEIPT)}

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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--role', required=True, choices=('experiments', 'implementation', 'theory', 'formal', 'coordinator', 'evidence'))
    ap.add_argument('--phase', required=True, choices=('target',))
    ap.add_argument('--seconds', required=True, type=float)
    ap.add_argument('command', nargs=argparse.REMAINDER)
    args = ap.parse_args()
    argv = args.command[1:] if args.command[:1] == ['--'] else args.command
    if len(argv)>128 or any(len(x)>4096 for x in argv) or len(json.dumps(argv).encode())>24576:
        raise ValueError('command argv envelope')
    if not argv or not 0 < args.seconds <= (900 if args.phase == 'target' else 60):
        raise ValueError('command and bounded duration required')
    if args.phase == 'target' and args.role != 'experiments':
        raise ValueError('target phase belongs to experiments')
    live()
    gate = (COORD / 'phase.lock').open('a+b')
    mode = fcntl.LOCK_EX if args.phase == 'target' else fcntl.LOCK_SH
    # Fail promptly rather than launch outside coordination or hide queued work.
    fcntl.flock(gate, mode | fcntl.LOCK_NB)
    # Historical failure is read-only. Only a separately approved activity may run.
    historical_raw = bounded_read(COORD/'PHASE.json', READ_CAPS['phase'])
    if (hashlib.sha256(historical_raw).hexdigest()!=HISTORICAL_PHASE_SHA256 or
            _parse(historical_raw).get('phase')!='target_failed_unknown'):
        raise RuntimeError('historical failed phase changed')
    phase_path = ACTIVE_PATH
    state = _parse(bounded_read(phase_path,READ_CAPS['phase']))
    if (state.get('schema')!='E19-candidate-activity-v1' or
            state.get('phase')!='ready_for_explicit_once' or
            state.get('task')!=TASK or state.get('slot')!=SLOT or
            state.get('activation_decision')!='approved_candidate_once' or
            state.get('original_slot_entered_no_retry') is not False or
            state.get('historical_phase_sha256')!=HISTORICAL_PHASE_SHA256):
        raise RuntimeError('candidate activity not explicitly admitted or already consumed')
    activation_bindings=target_bindings(argv,args.seconds)
    if (state.get('admission_sha256')!=activation_bindings['grant_sha256'] or
            state.get('spec_sha256')!=activation_bindings['spec_sha256'] or
            state.get('gate_sha256')!=hashlib.sha256(bounded_read(BASE/'command_lease.py',READ_CAPS['source'])).hexdigest()):
        raise RuntimeError('candidate activity exact source/grant/spec binding differs')
    slots = []
    for number in range(2):
        handle = (COORD / ('slot%d.lock' % number)).open('a+b')
        try: fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            handle.close()
            continue
        slots.append((number, handle))
        if args.phase != 'target': break
    if len(slots) != (2 if args.phase == 'target' else 1):
        raise RuntimeError('project command slots busy')
    token = uuid.uuid4().hex
    start = time.monotonic()
    record = {'schema': 'E15-cooperative-command-lease-v1', 'id': token,
              'task': TASK, 'slot': SLOT if args.phase=='target' else None,
              'wrapper_path': str(BASE/'command_lease.py'), 'shared_coordination_root':str(COORD),
              'work_poll_limit':POLL_LIMIT,'work_polls':0,'poll_overflow':False,
              'role': args.role, 'phase': args.phase, 'wrapper_pid': os.getpid(),
              'slots': [x[0] for x in slots], 'start_unix': time.time(),
              'start_monotonic_ns': int(start * 1000000000),
              'argv': argv, 'argv_sha256': hashlib.sha256(json.dumps(argv).encode()).hexdigest(),
              'seconds_cap': args.seconds, 'thread_environment': {k: '1' for k in ENV_KEYS},
              'target_admission_granted_by_lease': False,
              'historical_phase_sha256':HISTORICAL_PHASE_SHA256}
    record_path = COORD / 'records' / (token + '.json')
    publish(record_path, record)
    if args.phase == 'target':
        publish(phase_path, {'schema':'E19-candidate-activity-v1',
                             'historical_phase_sha256':HISTORICAL_PHASE_SHA256,
                             'phase': 'target', 'task':TASK, 'slot':SLOT,
                             'original_slot_entered_no_retry':True, 'lease_id': token, 'wrapper_pid': os.getpid(),
                             'preparation_commands_blocked': True, 'start_monotonic_ns': record['start_monotonic_ns'], 'at_unix': time.time()})
    proc = None
    code = 125
    deadline = start + args.seconds
    work_deadline = deadline - 2
    interrupted = [None]
    previous = {}
    target_pin = None
    try:
        for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):
            previous[sig]=signal.signal(sig,lambda n,f:interrupted.__setitem__(0,n))
        live()
        if args.phase=='target':
            target_pin=target_bindings(argv,args.seconds)
            record['target_bindings']=target_pin
        if time.monotonic()>=work_deadline:raise RuntimeError('lease startup exhausted work interval')
        env = dict(os.environ)
        env.update({k: '1' for k in ENV_KEYS})
        env['E15_COMMAND_LEASE_ID'] = token
        record['child_spawn_attempted']=True
        proc = subprocess.Popen(argv, env=env, start_new_session=True)
        record['child_pid'] = proc.pid
        publish(record_path, record)
        while True:
            if record['work_polls']>=POLL_LIMIT:
                record['poll_overflow']=True
                record['rejected_work_poll_attempt']=1
                raise RuntimeError('command lease work poll ceiling')
            record['work_polls']+=1
            live()
            if interrupted[0] is not None:raise InterruptedError('command lease interrupted')
            remaining=work_deadline-time.monotonic()
            if remaining<=0:
                record['timeout']=True;code=124;break
            try:
                code=proc.wait(timeout=min(.1,remaining));break
            except subprocess.TimeoutExpired:pass
    except BaseException as exc:
        record['command_exception']=error_summary(exc,512)
        record['interrupted_signal']=interrupted[0]
        code=125
    finally:
        cleanup_child(proc,deadline,record)
        if record.get('poll_overflow'):
            record['cleanup_after_counter_failure']=True
            record['counter_failure_unknown_residual']=True
        record.update({'returncode': code, 'elapsed_seconds': time.monotonic() - start,
                       'end_unix': time.time(), 'child_reaped': (not record.get('child_spawn_attempted',False)) if proc is None else proc.returncode is not None})
        record['conservative_command_charge_seconds'] = math.ceil(record['elapsed_seconds']) + 1
        publish(record_path, record)
        if args.phase == 'target':
            cleared = False
            try:
                # Cleanup evidence is separate from fit/evidence acceptance.
                if target_pin is None:raise RuntimeError('target binding not established')
                # Re-read exact grant/spec/entry hashes before trusting cleanup.
                final_pin=target_bindings(argv,args.seconds)
                if final_pin!=target_pin:raise RuntimeError('target bindings changed')
                saved_raw=bounded_read(record_path,READ_CAPS['record'])
                saved_record=_parse(saved_raw)
                if saved_record!=record:raise RuntimeError('retained lease record bytes/fields differ')
                if (saved_record.get('id')!=token or saved_record.get('task')!=TASK
                        or saved_record.get('wrapper_pid')!=os.getpid()
                        or saved_record.get('target_bindings')!=target_pin
                        or saved_record.get('argv')!=argv):
                    raise RuntimeError('retained lease record differs')
                record['retained_lease_record_sha256']=hashlib.sha256(saved_raw).hexdigest()
                receipt_raw=bounded_read(RECEIPT,READ_CAPS['receipt'])
                receipt=_parse(receipt_raw)
                cleared = (receipt.get('schema') == 'E15-outer-receipt-v1' and receipt.get('lease_id') == token
                           and receipt.get('admission_sha256') == target_pin['grant_sha256']
                           and receipt.get('slot') == SLOT
                           and receipt.get('outer_pid') == record.get('child_pid')
                           and receipt.get('lease_start_ns') == record['start_monotonic_ns']
                           and record['poll_overflow'] is False
                           and receipt.get('direct_child_reaped') is True
                           and receipt.get('exit_notification_seen') is True
                           and receipt.get('session_clear_before_reap') is True
                           and receipt.get('unknown_residual') is False
                           and record['child_reaped'] is True and record['child_cleanup_unknown'] is False)
                record['outer_cleanup_receipt_sha256'] = hashlib.sha256(receipt_raw).hexdigest()
            except Exception as exc:
                record['cleanup_evidence_error'] = type(exc).__name__
            record['outer_session_clearance_observed'] = cleared
            publish(record_path, record)
            publish(phase_path, {'schema':'E19-candidate-activity-v1',
                                 'historical_phase_sha256':HISTORICAL_PHASE_SHA256,
                                 'phase': 'target_closed' if cleared else 'target_failed_unknown',
                                 'task':TASK,'slot':SLOT,'original_slot_entered_no_retry':True,
                                 'lease_id': token, 'returncode': code, 'at_unix': time.time(),
                                 'preparation_commands_blocked': True,
                                 'session_clearance': cleared,
                                 'unknown_process_residual_requires_safe_reconciliation': not cleared})
        for sig,handler in previous.items():signal.signal(sig,handler)
        for _, handle in slots: handle.close()
        gate.close()
    return code

if __name__ == '__main__':
    sys.exit(main())
