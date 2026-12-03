"""One real supervised E12 default-budget contest child; no retry or scientific certification."""
import hashlib
import json
import os
from pathlib import Path
import selectors
import time

HERE = Path(__file__).resolve().parent
CONTROL = HERE.parents[2] / 'research/continuous_20261012'
OUTPUT = HERE / 'check_runs/R04_E12_CONTEST01'
ATTEMPT = 'R04-E12-CONTEST01'
COUNTS = dict(calls=298, snapshots=596, actual_training_epochs=126,
              batches_per_epoch=1)


def _check(deadline):
    from bounded_io import read_file
    if time.monotonic() >= deadline:
        raise RuntimeError('CONTEST parent 255-second deadline')
    if any(os.path.lexists(CONTROL / name) for name in ('STOP', 'STOP.json')):
        raise RuntimeError('CONTEST parent STOP')
    control = json.loads(read_file(CONTROL / 'CONTROL.json', 1048576))
    if control.get('mode') != 'active' or not any(
            w.get('role') == 'experiments' and w.get('task_id') == 'R04-E12-DEFAULT-DELETION-CONTEST01'
            and w.get('thread_id') == '01a162e0-7b20-7833-96d1-9d90d0579895'
            for w in control.get('workers', [])):
        raise RuntimeError('CONTEST parent CONTROL/task/owner differs')


def main(output):
    from startup_env import base_environment, verify_environment
    expected = dict(base_environment(), E08_OWNED_PGID=str(os.getpgrp()))
    startup = verify_environment(expected, 'CONTEST.W.before_supervisor')
    from bounded_io import read_file, worker_tree
    from io_bounds import AggregateBudget
    from attempts import Supervisor

    deadline = time.monotonic() + 255
    check = lambda: _check(deadline)
    check()
    tree = worker_tree()
    root = Path(output).absolute()
    if root != OUTPUT or root != tree.root or os.getpid() == os.getpgrp():
        raise RuntimeError('CONTEST fixed output/group identity absent')
    plan_path, freeze_path = HERE / 'CONTEST_PLAN.json', HERE / 'SOURCE_FREEZE.json'
    plan_raw, freeze_raw = read_file(plan_path, 262144), read_file(freeze_path, 1048576)
    plan, freeze = json.loads(plan_raw), json.loads(freeze_raw)
    runtime = plan['runtime']
    if freeze['runtime'] != runtime or hashlib.sha256(read_file(runtime['path'], 134217728)).hexdigest() != runtime['sha256']:
        raise RuntimeError('CONTEST current runtime/freeze differs')
    command = [runtime['path'], '-I', '-S', '-B', str(HERE / 'contest_worker.py')]
    if (plan['task'] != ATTEMPT or plan['output_root'] != str(OUTPUT)
            or plan['numeric_argv'] != command or plan['inner_seconds'] != 255
            or plan['expected_report']['actual_counts'] != COUNTS):
        raise RuntimeError('CONTEST exact plan/command/counts differ')
    aggregate = root / 'attempt'
    os.environ['ADAPTER_AGGREGATE_ROOT'] = str(aggregate)
    verify_environment(dict(expected, ADAPTER_AGGREGATE_ROOT=str(aggregate)), 'CONTEST.W.before_spawn')
    budget = AggregateBudget(aggregate)
    sources = freeze['journal_sources']
    if len(sources) > 128 or any(freeze['sources'].get(p) != h for p, h in sources.items()):
        raise RuntimeError('CONTEST effective Journal source subset differs')
    spec = dict(attempt_id=ATTEMPT, mode='engineering', sources=sources,
        config={'task': 'E12-default-deletion-contest-engineering-only'}, plan_path=str(plan_path),
        plan_sha256=hashlib.sha256(plan_raw).hexdigest(),
        resource_limits=dict(seconds=255, aggregate_bytes=16 * 1024**2, threads=1),
        resource_receipt_path=str(aggregate / 'resource.json'), output_root=str(aggregate / 'outputs'),
        command=command, validator=dict(path=str(HERE / 'contest_worker.py'), entrypoint='run',
                                       sha256=sources[str(HERE / 'contest_worker.py')]),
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
                    raise RuntimeError('CONTEST numerical console cap')
                tree.append_bytes('NUMERIC_CONSOLE.log', raw)
        check()
        process.wait(timeout=max(.001, deadline - time.monotonic()))
    finally:
        selector.close()
        if process.stdout is not None:
            process.stdout.close()
    observed = supervisor.observe_exit()
    if observed['exit_code'] != 0 or observed['reaped'] is not True:
        raise RuntimeError('CONTEST numerical child failed/unresolved')
    # This is existing process/evidence verification, not certification or a grant.
    context = supervisor._context()
    report = context['child_report']
    result = report['result']
    if (result.get('kind') != 'actual-default-deletion-contest-engineering-smoke'
            or result.get('actual_counts') != COUNTS or result.get('scientific_acceptance') is not False
            or result.get('validated_trial_roots') != [] or len(report['trials']) != 1
            or report['trials'][0]['fixture'] is not True or report['trials'][0]['poisoned']
            or report['trials'][0]['root'] != result['journal_root']):
        raise RuntimeError('CONTEST real child result/trial identity differs')
    audit = result['audit']
    actions = result['width_path']
    paths = [p for p in plan['width_paths'] if p['actions'] == actions]
    if len(paths) != 1 or audit['width_path'] != actions:
        raise RuntimeError('CONTEST actual width path is not uniquely frozen')
    path = paths[0]
    variants = [v for v in path['selected_width_variants']
                if v['selected_width'] == result['selected_width']]
    if (len(variants) != 1 or variants[0]['proxy'] != result['proxy']
            or result['proxy'] != audit['proxy']
            or result['parameter_updates'] != path['parameter_updates']
            or result['parameter_updates'] != audit['parameter_updates']
            or result['selected_width'] != audit['selected_width']
            or result['selected_deletion_edits'] != actions.count('delete')
            or result['selected_deletion_edits'] != audit['selected_deletion_edits']
            or not 0 <= result['selected_deletion_edits'] <= 3
            or result['structural_proposal_evaluations'] != 3
            or result['admitted_deletion_contests'] != 3 or result['structure_refusals'] != 3
            or result['checkpoints'] != 25 or audit['independent_gradient_adam_checks'] != 126
            or audit['independent_forward_checks'] != 32
            or audit['admitted_deletion_contests'] != 3 or audit['geometry_refusals'] != 3
            or result['scientific_validator_called'] is not False
            or result['scientific_validator_verdict'] is not None
            or result['exposed_fixture'] is not True or result['heldout'] is not False
            or result['algorithm_advantage_claim'] is not False):
        raise RuntimeError('CONTEST actual branch/count/proxy/boundary evidence differs')
    trial_root = Path(result['trial_root'])
    if aggregate not in trial_root.parents or Path(result['journal_root']).parent != trial_root:
        raise RuntimeError('CONTEST retained evidence outside trial')
    artifacts = result['artifacts']
    if type(artifacts) is not list or len(artifacts) > 64:
        raise RuntimeError('CONTEST evidence index exceeds bound')
    total = 0
    for item in artifacts:
        path = Path(item['path'])
        if trial_root not in path.parents:
            raise RuntimeError('CONTEST evidence path escaped trial')
        raw = read_file(path, 262144)
        if len(raw) != item['bytes'] or hashlib.sha256(raw).hexdigest() != item['sha256']:
            raise RuntimeError('CONTEST evidence readback differs')
        total += len(raw)
    if total != result['auxiliary_bytes'] or total > 2 * 1024**2:
        raise RuntimeError('CONTEST auxiliary evidence ceiling/accounting')
    check()
    payload = dict(kind='actual-default-deletion-contest-engineering-smoke', actual_counts=dict(COUNTS),
        proxy=result['proxy'], parameter_updates=result['parameter_updates'],
        structural_proposal_evaluations=3, selected_deletion_edits=result['selected_deletion_edits'],
        width_path=actions, selected_width=result['selected_width'],
        startup_metadata=startup, numeric_child_exit=observed, result=result,
        child_report_sha256=context['child_report_sha256'], scientific_acceptance=False,
        validated_trial_roots=[], full_fit_covered=True, full_cohort=False,
        full_fit_scope='one exposed tiny candidate fit with three admitted deletion contests', admitted_dynamic_branch_covered=True,
        exposed_fixture=True, heldout=False, algorithm_advantage_claim=False,
        scientific_validator_called=False, scientific_validator_verdict=None, throughput_claim=False)
    tree.write_bytes('REPORT.json', (json.dumps(payload, sort_keys=True, indent=2,
                                               allow_nan=False) + '\n').encode(), closure=True)
    check()


if __name__ == '__main__':
    raise SystemExit('use the one-use admitted CONTEST observer entry')
