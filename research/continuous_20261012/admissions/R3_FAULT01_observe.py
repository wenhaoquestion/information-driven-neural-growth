"""Coordinator's one-use observation of the frozen R3 wrapper invocation.

No target is imported. An uncertain/failed attempt is never retried here.
Only the directly owned wrapper is signalled; descendant cleanup requires the
wrapper's actual evidence and is never inferred from wrapper disappearance.
"""
import datetime
import hashlib
import json
import os
from pathlib import Path
import selectors
import signal
import subprocess
import time

PROJECT = Path(__file__).resolve().parents[3]
CONTROL = PROJECT / 'research/continuous_20261012'
ADMISSIONS = CONTROL / 'admissions'
LEASE = ADMISSIONS / 'R04-E05-R3-FAULT01.json'
CLAIM = ADMISSIONS / 'R3_FAULT01_OBSERVER_CLAIM.json'
RECEIPT = ADMISSIONS / 'R3_FAULT01_OBSERVER_RECEIPT.json'
ROOT = PROJECT / 'experiment_line_20261011/round4/adapter_io_v3_r3'
CAPTURE_MAX = 4096
EXTERNAL_MAX = 65536
FILES = [Path(__file__).resolve(), LEASE, CLAIM, RECEIPT]


def active():
    return (not (CONTROL / 'STOP.json').exists()
            and json.loads((CONTROL / 'CONTROL.json').read_text())['mode'] == 'active')


def write_once(path, value):
    raw = (json.dumps(value, indent=2, ensure_ascii=True) + '\n').encode()
    if path == RECEIPT and len(raw) > 49152:
        raise RuntimeError('observer receipt size exceeded')
    total = sum(p.stat().st_size for p in FILES if p.exists()) + len(raw)
    if total > EXTERNAL_MAX:
        raise RuntimeError('coordinator external observation cap exceeded')
    with path.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())


def main():
    raw = LEASE.read_bytes()
    lease = json.loads(raw)
    assert active() and lease['decision'] == 'approved'
    assert lease['task'] == 'R04-E05-R3-FAULT01' and lease['max_attempts'] == 1
    assert lease['observer_sha256'] == hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    assert not CLAIM.exists() and not RECEIPT.exists()
    assert not (ROOT / 'outside_launch').exists()
    assert datetime.datetime.fromisoformat(lease['expires_at_utc']).timestamp() > time.time() + 45
    command = lease['command']
    assert command == [str(PROJECT / '.venv/bin/python'), '-B',
                       str(ROOT / 'launch_envelope.py'), '--outside', '--admission', str(LEASE)]
    write_once(CLAIM, {'task': lease['task'], 'lease_sha256': hashlib.sha256(raw).hexdigest(),
                       'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                       'single_use': True, 'automatic_retry': False})
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONOPTIMIZE='0')
    for name in ['OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS',
                 'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS']:
        env[name] = '1'
    start = time.perf_counter()
    proc = None
    output = bytearray()
    observed_bytes = 0
    problem = None
    interrupt_sent = kill_sent = False
    selector = selectors.DefaultSelector()
    try:
        proc = subprocess.Popen(command, cwd=ROOT, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, start_new_session=True)
        os.set_blocking(proc.stdout.fileno(), False)
        selector.register(proc.stdout, selectors.EVENT_READ)
        while True:
            elapsed = time.perf_counter() - start
            if not active():
                problem = problem or 'human/control stop during invocation'
            if elapsed >= 43:
                problem = problem or 'coordinator closure deadline reached'
            if problem and proc.poll() is None and not interrupt_sent:
                proc.send_signal(signal.SIGINT)
                interrupt_sent = True
            if elapsed >= 44 and proc.poll() is None and not kill_sent:
                proc.kill()
                kill_sent = True
            for key, _ in selector.select(timeout=.02):
                chunk = os.read(key.fd, 4096)
                if not chunk:
                    selector.unregister(key.fileobj)
                else:
                    observed_bytes += len(chunk)
                    room = max(0, CAPTURE_MAX - len(output))
                    output.extend(chunk[:room])
                    if observed_bytes > CAPTURE_MAX:
                        problem = problem or 'wrapper output cap exceeded'
            if proc.poll() is not None and not selector.get_map():
                break
            if time.perf_counter() - start >= 45:
                problem = problem or 'complete wrapper exit/output unresolved at deadline'
                break
    except BaseException as exc:
        problem = problem or (type(exc).__name__ + ': ' + str(exc))[:512]
        if proc is not None and proc.poll() is None:
            try:
                proc.send_signal(signal.SIGINT)
                interrupt_sent = True
                proc.wait(timeout=max(0, min(1, 44 - (time.perf_counter() - start))))
            except BaseException:
                pass
            if proc.poll() is None:
                try:
                    proc.kill()
                    kill_sent = True
                    proc.wait(timeout=max(0, 45 - (time.perf_counter() - start)))
                except BaseException:
                    pass
    finally:
        selector.close()
        if proc is not None and proc.stdout is not None:
            proc.stdout.close()
    elapsed = time.perf_counter() - start
    reaped = proc is not None and proc.poll() is not None
    code = None if proc is None else proc.returncode
    text = output.decode('utf-8', errors='replace')
    try:
        acknowledgment = json.loads(text.strip())
    except (ValueError, TypeError):
        acknowledgment = None
    if code != 0 or not reaped or elapsed > 45:
        problem = problem or 'wrapper nonzero, unreaped or overrun'
    if not isinstance(acknowledgment, dict) or acknowledgment.get('engineering_acknowledged') is not True:
        problem = problem or 'missing positive final wrapper acknowledgment'
    record = {'task': lease['task'], 'lease_sha256': hashlib.sha256(raw).hexdigest(),
              'pid': None if proc is None else proc.pid, 'wrapper_reaped': reaped,
              'wrapper_returncode': code, 'wrapper_full_invocation_seconds': elapsed,
              'charged_seconds': max(45, elapsed), 'output_observed_bytes': observed_bytes,
              'output_truncated': observed_bytes > CAPTURE_MAX, 'output': text,
              'interrupt_sent': interrupt_sent, 'kill_sent': kill_sent, 'problem': problem,
              'invocation_pass': problem is None, 'independent_artifact_intake_pending': True,
              'descendant_cleanup_inferred_from_wrapper_exit': False,
              'scientific_acceptance': False, 'automatic_retry': False,
              'observer_bootstrap_and_receipt_overhead': 'Tool-command duration separately observed; not zero.'}
    write_once(RECEIPT, record)
    print(json.dumps({k: v for k, v in record.items() if k != 'output'}), flush=True)
    return 0 if problem is None else 2


if __name__ == '__main__':
    raise SystemExit(main())
