"""R3 runtime-bound outside-supervised fault-first engineering proposal. No execution without a new exact lease.

One supervised child; expected failed logical fixtures never become scientific
results. A successful external certificate attests engineering assertions only.
The complete scientific validator is deliberately unavailable in this revision.
"""
import time
MODULE_STARTED = time.perf_counter()

import argparse
import datetime
import fcntl
import functools
import hashlib
import json
import math
import os
from pathlib import Path
import selectors
import signal
import sys

sys.dont_write_bytecode = True
from io_bounds import (AggregateBudget, NEW_BYTES, NEW_SECONDS, PRIOR_E03_SECONDS,
                       PRIOR_E04_SECONDS, COUNTER_ALLOWANCE, durable_makedirs)
from attempts import Supervisor, WorkerSession

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
CONTROL = PROJECT / 'research/continuous_20261012'
TASK = 'R04-E05-R3-FAULT01'
PATTERNS = ('test_outcome_policy.py',)
TERM_GRACE = 2.0
REAP_HEADROOM = 1.0
FINALIZATION_HEADROOM = 10.0
CONSOLE_LIMIT = 1024 ** 2
POLL_SECONDS = .05


def active():
    control = json.loads((CONTROL / 'CONTROL.json').read_bytes())
    if control.get('mode') != 'active' or control.get('round') != 'round04' or (CONTROL / 'STOP.json').exists():
        raise RuntimeError('CONTROL/STOP blocks new diagnostic work')


def source_files():
    for directory, names, files in os.walk(ROOT, topdown=True, followlinks=False):
        names[:] = sorted(n for n in names if n not in (
            'check_runs', 'outside_launch', '__pycache__', '.git', 'messages', 'review_intake', 'diffs'))
        for name in sorted(files):
            path = Path(directory) / name
            if path.suffix in ('.py', '.md'):
                if path.is_symlink():
                    raise RuntimeError('source symlink')
                yield path


def checked_admission(path, seconds):
    active()
    path = Path(path).absolute()
    if path.is_symlink() or path.parent.resolve() != (CONTROL / 'admissions').resolve():
        raise RuntimeError('coordinator-owned regular admission file required')
    raw = path.read_bytes()
    if len(raw) > 256 * 1024:
        raise RuntimeError('admission metadata quota')
    lease = json.loads(raw)
    expected = dict(task=TASK, decision='approved', source_only=False,
        max_attempts=1, seconds=NEW_SECONDS, outside_seconds=45.0,
        bootstrap_cleanup_seconds=15.0, protected_bytes=2 * 1024 ** 2,
        aggregate_bytes=NEW_BYTES, threads=1,
        patterns=list(PATTERNS), preserved_E03_seconds=PRIOR_E03_SECONDS,
        preserved_E04_seconds=PRIOR_E04_SECONDS, full_cohort=False, real_data=False,
        policy_sha256='79200101ac9f35aa826e1978ed2245d3b9266ed5dcc739f4627904471e79cf45')
    if any(lease.get(k) != v for k, v in expected.items()) or seconds != NEW_SECONDS:
        raise RuntimeError('new lease scope/resource/policy identity mismatch')
    expiry = datetime.datetime.fromisoformat(lease['expires_at_utc'])
    if expiry.tzinfo is None or expiry <= datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=45.0):
        raise RuntimeError('lease does not cover the complete reservation')
    freeze_raw = (ROOT / 'SOURCE_FREEZE.json').read_bytes()
    freeze_hash = hashlib.sha256(freeze_raw).hexdigest()
    freeze = json.loads(freeze_raw)
    actual = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in source_files()}
    if lease.get('source_freeze_sha256') != freeze_hash or freeze['source_sha256'] != actual:
        raise RuntimeError('frozen reviewed source mismatch')
    plan_raw = (ROOT / 'FAULT_PLAN.json').read_bytes()
    plan_hash = hashlib.sha256(plan_raw).hexdigest()
    if lease.get('plan_sha256') != plan_hash or freeze['plan_sha256'] != plan_hash:
        raise RuntimeError('frozen fault plan mismatch')
    schedule_hash = hashlib.sha256((ROOT / 'resource/BYTE_SCHEDULE.json').read_bytes()).hexdigest()
    wrapper_hash = hashlib.sha256((ROOT / 'launch_envelope.py').read_bytes()).hexdigest()
    if (lease.get('byte_schedule_sha256') != schedule_hash or
            lease.get('outside_wrapper_sha256') != wrapper_hash or
            freeze.get('byte_schedule_sha256') != schedule_hash):
        raise RuntimeError('frozen outside wrapper / finite byte schedule mismatch')
    runtime_hash = hashlib.sha256((ROOT / 'RUNTIME_BINDING.json').read_bytes()).hexdigest()
    if (lease.get('runtime_binding_sha256') != runtime_hash or
            freeze.get('runtime_binding_sha256') != runtime_hash):
        raise RuntimeError('frozen runtime binding mismatch')
    reviews = lease.get('reviews')
    if not isinstance(reviews, dict) or set(reviews) != {'outcome_repair', 'resource', 'environment_recovery'}:
        raise RuntimeError('affected-source review and new resource decision required')
    for item in reviews.values():
        evidence = (PROJECT / item['path']).resolve()
        if PROJECT not in evidence.parents or hashlib.sha256(evidence.read_bytes()).hexdigest() != item['sha256']:
            raise RuntimeError('review binding mismatch')
    return dict(path=str(path), sha256=hashlib.sha256(raw).hexdigest(), lease=lease,
                source_freeze_sha256=freeze_hash, plan_sha256=plan_hash,
                byte_schedule_sha256=schedule_hash, outside_wrapper_sha256=wrapper_hash,
                runtime_binding_sha256=runtime_hash, plan=json.loads(plan_raw), sources={str(ROOT / p): h for p, h in actual.items()})


def _test_ids(suite):
    import unittest
    result = []
    for item in suite:
        result.extend(_test_ids(item) if isinstance(item, unittest.TestSuite) else [item.id()])
    return result


def worker(checked):
    # Inherited pipe + retained consumed start claim + actual parent binding;
    # environment, PID, source hash or copied lease alone cannot issue ownership.
    budget = AggregateBudget.from_environment()
    from finite_bytes import finite_preflight
    preflight = finite_preflight(ROOT, checked['sources'], stage='worker', budget=budget)
    if preflight['byte_schedule_sha256'] != checked['byte_schedule_sha256']:
        raise RuntimeError('worker finite schedule differs from lease')
    session = WorkerSession.from_handoff(budget=budget, check=active)
    import unittest
    signal_events = []
    def terminate(signum, frame):
        signal_events.append(signum)
        raise TimeoutError('reserved worker termination deadline')
    signal.signal(signal.SIGTERM, terminate)
    active()
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for pattern in PATTERNS:
        suite.addTests(loader.discover(str(ROOT / 'tests'), pattern=pattern))
    ids = _test_ids(suite)
    if ids != checked['plan']['expected_test_ids']:
        raise RuntimeError('discovered tests differ from frozen fault plan')
    result = unittest.TextTestRunner(verbosity=2, failfast=True).run(suite)
    output = Path(os.environ['ADAPTER_TEST_OUTPUT'])
    report = dict(schema='R04-E05-R1-test-result-v1', test_ids=ids, tests_run=result.testsRun,
        errors=len(result.errors), failures=len(result.failures), skipped=len(result.skipped),
        success=result.wasSuccessful(), observed_worker_signals=signal_events,
        engineering_assertions_only=True, full_training_pipeline_executed=False)
    budget.write_json(output / checked['plan']['result_path'], report)
    session.finish({'result_path': checked['plan']['result_path'], 'success': result.wasSuccessful(),
                    'engineering_assertions_only': True})
    return 0 if result.wasSuccessful() else 1


def _readonly_release_check(grant, plan, attempt, supervisor):
    """A real reaped child precedes this engineering-only result access check."""
    from durability import Journal, Blocked
    fixture = next(f for f in plan['fixtures'] if f['outcome'] == 'complete')
    kwargs = dict(fixture['journal_kwargs'])
    kwargs['control_dir'] = attempt / kwargs['control_dir']
    sources = {str(attempt / p): h for p, h in fixture['sources'].items()}
    journal = Journal.open_results(attempt / fixture['root'], sources, fixture['config'],
                                   authority=grant, **kwargs)
    if not journal.guard()['complete']:
        raise RuntimeError('external result grant did not cover complete fixture')
    name = fixture['expected_calls'][-1]['name']
    first = journal.load(name)
    first['value']['nested'][1]['v'] = 999
    if journal.load(name)['value']['nested'][1]['v'] != 2:
        raise RuntimeError('external result load was not detached')
    try:
        Journal(attempt / fixture['root'], sources, fixture['config'], **kwargs)
    except Blocked:
        pass
    else:
        raise RuntimeError('new no-capability Journal inherited execution')
    audit = Journal.open_audit(attempt / fixture['root'], sources, fixture['config'],
                               authority=supervisor.audit(), **kwargs)
    if not audit.audit_snapshot()['complete']:
        raise RuntimeError('complete engineering evidence unreadable through audit')
    try:
        audit.load(name)
    except Blocked:
        pass
    else:
        raise RuntimeError('audit grant permitted a normal scientific load')
    try:
        journal.enroll({'forbidden_restart': True})
    except Blocked:
        return {'engineering_only': True, 'fresh_detached_load': True, 'mutation_denied': True,
                'new_instance_execution_denied': True, 'audit_normal_load_denied': True}
    raise RuntimeError('result authority admitted mutation')


def _reason(exc):
    return (type(exc).__name__ + ': ' + str(exc))[:512]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--worker', action='store_true')
    parser.add_argument('--admission', required=True)
    parser.add_argument('--seconds', type=float, default=NEW_SECONDS)
    args = parser.parse_args()
    if not math.isfinite(args.seconds) or args.seconds != NEW_SECONDS:
        raise RuntimeError('only the separately admitted fixed reservation is accepted')
    checked = checked_admission(args.admission, args.seconds)
    if args.worker:
        return worker(checked)
    from launch_envelope import parent_bind, worker_command, final_parent_ack, report_owned_worker_reaped
    from finite_bytes import finite_preflight
    outside = parent_bind(MODULE_STARTED, checked)
    runs = ROOT / 'check_runs'
    durable_makedirs(runs)
    with (runs / '.batch.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        # A fixed, permanently consumed destination prevents silent retries,
        # including partial preparation and parent publication ambiguity.
        attempt = runs / 'R04_E05_R3_FAULT01'
        if attempt.exists():
            raise RuntimeError('single-use attempt exists; audit only, never restart')
        # Include source/admission checks, imports after the first clock sample,
        # and directory/lock preparation in the same reservation.
        start = MODULE_STARTED
        deadline = min(start + args.seconds, outside['deadline_monotonic'])
        deadline_epoch = time.time() + max(0., deadline - time.perf_counter())
        def admitted():
            active()
            if time.perf_counter() >= deadline:
                raise TimeoutError('complete preparation/worker/audit/certificate reservation exhausted')
        budget = AggregateBudget(ROOT)
        proc = supervisor = None
        reason = None
        term_sent = kill_sent = certified = False
        log_bytes = 0
        resource_error = None
        readonly_check = None
        preflight = None
        command = worker_command()
        spec = dict(attempt_id=TASK, mode='engineering', output_root=str(attempt),
            aggregate_root=str(ROOT), command=command,
            sources=checked['sources'], config={'task': TASK, 'patterns': list(PATTERNS)},
            plan_path=str(ROOT / 'FAULT_PLAN.json'), plan_sha256=checked['plan_sha256'],
            source_freeze_path=str(ROOT / 'SOURCE_FREEZE.json'),
            source_freeze_sha256=checked['source_freeze_sha256'],
            resource_limits={'seconds': args.seconds, 'outside_seconds': 45.0,
                'protected_bytes': 2 * 1024 ** 2, 'aggregate_bytes': NEW_BYTES, 'threads': 1},
            outside_launch_sha256=outside['launch_sha256'],
            byte_schedule_sha256=checked['byte_schedule_sha256'],
            runtime_binding_sha256=checked['runtime_binding_sha256'],
            resource_receipt_path=str(attempt / 'resource_receipt_before_certification.json'),
            validator={'path': str(ROOT / 'evidence.py'), 'sha256': checked['sources'][str(ROOT / 'evidence.py')],
                       'entrypoint': 'validate_engineering_evidence'})
        try:
            budget.reconcile()
            preflight = finite_preflight(ROOT, checked['sources'], stage='parent', budget=budget)
            if preflight['byte_schedule_sha256'] != checked['byte_schedule_sha256']:
                raise RuntimeError('finite preflight schedule differs from lease')
            supervisor = Supervisor.reserve(attempt, spec, budget, check=admitted)
            budget.write_json(attempt / 'coordinator_admission.json', checked['lease'])
            for path in source_files():
                budget.write_bytes(attempt / 'source_snapshot' / path.relative_to(ROOT), path.read_bytes())
            budget.write_bytes(attempt / 'source_snapshot/FAULT_PLAN.json', (ROOT / 'FAULT_PLAN.json').read_bytes())
            admitted()
            if deadline - time.perf_counter() <= TERM_GRACE + REAP_HEADROOM + FINALIZATION_HEADROOM:
                raise TimeoutError('preparation consumed child/finalization headroom')
            env = dict(os.environ, ADAPTER_TEST_OUTPUT=str(attempt), ADAPTER_AGGREGATE_ROOT=str(ROOT),
                       PYTHONDONTWRITEBYTECODE='1')
            for key in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS',
                        'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
                env[key] = '1'
            proc = supervisor.spawn(command, env=env)
            os.set_blocking(proc.stdout.fileno(), False)
            selector = selectors.DefaultSelector()
            selector.register(proc.stdout, selectors.EVENT_READ)
            term_at = deadline - TERM_GRACE - REAP_HEADROOM - FINALIZATION_HEADROOM
            kill_at = deadline - REAP_HEADROOM - FINALIZATION_HEADROOM
            reap_at = deadline - FINALIZATION_HEADROOM
            try:
                while True:
                    now = time.perf_counter()
                    try:
                        admitted()
                    except BaseException as exc:
                        reason = reason or _reason(exc)
                    if now >= term_at:
                        reason = reason or 'reserved finalization headroom reached'
                    if reason and not term_sent and proc.poll() is None:
                        os.killpg(proc.pid, signal.SIGTERM); term_sent = True
                        kill_at = min(kill_at, now + TERM_GRACE)
                    if proc.poll() is None and now >= kill_at:
                        os.killpg(proc.pid, signal.SIGKILL); kill_sent = True
                    for key, _ in selector.select(timeout=min(POLL_SECONDS, max(0., reap_at - now))):
                        chunk = os.read(key.fileobj.fileno(), 65536)
                        if not chunk:
                            selector.unregister(key.fileobj)
                        elif log_bytes + len(chunk) <= CONSOLE_LIMIT:
                            budget.append_bytes(attempt / 'console.log', chunk); log_bytes += len(chunk)
                        else:
                            reason = reason or 'console limit exceeded'
                    if proc.poll() is not None and not selector.get_map():
                        break
                    if time.perf_counter() >= reap_at:
                        reason = reason or 'reap headroom exhausted'
                        break
            finally:
                selector.close()
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGKILL); kill_sent = True
                remaining = max(0., deadline - FINALIZATION_HEADROOM - time.perf_counter())
                if remaining:
                    proc.wait(timeout=remaining)
            supervisor.observe_exit()
            if proc.returncode != 0:
                reason = reason or ('child exited with code ' + str(proc.returncode))
        except BaseException as exc:
            reason = reason or _reason(exc)
            # A post-Popen failure still leaves an owned child to terminate.
            if proc is None and supervisor is not None:
                proc = supervisor.process
            if proc is not None and proc.poll() is None:
                try:
                    os.killpg(proc.pid, signal.SIGKILL); kill_sent = True
                    # Outer cleanup allowance is independent of exhausted inner work.
                    remaining = max(0., min(outside['outside_deadline_monotonic'] - 6.,
                                            time.perf_counter() + 1.) - time.perf_counter())
                    if remaining:
                        proc.wait(timeout=remaining)
                except BaseException:
                    pass
        reaped = proc is not None and proc.poll() is not None
        if reaped:
            try:
                report_owned_worker_reaped(proc)
            except BaseException as exc:
                reason = reason or _reason(exc)
        # Charge the whole reservation, including all independent revalidation
        # and publication. This is conservative, not measured useful work.
        try:
            reconciliation = budget.reconcile()
            receipt = dict(schema='R04-E05-R3-resource-v1', reserved_seconds=args.seconds,
                charged_seconds=args.seconds, outside_seconds=45.0,
                outside_launch_sha256=outside['launch_sha256'],
                byte_schedule_sha256=checked['byte_schedule_sha256'],
                runtime_binding_sha256=checked['runtime_binding_sha256'],
                finite_preflight=preflight, measured_seconds_before_certification=time.perf_counter()-start,
                attempt_claim_sha256=None if supervisor is None else supervisor.claim_sha256,
                process_receipt_sha256=(hashlib.sha256((attempt / 'exit.json').read_bytes()).hexdigest()
                    if (attempt / 'exit.json').is_file() else None),
                plan_sha256=checked['plan_sha256'],
                deadline_epoch=deadline_epoch, child_reaped=reaped,
                exit_code=None if proc is None else proc.returncode, threads=1,
                aggregate_bytes_limit=NEW_BYTES, resource_error=reason,
                counter_publication_unresolved=False, budget_reconciliation=reconciliation,
                source_freeze_sha256=checked['source_freeze_sha256'],
                prior_E03_seconds=PRIOR_E03_SECONDS, prior_E04_seconds=PRIOR_E04_SECONDS,
                parent_sigterm_sent=term_sent, parent_sigkill_sent=kill_sent,
                other_overhead='prior source preparation/review is unknown, not zero')
            budget.write_json(Path(spec['resource_receipt_path']), receipt)
            if reason is None and reaped and proc.returncode == 0:
                admitted()
                from durability import Journal
                from evidence import validate_engineering_evidence
                validator = functools.partial(validate_engineering_evidence,
                    plan=checked['plan'], journal_factory=Journal.open_audit)
                grant = supervisor.certify(validator)
                admitted()
                readonly_check = _readonly_release_check(grant, checked['plan'], attempt, supervisor)
                budget.reconcile()
                admitted()
                certified = True
        except BaseException as exc:
            reason = reason or _reason(exc)
            resource_error = _reason(exc)
            certified = False
        final = dict(task=TASK, attempt=str(attempt), child_reaped=reaped,
            exit_code=None if proc is None else proc.returncode,
            measured_seconds_through_certification=time.perf_counter()-start,
            charged_seconds=max(args.seconds, time.perf_counter()-start),
            prior_E03_seconds=PRIOR_E03_SECONDS, prior_E04_seconds=PRIOR_E04_SECONDS,
            engineering_certificate_acknowledged=certified, readonly_release_check=readonly_check,
            reason=reason, resource_error=resource_error, scientific_results_accepted=False,
            timing_origin='inner module clock; target parent bootstrap and actual exit additionally measured by outside envelope',
            outside_launch_sha256=outside['launch_sha256'],
            outside_final_exit_and_ack_required=True,
            single_use=True, automatic_retry=False,
            certificate_file_existence_alone_is_not_acknowledgment=True)
        try:
            budget.write_json(attempt / 'parent_outcome.json', final)
            budget.reconcile()
            admitted()
        except BaseException as exc:
            # Do not presume this failure can itself be made durable. A surviving
            # certificate or outcome file cannot supply a lost runtime ack.
            certified = False
            reason = reason or _reason(exc)
        observed = time.perf_counter() - start
        if observed > args.seconds:
            certified = False
            reason = reason or 'final closure exceeded complete reservation'
            try:
                budget.write_json(attempt / 'deadline_breach.json',
                    {'observed_seconds': observed, 'charged_seconds': observed, 'automatic_retry': False})
            except BaseException:
                pass
        print(json.dumps({'attempt':str(attempt), 'observed_seconds':observed,
            'charged_seconds':max(args.seconds,observed),'reaped':reaped,
            'engineering_certificate_acknowledged':certified,'reason':reason,
            'scientific_results_accepted':False}))
        final_parent_ack(certified and reason is None, reason)
        return 0 if certified and reason is None else 2


if __name__ == '__main__':
    raise SystemExit(main())
