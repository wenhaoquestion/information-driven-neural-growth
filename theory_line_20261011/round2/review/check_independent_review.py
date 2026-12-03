#!/usr/bin/env python3
"""Reproduce independent review checks without executing either original runner.

Reads the copied model, frozen diagnostic/results, and listed training-side files.
Only writes review/independent_check_results.json. Random gradient streams test
the universal radius algebra; they are not asserted to be network gradients.
Run from any directory with the project's existing NumPy/SciPy environment.
"""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
import copy
import csv
import hashlib
import json

import numpy as np

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
PROJECT = ROUND.parents[1]
assert (ROUND / 'results').is_dir()
sys.path.insert(0, str(ROUND / 'code'))
import reference_adaptive as a
import finite_refit_diagnostic as d


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    seed = 2026101107
    rng = np.random.default_rng(seed)
    coordinate_checks = 0
    for rep in range(80):
        state = a.init(rep, 5, d=3, c=4)
        for _ in range(rep % 13):
            grads = {k: rng.normal(size=v.shape) * 10 ** rng.uniform(-6, 4)
                     for k, v in state['p'].items()}
            a.adam(state, grads, .003, 5.)
        if rep % 2:
            state = a.grow(state, rng.normal(size=(2, 4)), 4)
        state = a.remove(state, [1])
        initial = copy.deepcopy(state)
        for step in range(1, 43):
            grads = {k: rng.normal(size=v.shape) * 10 ** rng.uniform(-8, 5)
                     for k, v in state['p'].items()}
            if rep % 5 == 0:
                grads = {k: np.zeros_like(v) for k, v in grads.items()}
            a.adam(state, grads, .003, 5.)
            if step in (1, 5, 42):
                radius = d.radii(initial, step, .003)
                for key in state['p']:
                    assert np.all(abs(state['p'][key] - initial['p'][key])
                                  <= radius[key] + 1e-13)
                    coordinate_checks += state['p'][key].size
    assert coordinate_checks == 10560

    ce_checks = 0
    for rep in range(50):
        state = a.init(rep, 5, d=3, c=4)
        radius = {k: rng.uniform(0, 1, size=v.shape)
                  for k, v in state['p'].items()}
        x = rng.normal(size=(13, 3))
        y = rng.integers(0, 4, 13)
        lo, hi = d.ce_intervals(state, radius, x, y)
        for _ in range(20):
            sampled = copy.deepcopy(state)
            for key in sampled['p']:
                sampled['p'][key] += rng.uniform(-1, 1, size=sampled['p'][key].shape) * radius[key]
            value = a.losses(sampled, x, y)
            assert np.all(value >= lo - 1e-12)
            assert np.all(value <= hi + 1e-12)
            ce_checks += len(y)
    assert ce_checks == 13000

    boundary_cases = []
    for removed in (1, 4):
        threshold = min(.002, .001 * removed)
        choices = [dict(losses=np.zeros(2), kind='continue', width=10, order=0),
                   dict(losses=np.full(2, threshold), kind='delete', width=10-removed, order=1)]
        chosen = a.select_candidate(choices, a.DEFAULT)
        boundary_cases.append(dict(removed=removed, threshold=threshold,
                                   chosen=chosen['kind'], scores=[r['score'] for r in choices],
                                   difference_rule_competitive=True))
    assert boundary_cases[0]['chosen'] == 'continue'
    assert boundary_cases[1]['chosen'] == 'delete'

    summary_path = ROUND / 'results/finite_refit_summary.json'
    rows_path = ROUND / 'results/finite_refit_rows.csv'
    summary = json.loads(summary_path.read_text())
    with rows_path.open(newline='') as handle:
        rows = list(csv.DictReader(handle))
    endpoint = [r for r in rows if int(r['K']) == 42]
    assert len(rows) == 555 and len(endpoint) == 111
    keys = ('immediate_difference', 'one_step_difference',
            'five_step_difference', 'train_then_delete_difference')
    for key in keys:
        numeric = [{k: float(v) if k in (key, 'difference', 'competitive_threshold') else v
                    for k, v in r.items()} for r in endpoint]
        derived = d.summary_pred(numeric, key)
        for field, value in derived.items():
            assert np.isclose(value, summary['predictors'][key][field], rtol=1e-12, atol=1e-12)
    margins = {key: min(abs(float(r[key])-float(r['competitive_threshold'])) for r in endpoint)
               for key in ('difference',) + keys}
    checked_hashes = {}
    for field, relative in [('script_sha256', 'code/finite_refit_diagnostic.py'),
                            ('copied_learner_sha256', 'code/reference_adaptive.py'),
                            ('protocol_sha256', 'PROTOCOL.md')]:
        checked_hashes[relative] = digest(ROUND / relative)
        assert checked_hashes[relative] == summary[field]
    assert (ROUND / 'code/reference_adaptive.py').read_bytes() == (
        PROJECT / 'experiment_line_20261011/code/adaptive.py').read_bytes()
    for relative, expected in summary['sha256'].items():
        checked_hashes[relative] = digest(PROJECT / relative)
        assert checked_hashes[relative] == expected
    split = json.loads((PROJECT / 'experiment_line_20261011/data/split.json').read_text())
    assert not set(split['fit_ids']) & set(split['structure_ids'])
    cost = json.loads((ROUND / 'results/cost_audit.json').read_text())
    assert cost['total_declared_work'] == sum(c['total_declared_work'] for c in cost['cases'])
    for case in cost['cases']:
        assert case['total_declared_work'] == sum(case['declared_work'].values())
    for row in endpoint:
        assert float(row['competitive_threshold']) == min(.002, .001*int(row['removed']))
    safe_rejects = sum(r['safe_reject'] == 'True' for r in endpoint)
    assert safe_rejects == summary['safe_rejections'] == 0
    result = dict(status='all_checks_passed', seed=seed, numpy=np.__version__,
                  synthetic_optimizer_trajectories=80, radius_coordinate_checks=coordinate_checks,
                  sampled_parameter_boxes=50, sampled_parameter_points=1000,
                  ce_per_example_checks=ce_checks, floating_boundary_cases=boundary_cases,
                  rows_reconciled=len(rows), endpoint_candidates=len(endpoint), safe_rejections=safe_rejects,
                  minimum_competitiveness_threshold_margins=margins,
                  fit_rows=len(split['fit_ids']), structure_rows=len(split['structure_ids']),
                  cost_audit_arithmetic_reconciled=cost['total_declared_work'],
                  checked_hashes=checked_hashes,
                  frozen_rows_sha256=digest(rows_path), frozen_summary_sha256=digest(summary_path),
                  reviewer_script_sha256=digest(Path(__file__)),
                  limitations=['Random tests supplement the proof and are not exhaustive.',
                               'Floating containment checks are not outward-rounded certificates.',
                               'Artificial bounded gradient streams need not be neural-network gradients.',
                               'No original output-writing runner is executed; no official test file is read.'])
    (HERE / 'independent_check_results.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'checked_hashes'}, indent=2))


if __name__ == '__main__':
    main()
