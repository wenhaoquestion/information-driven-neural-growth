"""Transfer the frozen R8 normalized full-quadratic rate to R10 Seattle."""
import csv
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
from statistics import median
import sys
from time import perf_counter_ns
from unittest.mock import patch

for variable in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
    os.environ[variable] = '1'
import numpy as np

HERE = Path(__file__).resolve().parent
EVALUATION = HERE.parent / 'evaluation'
R8 = HERE.parents[1] / 'round_08'
sys.path[:0] = [str(R8 / 'prototype'), str(EVALUATION)]
sys.dont_write_bytecode = True
import pair_head as native
from source.continuation import reconstruct

PROTOCOL_HASH = '48dace8625cb879e011b7b61c1b737f90792d61683674ac6af759bdd854f1c9d'
SCALED_RATE = .2 * math.sqrt(46 / 1036)


def digest(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


def normalized_update(state, signs, products, p, y):
    residual = y - p
    state.accumulator[0] += residual * residual
    delta = SCALED_RATE * residual / math.sqrt(state.accumulator[0])
    state.main[0] += delta
    state.main[1:] += delta * signs.astype(float, copy=False)
    state.pair_weights += delta * products.astype(float, copy=False)


def inputs(release):
    samples, source = reconstruct()
    rows = iter(samples)
    warm, scored = [], []
    names = list(release['loss_nats'])
    reference_losses = {name: [] for name in names}
    full_ref, main_ref = [], []
    for phase, file, sha in (('warm','seattle_warm.csv.gz','warm_ledger_sha256'),
                             ('deployment','seattle.csv.gz','ledger_sha256')):
        path = EVALUATION / 'ledgers' / file
        assert digest(path) == release[sha]
        with gzip.open(path, 'rt') as f:
            for row in csv.DictReader(f):
                sample = next(rows)
                ts, y = sample.stamp.isoformat(), int(row['y'])
                assert (ts, sample.target, sample.deployed) == (row['timestamp'], y, phase=='deployment')
                if phase == 'warm':
                    warm.append((int(row['route']), float(row['prelabel_base']), sample.bits, y))
                    continue
                scored.append((int(row['route']), float(row['base']), sample.bits, y))
                full_ref.append((float(row['eta_full']), float(row['p_full'])))
                main_ref.append((float(row['eta_main']), float(row['p_main'])))
                for name in names:
                    if 'eta_'+name in row:
                        loss = float(np.logaddexp(0., (1-2*y)*float(row['eta_'+name])))
                    else:
                        p = float(row['p_'+name])
                        loss = -math.log(p) if y else -math.log1p(-p)
                    reference_losses[name].append(loss)
    assert next(rows, None) is None
    assert (len(warm), len(scored)) == (release['warm_n'], release['n']) == (35056, 17516)
    sums = {name: math.fsum(losses) for name, losses in reference_losses.items()}
    assert max(abs(sums[name]-release['loss_nats'][name]) for name in names) < 1e-8
    return warm, scored, source, np.asarray(full_ref), np.asarray(main_ref), sums


def replay(warm, rows, routes, update):
    # Private binding in this process only. Native commission, tickets, counters and reduction stay identical.
    with patch.object(native, '_learn', update):
        start = perf_counter_ns()
        head = native.commission(45, routes, warm, mode='full')
        fit_ns = perf_counter_ns() - start
        predictions = np.empty((len(rows), 2))
        forecast_ns = update_ns = 0
        for i, (route, base, bits, y) in enumerate(rows):
            start = perf_counter_ns()
            p, ticket = head.forecast(route, base, bits)
            issued = perf_counter_ns()
            head.update(route, base, bits, y, ticket)
            closed = perf_counter_ns()
            predictions[i] = (ticket.eta, p)
            forecast_ns += issued - start
            update_ns += closed - issued
        counters = head.accounting()
    return predictions, counters, dict(warm_seconds=fit_ns/1e9, forecast_us=forecast_ns/len(rows)/1e3,
                                       update_us=update_ns/len(rows)/1e3,
                                       forecast_plus_update_us=(forecast_ns+update_ns)/len(rows)/1e3)


def stats(series, labels):
    eta, p = series.T
    margin = (2*labels-1)*eta
    return dict(loss_nats=math.fsum(np.logaddexp(0., -margin)),
                confident_correct=int(np.count_nonzero(margin >= math.log(99))),
                confident_wrong=int(np.count_nonzero(margin <= -math.log(99))),
                rounded_zero=int(np.count_nonzero(p == 0)), rounded_one=int(np.count_nonzero(p == 1)),
                maximum_absolute_logit=float(np.max(abs(eta))),
                eta_probability_be_f64_sha256=hashlib.sha256(series.astype('>f8').tobytes()).hexdigest())


def main():
    assert digest(R8/'checks'/'scale_protocol.md') == PROTOCOL_HASH
    release_path = EVALUATION/'results.json'
    release = json.loads(release_path.read_text())
    warm, rows, source, full_ref, main_ref, losses = inputs(release)
    routes = sorted({row[0] for row in warm})
    original, original_cost, original_t = replay(warm, rows, routes, native._learn)
    max_errors = np.max(abs(original-full_ref), axis=0)
    assert np.array_equal(original, full_ref), max_errors
    scaled_times = []
    for pass_id in range(3):
        series, cost, clock = replay(warm, rows, routes, normalized_update)
        assert cost == original_cost
        if pass_id == 0:
            scaled = series.copy()
        else:
            assert np.array_equal(scaled, series)
        scaled_times.append(clock)
    labels = np.array([r[-1] for r in rows], dtype=int)
    summaries = {name: stats(series, labels) for name,series in
                 [('main',main_ref),('full',full_ref),('normalized_full',scaled)]}
    best = summaries['normalized_full']['loss_nats']
    retained = {key:cost[key] for key in ('state_array_bytes','peak_state_array_bytes','parameter_count',
                'issued_predictions','served_pair_products','served_pair_coefficient_updates','main_slope_updates',
                'intercept_updates','accumulator_updates','forecast_bit_reads','validation_bit_reads','warm')}
    assert all(release['final']['full'][key] == value for key, value in retained.items())
    assert set(routes) == {row[0] for row in rows}
    timing = {key: median(clock[key] for clock in scaled_times) for key in scaled_times[0]}
    artifact = HERE/'scale_forecasts.npz'
    np.savez_compressed(artifact, eta=scaled[:,0], probability=scaled[:,1])
    report = dict(analysis='Secondary transfer using the unchanged Round 8 dimension-scaled multiplier; the registered Round 10 losses were already released.',
                  frozen_rate=SCALED_RATE, original_rate=.2, protocol_sha256=PROTOCOL_HASH,
                  release_sha256=digest(release_path), warm_ledger_sha256=release['warm_ledger_sha256'],
                  deployment_ledger_sha256=release['ledger_sha256'], source_sample_sha256=source['sample_sha256'],
                  source_raw_sha256=source['source_raw_sha256'], normalized_forecasts_sha256=digest(artifact),
                  warm_rows=len(warm), scored_rows=len(rows), routes=routes,
                  positive=int(labels.sum()), summaries=summaries,
                  other_policy_loss_nats=losses, normalized_minus_other_nats={k:best-v for k,v in losses.items()},
                  fraction_excess_above_main_removed=(losses['full']-best)/(losses['full']-losses['main']),
                  validation=dict(full_archive_rows_bitwise_matched=len(rows), max_logit_abs_error=float(max_errors[0]),
                                  max_probability_abs_error=float(max_errors[1]),
                                  largest_reference_total_difference_nats=max(abs(v-release['loss_nats'][k]) for k,v in losses.items()),
                                  bitwise_identical_normalized_passes=3),
                  normalized_work=retained, original_check_timing=original_t, normalized_timing_passes=scaled_times,
                  normalized_timing_median=timing, timing_scope='Forecast/update includes native validation, product construction, ticket creation and counters. Excludes source reconstruction, routing, FTRL baseline, persisting output and scoring. Numeric state excludes Python overhead and temporary buffers.')
    (HERE/'scale_results.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')
    print('normalized loss',best,'vs main',best-losses['main'],'vs fixed additive',best-losses['prior_additive4'])
    print('confidence',summaries,'time',timing,'state',retained['state_array_bytes'])


if __name__ == '__main__':
    main()
