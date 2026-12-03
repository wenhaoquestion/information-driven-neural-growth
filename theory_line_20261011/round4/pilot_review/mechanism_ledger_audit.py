"""R04-T02: bounded JSON-only accounting of the eight locked training traces.

No learner imports, model arrays, test records, evaluator, or loss recomputation.
The hypothetical free-oracle amounts are accounting scenarios, not algorithms.
"""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import time

START = time.monotonic()
CPU = time.process_time()
ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / 'experiment_line_20261011/round4'
OUT = Path(__file__).with_name('mechanism_ledger_audit.json')
CONTROL = ROOT / 'research/continuous_20261012'
HASHES = {}


def guard():
    assert not (CONTROL / 'STOP.json').exists(), 'STOP override'
    c = json.loads((CONTROL / 'CONTROL.json').read_text())
    assert c['mode'] == 'active' and c['round'] == 'round04'
    assert time.monotonic() - START < 90, '90-second budget'


def read_json(path):
    guard()
    b = path.read_bytes()
    HASHES[str(path.relative_to(ROOT))] = hashlib.sha256(b).hexdigest()
    return json.loads(b)


guard()
lock = read_json(BASE / 'EVALUATION_LOCK.json')
assert HASHES[str((BASE / 'EVALUATION_LOCK.json').relative_to(ROOT))] == (
    'fc01843f455a6b345603c95d64b98f82f2a94446de244609a4f47945fc16e776')
for name in ['code/kernel.py', 'PROTOCOL.md']:
    p = BASE / name
    HASHES[str(p.relative_to(ROOT))] = hashlib.sha256(p.read_bytes()).hexdigest()
p = ROOT / 'experiment_line_20261011/round2/code/controller.py'
HASHES[str(p.relative_to(ROOT))] = hashlib.sha256(p.read_bytes()).hexdigest()
HASHES[str(Path(__file__).relative_to(ROOT))] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def locked_training(path):
    record = read_json(path)
    assert HASHES[str(path.relative_to(ROOT))] == lock['files'][str(path.relative_to(BASE))]
    return record


rows = []
event_rows = []
category_sums = Counter()
for seed in range(20114200, 20114208):
    s = locked_training(BASE / f'results/pilot_dynamic/screened_h8_lr0.003_constant_s{seed}.json')
    r = s['result']
    assert r['seed'] == seed and r['arm'] == 'screened'
    assert r['terminal_epoch'] == 120 and len(r['events']) == 24
    paths = list((BASE / 'results/pilot_fixed').glob(f'fixed_h{r["width"]}_*_s{seed}.json'))
    assert len(paths) == 1, (seed, paths)
    scratch = locked_training(paths[0])
    assert scratch['width'] == r['width']
    work = r['cost']['work']
    assert sum(work.values()) == r['cost']['total_work']
    assert s['segment_work'] == r['cost']['total_work'] + s['development_work']
    category_sums.update(work)
    category_sums['outer_development_score'] += s['development_work']
    selected = 0
    eliminated_midpoint = 0
    rejected_final = 0
    actions = Counter()
    action_fit = Counter()
    screened_kind = Counter()
    final_reject_kind = Counter()
    previous_event_work = Counter()
    continuation_event_oracle_saving = 0
    skipped_controller_categories = ('proposal', 'ablation', 'structure_copy',
        'validation', 'gate_loss_reduction', 'candidate_screen',
        'screening_selection', 'candidate_selection')
    for event in r['events']:
        guard()
        mid = {c['order']: c for c in event['screen']['midpoint']}
        final = {c['order']: c for c in event['candidates']}
        chosen = final[event['selected_order']]
        assert chosen['kind'] == event['action']
        assert set(final) == set(event['screen']['survivor_orders'])
        assert set(mid) == set(final) | set(event['screen']['screened_out_orders'])
        assert all(c['refit_epochs'] == [event['epoch']-2, event['epoch']-1] for c in final.values())
        kept = chosen['fit_work']
        lost_mid = sum(mid[o]['fit_work'] for o in event['screen']['screened_out_orders'])
        lost_final = sum(c['fit_work'] for o, c in final.items() if o != event['selected_order'])
        all_fit = sum(c['fit_work'] for c in mid.values()) + sum(c['fit_work'] - mid[o]['fit_work'] for o, c in final.items())
        assert all_fit == kept + lost_mid + lost_final
        cumulative_work = event['cost_cumulative']['work']
        delta = {k: cumulative_work.get(k, 0)-previous_event_work.get(k, 0)
                 for k in set(cumulative_work) | set(previous_event_work)}
        assert sum(v for k, v in delta.items() if k.startswith('branch_')) == all_fit
        # A retrospective, perfect flag skips the entire structural contest
        # only when this observed event chose continuation. Its continuation
        # updates, all checkpoint costs and both initial/final epochs remain.
        # This is an oracle accounting scenario, not a deployable classifier.
        continue_skip = 0
        if event['action'] == 'continue':
            assert lost_mid + lost_final == delta.get('branch_grow', 0)+delta.get('branch_delete', 0)
            continue_skip = lost_mid + lost_final + sum(delta.get(k, 0) for k in skipped_controller_categories)
            continuation_event_oracle_saving += continue_skip
        previous_event_work = Counter(cumulative_work)
        selected += kept
        eliminated_midpoint += lost_mid
        rejected_final += lost_final
        actions[event['action']] += 1
        action_fit[event['action']] += kept
        for o in event['screen']['screened_out_orders']:
            screened_kind[mid[o]['kind']] += mid[o]['fit_work']
        for o, c in final.items():
            if o != event['selected_order']:
                final_reject_kind[c['kind']] += c['fit_work']
        event_rows.append(dict(seed=seed, event=event['event'], epoch=event['epoch'],
            chosen_action=event['action'], width_before=event['width_before'],
            width_after=event['width_after'], adopted_branch_fit_work=kept,
            midpoint_rejected_fit_work=lost_mid, final_rejected_fit_work=lost_final,
            total_branch_fit_work=all_fit,
            perfect_continuation_event_oracle_saving=continue_skip))
    all_branch = sum(v for k, v in work.items() if k.startswith('branch_'))
    assert all_branch == selected + eliminated_midpoint + rejected_final
    total = s['segment_work']
    discarded = eliminated_midpoint + rejected_final
    trace_fit = work['fit'] + selected
    nonfit = total - work['fit'] - all_branch
    assert total == trace_fit + discarded + nonfit
    ceiling = 1.15 * scratch['segment_work']
    rows.append(dict(seed=seed, selected_width=r['width'], selected_epoch=r['selected_epoch'],
        terminal_width=r['terminal_width'], screened_complete_work=total,
        same_width_scratch_file=str(paths[0].relative_to(ROOT)),
        scratch_complete_work=scratch['segment_work'], frozen_cost_ceiling=ceiling,
        ordinary_fit_work=work['fit'], adopted_branch_fit_work=selected,
        midpoint_rejected_fit_work=eliminated_midpoint, final_rejected_fit_work=rejected_final,
        all_unadopted_branch_fit_work=discarded, all_nonfit_work=nonfit,
        all_branch_fit_work=all_branch, trace_fit_component=trace_fit,
        cost_if_all_unadopted_fits_free=total-discarded,
        overhead_allowance_above_trace_fit=ceiling-trace_fit,
        rank_and_proposal=work['ablation']+work['proposal'],
        perfect_continuation_event_oracle_saving=continuation_event_oracle_saving,
        perfect_continuation_event_oracle_work=total-continuation_event_oracle_saving,
        perfect_continuation_event_oracle_headroom=ceiling-(total-continuation_event_oracle_saving),
        actions=dict(actions), adopted_fit_by_action=dict(action_fit),
        midpoint_rejected_fit_by_kind=dict(screened_kind), final_rejected_fit_by_kind=dict(final_reject_kind)))

fields = [k for k, v in rows[0].items() if isinstance(v, (int, float)) and k != 'seed']
means = {k: sum(r[k] for r in rows)/len(rows) for k in fields}
means['required_total_saving'] = means['screened_complete_work'] - means['frozen_cost_ceiling']
means['required_total_saving_fraction'] = means['required_total_saving']/means['screened_complete_work']
means['rank_proposal_only_floor'] = means['screened_complete_work']-means['rank_and_proposal']
means['all_nonfit_free_floor'] = means['screened_complete_work']-means['all_nonfit_work']
means['trace_fit_to_scratch_ratio'] = means['trace_fit_component']/means['scratch_complete_work']
means['free_unadopted_fits_to_scratch_ratio'] = means['cost_if_all_unadopted_fits_free']/means['scratch_complete_work']
means['minimum_discarded_fit_saving_fraction_if_all_nonfit_free'] = (
    max(0, means['all_nonfit_free_floor']-means['frozen_cost_ceiling']) / means['all_unadopted_branch_fit_work'])
means['required_nonfit_saving_if_all_unadopted_fits_free'] = max(0, means['cost_if_all_unadopted_fits_free']-means['frozen_cost_ceiling'])
means['required_nonfit_saving_fraction_if_all_unadopted_fits_free'] = means['required_nonfit_saving_if_all_unadopted_fits_free']/means['all_nonfit_work']
means['perfect_continuation_event_oracle_to_scratch_ratio'] = means['perfect_continuation_event_oracle_work']/means['scratch_complete_work']
actions = Counter()
for r in rows:
    actions.update(r['actions'])
result = dict(task='R04-T02 HB03-C-T01', scope='JSON-only frozen final-cohort training/development ledger analysis',
    interpretation='Conditional source-trace accounting; neither a realizable oracle nor a universal lower bound on training algorithms.',
    input_sha256=HASHES, rows=rows, means=means,
    mean_cost_categories={k: v/8 for k,v in category_sums.items()},
    actions_all_192_events=dict(actions), events=event_rows,
    checks=dict(eight_seeds=True, matched_widths=True, training_files_match_lock=True,
        branch_work_exactly_partitioned=True, complete_work_exactly_partitioned=True,
        no_learner_import=True, no_npz_or_test_file_read=True),
    resource=dict(wall_seconds=time.monotonic()-START, cpu_seconds=time.process_time()-CPU,
        threads=1, max_seconds=90, max_new_bytes=3*1024*1024,
        scope='This saved-ledger script only; prose/source inspection overhead is not modeled.'))
guard()
encoded = json.dumps(result, indent=2)+'\n'
assert len(encoded.encode()) + Path(__file__).stat().st_size < 3*1024*1024
OUT.write_text(encoded)
print(json.dumps(dict(means=means, actions=dict(actions), mean_cost_categories=result['mean_cost_categories'],
    output=str(OUT.relative_to(ROOT)), bytes=OUT.stat().st_size,
    output_sha256=hashlib.sha256(OUT.read_bytes()).hexdigest(), resource=result['resource']), indent=2))
