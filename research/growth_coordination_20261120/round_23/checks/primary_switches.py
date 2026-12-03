"""Verify the controlled switch attribution from the original bits and each actually served tree."""
import argparse
import csv
from functools import lru_cache
import gzip
import hashlib
import json
from pathlib import Path
from statistics import fmean, stdev
import struct
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / 'round_22'
SOURCE = OLD / 'prototype/results'
NEW = HERE.parent / 'prototype/results'
sys.path.insert(0, str(OLD / 'checks'))
from continuation_controlled import direct

COHORT = [('common_subgroup', 2), ('common_subgroup', 1), ('persistent', 2), ('stationary', 2)]
SEEDS = range(92200, 92224)
ORDERS = ('G_prefix', 'U_prefix')
WARM = 24
METRICS = ('held_zero', 'held_one', 'held', 'expected_zero', 'expected_one', 'expected',
           'all_zero', 'all_one', 'all', 'all_expected_zero', 'all_expected_one', 'all_expected')
TOL = 2e-9


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def save(path, data):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, allow_nan=False, indent=1) + '\n')
    tmp.replace(path)


def original_mask(seed):
    return np.array([[hashlib.sha256(f'R22-A|{seed}|{t}|{h}'.encode()).digest()[0] < 64
                      for h in range(64)] for t in range(WARM, 216)])


def binary_gain(p_guard, p_unguard):
    return np.stack((np.log1p(-p_guard) - np.log1p(-p_unguard), np.log(p_guard) - np.log(p_unguard)), axis=-1)


def price(bit_gains, y, theta, keep):
    zeros, ones = bit_gains[..., 0], bit_gains[..., 1]
    items = []
    for mask in (keep, np.ones_like(keep)):
        for weight in (y, theta):
            low = ((1 - weight) * zeros * mask).sum(axis=-1)
            high = (weight * ones * mask).sum(axis=-1)
            items.extend((low, high, low + high))
    return np.stack(items, axis=-1)


def forecast_digest(t, q, p):
    joint = q.copy()
    update = (q[:, 1] + q[:, 3]) != p
    changed = q[update]
    for a, columns in ((0, (0, 2)), (1, (1, 3))):
        mass = (p if a else 1. - p)[update]
        i, j = columns
        total = changed[:, i] + changed[:, j]
        for k in columns:
            joint[update, k] = mass * (changed[:, k] / total)
    if update.any():
        np.maximum(np.nextafter(0., 1.), joint, out=joint)
    token = hashlib.sha256(b'forecast\0' + struct.pack('<i', t))
    for v in (joint, p):
        token.update(v.astype('<f8', copy=False).tobytes())
    return token.hexdigest()


def summarize(v):
    center = fmean(v)
    half = 1.96 * stdev(v) / len(v) ** .5
    return dict(mean=center, interval=[center - half, center + half], wins=sum(x > 1e-8 for x in v),
                ties=sum(abs(x) <= 1e-8 for x in v))


def compare(actual, expected):
    diff = float(np.max(np.abs(np.asarray(actual) - np.asarray(expected))))
    if not diff <= TOL:
        raise ValueError(f'Numerical disagreement of {diff}, tolerance {TOL}')
    return diff


def check_order(rec, horizons, raw_hash, native, x, base, joint, grid, labels, theta, mask, endpoint):
    order = rec['order']
    sign = 1 if order == 'G_prefix' else -1
    final, initial = ('guarded', 'unguarded') if sign == 1 else ('unguarded', 'guarded')
    assert rec['prefix_rule'] == final and rec['continuation_rule'] == initial
    prev = native[initial].copy()
    digests = list(raw_hash[initial])
    def path_hash(digs):
        return hashlib.sha256(bytes.fromhex(''.join(digs))).hexdigest()
    assert path_hash(digests) == rec['baseline_sha256']
    assert raw_hash[final] == rec['native']['issue_hashes']
    @lru_cache(maxsize=None)
    def pred(j, tree_key):
        tree = json.loads(tree_key)
        p = direct(tree, x[j], base[j], grid)
        return p, forecast_digest(WARM + j, joint[j], p)
    def project(j, tree):
        return pred(j, json.dumps(tree, separators=(',', ':')))
    checked = 0
    near_later = np.zeros((2, len(METRICS)))
    total = np.zeros((*mask.shape, 2))
    worst_price = 0.
    for j, switch in enumerate(rec['switches']):
        absolute = WARM + j
        assert switch['issue_id'] == absolute and switch['changed'] == (switch['g_state_sha256'] != switch['u_state_sha256'])
        if switch['changed']:
            trees = switch['suffix_trees']
            assert len(trees) == len(prev) - j
            assert trees[0] == switch['g_tree' if sign == 1 else 'u_tree']
            alt = switch['u_tree' if sign == 1 else 'g_tree']
            assert np.array_equal(prev[j], project(j, alt)[0])
            for idx, tree in enumerate(trees, j):
                p, sha = project(idx, tree)
                assert sha == switch['suffix_issue_hashes'][idx - j]
                row = next(horizons)
                key = (row['law'], int(row['delay']), int(row['seed']), row['order'])
                assert key == (rec['law'], rec['delay'], rec['seed'], order)
                assert [int(row[c]) for c in ('switch_issue', 'target_issue', 'horizon')] == [absolute, WARM + idx, idx - j + 1]
                assert int(row['held_n']) == mask[idx].sum() and int(row['held_one_n']) == labels[idx,mask[idx]].sum()
                assert int(row['held_zero_n']) == int(row['held_n']) - int(row['held_one_n']) and int(row['all_n']) == len(mask[idx])
                assert bool(int(row['changed_forecast'])) == (sha != digests[idx])
                delta = sign * binary_gain(p, prev[idx])
                subtotal = price(delta, labels[idx], theta[idx], mask[idx])
                worst_price = max(worst_price, compare(subtotal, [float(row[c + '_gain']) for c in METRICS]))
                total[idx] += delta
                near_later[int(idx - j >= 3)] += subtotal
                prev[idx] = p
                digests[idx] = sha
                checked += 1
        assert path_hash(digests) == switch['hybrid_sha256']
    assert len(rec['switches']) == len(prev) and np.array_equal(prev, native[final])
    assert digests == raw_hash[final] and path_hash(digests) == rec['native']['path_sha256']
    return dict(seed=rec['seed'], horizon_rows=checked, maximum_horizon_price_error=worst_price,
                maximum_per_case_endpoint_error=compare(total, endpoint), first3=near_later[0].tolist(),
                later=near_later[1].tolist(), later_minus_first3=(near_later[1]-near_later[0]).tolist())


def run(with_switches):
    from contextlib import ExitStack
    registry = json.loads((SOURCE/'controlled.json').read_bytes())
    reference = json.loads((OLD/'checks/primary_controlled.json').read_bytes())
    grid = np.asarray(registry['leaf_offsets'])
    mask_by_seed = {s:original_mask(s) for s in SEEDS}
    reports = {}
    inputs = {}
    with ExitStack() as stack:
        if with_switches:
            updated = json.loads((NEW/'controlled.json').read_bytes())
            for name in ('controlled_paths.jsonl.gz', 'controlled_horizons.csv.gz'):
                inputs[name] = digest(NEW/name)
                assert inputs[name] == updated['files'][name]['sha256']
            paths = (json.loads(z) for z in stack.enter_context(gzip.open(NEW/'controlled_paths.jsonl.gz','rt')))
            horizons = csv.DictReader(stack.enter_context(gzip.open(NEW/'controlled_horizons.csv.gz','rt')))
        for law, delay in COHORT:
            clock = 'delayed' if delay == 2 else 'prompt'
            key = law + '/' + clock
            old = reference['comparisons'][key + '/unguarded/full']
            rows, results = [], {order:[] for order in ORDERS}
            archive = SOURCE/(law + '_permanent.npz')
            if archive.name not in inputs:
                inputs[archive.name] = digest(archive)
                assert inputs[archive.name] == reference['archives_sha256'][law] == registry['ledgers'][archive.name]
            with np.load(archive, allow_pickle=False) as data:
                ci = registry['delays'].index(delay)
                for seed, original in zip(SEEDS, old['seeds'], strict=True):
                    def get(k):
                        return data[f'seed_{seed}_{k}']
                    mask = mask_by_seed[seed]
                    y = get('labels')[WARM:, :, 0].astype(np.int8)
                    true = get('true_a')[WARM:]
                    assert np.array_equal(mask, get('assessment_mask')[WARM:])
                    assert np.array_equal(get('released_labels')[WARM:,:,0], np.where(mask, -1, y))
                    probs = get('a_probabilities')[ci,:,WARM:]
                    native = {arm:probs[registry['policies'].index(arm)] for arm in ('guarded','unguarded')}
                    delta = binary_gain(native['guarded'], native['unguarded'])
                    original_gains = price(delta, y, true, mask).sum(axis=0)
                    assert original['seed'] == seed and original['readings'] == mask.sum()
                    compare(original_gains[[0,1,2,5]], [original[k] for k in ('quiet_gain','busy_gain','gain','expected_gain')])
                    rows.append(dict(seed=seed, readings=int(mask.sum()), busy=int(y[mask].sum()), totals=original_gains.tolist()))
                    if with_switches:
                        hashes = get('forecast_hash')[ci,:,WARM:]
                        raw_hash = {arm:[bytes(v).hex() for v in hashes[registry['policies'].index(arm)]] for arm in native}
                        x, m, q = (get(col)[WARM:] for col in ('feature_masks','base_a','bases'))
                        for order in ORDERS:
                            rec = next(paths)
                            assert (rec['law'],rec['delay'],rec['seed'],rec['order']) == (law,delay,seed,order)
                            results[order].append(check_order(rec,horizons,raw_hash,native,x,m,q,grid,y,true,mask,delta))
            reports[key] = dict(original=rows, native_held=summarize([r['totals'][2] for r in rows]),
                                native_expected=summarize([r['totals'][5] for r in rows]))
            if with_switches:
                reports[key]['orders'] = {order:dict(seeds=rs, estimates={part:{k:summarize([r[part][i] for r in rs])
                    for i,k in enumerate(METRICS)} for part in ('first3','later','later_minus_first3')}) for order,rs in results.items()}
        if with_switches:
            assert next(paths,None) is next(horizons,None) is None
    return dict(source_sha256=inputs, gain_columns=METRICS, alpha_interval='paired seed mean +/- 1.96 sample SE',
                independent_replicates_per_stratum=len(SEEDS), original_issue_panels=4*24*192,
                checked_switches=with_switches, strata=reports)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--endpoints-only', action='store_true')
    args = cli.parse_args()
    out = HERE/('native_anchors.json' if args.endpoints_only else 'primary_switches.json')
    result = run(not args.endpoints_only)
    save(out, result)
    print(out.name, 'verified', result['original_issue_panels'], 'original issue panels')
