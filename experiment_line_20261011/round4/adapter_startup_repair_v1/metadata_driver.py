"""Metadata-only W -> N probe through the real one-use Supervisor topology.

No trial, Journal, numerical kernel, fixture or certificate is created. The
outside observer retains process-group cleanup authority on every failure.
"""
import hashlib
import json
import os
from pathlib import Path
import selectors
import time

HERE = Path(__file__).resolve().parent
CONTROL = HERE.parents[2] / 'research/continuous_20261012'
PYTHON = '/Users/question/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3.12'
ATTEMPT = 'R04-E10-METADATA01'
OUTPUT = HERE / 'check_runs/R04_E10_METADATA01'
COUNTS = dict(trials=0, calls=0, snapshots=0, model_initializations=0,
              training_epochs=0, unit_deletions=0, recovery_epochs=0)


def _check_control(deadline):
    from bounded_io import read_file
    if time.monotonic() >= deadline:
        raise RuntimeError('metadata parent absolute 90-second deadline')
    if any(os.path.lexists(CONTROL / name) for name in ('STOP', 'STOP.json')):
        raise RuntimeError('metadata parent STOP')
    control = json.loads(read_file(CONTROL / 'CONTROL.json', 1048576))
    if control.get('mode') != 'active' or not any(
            w.get('role') == 'experiments' and
            w.get('thread_id') == '01a162e0-7b20-7833-96d1-9d90d0579895'
            for w in control.get('workers', [])):
        raise RuntimeError('metadata parent CONTROL/owner differs')


def main(output):
    from startup_env import base_environment, verify_environment, assert_metadata_only
    expected = dict(base_environment(), E08_OWNED_PGID=str(os.getpgrp()))
    environment = verify_environment(expected, 'metadata.W.before_supervisor')
    assert_metadata_only()

    from bounded_io import read_file, worker_tree
    from io_bounds import AggregateBudget
    from attempts import Supervisor

    deadline = time.monotonic() + 90
    check = lambda: _check_control(deadline)
    check()
    tree = worker_tree()
    root = Path(output).absolute()
    if root != OUTPUT or root != tree.root or os.getpid() == os.getpgrp():
        raise RuntimeError('metadata parent fixed output/group binding absent')
    aggregate = root / 'attempt'
    os.environ['ADAPTER_AGGREGATE_ROOT'] = str(aggregate)
    verify_environment(dict(expected, ADAPTER_AGGREGATE_ROOT=str(aggregate)),
                       'metadata.W.before_spawn')
    budget = AggregateBudget(aggregate)
    freeze_path = HERE / 'SOURCE_FREEZE.json'
    plan_path = HERE / 'METADATA_PLAN.json'
    freeze_raw = read_file(freeze_path, 1048576)
    plan_raw = read_file(plan_path, 262144)
    sources = json.loads(freeze_raw)['sources']
    plan = json.loads(plan_raw)
    if plan['task'] != ATTEMPT or plan['output_root'] != str(OUTPUT):
        raise RuntimeError('metadata fixed plan identity differs')
    command = [PYTHON, '-I', '-S', '-B', str(HERE / 'metadata_child.py')]
    if plan['numeric_argv'] != command:
        raise RuntimeError('metadata admitted child command differs')
    spec = dict(attempt_id=ATTEMPT, mode='engineering', sources=sources,
        config={'task': 'E10-startup-topology-metadata'}, plan_path=str(plan_path),
        plan_sha256=hashlib.sha256(plan_raw).hexdigest(),
        resource_limits=dict(seconds=90, aggregate_bytes=16 * 1024**2, threads=1),
        resource_receipt_path=str(aggregate / 'resource.json'),
        output_root=str(aggregate / 'outputs'), command=command,
        validator=dict(path=str(HERE / 'metadata_child.py'), entrypoint='run',
                       sha256=sources[str(HERE / 'metadata_child.py')]),
        source_freeze_path=str(freeze_path),
        source_freeze_sha256=hashlib.sha256(freeze_raw).hexdigest(),
        aggregate_root=str(aggregate))
    supervisor = Supervisor.reserve(aggregate / 'session', spec, budget, check=check)
    process = supervisor.spawn(command)
    selector = selectors.DefaultSelector()
    total = 0
    try:
        os.set_blocking(process.stdout.fileno(), False)
        selector.register(process.stdout, selectors.EVENT_READ)
        while selector.get_map():
            check()
            for key, _ in selector.select(.05):
                try:
                    raw = os.read(key.fileobj.fileno(), 4096)
                except BlockingIOError:
                    continue
                if not raw:
                    selector.unregister(key.fileobj)
                    continue
                total += len(raw)
                if total > 65536:
                    raise RuntimeError('metadata child console ceiling')
                tree.append_bytes('METADATA_CHILD_CONSOLE.log', raw)
        check()
        process.wait(timeout=max(.001, deadline - time.monotonic()))
    finally:
        selector.close()
        if process.stdout is not None:
            process.stdout.close()
    observed = supervisor.observe_exit()
    if observed['exit_code'] != 0 or observed['reaped'] is not True:
        raise RuntimeError('metadata child nonzero or unresolved exit')

    session_root = aggregate / 'session'
    report_raw = read_file(session_root / 'child_report.json', 131072)
    marker_raw = read_file(session_root / 'child_started.json', 16384)
    start_raw = read_file(session_root / 'start.json', 16384)
    claim_raw = read_file(session_root / 'claim.json', 262144)
    report, marker, start = map(json.loads, (report_raw, marker_raw, start_raw))
    claim_hash = hashlib.sha256(claim_raw).hexdigest()
    start_hash = hashlib.sha256(start_raw).hexdigest()
    if (report.get('success') is not True or report.get('scientific_poison') is not False
            or report.get('mock_process_fixture') is not False or report.get('trials') != []
            or report.get('claim_sha256') != claim_hash or marker.get('claim_sha256') != claim_hash
            or start.get('claim_sha256') != claim_hash or observed['claim_sha256'] != claim_hash
            or report.get('start_sha256') != start_hash or marker.get('start_sha256') != start_hash
            or observed['start_sha256'] != start_hash
            or report.get('child_started_sha256') != hashlib.sha256(marker_raw).hexdigest()
            or any(x.get('child_pid') != process.pid or x.get('parent_pid') != os.getpid()
                   for x in (report, marker, observed))):
        raise RuntimeError('metadata actual child/consumed-handoff evidence differs')
    result = report.get('result')
    if (type(result) is not dict or result.get('kind') != 'startup-topology-metadata'
            or result.get('no_target_imports') is not True
            or result.get('scientific_acceptance') is not False
            or result.get('validated_trial_roots') != [] or result.get('actual_counts') != COUNTS
            or result.get('fifo_validated_before_handoff') is not True
            or result.get('handoff_environment_consumed') is not True
            or result.get('pid') != process.pid or result.get('ppid') != os.getpid()
            or result.get('pgid') != os.getpgrp()):
        raise RuntimeError('metadata child result differs')
    assert_metadata_only()
    check()
    payload = dict(kind='startup-topology-metadata', no_target_imports=True,
        worker_environment=environment, child_exit=observed, result=result,
        actual_counts=dict(COUNTS), child_report_sha256=hashlib.sha256(report_raw).hexdigest(),
        scientific_acceptance=False, validated_trial_roots=[], full_fit_covered=False,
        full_cohort=False, throughput_claim=False)
    tree.write_bytes('REPORT.json', (json.dumps(payload, sort_keys=True, indent=2,
                                               allow_nan=False) + '\n').encode(), closure=True)
    check()


if __name__ == '__main__':
    raise SystemExit('use the admitted observer metadata worker entry')
