#!/usr/bin/env python3
"""Read-only structural-shadow provenance audit; prints JSON and writes no files.

Never imports run_study, opens test metrics, or reads a test payload. Candidate
losses here are the stored training-side structure losses. Fixed filename
allowlists prevent broad data/metric discovery from becoming accidental input.
"""
from pathlib import Path
import collections
import hashlib
import json
import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
ROOT = PROJECT / 'experiment_line_20261011/round2'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def array_digest(value):
    return hashlib.sha256(np.ascontiguousarray(value).tobytes()).hexdigest()


def main():
    result = []
    specs = [('shadows', 'optical', 'development', [20111000, 20111001], ['q1', 'q2'], .003),
             ('transfer_shadows', 'pendigits', 'transfer_pilot', list(range(20112200, 20112208)), ['screened'], .01)]
    for folder, task, production, seeds, arms, rate in specs:
        dest = ROOT / 'results' / folder
        freeze = json.loads((dest / 'freeze.json').read_text())
        source_hashes = {name: sha(dest / 'sources' / name) for name in freeze['source_sha256']}
        assert source_hashes == freeze['source_sha256']
        split_path = ROOT / 'configs' / f'{task}_split.json'
        assert sha(split_path) == freeze['split_sha256']
        split = json.loads(split_path.read_text())
        nfit, ngate, _ = split['part_counts']
        train_path = PROJECT / 'experiment_line_20261011/data/optdigits.tra' if task == 'optical' else ROOT / 'data_provenance/pendigits.tra'
        assert sha(train_path) == split['source_sha256']
        records = []
        file_hashes = {}
        counts = collections.Counter()
        unique = set()
        trajectory_keys = set()
        menus = collections.Counter()
        full_winner_misses = 0
        regrets = []
        for seed in seeds:
            for arm in arms:
                filename = f'{arm}_{seed}_lr{rate}.json'
                path = dest / filename
                record = json.loads(path.read_text())
                prod = json.loads((ROOT / 'results' / production / filename).read_text())
                assert record['seed'] == seed and record['arm'] == arm and record['task'] == task
                assert record['config']['shadows'] and not prod['config']['shadows']
                assert record['final_model_sha256'] == prod['final_model_sha256']
                assert record['cost'] == prod['cost']
                assert len(record['events']) == len(prod['events']) == 12
                cfg = record['config']
                for event, pevent in zip(record['events'], prod['events']):
                    for name in ('event', 'start_model_sha256', 'selected_order', 'action', 'width_before', 'width_after'):
                        assert event[name] == pevent[name]
                    screen = event['screen']
                    start = (event['event'] - 1) * cfg['period'] + cfg['period'] - cfg['refit_epochs']
                    epochs = []
                    for epoch in (start, start + 1):
                        ids = np.random.default_rng(np.random.SeedSequence([seed, 2, epoch])).permutation(nfit)
                        epochs.append([ids[k:k+cfg['batch']] for k in range(0, nfit, cfg['batch'])])
                    assert array_digest(np.concatenate(epochs[0])) == screen['first_minibatch_sha256']
                    assert array_digest(np.concatenate(epochs[1])) == screen['second_minibatch_sha256']
                    unique.add((seed, event['event'], event['start_model_sha256'], screen['first_minibatch_sha256']))
                    mids = screen['midpoint']
                    finals = screen['shadow_all_final']
                    assert len(mids) == len(finals)
                    menus[tuple(f['kind'] for f in finals)] += 1
                    eligible = []
                    base = np.asarray(finals[0]['losses'])
                    for mid, final in zip(mids, finals):
                        assert (mid['order'], mid['kind'], mid['width']) == (final['order'], final['kind'], final['width'])
                        loss = np.asarray(final['losses'])
                        assert len(mid['losses']) == len(loss) == ngate
                        assert mid['updates'] == len(epochs[0]) and final['updates'] == sum(map(len, epochs))
                        assert abs(np.mean(mid['losses']) - mid['ce']) < 1e-12
                        assert abs(loss.mean() - final['ce']) < 1e-12
                        gain = base - loss
                        mean = float(gain.mean())
                        se = float(gain.std(ddof=1) / np.sqrt(ngate))
                        ok = final['kind'] == 'continue'
                        if final['kind'] == 'grow': ok = mean > cfg['growth_margin'] + cfg['se_multiplier'] * se
                        if final['kind'] == 'delete': ok = -mean <= cfg['deletion_tolerance']
                        score = float(loss.mean()) + cfg['width_penalty'] * final['width']
                        assert ok == final['eligible'] and score == final['score']
                        if ok: eligible.append(final)
                        counts[final['kind']] += 1
                        trajectory_keys.add((seed, event['event'], event['start_model_sha256'], mid['order'], mid['model_sha256'], final['model_sha256']))
                    winner = min(eligible, key=lambda v: (v['score'], v['width'], v['order']))
                    assert winner['order'] == screen['shadow_full_winner_order']
                    miss = winner['order'] not in screen['survivor_orders']
                    assert miss == screen['missed_full_winner']
                    full_winner_misses += miss
                    selected = next(f for f in finals if f['order'] == event['selected_order'])
                    assert selected['eligible']
                    regrets.append(selected['score'] - winner['score'])
                records.append(record)
                file_hashes[filename] = sha(path)
        schema_stem = f'{arms[0]}_{seeds[0]}_lr{rate}'
        with np.load(dest / f'{schema_stem}.npz') as state:
            final_state_keys = list(state.files)
        with np.load(dest / f'{schema_stem}_checkpoints.npz') as checkpoints:
            checkpoint_keys = list(checkpoints.files)
        result.append(dict(folder=folder, runs=len(records), events=12*len(records),
                           unique_opportunities=len(unique), candidate_rows=sum(counts.values()),
                           unique_candidate_trajectories=len(trajectory_keys), kind_counts=dict(counts),
                           menu_counts={str(k): v for k, v in menus.items()}, fit_rows=nfit, structure_rows=ngate,
                           midpoint_updates=int(np.ceil(nfit / 128)), full_updates=2*int(np.ceil(nfit / 128)),
                           full_winner_misses=full_winner_misses, maximum_local_score_regret=max(regrets),
                           total_local_score_regret=sum(regrets),
                           final_state_keys=final_state_keys, checkpoint_keys=checkpoint_keys,
                           source_hashes=source_hashes, split_sha256=sha(split_path), training_source_sha256=sha(train_path),
                           shadow_record_sha256=file_hashes,
                           production_shadow_identity='decisions, parameter hashes and production ledgers match',
                           note='Event and candidate rows are dependent. Optical q1/q2 duplicates are not independent opportunities.'))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
