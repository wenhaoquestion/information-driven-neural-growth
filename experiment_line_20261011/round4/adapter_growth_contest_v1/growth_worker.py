"""One E13 candidate17 default-budget growth-contest fit with raw audit.

Target imports and all numerical work occur only inside the admitted child.
No utility, scratch, screened fit or scientific certification is invoked.
"""
import hashlib
import json
import os
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
E07 = HERE.with_name('adapter_witness_bridge_v1')
TRACE = HERE.with_name('adapter_trace_v1')
SITE = Path('/Users/question/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/site-packages')
CONTROL = HERE.parents[2] / 'research/continuous_20261012'
AGGREGATE = HERE / 'check_runs/R04_E13_GROWTH01/attempt'
ATTEMPT = 'R04-E13-GROWTH01'


def _check(deadline):
    from bounded_io import read_file
    if time.monotonic() >= deadline:
        raise RuntimeError('GROWTH child 255-second deadline')
    if any(os.path.lexists(CONTROL / name) for name in ('STOP', 'STOP.json')):
        raise RuntimeError('GROWTH child STOP')
    control = json.loads(read_file(CONTROL / 'CONTROL.json', 1048576))
    if control.get('mode') != 'active' or not any(
            w.get('role') == 'experiments' and w.get('task_id') == 'R04-E13-ADMITTED-GROWTH-CONTEST01'
            and w.get('thread_id') == '01a162e0-7b20-7833-96d1-9d90d0579895'
            for w in control.get('workers', [])):
        raise RuntimeError('GROWTH child CONTROL/task/owner differs')


def run():
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise RuntimeError('GROWTH requires -I -S -B')
    sys.path[:0] = [str(HERE), str(E07), str(TRACE), str(SITE)]
    from startup_env import child_environment, verify_environment
    expected = child_environment(AGGREGATE)  # Validates the actual inherited FIFO.
    startup = verify_environment(expected, 'GROWTH.N.before_handoff')
    from bounded_io import read_file
    from attempts import WorkerSession, _write, _json
    from io_bounds import AggregateBudget

    deadline = time.monotonic() + 255
    check = lambda: _check(deadline)
    check()
    budget = AggregateBudget.from_environment()
    if budget is None or budget.root != AGGREGATE or budget.limit != 24 * 1024**2:
        raise RuntimeError('GROWTH child aggregate identity')
    session = WorkerSession.from_handoff(budget=budget, check=check)
    if (session.claim['spec']['attempt_id'] != ATTEMPT
            or session.claim['spec']['mode'] != 'engineering'
            or session.claim['spec']['config'] != {'task': 'E13-admitted-growth-contest-engineering-only'}
            or session.root != AGGREGATE / 'session' or 'ADAPTER_ATTEMPT_FD' in os.environ):
        raise RuntimeError('GROWTH child consumed handoff/spec differs')
    after = dict(expected)
    del after['ADAPTER_ATTEMPT_FD']
    verify_environment(after, 'GROWTH.N.after_handoff')
    plan = json.loads(read_file(HERE / 'GROWTH_PLAN.json', 262144))
    freeze = json.loads(read_file(HERE / 'SOURCE_FREEZE.json', 1048576))
    sources = session.claim['spec']['sources']
    if (freeze['journal_sources'] != sources or freeze['runtime'] != plan['runtime']
            or plan['task'] != ATTEMPT or plan.get('fixture_sha256') is not None
            or plan['expected_report'] != dict(kind='actual-admitted-growth-contest-engineering-smoke',
                scientific_acceptance=False, validated_trial_roots=[])
            or plan['journal_deadline_seconds'] != 240
            or str(Path(sys.executable).absolute()) != plan['runtime']['path']
            or list(sys.version_info[:3]) != plan['runtime']['version']
            or hashlib.sha256(read_file(plan['runtime']['path'], 134217728)).hexdigest() != plan['runtime']['sha256']):
        raise RuntimeError('GROWTH frozen source/runtime/plan differs')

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

    need_sources = freeze['sources']
    if len(sources) > 128 or any(need_sources.get(p) != h for p, h in sources.items()):
        raise RuntimeError('GROWTH effective Journal source subset differs')
    for path, digest in need_sources.items():
        if hashlib.sha256(read_file(path, 16 * 1024**2)).hexdigest() != digest:
            raise RuntimeError('GROWTH full frozen provenance changed: ' + path)

    # Numerical modules load only after actual ownership and startup validation.
    import numpy as np
    from durability import Journal
    from tiny_synthetic import make_synthetic, require_synthetic
    from frozen_costs import Costs
    import engine
    import numerics as num
    from journal_reader import parse_journal, need, equal, Rejected
    from journal_bridge import Bridge, normalized_engineering_draft
    from growth_audit import audit

    cap = session.trial('E13-admitted-growth-contest-candidate17', fixture=True)
    artifacts = []
    auxiliary_bytes = 0

    def persist(name, value):
        nonlocal auxiliary_bytes
        check()
        raw = _json(value)
        need(len(raw) <= 262144 and auxiliary_bytes + len(raw) <= 2 * 1024**2
             and len(artifacts) < 64, 'GROWTH auxiliary pre-write quota')
        path = cap.root / name
        digest = _write(path, value, budget)
        need(read_file(path, 262144) == raw, 'GROWTH auxiliary durable readback')
        auxiliary_bytes += len(raw)
        artifacts.append(dict(path=str(path), sha256=digest, bytes=len(raw)))

    def array_record(array):
        return dict(dtype=str(array.dtype), dtype_str=array.dtype.str, shape=list(array.shape),
                    rows=array.tolist(), c_order_sha256=hashlib.sha256(array.tobytes(order='C')).hexdigest())

    def typed(value):
        if isinstance(value, np.ndarray):
            return array_record(value)
        if isinstance(value, np.generic):
            return value.item()
        if isinstance(value, dict):
            return {k: typed(v) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [typed(v) for v in value]
        return value

    data = make_synthetic(seed=91, n=4, g=2, v=2, d=6)
    require_synthetic(data, 17)
    num.verify_source_bindings()
    shape = dict(d=6, c=6, n=4, g=2, v=2)
    need(plan['shape'] == shape, 'actual fixture shape differs from prospective plan')
    actual_fixture = data.specification()
    actual_fixture_sha256 = actual_fixture['sha256']
    equal({k: v for k, v in actual_fixture.items() if k != 'sha256'},
          dict(provenance='generated_synthetic_only', generator_seed=91, **shape))
    need(fixture_spec['dtypes'] == {'features': 'float64', 'labels': 'int64'}
         and fixture_spec['generation_count_allowed'] == 1 and fixture_spec['readonly_arrays'] is True
         and fixture_spec['scientific_or_heldout'] is False, 'prospective fixture dtype/generation policy')
    for features, labels in ((data.x, data.y), (data.gate_x, data.gate_y), (data.dev_x, data.dev_y)):
        need(features.dtype == np.float64 and labels.dtype == np.int64
             and not features.flags.writeable and not labels.flags.writeable, 'actual fixture dtypes/read-only')
    partitions = {'fit': (data.x, data.y), 'gate': (data.gate_x, data.gate_y),
                  'development': (data.dev_x, data.dev_y)}
    rows = {}
    for key, arrays in partitions.items():
        digest = hashlib.sha256()
        for array in arrays:
            digest.update(str(array.shape).encode())
            digest.update(str(array.dtype).encode())
            digest.update(array.tobytes(order='C'))
        rows[key] = digest.hexdigest()
    persist('FIXTURE_ROWS.json', dict(specification=actual_fixture, prospective_spec_sha256=fixture_spec_sha256,
        content_digest_known_before_target=False, generated_once_in_target=True, row_order_sha256=rows,
        partition_rows={k: [array_record(a) for a in pair] for k, pair in partitions.items()},
        row_hash_encoding='ordered x then y; str(shape),str(dtype),C-order bytes per array'))
    costs = Costs(**shape)
    need(15 * costs.fixed(16) // 100 == 600927
         and costs.candidate_fit_bound() == 4607108, 'unchanged default algorithm budget')
    config = dict(task='E13-admitted-growth-contest-engineering-only', algorithm=engine.CONFIG,
                  fixture=data.specification(), seeds=[17])
    # Historical engine.make_journal/source_bindings paths are deliberately unused.
    journal = Journal(cap.root / 'journal', sources, config, execution=cap,
        control_dir=CONTROL, cap=4064379, deadline_seconds=240,
        storage_limit=16 * 1024**2, max_calls=384, max_stages=4)
    journal.enroll(dict(kind='engineering-admitted-growth-contest', arm='candidate', seed=17,
        default_extra_cap=600927, default_total_cap=4607108, full_cohort=False,
        main_epochs=120, prospective_training_epochs=[130, 132], checkpoints=25,
        prospective_fixture_spec_sha256=fixture_spec_sha256, actual_fixture_sha256=actual_fixture_sha256))
    fit_started = time.monotonic()
    returned = engine.run_fit(data, journal, 'candidate', seed=17, initial_width=8)
    journal.complete([returned.name + '/complete'])
    fit_seconds = time.monotonic() - fit_started
    check()
    inventory = {}
    raw_rows = []
    for path in sorted(journal.root.rglob('*')):
        if path.is_file():
            raw = read_file(path, 16 * 1024**2)
            relative = str(path.relative_to(journal.root))
            digest = hashlib.sha256(raw).hexdigest()
            inventory[relative] = digest
            raw_rows.append(dict(path=relative, bytes=len(raw), sha256=digest))
    parsed = parse_journal(journal.root, inventory, journal._identity, max_bytes=16 * 1024**2)
    need(len(parsed['stages']) == 1 and len(parsed['calls']) in (314, 322) and 2274259 <= parsed['total'] <= 4064379,
         'one complete candidate stage/call/proxy identity')
    snapshots = sum(sum(key in row for key in ('before', 'output')) for row in parsed['calls'])
    epochs = sum(row['core']['request'].get('category', '').startswith('train_') for row in parsed['calls'])
    actual_counts = dict(calls=len(parsed['calls']), snapshots=snapshots,
        actual_training_epochs=epochs, batches_per_epoch=1)
    bridge = Bridge(parsed, shape, rows)
    fit, terminal = bridge.fit(parsed['stages'][0], 'candidate', 17)
    need(returned.work == parsed['total'], 'returned proxy differs')
    charged = 0
    for row in parsed['calls']:
        request = row['core']['request']
        category = request.get('category')
        before = row['before']
        def width(state):
            return len(bridge.raw.array(state['ids']))
        if category == 'initialization_input_validation':
            cost = costs.init(8)
        elif category == 'epoch_stream':
            cost = costs.stream()
        elif category == 'checkpoint':
            h = width(before['current'])
            equal(request['width'], h)
            cost = costs.checkpoint(h)
        elif category in ('train_ordinary', 'train_ordinary_after_refusal', 'train_continue', 'train_delete', 'train_grow'):
            branch = category[len('train_'):]
            state = (before['current'] if branch.startswith('ordinary') else
                     before['alternatives'][1 if branch == 'continue' else 0])
            h = width(state)
            equal(request['width'], h)
            cost = costs.epoch(h)
        elif category == 'opportunity_decision':
            cost = costs.decision(width(before['current']))
        elif category == 'all_row_deletion_norms':
            cost = costs.norm(width(before['current']))
        elif category == 'residual_svd_qr_proposal':
            h = width(before['current'])
            k = min(4, 5, 48 - h)
            need(k == 4 and len(bridge.raw.array(row['output']['value'][0])) == k,
                 'actual four-direction growth proposal')
            cost = costs.proposal(h, k)
        elif category in ('deletion_copy', 'continuation_copy', 'growth_copy'):
            h = width(before['current'])
            hp = h - 1 if category == 'deletion_copy' else h + 4 if category == 'growth_copy' else h
            equal(request['source_width'], h)
            equal(request['target_width'], hp)
            cost = costs.copy_state(h, hp)
        elif category == 'candidate_final_gate':
            # The independent branch audit binds request width to the actual
            # continuation/challenger ordering and their retained states.
            cost = costs.gate(request['width'])
        elif category == 'paired_selection':
            h = width(before['current'])
            cost = costs.selection_pair(h, width(before['alternatives'][0]))
        elif category == 'restore_and_development':
            cost = costs.output(width(before['best']))
        else:
            equal(request, {'instrumentation': 'fit_terminal_receipt'})
            cost = 0
        need(row['core']['reserved'] == row['receipt']['actual_charge'] == cost,
             'actual physical-width reserved/charged cost')
        charged += cost
    equal(charged, parsed['total'])
    audit_started = time.monotonic()
    audit_result = audit(bridge.raw, parsed, fit, terminal, returned, data, plan)
    audit_seconds = time.monotonic() - audit_started
    actions = [event['action'] for event in terminal['events']]
    equal(audit_result['width_path'], actions)
    paths = [p for p in plan['width_paths'] if p['actions'] == actions]
    need(len(paths) == 1, 'one frozen actual width path')
    path = paths[0]
    need(path['metric_forward_checks'] == audit_result['independent_forward_checks']
         and path['proposal_residual_forward_checks'] == audit_result['proposal_residual_forward_checks'],
         'literal path metric and residual audit counts')
    expected_counts = dict(calls=path['journal_calls'], snapshots=path['snapshots'],
        actual_training_epochs=path['actual_training_epochs'], batches_per_epoch=1)
    equal(actual_counts, expected_counts)
    grammar = plan['call_grammars'][path['call_grammar_key']]
    need(len(grammar) == len(parsed['calls']), 'actual path frozen call grammar length')
    for row, expected_call in zip(parsed['calls'], grammar):
        request = row['core']['request']
        need(set(expected_call) <= {'category', 'epoch', 'end_epoch', 'event', 'instrumentation'},
             'frozen literal request grammar keys')
        for key, value in expected_call.items():
            equal(request.get(key), value)
    variants = [v for v in path['selected_width_variants']
                if v['selected_width'] == audit_result['selected_width']]
    need(len(variants) == 1 and variants[0]['proxy'] == audit_result['proxy'] == parsed['total']
         and path['parameter_updates'] == audit_result['parameter_updates'], 'actual width-path accounting')
    growths = sum(e['admitted'] and e['kind'] == 'grow' for e in terminal['events'])
    deletions = sum(e['admitted'] and e['kind'] == 'delete' for e in terminal['events'])
    refusals = sum(not e['admitted'] for e in terminal['events'])
    need(growths == path['admitted_growth_contests'] == 3
         and deletions == path['admitted_deletion_contests'] and deletions in (2, 3)
         and refusals == path['structure_refusals'] == 3 - deletions,
         'actual admitted opportunities and possible final refusal')
    need(audit_result['independent_gradient_adam_checks'] == actual_counts['actual_training_epochs']
         and audit_result['independent_forward_checks'] == 26 + 2 * (growths + deletions)
         and audit_result['proposal_residual_forward_checks'] == 3
         and audit_result['admitted_growth_contests'] == growths
         and audit_result['admitted_deletion_contests'] == deletions
         and audit_result['structure_refusals'] == refusals
         and len(audit_result['physical_growths']) == len(audit_result['factor_checks']) == 3
         and len(audit_result['physical_deletions']) == deletions
         and len(audit_result['continuation_clones']) == len(audit_result['paired_selections']) == growths + deletions
         and len(fit['checkpoints']) == 25 and len(terminal['events']) == 6, 'actual growth audit counts')
    selected_growths, selected_deletions = actions.count('grow'), actions.count('delete')
    need(audit_result['selected_growth_edits'] == selected_growths
         and audit_result['selected_deletion_edits'] == selected_deletions,
         'actual adopted edits distinct from evaluated structural proposals')
    rejections = {}
    try:
        Bridge(parsed, shape, rows).reconstruct()
        raise RuntimeError('single fit unexpectedly reconstructed complete cohort')
    except Rejected as exc:
        need(str(exc) == 'bound values differ', 'wrong missing-cohort rejection')
        rejections['missing_complete_cohort'] = str(exc)
    try:
        normalized_engineering_draft(parsed, shape, rows, [], {})
        raise RuntimeError('tiny shape unexpectedly passed main-shape draft guard')
    except Rejected as exc:
        need(str(exc) == 'v2 full-schema draft requires frozen main shape', 'wrong tiny-shape rejection')
        rejections['tiny_main_shape'] = str(exc)
    persist('BRIDGE_GROWTH.json', fit)
    persist('BRIDGE_TERMINAL.json', terminal)
    persist('RETURNED_RESULT.json', typed(dict(name=returned.name, arm=returned.arm, seed=returned.seed,
        selected_state=returned.selected_state, selected_epoch=returned.selected_epoch,
        terminal_step=returned.terminal_step, history=returned.history, events=returned.events,
        work=returned.work, development=returned.development)))
    persist('GROWTH_AUDIT.json', audit_result)
    persist('NEGATIVE_GATES.json', dict(actual_rejections=rejections, scientific_validator_called=False,
        scientific_validator_verdict=None, no_external_process_observation_fabricated=True))
    for offset in range(0, len(raw_rows), 128):
        persist('RAW_INVENTORY_%03d.json' % (offset // 128), raw_rows[offset:offset + 128])
    persist('RAW_INVENTORY_INDEX.json', dict(journal_root=str(journal.root), file_count=len(raw_rows),
        bytes=sum(row['bytes'] for row in raw_rows), identity=journal._identity,
        inventory_sha256=hashlib.sha256(_json(inventory)).hexdigest(),
        shard_paths=[item['path'] for item in artifacts if Path(item['path']).name.startswith('RAW_INVENTORY_')]))
    check()
    session.finish(dict(success=True, kind='actual-admitted-growth-contest-engineering-smoke',
        startup_metadata=startup, actual_counts=actual_counts, proxy=parsed['total'], trial_root=str(cap.root),
        journal_root=str(journal.root), fixture_sha256=actual_fixture_sha256,
        fixture_spec_sha256=fixture_spec_sha256, fixture_generated_once=True, fixture_digest_known_before_target=False,
        selected_epoch=returned.selected_epoch, terminal_step=returned.terminal_step,
        checkpoints=len(fit['checkpoints']), structure_refusals=refusals,
        admitted_growth_contests=growths, admitted_deletion_contests=deletions,
        structural_proposal_evaluations=growths + deletions,
        selected_growth_edits=selected_growths, selected_deletion_edits=selected_deletions,
        width_path=audit_result['width_path'], selected_width=audit_result['selected_width'],
        parameter_updates=audit_result['parameter_updates'], audit=audit_result,
        actual_negative_gates=rejections, scientific_validator_called=False, scientific_validator_verdict=None,
        artifacts=artifacts, auxiliary_bytes=auxiliary_bytes,
        timing=dict(fit_and_seal_seconds=fit_seconds, independent_audit_seconds=audit_seconds),
        scientific_acceptance=False, validated_trial_roots=[], full_fit_covered=True,
        fixture_spec_frozen_before_target=True, fixture_used_for_engineering=True,
        heldout=False, algorithm_advantage_claim=False,
        full_fit_scope='one tiny d6 candidate fit with observed growth contests and path-dependent deletions', full_cohort=False,
        admitted_dynamic_branch_covered=True))


if __name__ == '__main__':
    run()
