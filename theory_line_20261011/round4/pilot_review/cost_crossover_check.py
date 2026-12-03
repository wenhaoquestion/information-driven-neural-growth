"""Bounded exact accounting from saved pilot metadata; no model or data imports."""
import hashlib
import json
import math
import time
from fractions import Fraction as F
from pathlib import Path


def main():
    start = time.perf_counter()
    project = Path(__file__).resolve().parents[3]
    control = project / 'research/continuous_20261012'
    cfg = json.loads((control / 'CONTROL.json').read_text())
    assert cfg['mode'] == 'active' and cfg['round'] == 'round04'
    assert not (control / 'STOP.json').exists()
    root = project / 'experiment_line_20261011/round4'
    hashes = {}

    def read(rel):
        path = root / rel
        assert path.name not in {'sat.tst', 'sat.trn'}
        payload = path.read_bytes()
        hashes[str(path.relative_to(project))] = hashlib.sha256(payload).hexdigest()
        return json.loads(payload)

    def bind(rel):
        path = root / rel
        assert path.name not in {'sat.tst', 'sat.trn'}
        hashes[str(path.relative_to(project))] = hashlib.sha256(path.read_bytes()).hexdigest()

    summary = read('results/analysis/summary.json')
    scenarios = read('results/analysis/scenarios.json')
    records = read('results/analysis/seed_records.json')
    lock = read('EVALUATION_LOCK.json')
    bind('PROTOCOL.md')
    bind('code/analyze.py')
    assert hashes[str((root / 'EVALUATION_LOCK.json').relative_to(project))] == summary['evaluation_lock_sha256']
    assert hashes[str((root / 'code/analyze.py').relative_to(project))] == summary['analyzer_sha256']
    assert hashes[str((root / 'PROTOCOL.md').relative_to(project))] == lock['signature']['protocol_sha256']
    assert hashes[str((root / 'code/analyze.py').relative_to(project))] == lock['signature']['sources'][str((root / 'code/analyze.py').relative_to(project))]

    def locked_read(rel):
        value = read(rel)
        assert hashes[str((root / rel).relative_to(project))] == lock['files'][rel]
        return value

    stages = {name: locked_read(f'results/{name}/completion.json') for name in summary['stages']}
    fixed = locked_read('results/select_fixed/selections.json')
    locked_read('results/select_dynamic/selections.json')
    conditional = locked_read('results/tune_conditional/freeze.json')['metadata']
    pilot_aliases = locked_read('results/pilot_fixed/freeze.json')['metadata']['aliases']
    assert sum(s['executed_work'] for s in stages.values()) == lock['all_pretest_work'] == summary['actual_costs']['pretest_training_search_work']
    assert len(records) == 46 and sum(len(r['labels']) for r in records) == 56
    assert len(pilot_aliases) == 32

    means = {}
    bylabel = {}
    for label in summary['methods']:
        rows = sorted((r for r in records if label in r['labels']), key=lambda r: r['seed'])
        assert [r['seed'] for r in rows] == list(range(20114200, 20114208))
        assert all(r['terminal_epoch'] == 120 for r in rows)
        bylabel[label] = rows
        means[label] = F(sum(r['fit_work'] for r in rows), 8)
        assert float(means[label]) == summary['methods'][label]['means']['fit_work']
    assert [r['width'] for r in bylabel['screened']] == [r['width'] for r in bylabel['scratch_same_width']]

    bywidth = {int(width): sum(o['tuning_trial_work'] for o in entry['options']) + 216 for width, entry in fixed['bywidth'].items()}
    assert bywidth == {int(k): v for k, v in scenarios['fixed_hpo_by_width'].items()}
    grid = [8, 12, 16, 24, 32]
    requested = sorted({r['width'] for r in bylabel['screened']})
    new = sorted(set(requested) - set(grid))
    reused = sorted(set(requested) & set(grid))
    assert requested == conditional['requested_widths'] == scenarios['requested_conditional_widths']
    assert new == conditional['new_widths'] and reused == conditional['reused_widths']
    assert stages['select_fixed']['selection_work'] == len(bywidth) * 216 + 1800
    dynamic_hpo = {a: stages[f'tune_{a}']['executed_work'] + stages['select_dynamic']['selection_work'] // 3 for a in ['cached', 'screened', 'grow_only']}
    assert dynamic_hpo == scenarios['dynamic_hpo_by_arm']
    hd = F(dynamic_hpo['screened'])
    hs = F(sum(bywidth[h] for h in requested))
    hn = F(sum(bywidth[h] for h in new))
    hb = F(sum(bywidth[h] for h in reused))
    hg = F(sum(bywidth[h] for h in grid) + 1800)
    d, s, g = means['screened'], means['scratch_same_width'], means['grid_compact']
    assert hs == hn + hb
    assert hs == scenarios['conditional_hpo_all_requested']
    assert hn == scenarios['conditional_hpo_incremental_new']
    assert hb == scenarios['conditional_hpo_borrowed_fixed_trials']
    assert hg == scenarios['grid_hpo']
    assert fixed['grid_best']['config'] == fixed['grid_compact']['config']
    assert means['grid_best'] == g

    def totals(m):
        return {
            'screened': hd + m*d,
            'scratch_supplied_architecture': hs + m*s,
            'scratch_conservative_independent_discovery': hd + hs + m*(d+s),
            'scratch_incremental_given_paid_shared_search': hn + m*s,
            'grid_compact': hg + m*g,
        }

    for row in scenarios['scenarios']:
        if row['label'] in totals(row['delivered_fits']):
            assert totals(row['delivered_fits'])[row['label']] == F(str(row['total_work']))
    for m in [0, 1, 10, 20, 28, 44, 45, 100]:
        t = totals(m)
        assert t['scratch_conservative_independent_discovery'] - t['screened'] == hs + m*s > 0
        assert t['scratch_incremental_given_paid_shared_search'] + hd + m*d + hb == t['scratch_conservative_independent_discovery']

    def crossing(offset, saving):
        assert offset > 0 and saving > 0
        threshold = offset/saving
        first = math.floor(threshold) + 1
        assert offset - (first-1)*saving >= 0
        assert offset - first*saving < 0
        return {'real_tie': str(threshold), 'real_tie_float': float(threshold), 'first_strictly_cheaper_integer': first,
                'difference_at_previous_integer': str(offset-(first-1)*saving), 'difference_at_first_integer': str(offset-first*saving)}

    ratios = [F(b['fit_work'], a['fit_work']) for a, b in zip(bylabel['scratch_same_width'], bylabel['screened'])]
    assert all(r > F(115, 100) for r in ratios)
    result = {
        'status': 'passed',
        'scope': 'Exact scalar arithmetic on locked stage metadata and saved analysis; no dataset/model/per-example replay.',
        'source_sha256': hashes,
        'coefficients_exact': {k: str(v) for k, v in {'H_D':hd, 'H_S':hs, 'H_new':hn, 'H_borrowed':hb, 'H_grid':hg, 'D':d, 'S':s, 'F_grid':g}.items()},
        'width_pool': {'requested':requested, 'new':new, 'reused':reused},
        'primary_cost': {
            'scratch_over_screened':float(s/d),
            'screened_over_scratch':float(d/s),
            'required_screened_ceiling_at_fixed_scratch_cost':float(F(115,100)*s),
            'minimum_screened_cost_reduction_fraction':float(1-F(115,100)*s/d),
            'minimum_screened_cost_reduction_units':float(d-F(115,100)*s),
            'paired_screened_over_scratch_ratios':[float(r) for r in ratios],
            'all_paired_dynamic_cost_gates_fail':True,
        },
        'supplied_scratch_vs_screened': crossing(hs-hd, d-s),
        'grid_vs_screened': crossing(hg-hd, d-g),
        'incremental_vs_full_screened_unequal_cost_boundaries_not_a_standalone_claim': crossing(hn-hd,d-s),
        'hypothetical_reusable_width_pool_and_common_paid_dynamic_hpo_only': crossing(hn,d-s),
        'conservative_scratch_vs_screened': {'difference':'H_S + M*S', 'positive_for_all_nonnegative_M': True},
        'fixed16': {'hpo_work':bywidth[16], 'fit_work':float(means['fixed16']), 'screened_costlier_for_all_nonnegative_M':bywidth[16]<hd and means['fixed16']<d},
        'scenario_totals': {str(m): {k: float(v) for k,v in totals(m).items()} for m in [1,10,100]},
        'actual_pretest_work': lock['all_pretest_work'],
        'elapsed_seconds': time.perf_counter()-start,
        'numeric_threads': 1,
        'training_updates': 0,
        'model_forward_calls': 0,
        'raw_test_access': False,
    }
    assert result['elapsed_seconds'] < 60
    destination = Path(__file__).with_name('cost_crossover_calculations.json')
    payload = json.dumps(result, indent=2).encode()
    assert len(payload) < 2*1024**2
    destination.write_bytes(payload)
    print(json.dumps({k:v for k,v in result.items() if k not in ['source_sha256','scenario_totals']},indent=2))


if __name__ == '__main__':
    main()
