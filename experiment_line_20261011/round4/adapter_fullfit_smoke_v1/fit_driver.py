"""One real supervised E11 fit child; no retry or scientific certification."""
import hashlib
import json
import os
from pathlib import Path
import selectors
import time

HERE = Path(__file__).resolve().parent
CONTROL = HERE.parents[2] / 'research/continuous_20261012'
OUTPUT = HERE / 'check_runs/R04_E11_FIT01'
ATTEMPT = 'R04-E11-FIT01'
COUNTS = dict(calls=274, snapshots=548, actual_training_epochs=120,
              batches_per_epoch=1, proxy=1619013)


def _check(deadline):
    from bounded_io import read_file
    if time.monotonic() >= deadline:
        raise RuntimeError('FIT parent 255-second deadline')
    if any(os.path.lexists(CONTROL / name) for name in ('STOP', 'STOP.json')):
        raise RuntimeError('FIT parent STOP')
    control = json.loads(read_file(CONTROL / 'CONTROL.json', 1048576))
    if control.get('mode') != 'active' or not any(
            w.get('role') == 'experiments' and w.get('task_id') == 'R04-E11-FULLFIT-REFUSAL-SMOKE01'
            and w.get('thread_id') == '01a162e0-7b20-7833-96d1-9d90d0579895'
            for w in control.get('workers', [])):
        raise RuntimeError('FIT parent CONTROL/task/owner differs')


def main(output):
    from startup_env import base_environment, verify_environment
    expected = dict(base_environment(), E08_OWNED_PGID=str(os.getpgrp()))
    startup = verify_environment(expected, 'FIT.W.before_supervisor')
    from bounded_io import read_file, worker_tree
    from io_bounds import AggregateBudget
    from attempts import Supervisor

    deadline = time.monotonic() + 255
    check = lambda: _check(deadline)
    check()
    tree = worker_tree()
    root = Path(output).absolute()
    if root != OUTPUT or root != tree.root or os.getpid() == os.getpgrp():
        raise RuntimeError('FIT fixed output/group identity absent')
    plan_path, freeze_path = HERE / 'FIT_PLAN.json', HERE / 'SOURCE_FREEZE.json'
    plan_raw, freeze_raw = read_file(plan_path, 262144), read_file(freeze_path, 1048576)
    plan, freeze = json.loads(plan_raw), json.loads(freeze_raw)
    runtime = plan['runtime']
    if freeze['runtime'] != runtime or hashlib.sha256(read_file(runtime['path'], 134217728)).hexdigest() != runtime['sha256']:
        raise RuntimeError('FIT current runtime/freeze differs')
    command = [runtime['path'], '-I', '-S', '-B', str(HERE / 'fit_worker.py')]
    if (plan['task'] != ATTEMPT or plan['output_root'] != str(OUTPUT)
            or plan['numeric_argv'] != command or plan['inner_seconds'] != 255
            or plan['expected_report']['actual_counts'] != COUNTS):
        raise RuntimeError('FIT exact plan/command/counts differ')
    aggregate = root / 'attempt'
    os.environ['ADAPTER_AGGREGATE_ROOT'] = str(aggregate)
    verify_environment(dict(expected, ADAPTER_AGGREGATE_ROOT=str(aggregate)), 'FIT.W.before_spawn')
    budget = AggregateBudget(aggregate)
    sources = freeze['sources']
    spec = dict(attempt_id=ATTEMPT, mode='engineering', sources=sources,
        config={'task': 'E11-fullfit-refusal-engineering-only'}, plan_path=str(plan_path),
        plan_sha256=hashlib.sha256(plan_raw).hexdigest(),
        resource_limits=dict(seconds=255, aggregate_bytes=16 * 1024**2, threads=1),
        resource_receipt_path=str(aggregate / 'resource.json'), output_root=str(aggregate / 'outputs'),
        command=command, validator=dict(path=str(HERE / 'fit_worker.py'), entrypoint='run',
                                       sha256=sources[str(HERE / 'fit_worker.py')]),
        source_freeze_path=str(freeze_path), source_freeze_sha256=hashlib.sha256(freeze_raw).hexdigest(),
        aggregate_root=str(aggregate))
    supervisor = Supervisor.reserve(aggregate / 'session', spec, budget, check=check)
    process = supervisor.spawn(command)
    selector = selectors.DefaultSelector()
    console_bytes = 0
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
                console_bytes += len(raw)
                if console_bytes > 65536:
                    raise RuntimeError('FIT numerical console cap')
                tree.append_bytes('NUMERIC_CONSOLE.log', raw)
        check()
        process.wait(timeout=max(.001, deadline - time.monotonic()))
    finally:
        selector.close()
        if process.stdout is not None:
            process.stdout.close()
    observed = supervisor.observe_exit()
    if observed['exit_code'] != 0 or observed['reaped'] is not True:
        raise RuntimeError('FIT numerical child failed/unresolved')
    # This is existing process/evidence verification, not certification or a grant.
    context = supervisor._context()
    report = context['child_report']
    result = report['result']
    if (result.get('kind') != 'actual-fullfit-refusal-engineering-smoke'
            or result.get('actual_counts') != COUNTS or result.get('scientific_acceptance') is not False
            or result.get('validated_trial_roots') != [] or len(report['trials']) != 1
            or report['trials'][0]['fixture'] is not True or report['trials'][0]['poisoned']
            or report['trials'][0]['root'] != result['journal_root']):
        raise RuntimeError('FIT real child result/trial identity differs')
    trial_root = Path(result['trial_root'])
    if aggregate not in trial_root.parents or Path(result['journal_root']).parent != trial_root:
        raise RuntimeError('FIT retained evidence outside trial')
    artifacts = result['artifacts']
    if type(artifacts) is not list or len(artifacts) > 64:
        raise RuntimeError('FIT evidence index exceeds bound')
    total = 0
    for item in artifacts:
        path = Path(item['path'])
        if trial_root not in path.parents:
            raise RuntimeError('FIT evidence path escaped trial')
        raw = read_file(path, 262144)
        if len(raw) != item['bytes'] or hashlib.sha256(raw).hexdigest() != item['sha256']:
            raise RuntimeError('FIT evidence readback differs')
        total += len(raw)
    if total != result['auxiliary_bytes'] or total > 2 * 1024**2:
        raise RuntimeError('FIT auxiliary evidence ceiling/accounting')
    check()
    payload = dict(kind='actual-fullfit-refusal-engineering-smoke', actual_counts=dict(COUNTS),
        startup_metadata=startup, numeric_child_exit=observed, result=result,
        child_report_sha256=context['child_report_sha256'], scientific_acceptance=False,
        validated_trial_roots=[], full_fit_covered=True, full_cohort=False,
        full_fit_scope='one tiny candidate no-edit refusal fit', admitted_dynamic_branch_covered=False,
        throughput_claim=False)
    tree.write_bytes('REPORT.json', (json.dumps(payload, sort_keys=True, indent=2,
                                               allow_nan=False) + '\n').encode(), closure=True)
    check()


if __name__ == '__main__':
    raise SystemExit('use the one-use admitted FIT observer entry')
