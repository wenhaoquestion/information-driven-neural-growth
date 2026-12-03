"""Actual-optimizer checks on explicitly initialized full Adam states.

Run with the existing project environment; no dependency or source mutations.
All generated artifacts are stored beside this script.
The historical input stream is not a gradient history of the fixed zero-input
softmax-CE problem. Full-state reachability from network training is not proved.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REFERENCE = HERE / "adaptive_reference.py"
ORIGINAL = ROOT / "experiment_line_20261011/code/adaptive.py"
spec = importlib.util.spec_from_file_location("obstruction_adaptive_reference", REFERENCE)
ad = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = ad
spec.loader.exec_module(ad)

A, K, LR, CLIP = 1000, 42, .003, 5.
X = np.zeros((128, 1))
Y_BALANCED = np.tile([0, 1], 64)
Y_ZERO = np.zeros(128, dtype=int)
X_GATE = np.zeros((1, 1))
Y_GATE = np.zeros(1, dtype=int)


def initial(sign: int, output_bias: float = 0.):
    state = ad.init(0, 5, d=1, c=2)
    previous_m = -.1 * (1 - (-.9) ** 999) / 1.9
    last_g = -9 * previous_m
    variance_other = .999 * (1 - .999 ** 999) + .001 * last_g ** 2
    for key in state['p']:
        state['p'][key].fill(0.)
        state['m'][key].fill(0.)
        state['v'][key].fill(variance_other)
        state['age'][key].fill(A)
    state['p']['v'][0] = [.5, -.5]
    state['p']['c'][:] = [output_bias, -output_bias]
    state['m']['b'][0] = sign * (1 - .9 ** A)
    state['v']['b'][0] = 1 - .999 ** A
    state['step'] = A
    return state


def audit_history():
    # Abstract coordinate order: five biases, five incoming weights,
    # five outgoing two-class rows, two output biases. Coordinate zero is
    # the prospective deleted bias. This is only an Adam-input construction,
    # not a historical network-gradient trajectory.
    m = np.zeros(22)
    v = np.zeros(22)
    coordinate_sign = np.ones(22)
    coordinate_sign[[11, 13, 15, 17, 19, 21]] = -1.
    max_norm = 0.
    maximum_output_pair_sum = 0.
    for t in range(1, A + 1):
        g = coordinate_sign * (-1.) ** t
        if t == A:
            g = -9 * m
        g[0] = 1.
        max_norm = max(max_norm, float(np.linalg.norm(g)))
        maximum_output_pair_sum = max(maximum_output_pair_sum,
                                      float(np.max(np.abs(g[10:].reshape(6, 2).sum(axis=1)))))
        m = .9 * m + .1 * g
        v = .999 * v + .001 * g * g
    state = initial(1)
    assert max_norm < CLIP
    assert maximum_output_pair_sum == 0.
    assert np.isclose(m[0], state['m']['b'][0], atol=1e-14)
    assert np.max(np.abs(m[1:])) < 1e-14
    assert np.isclose(v[0], state['v']['b'][0], atol=1e-14)
    assert np.max(np.abs(v[1:] - state['v']['c'][0])) < 1e-14
    return {'maximum_past_gradient_norm': max_norm,
            'first_moment_deleted_bias': float(m[0]),
            'second_moment_deleted_bias': float(v[0]),
            'second_moment_other': float(v[1]),
            'maximum_other_first_moment_error': float(np.max(np.abs(m[1:]))),
            'maximum_output_gradient_pair_sum': maximum_output_pair_sum,
            'scope': 'Abstract Adam-input feasibility only. The exhibited stream is not a gradient history of the fixed zero-input softmax-CE training problem. Full state reachability from actual network training, even on another dataset, is not proved.'}


def run_case(sign, labels, output_bias=0., reset_first_moment=False):
    state = initial(sign, output_bias)
    if reset_first_moment:
        state['m']['b'][0] = 0.
    deletion = ad.remove(state, [0])
    continuation = copy.deepcopy(state)
    proxy_del = copy.deepcopy(deletion)
    proxy_cont = copy.deepcopy(continuation)
    initial_gradient = ad.gradients(state, X, labels)
    initial_norm = float(np.sqrt(sum(np.sum(g * g) for g in initial_gradient.values())))
    immediate = float(ad.losses(deletion, X_GATE, Y_GATE)[0] - ad.losses(state, X_GATE, Y_GATE)[0])
    trace = []
    clip_count = 0
    for t in range(1, K + 1):
        g = ad.gradients(continuation, X, labels)
        norm = float(np.sqrt(sum(np.sum(a * a) for a in g.values())))
        clip_count += ad.adam(continuation, g, LR, CLIP)
        clip_count += ad.adam(deletion, ad.gradients(deletion, X, labels), LR, CLIP)
        for proxy in [proxy_del, proxy_cont]:
            ad.adam(proxy, {key: np.zeros_like(value) for key, value in proxy['p'].items()}, LR, CLIP)
        p = continuation['p']
        d = float((ad.forward(continuation, X_GATE)[0][0, 0] - ad.forward(continuation, X_GATE)[0][0, 1]) / 2)
        trace.append({'step': t, 'b': float(p['b'][0]), 'a': float(p['v'][0, 0]),
                      'z': float(p['c'][0]), 'half_logit_contrast': d,
                      'gradient_norm': norm, 'fit_ce': float(ad.losses(continuation, X, labels).mean())})
    delta = float(ad.losses(deletion, X_GATE, Y_GATE)[0] - ad.losses(continuation, X_GATE, Y_GATE)[0])
    proxy_delta = float(ad.losses(proxy_del, X_GATE, Y_GATE)[0] - ad.losses(proxy_cont, X_GATE, Y_GATE)[0])
    return {'sign': sign, 'output_bias': output_bias, 'reset_first_moment': reset_first_moment,
            'initial_fit_gradient_norm': initial_norm, 'immediate_deletion_difference': immediate,
            'actual_deletion_minus_continuation': delta,
            'optimizer_only_drift_proxy': proxy_delta, 'proxy_error': proxy_delta - delta,
            'eligible_at_tolerance_002': bool(delta <= .002), 'clipped_updates': clip_count,
            'fit_updates_both_branches': 2 * K, 'fit_example_visits_both_branches': 2 * K * len(X),
            'trace': trace}


def main():
    copied_hash = hashlib.sha256(REFERENCE.read_bytes()).hexdigest()
    original_hash = hashlib.sha256(ORIGINAL.read_bytes()).hexdigest()
    assert copied_hash == original_hash, 'Experimental source changed after the reference was copied.'
    feasibility = audit_history()
    negative_m = initial(-1)
    positive_m = initial(1)
    for key in negative_m['p']:
        assert np.array_equal(negative_m['p'][key], positive_m['p'][key])
        assert np.array_equal(negative_m['v'][key], positive_m['v'][key])
        assert np.array_equal(negative_m['age'][key], positive_m['age'][key])
        assert np.array_equal(ad.gradients(negative_m, X, Y_BALANCED)[key], ad.gradients(positive_m, X, Y_BALANCED)[key])
    core = [run_case(s, Y_BALANCED) for s in [-1, 1]]
    assert core[0]['actual_deletion_minus_continuation'] > .0115
    assert core[1]['actual_deletion_minus_continuation'] < -.0117
    assert all(c['initial_fit_gradient_norm'] == 0 for c in core)
    assert all(c['immediate_deletion_difference'] == 0 for c in core)
    assert all(c['clipped_updates'] == 0 for c in core)
    reset = run_case(1, Y_BALANCED, reset_first_moment=True)
    assert reset['actual_deletion_minus_continuation'] == 0.
    same_data = [run_case(s, Y_ZERO, output_bias=5.) for s in [-1, 1]]
    assert same_data[0]['actual_deletion_minus_continuation'] > 0
    assert same_data[1]['actual_deletion_minus_continuation'] < 0
    result = {'status': 'all_checks_passed', 'source_sha256': copied_hash,
              'source_copy': str(REFERENCE.relative_to(ROOT)), 'K': K, 'lr': LR, 'clip': CLIP,
              'age': A, 'numpy': np.__version__, 'moment_history_audit': feasibility,
              'core_theorem_cases': core, 'moment_reset_control': reset,
              'same_fit_and_gate_labels_numerical_extension': same_data,
              'limitations': ['Synthetic deterministic diagnostic on explicitly initialized full Adam states.',
                              'Gate labels differ from balanced fit labels in the theorem.',
                              'The exhibited bounded-gradient Adam input stream is not a gradient history of the fixed zero-input softmax-CE model.',
                              'Full state reachability from actual network training, even on another dataset, is not proved.',
                              'Optimizer-only drift proxy is not a certificate.']}
    (HERE / 'adam_state_obstruction_results.json').write_text(json.dumps(result, indent=2) + '\n')
    compact = {'status': result['status'], 'source_sha256': copied_hash,
               'moment_history_audit': feasibility,
               'core': [{k: v for k, v in case.items() if k != 'trace'} for case in core],
               'reset_delta': reset['actual_deletion_minus_continuation'],
               'same_data_deltas': [case['actual_deletion_minus_continuation'] for case in same_data]}
    print(json.dumps(compact, indent=2))


if __name__ == '__main__':
    main()
