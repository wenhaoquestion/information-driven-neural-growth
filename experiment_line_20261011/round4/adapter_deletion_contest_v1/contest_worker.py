"""One E12 candidate17 default-budget deletion-contest fit with raw audit.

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
AGGREGATE = HERE / 'check_runs/R04_E12_CONTEST01/attempt'
ATTEMPT = 'R04-E12-CONTEST01'
FIXTURE_SHA256 = '5c203cf6b42e76b75f34cf262d565558f199f5e715a401346a811c80a985be55'
COUNTS = dict(calls=298, snapshots=596, actual_training_epochs=126,
              batches_per_epoch=1)


def _check(deadline):
    from bounded_io import read_file
    if time.monotonic() >= deadline:
        raise RuntimeError('CONTEST child 255-second deadline')
    if any(os.path.lexists(CONTROL / name) for name in ('STOP', 'STOP.json')):
        raise RuntimeError('CONTEST child STOP')
    control = json.loads(read_file(CONTROL / 'CONTROL.json', 1048576))
    if control.get('mode') != 'active' or not any(
            w.get('role') == 'experiments' and w.get('task_id') == 'R04-E12-DEFAULT-DELETION-CONTEST01'
            and w.get('thread_id') == '01a162e0-7b20-7833-96d1-9d90d0579895'
            for w in control.get('workers', [])):
        raise RuntimeError('CONTEST child CONTROL/task/owner differs')


def run():
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise RuntimeError('CONTEST requires -I -S -B')
    sys.path[:0] = [str(HERE), str(E07), str(TRACE), str(SITE)]
    from startup_env import child_environment, verify_environment
    expected = child_environment(AGGREGATE)  # Validates the actual inherited FIFO.
    startup = verify_environment(expected, 'CONTEST.N.before_handoff')
    from bounded_io import read_file
    from attempts import WorkerSession, _write, _json
    from io_bounds import AggregateBudget

    deadline = time.monotonic() + 255
    check = lambda: _check(deadline)
    check()
    budget = AggregateBudget.from_environment()
    if budget is None or budget.root != AGGREGATE:
        raise RuntimeError('CONTEST child aggregate identity')
    session = WorkerSession.from_handoff(budget=budget, check=check)
    if (session.claim['spec']['attempt_id'] != ATTEMPT
            or session.claim['spec']['mode'] != 'engineering'
            or session.claim['spec']['config'] != {'task': 'E12-default-deletion-contest-engineering-only'}
            or session.root != AGGREGATE / 'session' or 'ADAPTER_ATTEMPT_FD' in os.environ):
        raise RuntimeError('CONTEST child consumed handoff/spec differs')
    after = dict(expected)
    del after['ADAPTER_ATTEMPT_FD']
    verify_environment(after, 'CONTEST.N.after_handoff')
    plan = json.loads(read_file(HERE / 'CONTEST_PLAN.json', 262144))
    freeze = json.loads(read_file(HERE / 'SOURCE_FREEZE.json', 1048576))
    sources = session.claim['spec']['sources']
    if (freeze['journal_sources'] != sources or freeze['runtime'] != plan['runtime']
            or plan['task'] != ATTEMPT or plan['fixture_sha256'] != FIXTURE_SHA256
            or plan['expected_report']['actual_counts'] != COUNTS
            or plan['journal_deadline_seconds'] != 240
            or str(Path(sys.executable).absolute()) != plan['runtime']['path']
            or list(sys.version_info[:3]) != plan['runtime']['version']
            or hashlib.sha256(read_file(plan['runtime']['path'], 134217728)).hexdigest() != plan['runtime']['sha256']):
        raise RuntimeError('CONTEST frozen source/runtime/plan differs')

    need_sources = freeze['sources']
    if len(sources) > 128 or any(need_sources.get(p) != h for p, h in sources.items()):
        raise RuntimeError('CONTEST effective Journal source subset differs')
    for path, digest in need_sources.items():
        if hashlib.sha256(read_file(path, 16 * 1024**2)).hexdigest() != digest:
            raise RuntimeError('CONTEST full frozen provenance changed: ' + path)

    # Numerical modules load only after actual ownership and startup validation.
    import numpy as np
    from durability import Journal
    from tiny_synthetic import make_synthetic, require_synthetic
    from frozen_costs import Costs
    import engine
    import numerics as num
    from journal_reader import parse_journal, need, equal, Rejected
    from journal_bridge import Bridge, normalized_engineering_draft
    from contest_audit import audit

    cap = session.trial('E12-default-deletion-contest-candidate17', fixture=True)
    artifacts = []
    auxiliary_bytes = 0

    def persist(name, value):
        nonlocal auxiliary_bytes
        check()
        raw = _json(value)
        need(len(raw) <= 262144 and auxiliary_bytes + len(raw) <= 2 * 1024**2
             and len(artifacts) < 64, 'CONTEST auxiliary pre-write quota')
        path = cap.root / name
        digest = _write(path, value, budget)
        need(read_file(path, 262144) == raw, 'CONTEST auxiliary durable readback')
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

    data = make_synthetic(seed=91, n=4, g=2, v=2, d=2)
    require_synthetic(data, 17)
    num.verify_source_bindings()
    shape = dict(d=2, c=6, n=4, g=2, v=2)
    need(data.specification()['sha256'] == FIXTURE_SHA256 and plan['shape'] == shape,
         'actual fixture shape/digest differs')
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
    persist('FIXTURE_ROWS.json', dict(specification=data.specification(), row_order_sha256=rows,
        partition_rows={k: [array_record(a) for a in pair] for k, pair in partitions.items()},
        row_hash_encoding='ordered x then y; str(shape),str(dtype),C-order bytes per array'))
    costs = Costs(**shape)
    need(15 * costs.fixed(16) // 100 == 439959
         and costs.candidate_fit_bound() == 3373020, 'unchanged default algorithm budget')
    config = dict(task='E12-default-deletion-contest-engineering-only', algorithm=engine.CONFIG,
                  fixture=data.specification(), seeds=[17])
    # Historical engine.make_journal/source_bindings paths are deliberately unused.
    journal = Journal(cap.root / 'journal', sources, config, execution=cap,
        control_dir=CONTROL, cap=1735782, deadline_seconds=240,
        storage_limit=12 * 1024**2, max_calls=320, max_stages=4)
    journal.enroll(dict(kind='engineering-default-deletion-contest', arm='candidate', seed=17,
        default_extra_cap=439959, default_total_cap=3373020, full_cohort=False,
        actual_main_epochs=120, actual_training_epochs=126, checkpoints=25, exposed_fixture=True))
    fit_started = time.monotonic()
    returned = engine.run_fit(data, journal, 'candidate', seed=17, initial_width=8)
    journal.complete([returned.name + '/complete'])
    fit_seconds = time.monotonic() - fit_started
    check()
    inventory = {}
    raw_rows = []
    for path in sorted(journal.root.rglob('*')):
        if path.is_file():
            raw = read_file(path, 12 * 1024**2)
            relative = str(path.relative_to(journal.root))
            digest = hashlib.sha256(raw).hexdigest()
            inventory[relative] = digest
            raw_rows.append(dict(path=relative, bytes=len(raw), sha256=digest))
    parsed = parse_journal(journal.root, inventory, journal._identity, max_bytes=12 * 1024**2)
    need(len(parsed['stages']) == 1 and len(parsed['calls']) == 298 and 1556322 <= parsed['total'] <= 1735782,
         'one complete candidate stage/call/proxy identity')
    need(len(plan['call_grammar']) == len(parsed['calls']), 'frozen call grammar length')
    for row, expected_call in zip(parsed['calls'], plan['call_grammar']):
        request = row['core']['request']
        need(set(expected_call) <= {'category', 'epoch', 'end_epoch', 'instrumentation'},
             'frozen literal request grammar keys')
        for key, value in expected_call.items():
            equal(request.get(key), value)
    snapshots = sum(sum(key in row for key in ('before', 'output')) for row in parsed['calls'])
    epochs = sum(row['core']['request'].get('category', '').startswith('train_') for row in parsed['calls'])
    actual_counts = dict(calls=len(parsed['calls']), snapshots=snapshots,
        actual_training_epochs=epochs, batches_per_epoch=1)
    equal(actual_counts, COUNTS)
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
        elif category in ('train_ordinary', 'train_ordinary_after_refusal', 'train_continue', 'train_delete'):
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
        elif category in ('deletion_copy', 'continuation_copy'):
            h = width(before['current'])
            hp = h - 1 if category == 'deletion_copy' else h
            equal(request['source_width'], h)
            equal(request['target_width'], hp)
            cost = costs.copy_state(h, hp)
        elif category == 'candidate_final_gate':
            # The independent branch audit binds request width to the actual
            # continuation/challenger ordering and their retained states.
            cost = costs.gate(request['width'])
        elif category == 'paired_selection':
            h = width(before['current'])
            cost = costs.selection_pair(h, h - 1)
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
    need(audit_result['independent_gradient_adam_checks'] == 126
         and audit_result['independent_forward_checks'] == 32
         and audit_result['geometry_refusals'] == audit_result['admitted_deletion_contests'] == 3
         and len(audit_result['physical_deletions']) == len(audit_result['continuation_clones'])
             == len(audit_result['paired_selections']) == 3
         and len(fit['checkpoints']) == 25 and len(terminal['events']) == 6, 'actual contest audit counts')
    paths = [p for p in plan['width_paths'] if p['actions'] == audit_result['width_path']]
    need(len(paths) == 1, 'one frozen actual width path')
    path = paths[0]
    variants = [v for v in path['selected_width_variants']
                if v['selected_width'] == audit_result['selected_width']]
    need(len(variants) == 1 and variants[0]['proxy'] == audit_result['proxy'] == parsed['total']
         and path['parameter_updates'] == audit_result['parameter_updates'], 'actual width-path accounting')
    selected_edits = audit_result['width_path'].count('delete')
    need(0 <= selected_edits <= 3 and audit_result['selected_deletion_edits'] == selected_edits,
         'actual selected edits distinct from evaluated deletion proposals')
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
    persist('BRIDGE_CONTEST.json', fit)
    persist('BRIDGE_TERMINAL.json', terminal)
    persist('RETURNED_RESULT.json', typed(dict(name=returned.name, arm=returned.arm, seed=returned.seed,
        selected_state=returned.selected_state, selected_epoch=returned.selected_epoch,
        terminal_step=returned.terminal_step, history=returned.history, events=returned.events,
        work=returned.work, development=returned.development)))
    persist('CONTEST_AUDIT.json', audit_result)
    persist('NEGATIVE_GATES.json', dict(actual_rejections=rejections, scientific_validator_called=False,
        scientific_validator_verdict=None, no_external_process_observation_fabricated=True))
    for offset in range(0, len(raw_rows), 128):
        persist('RAW_INVENTORY_%03d.json' % (offset // 128), raw_rows[offset:offset + 128])
    persist('RAW_INVENTORY_INDEX.json', dict(journal_root=str(journal.root), file_count=len(raw_rows),
        bytes=sum(row['bytes'] for row in raw_rows), identity=journal._identity,
        inventory_sha256=hashlib.sha256(_json(inventory)).hexdigest(),
        shard_paths=[item['path'] for item in artifacts if Path(item['path']).name.startswith('RAW_INVENTORY_')]))
    check()
    session.finish(dict(success=True, kind='actual-default-deletion-contest-engineering-smoke',
        startup_metadata=startup, actual_counts=actual_counts, proxy=parsed['total'], trial_root=str(cap.root),
        journal_root=str(journal.root), fixture_sha256=FIXTURE_SHA256,
        selected_epoch=returned.selected_epoch, terminal_step=returned.terminal_step,
        checkpoints=len(fit['checkpoints']), structure_refusals=3, admitted_deletion_contests=3,
        structural_proposal_evaluations=3, selected_deletion_edits=selected_edits,
        width_path=audit_result['width_path'], selected_width=audit_result['selected_width'],
        parameter_updates=audit_result['parameter_updates'], audit=audit_result,
        actual_negative_gates=rejections, scientific_validator_called=False, scientific_validator_verdict=None,
        artifacts=artifacts, auxiliary_bytes=auxiliary_bytes,
        timing=dict(fit_and_seal_seconds=fit_seconds, independent_audit_seconds=audit_seconds),
        scientific_acceptance=False, validated_trial_roots=[], full_fit_covered=True,
        exposed_fixture=True, heldout=False, algorithm_advantage_claim=False,
        full_fit_scope='one exposed tiny candidate fit with three admitted deletion contests', full_cohort=False,
        admitted_dynamic_branch_covered=True))


if __name__ == '__main__':
    run()
