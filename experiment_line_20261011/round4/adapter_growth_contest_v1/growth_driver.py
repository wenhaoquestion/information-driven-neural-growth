"""One real supervised E13 admitted-growth contest child; no retry or scientific certification."""
import hashlib
import json
import os
from pathlib import Path
import selectors
import time

HERE = Path(__file__).resolve().parent
CONTROL = HERE.parents[2] / 'research/continuous_20261012'
OUTPUT = HERE / 'check_runs/R04_E13_GROWTH01'
ATTEMPT = 'R04-E13-GROWTH01'


def _check(deadline):
    from bounded_io import read_file
    if time.monotonic() >= deadline:
        raise RuntimeError('GROWTH parent 255-second deadline')
    if any(os.path.lexists(CONTROL / name) for name in ('STOP', 'STOP.json')):
        raise RuntimeError('GROWTH parent STOP')
    control = json.loads(read_file(CONTROL / 'CONTROL.json', 1048576))
    if control.get('mode') != 'active' or not any(
            w.get('role') == 'experiments' and w.get('task_id') == 'R04-E13-ADMITTED-GROWTH-CONTEST01'
            and w.get('thread_id') == '01a162e0-7b20-7833-96d1-9d90d0579895'
            for w in control.get('workers', [])):
        raise RuntimeError('GROWTH parent CONTROL/task/owner differs')


def main(output):
    from startup_env import base_environment, verify_environment
    expected = dict(base_environment(), E08_OWNED_PGID=str(os.getpgrp()))
    startup = verify_environment(expected, 'GROWTH.W.before_supervisor')
    from bounded_io import read_file, worker_tree
    from io_bounds import AggregateBudget
    from attempts import Supervisor

    deadline = time.monotonic() + 255
    check = lambda: _check(deadline)
    check()
    tree = worker_tree()
    root = Path(output).absolute()
    if root != OUTPUT or root != tree.root or os.getpid() == os.getpgrp():
        raise RuntimeError('GROWTH fixed output/group identity absent')
    plan_path, freeze_path = HERE / 'GROWTH_PLAN.json', HERE / 'SOURCE_FREEZE.json'
    plan_raw, freeze_raw = read_file(plan_path, 262144), read_file(freeze_path, 1048576)
    plan, freeze = json.loads(plan_raw), json.loads(freeze_raw)
    runtime = plan['runtime']
    if freeze['runtime'] != runtime or hashlib.sha256(read_file(runtime['path'], 134217728)).hexdigest() != runtime['sha256']:
        raise RuntimeError('GROWTH current runtime/freeze differs')
    command = [runtime['path'], '-I', '-S', '-B', str(HERE / 'growth_worker.py')]
    if (plan['task'] != ATTEMPT or plan['output_root'] != str(OUTPUT)
            or plan['numeric_argv'] != command or plan['inner_seconds'] != 255
            or plan['expected_report'] != dict(kind='actual-admitted-growth-contest-engineering-smoke',
                scientific_acceptance=False, validated_trial_roots=[])):
        raise RuntimeError('GROWTH exact plan/command/counts differ')
    fixture_spec_path = HERE / 'FIXTURE_SPEC.json'
    if plan['fixture_spec_path'] != str(fixture_spec_path) or plan.get('fixture_sha256') is not None:
        raise RuntimeError('GROWTH prospective fixture path or unknown content binding differs')
    fixture_spec_raw = read_file(fixture_spec_path, 262144)
    fixture_spec_sha256 = hashlib.sha256(fixture_spec_raw).hexdigest()
    fixture_spec = json.loads(fixture_spec_raw)
    generator = HERE / 'tiny_synthetic.py'
    if (fixture_spec_sha256 != plan['fixture_spec_sha256']
            or fixture_spec['schema'] != 'E13-prospective-fixture-spec-v1'
            or fixture_spec['shape'] != dict(d=6, c=6, n=4, g=2, v=2)
            or fixture_spec['generator_seed'] != 91 or fixture_spec['model_seed'] != 17
            or fixture_spec['generator_source_path'] != str(generator)
            or fixture_spec['generator_source_sha256'] != freeze['sources'][str(generator)]
            or hashlib.sha256(read_file(generator, 262144)).hexdigest() != fixture_spec['generator_source_sha256']
            or fixture_spec['runtime'] != plan['runtime']
            or fixture_spec['numpy_version'] != '2.3.5'
            or fixture_spec['content_sha256_known_before_target'] is not False):
        raise RuntimeError('GROWTH prospective fixture constructor/spec binding differs')

    aggregate = root / 'attempt'
    os.environ['ADAPTER_AGGREGATE_ROOT'] = str(aggregate)
    verify_environment(dict(expected, ADAPTER_AGGREGATE_ROOT=str(aggregate)), 'GROWTH.W.before_spawn')
    budget = AggregateBudget(aggregate)
    if budget.limit != 24 * 1024**2:
        raise RuntimeError('GROWTH fixed 24 MiB aggregate quota differs')
    sources = freeze['journal_sources']
    if len(sources) > 128 or any(freeze['sources'].get(p) != h for p, h in sources.items()):
        raise RuntimeError('GROWTH effective Journal source subset differs')
    spec = dict(attempt_id=ATTEMPT, mode='engineering', sources=sources,
        config={'task': 'E13-admitted-growth-contest-engineering-only'}, plan_path=str(plan_path),
        plan_sha256=hashlib.sha256(plan_raw).hexdigest(),
        resource_limits=dict(seconds=255, aggregate_bytes=24 * 1024**2, threads=1),
        resource_receipt_path=str(aggregate / 'resource.json'), output_root=str(aggregate / 'outputs'),
        command=command, validator=dict(path=str(HERE / 'growth_worker.py'), entrypoint='run',
                                       sha256=sources[str(HERE / 'growth_worker.py')]),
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
                    raise RuntimeError('GROWTH numerical console cap')
                tree.append_bytes('NUMERIC_CONSOLE.log', raw)
        check()
        process.wait(timeout=max(.001, deadline - time.monotonic()))
    finally:
        selector.close()
        if process.stdout is not None:
            process.stdout.close()
    observed = supervisor.observe_exit()
    if observed['exit_code'] != 0 or observed['reaped'] is not True:
        raise RuntimeError('GROWTH numerical child failed/unresolved')
    # This is existing process/evidence verification, not certification or a grant.
    context = supervisor._context()
    report = context['child_report']
    result = report['result']
    if (result.get('kind') != 'actual-admitted-growth-contest-engineering-smoke'
            or result.get('scientific_acceptance') is not False
            or result.get('validated_trial_roots') != [] or len(report['trials']) != 1
            or report['trials'][0]['fixture'] is not True or report['trials'][0]['poisoned']
            or report['trials'][0]['root'] != result['journal_root']):
        raise RuntimeError('GROWTH real child result/trial identity differs')
    audit = result['audit']
    actions = result['width_path']
    paths = [p for p in plan['width_paths'] if p['actions'] == actions]
    if len(paths) != 1 or audit['width_path'] != actions:
        raise RuntimeError('GROWTH actual width path is not uniquely frozen')
    path = paths[0]
    variants = [v for v in path['selected_width_variants']
                if v['selected_width'] == result['selected_width']]
    expected_counts = dict(calls=path['journal_calls'], snapshots=path['snapshots'],
        actual_training_epochs=path['actual_training_epochs'], batches_per_epoch=1)
    growths, deletions = result['admitted_growth_contests'], result['admitted_deletion_contests']
    if (len(variants) != 1 or variants[0]['proxy'] != result['proxy']
            or result['actual_counts'] != expected_counts or result['proxy'] != audit['proxy']
            or result['parameter_updates'] != path['parameter_updates']
            or result['parameter_updates'] != audit['parameter_updates']
            or result['selected_width'] != audit['selected_width']
            or result['selected_growth_edits'] != actions.count('grow')
            or result['selected_growth_edits'] != audit['selected_growth_edits']
            or result['selected_deletion_edits'] != actions.count('delete')
            or result['selected_deletion_edits'] != audit['selected_deletion_edits']
            or growths != 3 or growths != path['admitted_growth_contests']
            or deletions not in (2, 3) or deletions != path['admitted_deletion_contests']
            or result['structural_proposal_evaluations'] != growths + deletions
            or result['structure_refusals'] != 3 - deletions
            or result['structure_refusals'] != path['structure_refusals']
            or result['checkpoints'] != 25
            or audit['independent_gradient_adam_checks'] != expected_counts['actual_training_epochs']
            or audit['independent_forward_checks'] != 26 + 2 * (growths + deletions)
            or audit['independent_forward_checks'] != path['metric_forward_checks']
            or audit['proposal_residual_forward_checks'] != 3
            or audit['admitted_growth_contests'] != growths
            or audit['admitted_deletion_contests'] != deletions
            or audit['structure_refusals'] != result['structure_refusals']
            or len(audit['factor_checks']) != 3 or len(audit['physical_growths']) != 3
            or len(audit['physical_deletions']) != deletions
            or len(audit['continuation_clones']) != growths + deletions
            or len(audit['paired_selections']) != growths + deletions
            or result['scientific_validator_called'] is not False
            or result['scientific_validator_verdict'] is not None
            or result['fixture_spec_sha256'] != fixture_spec_sha256
            or result['fixture_generated_once'] is not True
            or result['fixture_digest_known_before_target'] is not False
            or result['heldout'] is not False or result['algorithm_advantage_claim'] is not False):
        raise RuntimeError('GROWTH actual branch/count/proxy/boundary evidence differs')
    trial_root = Path(result['trial_root'])
    if aggregate not in trial_root.parents or Path(result['journal_root']).parent != trial_root:
        raise RuntimeError('GROWTH retained evidence outside trial')
    artifacts = result['artifacts']
    if type(artifacts) is not list or len(artifacts) > 64:
        raise RuntimeError('GROWTH evidence index exceeds bound')
    total = 0
    for item in artifacts:
        path = Path(item['path'])
        if trial_root not in path.parents:
            raise RuntimeError('GROWTH evidence path escaped trial')
        raw = read_file(path, 262144)
        if len(raw) != item['bytes'] or hashlib.sha256(raw).hexdigest() != item['sha256']:
            raise RuntimeError('GROWTH evidence readback differs')
        total += len(raw)
    if total != result['auxiliary_bytes'] or total > 2 * 1024**2:
        raise RuntimeError('GROWTH auxiliary evidence ceiling/accounting')
    check()
    payload = dict(kind='actual-admitted-growth-contest-engineering-smoke', actual_counts=result['actual_counts'],
        proxy=result['proxy'], parameter_updates=result['parameter_updates'],
        structural_proposal_evaluations=growths + deletions,
        admitted_growth_contests=growths, admitted_deletion_contests=deletions,
        selected_growth_edits=result['selected_growth_edits'], selected_deletion_edits=result['selected_deletion_edits'],
        width_path=actions, selected_width=result['selected_width'],
        startup_metadata=startup, numeric_child_exit=observed, result=result,
        child_report_sha256=context['child_report_sha256'], scientific_acceptance=False,
        validated_trial_roots=[], full_fit_covered=True, full_cohort=False,
        full_fit_scope='one tiny d6 candidate fit with observed growth contests and path-dependent deletions', admitted_dynamic_branch_covered=True,
        fixture_sha256=result['fixture_sha256'], fixture_spec_sha256=fixture_spec_sha256,
        fixture_digest_known_before_target=False, heldout=False, algorithm_advantage_claim=False,
        scientific_validator_called=False, scientific_validator_verdict=None, throughput_claim=False)
    tree.write_bytes('REPORT.json', (json.dumps(payload, sort_keys=True, indent=2,
                                               allow_nan=False) + '\n').encode(), closure=True)
    check()


if __name__ == '__main__':
    raise SystemExit('use the one-use admitted GROWTH observer entry')
