"""R04-E04 only: a retained, quota-bound synthetic I/O check batch.

No full learner/cohort suite is discoverable here. Source preparation is
separately disclosed overhead; the new cumulative 120-second meter covers
child lifetime, monitoring, termination and reaping. Deadline headroom also
reserves final receipt handling; an OS scheduling failure is reported, not
represented as a successful hard real-time guarantee.
"""
import argparse
import datetime
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import selectors
import signal
import subprocess
import sys
import time

from io_bounds import (AggregateBudget, AggregateQuotaExceeded, NEW_BYTES,
                       NEW_SECONDS, PRIOR_E03_SECONDS)

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
CONTROL = PROJECT / 'research/continuous_20261012'
TERM_GRACE = 2.0
REAP_HEADROOM = 1.0
RECEIPT_HEADROOM = 2.0
POLL_SECONDS = .05
FINAL_BYTES_RESERVE = 256 * 1024
CONSOLE_LIMIT = 1024 * 1024
PATTERNS = ('test_io_bounds.py', 'test_object_pool.py', 'test_journal_v2.py',
            'test_boundaries.py', 'test_tracebench.py')


def active():
    control = json.loads((CONTROL / 'CONTROL.json').read_bytes())
    if control.get('mode') != 'active' or control.get('round') != 'round04' or (CONTROL / 'STOP.json').exists():
        raise RuntimeError('CONTROL/STOP blocks synthetic checks')


def source_files(root=ROOT):
    """Prune before descent, so old attempts are never traversed for sources."""
    root = Path(root)
    for directory, names, files in os.walk(root, topdown=True, followlinks=False):
        names[:] = sorted(n for n in names if n not in ('check_runs', '__pycache__', '.git'))
        for name in sorted(files):
            path = Path(directory) / name
            if path.suffix in ('.py', '.md'):
                if path.is_symlink():
                    raise RuntimeError('source symlink')
                yield path


def prior_spent(runs):
    spent = 0.0
    for admission in sorted(runs.glob('attempt_*/admission.json')):
        if (admission.parent / 'deadline_breach.json').exists():
            raise RuntimeError('prior deadline breach requires explicit reconciliation')
        admitted = json.loads(admission.read_bytes())
        receipt = admission.parent / 'resource_receipt.json'
        if receipt.exists():
            saved = json.loads(receipt.read_bytes())
            if not saved.get('child_reaped', False):
                raise RuntimeError('unreaped prior attempt blocks any new batch')
            charge = saved['charged_seconds']
        else:
            # A vanished parent may leave its child alive. The full admitted
            # duration remains charged, but no new batch may infer death from
            # elapsed time or merely acquire the now-free parent lock.
            raise RuntimeError('unresolved prior attempt blocks new batch; reserved seconds=' +
                               str(admitted['reserved_seconds']) +
                               '; explicit durable termination/reap reconciliation required')
        if not isinstance(charge, (int, float)) or isinstance(charge, bool) or not math.isfinite(charge) or charge < 0:
            raise RuntimeError('invalid prior resource charge')
        spent += charge
    return spent


def worker():
    import unittest
    sys.dont_write_bytecode = True
    signal_events = []
    def terminate(signum, frame):
        signal_events.append(dict(signal=signum, monotonic=time.monotonic()))
        raise TimeoutError('Synthetic I/O batch termination deadline')
    signal.signal(signal.SIGTERM, terminate)
    active()
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for pattern in PATTERNS:
        suite.addTests(loader.discover(str(ROOT / 'tests'), pattern=pattern))
    # No default broad discovery: old full-engine fixtures are not admissible.
    result = unittest.TextTestRunner(verbosity=2, failfast=True).run(suite)
    budget = AggregateBudget.from_environment()
    budget.write_json(Path(os.environ['ADAPTER_TEST_OUTPUT']) / 'test_result.json',
        dict(tests_run=result.testsRun, errors=len(result.errors), failures=len(result.failures),
             skipped=len(result.skipped), success=result.wasSuccessful(),
             observed_worker_signal_events=signal_events,
             full_training_pipeline_executed=False))
    return 0 if result.wasSuccessful() else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--worker', action='store_true')
    parser.add_argument('--seconds', type=float, default=NEW_SECONDS)
    args = parser.parse_args()
    if args.worker:
        if not os.environ.get('ADAPTER_TEST_OUTPUT') or not os.environ.get('ADAPTER_AGGREGATE_ROOT'):
            raise RuntimeError('worker requires parent admission')
        return worker()
    if not math.isfinite(args.seconds) or args.seconds <= 0:
        raise ValueError('seconds must be finite and positive')
    active()
    for required in ('RESOURCE_ADMISSION.md', 'RESOURCE_BOUNDS.md', 'BYTE_FORMAT.md',
                     'INTEGRITY_BOUNDARY.md', 'TEST_PLAN.md'):
        if not (ROOT / required).is_file():
            raise RuntimeError('required preflight document missing: ' + required)
    runs = ROOT / 'check_runs'
    runs.mkdir(exist_ok=True)
    with (runs / '.batch.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        spent = prior_spent(runs)
        allowance = min(args.seconds, NEW_SECONDS - spent)
        headroom = TERM_GRACE + REAP_HEADROOM + RECEIPT_HEADROOM
        if allowance <= headroom + 1:
            raise RuntimeError('insufficient remaining budget including termination headroom')
        budget = AggregateBudget(ROOT)
        budget.reconcile()
        attempt = runs / ('attempt_' + str(time.time_ns()))
        attempt.mkdir()
        source_map = {}
        for path in source_files():
            payload = path.read_bytes()
            relative = path.relative_to(ROOT)
            budget.write_bytes(attempt / 'source_snapshot' / relative, payload)
            source_map[str(relative)] = hashlib.sha256(payload).hexdigest()
        receipt_path = attempt / 'resource_receipt.json'
        # Reserve receipt/emergency bytes before launching; used on closure.
        budget.before_write(receipt_path, FINAL_BYTES_RESERVE)
        budget.write_json(attempt / 'admission.json', dict(
            task='R04-E04', reserved_seconds=allowance, prior_new_seconds=spent,
            preserved_E03_diagnostic_seconds=PRIOR_E03_SECONDS,
            source_sha256=source_map, patterns=list(PATTERNS), threads=1,
            cumulative_new_seconds_limit=NEW_SECONDS, aggregate_bytes_limit=NEW_BYTES,
            term_grace_seconds=TERM_GRACE, reap_headroom_seconds=REAP_HEADROOM,
            receipt_headroom_seconds=RECEIPT_HEADROOM, source_packaging_overhead='unknown, not zero',
            time_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            scope='isolated journal/fault/trace checks; no learner or full cohort'))
        env = dict(os.environ, ADAPTER_TEST_OUTPUT=str(attempt),
                   ADAPTER_AGGREGATE_ROOT=str(ROOT), PYTHONDONTWRITEBYTECODE='1')
        for key in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS',
                    'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
            env[key] = '1'
        start = time.perf_counter()
        deadline = start + allowance
        term_at = deadline - headroom
        kill_at = deadline - REAP_HEADROOM - RECEIPT_HEADROOM
        reap_at = deadline - RECEIPT_HEADROOM
        reason = None
        term_sent = kill_sent = False
        log_bytes = 0
        monitor_failure = None
        proc = None
        try:
            proc = subprocess.Popen([sys.executable, '-B', str(Path(__file__).resolve()), '--worker'],
                env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)
            os.set_blocking(proc.stdout.fileno(), False)
            selector = selectors.DefaultSelector()
            selector.register(proc.stdout, selectors.EVENT_READ)
            while True:
                now = time.perf_counter()
                try:
                    active()
                except Exception as exc:
                    reason = reason or str(exc)
                if now >= term_at:
                    reason = reason or 'reserved termination headroom reached'
                if reason and not term_sent and proc.poll() is None:
                    os.killpg(proc.pid, signal.SIGTERM)
                    term_sent = True
                    # A STOP earlier than the time limit still gets bounded grace.
                    kill_at = min(kill_at, now + TERM_GRACE)
                if proc.poll() is None and now >= kill_at:
                    os.killpg(proc.pid, signal.SIGKILL)
                    kill_sent = True
                for key, _ in selector.select(timeout=min(POLL_SECONDS, max(0.0, reap_at - now))):
                    chunk = os.read(key.fileobj.fileno(), 65536)
                    if chunk:
                        if log_bytes + len(chunk) > CONSOLE_LIMIT:
                            reason = reason or 'bounded console quota reached'
                        elif monitor_failure is None:
                            try:
                                budget.append_bytes(attempt / 'console.log', chunk)
                                log_bytes += len(chunk)
                            except Exception as exc:
                                monitor_failure = repr(exc)
                                reason = reason or 'aggregate console admission failed'
                    else:
                        selector.unregister(key.fileobj)
                if proc.poll() is not None and not selector.get_map():
                    break
                if time.perf_counter() >= reap_at:
                    reason = reason or 'reap headroom exhausted'
                    if proc.poll() is None:
                        os.killpg(proc.pid, signal.SIGKILL)
                        kill_sent = True
                    # Nonblocking status below: never add an unbounded wait.
                    break
            selector.close()
        except BaseException as exc:
            monitor_failure = repr(exc)
            reason = reason or 'launcher failure'
            if proc is not None and proc.poll() is None:
                os.killpg(proc.pid, signal.SIGKILL)
                kill_sent = True
        if proc is not None and proc.poll() is None:
            remaining_reap = deadline - RECEIPT_HEADROOM - time.perf_counter()
            try:
                if remaining_reap > 0:
                    proc.wait(timeout=remaining_reap)
            except subprocess.TimeoutExpired:
                reason = reason or 'OS did not reap within admitted interval'
        elapsed = time.perf_counter() - start
        reaped = proc is not None and proc.poll() is not None
        # Unknown still-running work consumes the entire reservation. Future
        # batches are blocked by the retained non-reaped receipt below.
        closure_start = time.perf_counter()
        # Final reconciliation and receipt share this already reserved window;
        # the meter is not restarted after reconciliation.
        elapsed = closure_start - start
        charged = elapsed + RECEIPT_HEADROOM if reaped and elapsed <= allowance - RECEIPT_HEADROOM else max(elapsed, allowance)
        if charged > allowance:
            reason = reason or 'observed launch/reap overrun before final closure'
        try:
            observed = budget.reconcile()
        except Exception as exc:
            observed = {'reconciliation_error': repr(exc), 'counter': budget.snapshot()}
            reason = reason or 'aggregate reconciliation failed'
        receipt = dict(task='R04-E04', measured_seconds=elapsed, charged_seconds=charged,
            prior_new_seconds=spent, cumulative_new_seconds=spent + charged,
            preserved_E03_diagnostic_seconds=PRIOR_E03_SECONDS,
            exit_code=None if proc is None else proc.returncode, child_reaped=reaped,
            parent_sigterm_sent=term_sent, parent_sigkill_sent=kill_sent,
            interruption_reason=reason, monitor_failure=monitor_failure,
            graceful_partial_state_save='not inferred from signal delivery; inspect explicit worker/journal evidence',
            aggregate_before_receipt=observed, console_bytes=log_bytes,
            remaining_receipt_headroom_seconds=max(0.0, deadline - time.perf_counter()),
            within_new_budget=spent + charged <= NEW_SECONDS,
            time_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            timing_scope='child lifetime + monitoring + termination/reap; final receipt handling reserved inside interval',
            conservative_final_receipt_charge_seconds=RECEIPT_HEADROOM,
            other_overhead='source preparation/review/orchestration unknown, not zero')
        payload = json.dumps(receipt, indent=2, sort_keys=True, allow_nan=False).encode()
        if len(payload) > FINAL_BYTES_RESERVE:
            raise RuntimeError('receipt exceeded preallocated emergency space')
        # This is the settlement of the already reserved receipt write.
        with receipt_path.open('wb') as f:
            f.write(payload); f.flush(); os.fsync(f.fileno())
        budget.after_write(receipt_path, len(payload))
        final_elapsed = time.perf_counter() - start
        if final_elapsed > charged:
            # Do not hide a scheduler/filesystem overrun behind the reservation.
            # This exceptional marker also blocks another batch automatically.
            budget.write_json(attempt / 'deadline_breach.json', {
                'observed_seconds': final_elapsed, 'previous_charge_seconds': charged,
                'automatic_retry_forbidden': True})
            reason = reason or 'final closure exceeded reserved headroom'
        print(json.dumps({'attempt': str(attempt), 'new_cumulative_seconds': spent + charged,
                          'exit_code': receipt['exit_code'], 'reason': reason, 'reaped': reaped}))
        return 0 if reaped and proc.returncode == 0 and reason is None else 2


if __name__ == '__main__':
    raise SystemExit(main())
