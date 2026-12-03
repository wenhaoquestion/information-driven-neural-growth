#!/usr/bin/env python3
"""Prespecified 64-record block-orientation check. Written, not run, at creation.

Execute only after the protocol's review/handoff gate has been completed.
This script has no test-data interface and never chooses a direction from results.
"""
import os
for _key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[_key] = '1'
import sys
sys.dont_write_bytecode = True
import copy
import csv
import json
import resource
import signal
import time
import traceback
from pathlib import Path

import numpy as np
from duplicate_control_diagnostic import (
    ROOT, PROJECT, REFERENCE, KEYS, a, load_state, sha, check_control,
)

OUT = ROOT / 'results/block_orientation'
PROTOCOL = ROOT / 'BLOCK_ORIENTATION_PROTOCOL.md'
INPUT_MANIFEST = ROOT / 'results/duplication/summary.json'
GROUPS = ('p', 'm', 'v', 'age')
EPSILON = 1e-8
TOLERANCE = 1e-9
SECONDS_LIMIT = 120.
STORAGE_LIMIT = 8 * 1024**2
TASKS = (
    ('optical', 20111000, .003, 64, {1: 8, 8: 23},
     'experiment_line_20261011/data/optdigits.tra'),
    ('pendigits', 20112200, .01, 16, {1: 8, 8: 15},
     'experiment_line_20261011/round2/data_provenance/pendigits.tra'),
)
COST_MODEL = {
    'production_proposal': 'Exact inherited ledger proxy; SVD and discarded QR included.',
    'proposal_supplement': 'n+d*c+3*h*c+2*h+k*c+8: residual/division/scale/output proxy.',
    'gradient': '3*forward_work(state,n)+4*n per actual full gradient call.',
    'adam': '30*params(state) per actual Adam call, including its internal norm.',
    'forward': 'Inherited forward_work for each separate diagnostic forward.',
    'loss': 'Inherited loss_work for each CE call; mean reduction charged separately.',
    'state_copy': 'Inherited copy_work for each grow/deepcopy; charged before call.',
    'matrix_product': '2*rows*inner*cols for every explicitly computed matrix product.',
    'external_norm': '3*P+4 for each separate full raw-gradient norm.',
    'comparison': '3*elements+1 for subtract/absolute/max; broadcast result size.',
    'zero_comparison': '2*elements+1 for absolute/max.',
    'array_construction': 'Two units per copied/initialized element where enumerated.',
    'score': 'Elementwise arithmetic and reductions explicitly charged at each call site.',
    'unmetered': ['Python control/dispatch/comparisons and JSON/CSV processing',
                  'input loading/preprocessing/scaling, RNG sampling, hashes and file-system work',
                  'NPZ compression/serialization and report/audit work'],
    'interpretation': 'Declared arithmetic/copy proxies, not a complete FLOP or hardware trace.',
}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def state_size_bytes(d, h, c=10):
    # All four groups use eight-byte scalar entries; ids/born and two scalar metadata.
    return 32 * (h * (d + 1 + c) + c) + 16*h + 16


def storage_estimate():
    """Shape-only upper estimate, including one atomic NPZ replacement in flight."""
    payloads = []
    for _, _, _, d, widths, _ in TASKS:
        for h in widths.values():
            for k in (4, 8):
                p0, p1 = h*(d+11)+10, (h+k)*(d+11)+10
                payload = state_size_bytes(d, h) + 10*state_size_bytes(d, h+k)
                payload += 8*(p0+2*p1)  # Original and two complete raw gradients.
                payload += 8*768*10  # Original fit/structure logits.
                payload += 9*8*768  # Original and eight after-CE vectors.
                payload += 8*((d+1)*10 + 29*(d+1)*k)
                payload += 8*(3*k*k + 20*k + 200)
                payload += 8*(2*256+512)  # Fit-relative/global and structure indices.
                payloads.append(payload + 128*1024)  # Generous ZIP/member headers.
    return {
        'final_files_upper_estimate_bytes': sum(payloads) + 1024*1024,
        'peak_with_atomic_npz_replacement_estimate_bytes':
            sum(payloads) + max(payloads) + 1024*1024,
        'limit_bytes': STORAGE_LIMIT,
        'assumptions': 'Four declared shapes, shared before states/gradients per orientation; '
                       'eight complete after states per state/width; no saved input data.',
    }


class Run:
    def __init__(self, start):
        self.start = start
        self.work, self.calls, self.example_visits = {}, {}, {}
        self.rows, self.pairs, self.cases = [], [], []
        self.inputs, self.context = {}, {'stage': 'initializing'}
        self.arrays, self.case_name = {}, None
        self.provenance = {}

    def emit(self, event, **fields):
        record = {'event': event, 'elapsed_seconds': time.perf_counter()-self.start,
                  'context': dict(self.context), **fields}
        with (OUT/'journal.jsonl').open('a') as stream:
            stream.write(json.dumps(record, allow_nan=False)+'\n')
            stream.flush()

    def charge(self, category, units, visits=0):
        units = int(units)
        require(units >= 0, 'Negative declared charge')
        self.work[category] = self.work.get(category, 0)+units
        self.calls[category] = self.calls.get(category, 0)+1
        self.example_visits[category] = self.example_visits.get(category, 0)+int(visits)
        # Precharge and persist before the operation, retaining attempted work on failure.
        self.emit('charge', category=category, units=units, example_visits=int(visits))

    def guard(self):
        check_control()
        require(time.perf_counter()-self.start < SECONDS_LIMIT, '120-second guard')

    def matrix(self, left, right):
        self.charge('matrix_product', 2*left.shape[0]*left.shape[1]*right.shape[1])
        return left @ right

    def error(self, left, right):
        size = int(np.prod(np.broadcast_shapes(np.shape(left), np.shape(right))))
        self.charge('comparison', 3*size+1)
        return float(np.max(np.abs(np.asarray(left)-np.asarray(right))))

    def zero_error(self, value):
        self.charge('zero_comparison', 2*np.size(value)+1)
        return float(np.max(np.abs(value)))

    def check(self, name, values):
        # Raw residuals are retained before a failing assertion; JSON accepts no NaNs.
        serial = {key: float(value) if np.isfinite(value) else str(value)
                  for key, value in values.items()}
        self.emit('algebra_check', name=name, values=serial, tolerance=TOLERANCE)
        require(all(np.isfinite(v) and v <= TOLERANCE for v in values.values()),
                f'{name}: {serial}')

    def loss(self, state, x, y):
        self.charge('loss', a.loss_work(state, len(y)), len(y))
        values = a.losses(state, x, y)
        self.charge('score', len(y)+1)
        return values, float(values.mean())

    def forward(self, state, x):
        self.charge('forward', a.forward_work(state, len(x)), len(x))
        return a.forward(state, x)

    def gradient(self, state, x, y):
        self.charge('gradient', 3*a.forward_work(state, len(y))+4*len(y), len(y))
        return a.gradients(state, x, y)

    def keep_state(self, prefix, state):
        # Retain references only: each after-state is a distinct deepcopy, never reused.
        for group in GROUPS:
            for key in KEYS:
                self.arrays[f'{prefix}_{group}_{key}'] = state[group][key]
        for key in ('ids', 'born', 'step', 'next_id'):
            self.arrays[f'{prefix}_{key}'] = np.asarray(state[key])

    def keep_gradient(self, prefix, gradient):
        for key in KEYS:
            self.arrays[f'{prefix}_{key}'] = gradient[key]

    def save_case(self):
        if not self.arrays or self.case_name is None:
            return
        temporary = OUT/f'{self.case_name}.npz.tmp'
        with temporary.open('wb') as stream:
            np.savez_compressed(stream, **self.arrays)
        temporary.replace(OUT/f'{self.case_name}.npz')

    def save_tables(self):
        for filename, records in (('rows.csv', self.rows), ('pairs.csv', self.pairs)):
            if records:
                temporary = OUT/(filename+'.tmp')
                with temporary.open('w', newline='') as stream:
                    writer = csv.DictWriter(stream, fieldnames=list(records[0]))
                    writer.writeheader()
                    writer.writerows(records)
                temporary.replace(OUT/filename)

    def record(self, status):
        return {'status': status, **self.provenance,
                'inputs_sha256': self.inputs, 'rows': len(self.rows), 'pairs': len(self.pairs),
                'cases': self.cases, 'last_context': self.context,
                'work': self.work, 'calls': self.calls, 'example_visits': self.example_visits,
                'total_declared_work': sum(self.work.values()),
                'charging_convention': 'Precharged attempted-operation proxies; a failed '
                    'operation retains its whole reservation, not a measured partial FLOP count.',
                'elapsed_seconds': time.perf_counter()-self.start,
                'peak_process_rss_native': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                'rss_native_unit': 'bytes on macOS; KiB on Linux',
                'cost_model': COST_MODEL,
                'scope': 'Four exposed states, fixed k4/k8 and Hadamard, one full inherited '
                    'Adam step. No selection, new-task access, future-refit or gate guarantee.'}


def old_view(value, key, width):
    if key == 'w':
        return value[:, :width]
    if key in ('b', 'v'):
        return value[:width]
    return value


def incoming(run, mapping, width):
    count = mapping['w'][:, width:].size + mapping['b'][width:].size
    run.charge('array_construction', 2*count)
    return np.vstack((mapping['w'][:, width:], mapping['b'][None, width:]))


def hadamard(run, k):
    h = np.ones((1, 1))
    run.charge('array_construction', 2)
    while len(h) < k:
        run.charge('array_construction', 9*h.size)  # Four copied blocks and one negation.
        h = np.block([[h, h], [h, -h]])
    run.charge('score', h.size+1)
    return h/np.sqrt(k)


def ordering(value):
    # Exact ties are separately retained; no outcome-dependent indifference threshold.
    return 'hadamard' if value < 0 else 'source' if value > 0 else 'tie'


def verified_input(run, path, expected):
    relative = str(path.relative_to(PROJECT))
    actual = sha(path)
    require(actual == expected[relative], f'Input freeze mismatch: {relative}')
    run.inputs[relative] = actual
    run.emit('verified_input', path=relative, sha256=actual)


def run_state(run, task_index, task, seed, rate, d, event, width, x, y, split, expected):
    run.context = {'task': task, 'event': event, 'stage': 'source_state'}
    run.guard()
    path = ROOT.parent/f'round3/results/replayed_states/{task}_{seed}_event{event}.npz'
    verified_input(run, path, expected)
    original = load_state(path)
    require(original['p']['w'].shape == (d, width), 'Source shape differs from storage estimate')
    require(original['p']['c'].shape == (10,), 'Expected ten source classes')
    fit, gate = split['parts'][:2]
    local_ids = np.random.default_rng(np.random.SeedSequence(
        [20261012, task_index, event, 101])).choice(len(fit), 256, replace=False)
    fit_rows = np.asarray(fit)[local_ids]
    gate_rows = np.asarray(gate)[:512]
    require(len(gate_rows) == 512, 'Expected 512 exposed structure rows')
    run.charge('array_construction', 2*((256+512)*(d+1)+2*256+512))
    xb, yb, xg, yg = x[fit_rows], y[fit_rows], x[gate_rows], y[gate_rows]
    logits_fit, _, residual = run.forward(original, xb)
    logits_gate = run.forward(original, xg)[0]
    run.charge('score', residual.size+len(yb))
    residual[np.arange(len(yb)), yb] -= 1
    residual /= len(yb)
    run.charge('array_construction', 2*len(yb)*(d+1))
    augmented = np.column_stack((xb, np.ones(len(yb))))
    matrix = run.matrix(augmented.T, residual)
    original_gradient = run.gradient(original, xb, yb)
    before_fit_values, before_fit = run.loss(original, xb, yb)
    before_gate_values, before_gate = run.loss(original, xg, yg)
    n, c = len(yb), 10

    for k in (4, 8):
        run.context = {'task': task, 'event': event, 'k': k, 'stage': 'proposal'}
        run.guard()
        run.case_name = f'{task}_e{event}_k{k}'
        run.arrays = {'fit_local_indices': local_ids, 'fit_source_rows': fit_rows,
                      'structure_source_rows': gate_rows, 'M_augmented': matrix,
                      'original_fit_logits': logits_fit, 'original_structure_logits': logits_gate,
                      'before_fit_losses': before_fit_values, 'before_structure_losses': before_gate_values}
        run.keep_state('original', original)
        run.keep_gradient('original_gradient', original_gradient)
        proposal_ledger = a.Ledger()
        production_cost = a.forward_work(original, n)+2*n*d*c+10*c*c*d+4*c*k*k
        run.charge('production_proposal', production_cost, n)
        # The inherited ledger charges after its expensive operations; reserve first here.
        run.charge('proposal_supplement', n+d*c+3*width*c+2*width+k*c+8)
        outgoing, proposal_metadata = a.proposal(
            original, xb, yb, k, event, seed, False, proposal_ledger)
        require(proposal_ledger.total == production_cost, 'Production proposal proxy changed')
        require(outgoing.shape == (k, c), 'Proposal must retain the requested block width')
        scale = proposal_metadata['scale']
        q = hadamard(run, k)
        rotated = run.matrix(q.T, outgoing)
        run.charge('array_construction', 2*k*k)
        identity = np.eye(k)
        run.charge('score', k*k+1)
        target_gram = identity*scale**2
        bases = {'source': outgoing, 'hadamard': rotated}
        grams = {name: run.matrix(value, value.T) for name, value in bases.items()}
        projectors = {}
        for name, value in bases.items():
            run.charge('score', c*c+1)
            projectors[name] = run.matrix(value.T, value)/scale**2
        basis_errors = {'hadamard_orthogonality': run.error(run.matrix(q.T, q), identity),
                        'source_scaled_orthogonality': run.error(grams['source'], target_gram),
                        'rotated_scaled_orthogonality': run.error(grams['hadamard'], target_gram),
                        'output_projector': run.error(projectors['source'], projectors['hadamard'])}
        run.arrays['Q'] = q
        for name in bases:
            run.arrays[f'{name}_outgoing'] = bases[name]
            run.arrays[f'{name}_gram'] = grams[name]
            run.arrays[f'{name}_projector'] = projectors[name]
        case = {'case': run.case_name, 'task': task, 'event': event, 'k': k,
                'source_width': width, 'grown_width': width+k, 'proposal': proposal_metadata,
                'production_proposal_ledger': proposal_ledger.record(),
                'basis_errors': basis_errors, 'records': 0, 'status': 'in_progress'}
        run.cases.append(case)
        run.check('basis_invariances', basis_errors)
        prepared = {}
        for name, out in bases.items():
            run.context.update(orientation=name, stage='grow_and_gradient')
            target_bytes = a.state_bytes(original)+32*k*(d+1+c)+16*k
            run.charge('state_copy', 4*(a.state_bytes(original)+target_bytes)//8)
            born = a.grow(original, out, event)
            require(a.state_bytes(born) == target_bytes, 'Grow copy estimate changed')
            run.keep_state(f'{name}_before', born)
            gradient = run.gradient(born, xb, yb)
            run.keep_gradient(f'{name}_gradient', gradient)
            raw_new = incoming(run, gradient, width)
            expected_new = run.matrix(matrix, out.T)
            run.arrays[f'{name}_G'] = raw_new
            run.arrays[f'{name}_G_expected'] = expected_new
            errors = {'fit_initial_logits': run.error(run.forward(born, xb)[0], logits_fit),
                      'structure_initial_logits': run.error(run.forward(born, xg)[0], logits_gate),
                      'incoming_gradient': run.error(raw_new, expected_new),
                      'new_outgoing_gradient': run.zero_error(gradient['v'][width:])}
            for key in KEYS:
                errors[f'old_gradient_{key}'] = run.error(
                    old_view(gradient[key], key, width), original_gradient[key])
            for group in GROUPS:
                for key in ('w', 'b', 'v'):
                    if group == 'p' and key == 'v':
                        continue
                    tail = born[group][key][:, width:] if key == 'w' else born[group][key][width:]
                    errors[f'fresh_{group}_{key}'] = run.zero_error(tail)
            run.charge('external_norm', 3*a.params(born)+4)
            norm = float(np.sqrt(sum(np.sum(value*value) for value in gradient.values())))
            prepared[name] = {'born': born, 'gradient': gradient, 'G': raw_new,
                              'norm': norm, 'errors': errors}
            run.check(f'{name}_birth_formulas', errors)
        expected_rotation = run.matrix(prepared['source']['G'], q)
        run.arrays['G_source_right_rotated'] = expected_rotation
        shared_errors = {'incoming_gradient_rotation': run.error(
                            prepared['hadamard']['G'], expected_rotation),
                         'full_gradient_norm': run.error(prepared['source']['norm'],
                                                         prepared['hadamard']['norm'])}
        case['shared_errors'] = shared_errors
        run.check('shared_gradient_invariances', shared_errors)
        run.save_case()

        for clip in (5., .02):
            for eta_name, eta in (('small', 1e-6), ('inherited', rate)):
                paired = {}
                for name in ('source', 'hadamard'):
                    run.context.update(orientation=name, clip=clip, eta=eta, stage='adam')
                    run.guard()
                    source = prepared[name]
                    born, gradient, raw_new = source['born'], source['gradient'], source['G']
                    run.charge('score', 4)
                    alpha = min(1., clip/max(source['norm'], 1e-300))
                    run.charge('score', 5*raw_new.size+2)
                    denominator = np.abs(raw_new)+EPSILON/alpha
                    psi = raw_new/denominator
                    f_entries = raw_new*psi
                    f_score = float(f_entries.sum())
                    run.charge('state_copy', a.copy_work(born, born))
                    after = copy.deepcopy(born)
                    run.charge('adam', 30*a.params(after))
                    clipped = a.adam(after, gradient, eta, clip)
                    record_id = f'{name}_clip{clip:g}_{eta_name}'
                    after_ref = f'{record_id}_after'
                    run.keep_state(after_ref, after)
                    run.charge('score', a.params(after))
                    delta = {key: after['p'][key]-born['p'][key] for key in KEYS}
                    run.charge('score', 2*a.params(after)+5)
                    full_slope = sum(float(np.sum(gradient[key]*delta[key])) for key in KEYS)/eta
                    run.charge('score', 2*a.params(original)+5)
                    old_slope = sum(float(np.sum(old_view(gradient[key], key, width)*
                                                old_view(delta[key], key, width))) for key in KEYS)/eta
                    new_delta = incoming(run, delta, width)
                    run.charge('score', 2*raw_new.size)
                    normalized_delta = new_delta/eta
                    errors = {'new_adam_formula': run.error(normalized_delta, -psi),
                              'new_outgoing_update': run.zero_error(delta['v'][width:]),
                              'full_slope_decomposition': run.error(full_slope+f_score, old_slope)}
                    run.charge('score', 4*raw_new.size+2)
                    clipped_new = alpha*raw_new
                    errors['new_first_moment'] = run.error(incoming(run, after['m'], width), .1*clipped_new)
                    errors['new_second_moment'] = run.error(incoming(run, after['v'], width), .001*clipped_new**2)
                    errors['new_age'] = run.error(incoming(run, after['age'], width), 1)
                    errors['new_outgoing_moment'] = run.zero_error(after['m']['v'][width:])
                    errors['new_outgoing_second_moment'] = run.zero_error(after['v']['v'][width:])
                    errors['new_outgoing_age'] = run.error(after['age']['v'][width:], 1)
                    errors['global_step'] = run.error(after['step'], born['step']+1)
                    errors['returned_clip_flag'] = run.error(clipped, int(alpha < 1))
                    fit_values, fit_ce = run.loss(after, xb, yb)
                    gate_values, gate_ce = run.loss(after, xg, yg)
                    run.charge('score', 8)
                    fit_change, gate_change = fit_ce-before_fit, gate_ce-before_gate
                    row = {'case': run.case_name, 'record_id': record_id,
                           'task': task, 'event': event, 'k': k, 'orientation': name,
                           'clip': clip, 'eta_name': eta_name, 'eta': eta, 'scale': scale,
                           'raw_gradient_norm': source['norm'], 'clip_multiplier': alpha,
                           'clipped': bool(clipped), 'F_epsilon': f_score,
                           'birth_first_order_slope': -f_score, 'old_first_order_slope': old_slope,
                           'full_first_order_slope': full_slope,
                           'before_fit_ce': before_fit, 'after_fit_ce': fit_ce,
                           'before_structure_ce': before_gate, 'after_structure_ce': gate_ce,
                           'fit_ce_change': fit_change, 'structure_ce_change': gate_change,
                           'observed_fit_slope': fit_change/eta,
                           'fit_taylor_residual': fit_change-eta*full_slope,
                           'before_state_ref': f'{name}_before', 'after_state_ref': after_ref,
                           'raw_gradient_ref': f'{name}_gradient',
                           **{f'error_{key}': value for key, value in errors.items()}}
                    run.arrays[f'{record_id}_psi'] = psi
                    run.arrays[f'{record_id}_F_entries'] = f_entries
                    run.arrays[f'{record_id}_new_delta_over_eta'] = normalized_delta
                    run.arrays[f'{record_id}_fit_losses'] = fit_values
                    run.arrays[f'{record_id}_structure_losses'] = gate_values
                    run.rows.append(row)
                    case['records'] += 1
                    paired[name] = (row, after)
                    run.emit('record', row=row)
                    run.save_case()
                    run.check('record_formulas', errors)

                source_row, source_state = paired['source']
                rotated_row, rotated_state = paired['hadamard']
                pair_errors = {'clip_multiplier': run.error(source_row['clip_multiplier'],
                                                             rotated_row['clip_multiplier'])}
                for group in GROUPS:
                    for key in KEYS:
                        pair_errors[f'old_{group}_{key}'] = run.error(
                            old_view(source_state[group][key], key, width),
                            old_view(rotated_state[group][key], key, width))
                for key in ('ids', 'born', 'step', 'next_id'):
                    pair_errors[f'metadata_{key}'] = run.error(source_state[key], rotated_state[key])
                run.charge('score', 18)
                full_difference = rotated_row['full_first_order_slope']-source_row['full_first_order_slope']
                predicted_difference = -(rotated_row['F_epsilon']-source_row['F_epsilon'])
                fit_difference = rotated_row['fit_ce_change']-source_row['fit_ce_change']
                gate_difference = rotated_row['structure_ce_change']-source_row['structure_ce_change']
                pair_errors['full_first_order_difference'] = run.error(full_difference, predicted_difference)
                pair_errors['old_first_order_difference'] = run.error(
                    rotated_row['old_first_order_slope'], source_row['old_first_order_slope'])
                pair = {'case': run.case_name, 'task': task, 'event': event, 'k': k,
                        'clip': clip, 'eta_name': eta_name, 'eta': eta,
                        'source_record': source_row['record_id'],
                        'hadamard_record': rotated_row['record_id'],
                        'full_first_order_slope_difference': full_difference,
                        'predicted_newborn_slope_difference': predicted_difference,
                        'observed_fit_slope_difference': fit_difference/eta,
                        'observed_minus_predicted_slope_difference': fit_difference/eta-predicted_difference,
                        'fit_ce_difference': fit_difference, 'structure_ce_difference': gate_difference,
                        'first_order_preference': ordering(predicted_difference),
                        'fit_preference': ordering(fit_difference), 'structure_preference': ordering(gate_difference),
                        'fit_reversal': bool(predicted_difference*fit_difference < 0),
                        'structure_reversal': bool(predicted_difference*gate_difference < 0),
                        **{f'error_{key}': value for key, value in pair_errors.items()}}
                run.pairs.append(pair)
                run.emit('pair', pair=pair)
                run.save_tables()
                run.check('paired_full_update_invariances', pair_errors)
        case['status'] = 'completed'
        run.emit('case_completed', case=case)
        run.save_case()
        run.save_tables()
        run.arrays, run.case_name = {}, None


def deadline_handler(_signum, _frame):
    raise TimeoutError('120-second process timer; elapsed work is retained')


def failure_json_safe(value):
    """Keep numerical-failure evidence valid JSON even when a residual is nonfinite."""
    if isinstance(value, dict):
        return {key: failure_json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [failure_json_safe(item) for item in value]
    if isinstance(value, float) and not np.isfinite(value):
        return str(value)
    return value


def main():
    check_control()
    estimate = storage_estimate()
    require(estimate['peak_with_atomic_npz_replacement_estimate_bytes'] < STORAGE_LIMIT,
            'Declared pre-run storage estimate must remain below 8 MiB')
    # Any existing directory, including a failed or partial run, prevents an overwrite.
    OUT.mkdir(parents=True, exist_ok=False)
    start = time.perf_counter()
    run = Run(start)
    previous_handler = signal.signal(signal.SIGALRM, deadline_handler)
    signal.setitimer(signal.ITIMER_REAL, SECONDS_LIMIT)
    try:
        refhash = json.loads((REFERENCE/'SHA256.json').read_text())
        require(all(sha(REFERENCE/path) == value for path, value in refhash.items()),
                'Frozen reference hash mismatch')
        expected = json.loads(INPUT_MANIFEST.read_text())['inputs_sha256']
        run.provenance = {'protocol_sha256': sha(PROTOCOL), 'script_sha256': sha(__file__),
                          'helper_sha256': sha(ROOT/'code/duplicate_control_diagnostic.py'),
                          'reference_source_sha256': refhash,
                          'input_manifest_sha256': sha(INPUT_MANIFEST),
                          'storage_estimate': estimate, 'tolerance': TOLERANCE,
                          'epsilon': EPSILON, 'thread_limits': {key: os.environ[key] for key in
                              ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'MKL_NUM_THREADS')}}
        run.emit('started', **run.provenance, cost_model=COST_MODEL)
        (OUT/'intent.json').write_text(json.dumps(run.record('started'), indent=2)+'\n')
        for task_index, (task, seed, rate, d, widths, trainpath) in enumerate(TASKS):
            run.context = {'task': task, 'stage': 'load_exposed_source'}
            run.guard()
            splitpath = PROJECT/f'experiment_line_20261011/round2/configs/{task}_split.json'
            trainpath = PROJECT/trainpath
            verified_input(run, splitpath, expected)
            verified_input(run, trainpath, expected)
            split = json.loads(splitpath.read_text())
            require(sha(trainpath) == split['source_sha256'], 'Train/split source mismatch')
            data = np.loadtxt(trainpath, delimiter=',')
            x, y = data[:, :-1]/split['scale'], data[:, -1].astype(int)
            for event in (1, 8):
                run_state(run, task_index, task, seed, rate, d, event, widths[event],
                          x, y, split, expected)
        expected_keys = {(task, event, k, name, clip, eta_name)
                         for task, *_ in TASKS for event in (1, 8) for k in (4, 8)
                         for name in ('source', 'hadamard') for clip in (5., .02)
                         for eta_name in ('small', 'inherited')}
        actual_keys = {(r['task'], r['event'], r['k'], r['orientation'], r['clip'], r['eta_name'])
                       for r in run.rows}
        require(len(run.rows) == 64 and len(run.pairs) == 32 and actual_keys == expected_keys,
                'Prespecified 64-record/32-pair grid is incomplete')
        run.guard()
        run.save_tables()
        result = run.record('passed')
        result['npz_sha256'] = {p.name: sha(p) for p in sorted(OUT.glob('*.npz'))}
        result['artifacts_bytes_before_summary'] = sum(p.stat().st_size for p in OUT.iterdir() if p.is_file())
        result['elapsed_scope'] = 'Start through completed diagnostics, checkpoints and table writes; '
        result['elapsed_scope'] += 'final metadata/hash/summary overhead and independent audits are separate.'
        result['actual_rate_pairs'] = [p for p in run.pairs if p['eta_name'] == 'inherited']
        result['small_eta_pairs'] = [p for p in run.pairs if p['eta_name'] == 'small']
        (OUT/'summary.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
        run.emit('completed', rows=64, pairs=32, total_declared_work=sum(run.work.values()))
        print(json.dumps({key: result[key] for key in
                          ('status', 'rows', 'pairs', 'total_declared_work', 'elapsed_seconds')}, indent=2))
    except BaseException as error:
        # Stop the timer before serializing the retained partial scientific evidence.
        signal.setitimer(signal.ITIMER_REAL, 0)
        failure = run.record('failed_or_interrupted')
        failure.update(error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
        try:
            run.save_case()
            run.save_tables()
        except BaseException as save_error:
            failure['partial_serialization_error'] = repr(save_error)
        (OUT/'failure.json').write_text(json.dumps(failure_json_safe(failure), indent=2, allow_nan=False)+'\n')
        raise
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)


if __name__ == '__main__':
    main()
