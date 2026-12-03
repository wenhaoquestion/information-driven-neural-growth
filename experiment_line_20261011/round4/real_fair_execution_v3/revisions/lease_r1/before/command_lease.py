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
import subprocess
import sys
import time
import uuid

BASE = Path(__file__).resolve().parent
COORD = BASE.parent / 'real_fair_execution_v2' / 'coordination'
PROJECT = BASE.parents[2]
RESEARCH = PROJECT / 'research/continuous_20261012'
ENV_KEYS = ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS',
            'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
            'OMP_THREAD_LIMIT', 'NUMBA_NUM_THREADS')

def live():
    if any((RESEARCH / x).exists() for x in ('STOP', 'STOP.json')):
        raise RuntimeError('live STOP')
    c = json.loads((RESEARCH / 'CONTROL.json').read_text())
    if c['mode'] != 'active':
        raise RuntimeError('CONTROL is not active')

def publish(path, obj):
    raw = (json.dumps(obj, sort_keys=True, indent=2) + '\n').encode()
    if len(raw) > 65536:
        raise ValueError('coordination record cap')
    tmp = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    with tmp.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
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
    ap.add_argument('--phase', default='preparation', choices=('preparation', 'target', 'closure'))
    ap.add_argument('--seconds', required=True, type=float)
    ap.add_argument('command', nargs=argparse.REMAINDER)
    args = ap.parse_args()
    argv = args.command[1:] if args.command[:1] == ['--'] else args.command
    if not argv or not 0 < args.seconds <= (900 if args.phase == 'target' else 60):
        raise ValueError('command and bounded duration required')
    if args.phase == 'target' and args.role != 'experiments':
        raise ValueError('target phase belongs to experiments')
    live()
    gate = (COORD / 'phase.lock').open('a+b')
    mode = fcntl.LOCK_EX if args.phase == 'target' else fcntl.LOCK_SH
    # Fail promptly rather than launch outside coordination or hide queued work.
    fcntl.flock(gate, mode | fcntl.LOCK_NB)
    phase_path = COORD / 'PHASE.json'
    state = json.loads(phase_path.read_text()) if phase_path.exists() else {'phase': 'preparation'}
    if args.phase == 'preparation' and state['phase'] != 'preparation':
        raise RuntimeError('preparation phase closed')
    if args.phase == 'closure' and state['phase'] not in ('preparation', 'target_closed'):
        if not (state['phase'] == 'target_failed_unknown' and args.role == 'experiments'):
            raise RuntimeError('closure unavailable; only experiment safe reconciliation may run')
    if args.phase == 'target' and state['phase'] != 'preparation':
        raise RuntimeError('target already entered or closed')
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
              'role': args.role, 'phase': args.phase, 'wrapper_pid': os.getpid(),
              'slots': [x[0] for x in slots], 'start_unix': time.time(),
              'start_monotonic_ns': int(start * 1000000000),
              'argv': argv, 'argv_sha256': hashlib.sha256(json.dumps(argv).encode()).hexdigest(),
              'seconds_cap': args.seconds, 'thread_environment': {k: '1' for k in ENV_KEYS},
              'target_admission_granted_by_lease': False}
    record_path = COORD / 'records' / (token + '.json')
    publish(record_path, record)
    if args.phase == 'target':
        publish(phase_path, {'phase': 'target', 'lease_id': token, 'wrapper_pid': os.getpid(),
                             'preparation_commands_blocked': True, 'start_monotonic_ns': record['start_monotonic_ns'], 'at_unix': time.time()})
    proc = None
    code = 125
    deadline = start + args.seconds
    work_deadline = deadline - 2
    interrupted = [None]
    previous = {}
    try:
        for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):
            previous[sig]=signal.signal(sig,lambda n,f:interrupted.__setitem__(0,n))
        live()
        if time.monotonic()>=work_deadline:raise RuntimeError('lease startup exhausted work interval')
        env = dict(os.environ)
        env.update({k: '1' for k in ENV_KEYS})
        env['E15_COMMAND_LEASE_ID'] = token
        record['child_spawn_attempted']=True
        proc = subprocess.Popen(argv, env=env, start_new_session=True)
        record['child_pid'] = proc.pid
        publish(record_path, record)
        while True:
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
        record.update({'returncode': code, 'elapsed_seconds': time.monotonic() - start,
                       'end_unix': time.time(), 'child_reaped': (not record.get('child_spawn_attempted',False)) if proc is None else proc.returncode is not None})
        record['conservative_command_charge_seconds'] = math.ceil(record['elapsed_seconds']) + 1
        publish(record_path, record)
        if args.phase == 'target':
            cleared = False
            try:
                # Cleanup evidence is separate from fit/evidence acceptance.
                outer_index = argv.index(str(BASE / 'outer.py'))
                admission_path = Path(argv[outer_index + 1])
                admission_raw = admission_path.read_bytes()
                if len(admission_raw) > 1048576 or hashlib.sha256(admission_raw).hexdigest() != argv[outer_index + 2]:
                    raise ValueError('admission binding')
                admission = json.loads(admission_raw)
                spec_raw = Path(admission['spec']['path']).read_bytes()
                if len(spec_raw) > 2097152 or hashlib.sha256(spec_raw).hexdigest() != admission['spec']['sha256']:
                    raise ValueError('spec binding')
                spec = json.loads(spec_raw)
                receipt_path = Path(spec['paths']['outer_root']) / 'RECEIPT.json'
                receipt_raw = receipt_path.read_bytes()
                if len(receipt_raw) > 262144:
                    raise ValueError('outer receipt bound')
                receipt = json.loads(receipt_raw)
                cleared = (receipt.get('schema') == 'E15-outer-receipt-v1' and receipt.get('lease_id') == token
                           and receipt.get('admission_sha256') == argv[outer_index + 2]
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
            publish(phase_path, {'phase': 'target_closed' if cleared else 'target_failed_unknown',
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
