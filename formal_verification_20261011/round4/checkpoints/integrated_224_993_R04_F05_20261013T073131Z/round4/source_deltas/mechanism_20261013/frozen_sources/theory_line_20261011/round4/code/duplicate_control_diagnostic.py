#!/usr/bin/env python3
"""Frozen training-side trajectory check; no test data or performance selection."""
import os
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[key] = '1'
import sys
sys.dont_write_bytecode = True
import copy, csv, hashlib, json, resource, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[1]
REFERENCE = ROOT.parent / 'round3/reference'
sys.path.insert(0, str(REFERENCE / 'code'))
import controller as a

KEYS = ('w', 'b', 'v', 'c')
ARMS = ('conjugate', 'ordinary_adam', 'euclidean_clip', 'unscaled_outgoing_lr',
        'unscaled_epsilon', 'reset_ages')
OUT = ROOT / 'results/duplication'

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def check_control():
    p = PROJECT / 'research/continuous_20261012'
    assert not (p / 'STOP.json').exists(), 'Human stop override'
    assert json.loads((p / 'CONTROL.json').read_text())['mode'] == 'active'

def expand(s, reps):
    indices = np.repeat(np.arange(len(reps)), reps)
    rr = reps[indices].astype(float)
    t = copy.deepcopy(s)
    for group in ('p', 'm', 'v', 'age'):
        t[group]['w'] = s[group]['w'][:, indices].copy()
        t[group]['b'] = s[group]['b'][indices].copy()
        t[group]['v'] = s[group]['v'][indices, :].copy()
    t['p']['v'] /= rr[:, None]
    for key in ('w', 'b'):
        factor = rr[None, :] if key == 'w' else rr
        t['m'][key] /= factor
        t['v'][key] /= factor ** 2
    t['ids'] = np.arange(len(indices))
    t['born'] = s['born'][indices].copy()
    t['next_id'] = len(indices)
    return t, rr

def custom_adam(s, g, lr, clip, rr, arm):
    if arm == 'ordinary_adam':
        norm = np.sqrt(sum(np.sum(x*x) for x in g.values()))
        mult = min(1., clip / max(float(norm), 1e-300))
        a.adam(s, g, lr, clip)
        return float(norm), mult
    weights = {'w': rr[None, :], 'b': rr, 'v': 1/rr[:, None], 'c': 1.}
    norm = np.sqrt(sum(np.sum(g[k]**2 * (1. if arm == 'euclidean_clip' else weights[k])) for k in KEYS))
    mult = min(1., clip / max(float(norm), 1e-300))
    for k in KEYS:
        clipped = g[k] * mult
        s['m'][k] = .9*s['m'][k] + .1*clipped
        s['v'][k] = .999*s['v'][k] + .001*clipped**2
        s['age'][k] += 1
        eps = 1e-8
        if arm != 'unscaled_epsilon' and k in ('w', 'b'):
            eps = eps / (rr[None, :] if k == 'w' else rr)
        rate = lr
        if k == 'v' and arm != 'unscaled_outgoing_lr':
            rate = rate / rr[:, None]
        age = s['age'][k]
        s['p'][k] -= rate * (s['m'][k]/(1-.9**age)) / (np.sqrt(s['v'][k]/(1-.999**age)) + eps)
        assert np.isfinite(s['p'][k]).all()
    s['step'] += 1
    return float(norm), mult

def load_state(p):
    with np.load(p) as z:
        s = {group: {k: z[f'candidate0_{group}_{k}'].copy() for k in KEYS}
             for group in ('p', 'm', 'v', 'age')}
        for k in ('ids', 'born'):
            s[k] = z[f'candidate0_{k}'].copy()
        for k in ('step', 'next_id'):
            s[k] = int(z[f'candidate0_{k}'])
    return s

def main():
    check_control()
    start = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    assert not (OUT / 'summary.json').exists(), 'Preserve completed run before rerun'
    refhash = json.loads((REFERENCE / 'SHA256.json').read_text())
    assert all(sha(REFERENCE / p) == h for p, h in refhash.items())
    inputs = {}
    rows = []
    cases = []
    work = {'updates': 0, 'custom_optimizer_extra': 0, 'diagnostic_forwards': 0, 'state_copies': 0}
    for task_index, (task, seed, rate, trainpath) in enumerate([
        ('optical', 20111000, .003, 'experiment_line_20261011/data/optdigits.tra'),
        ('pendigits', 20112200, .01, 'experiment_line_20261011/round2/data_provenance/pendigits.tra')]):
        splitpath = PROJECT / f'experiment_line_20261011/round2/configs/{task}_split.json'
        split = json.loads(splitpath.read_text())
        trainpath = PROJECT / trainpath
        assert sha(trainpath) == split['source_sha256']
        inputs[str(trainpath.relative_to(PROJECT))] = sha(trainpath)
        inputs[str(splitpath.relative_to(PROJECT))] = sha(splitpath)
        data = np.loadtxt(trainpath, delimiter=',')
        x, y = data[:, :-1]/split['scale'], data[:, -1].astype(int)
        fit, gate = split['parts'][:2]
        xf, yf = x[fit], y[fit]
        xg, yg = x[gate][:512], y[gate][:512]
        for event in (1, 8):
            path = ROOT.parent / f'round3/results/replayed_states/{task}_{seed}_event{event}.npz'
            inputs[str(path.relative_to(PROJECT))] = sha(path)
            original = load_state(path)
            reps = 1 + np.arange(a.width(original)) % 3
            for clip in (5., .02):
                check_control()
                assert time.perf_counter()-start < 120, '120s guard'
                base = copy.deepcopy(original)
                arms = {}
                for arm in ARMS:
                    arms[arm], rr = expand(original, reps)
                    work['state_copies'] += a.copy_work(original, arms[arm])
                for k in KEYS:
                    arms['reset_ages']['age'][k].fill(0)
                prefix = f'{task}_e{event}_clip{clip:g}'
                case_rows = []
                for step in range(21):
                    if step:
                        ids = np.random.default_rng(np.random.SeedSequence([20261012, task_index, event, step])).choice(len(yf), 128, replace=False)
                        g = a.gradients(base, xf[ids], yf[ids])
                        base_norm = float(np.sqrt(sum(np.sum(v*v) for v in g.values())))
                        base_mult = min(1., clip / max(base_norm, 1e-300))
                        a.adam(base, g, rate, clip)
                        work['updates'] += a.train_work(base, len(ids))
                        activity = {}
                        for arm, state in arms.items():
                            activity[arm] = custom_adam(state, a.gradients(state, xf[ids], yf[ids]), rate, clip, rr, arm)
                            work['updates'] += a.train_work(state, len(ids))
                            if arm != 'ordinary_adam':
                                work['custom_optimizer_extra'] += 8*a.params(state)
                    else:
                        base_norm, base_mult = 0., 1.
                        activity = {arm: (0., 1.) for arm in ARMS}
                    logits = a.forward(base, xg)[0]
                    loss = a.losses(base, xg, yg)
                    work['diagnostic_forwards'] += a.forward_work(base, len(yg)) + a.loss_work(base, len(yg))
                    expected, _ = expand(base, reps)
                    work['state_copies'] += a.copy_work(base, expected)
                    for arm, state in arms.items():
                        error = {group: max(float(np.max(np.abs(state[group][k]-expected[group][k]))) for k in KEYS)
                                 for group in ('p', 'm', 'v', 'age')}
                        arm_logits = a.forward(state, xg)[0]
                        arm_loss = a.losses(state, xg, yg)
                        work['diagnostic_forwards'] += a.forward_work(state, len(yg)) + a.loss_work(state, len(yg))
                        row = dict(case=prefix, task=task, event=event, clip=clip, arm=arm, step=step,
                                   width=a.width(base), duplicate_width=a.width(state),
                                   max_logit_error=float(np.max(abs(arm_logits-logits))),
                                   max_loss_error=float(np.max(abs(arm_loss-loss))),
                                   ce_difference=float(np.mean(arm_loss-loss)), base_ce=float(loss.mean()),
                                   base_gradient_norm=base_norm, base_clip_multiplier=base_mult,
                                   arm_gradient_norm=activity[arm][0], arm_clip_multiplier=activity[arm][1],
                                   **{f'max_{k}_error': v for k,v in error.items()})
                        if arm == 'conjugate':
                            assert row['max_logit_error'] <= 1e-9 and max(error.values()) <= 1e-9, row
                        rows.append(row); case_rows.append(row)
                arrays = {f'{arm}_{group}_{k}': state[group][k] for arm, state in {'original':base, **arms}.items()
                          for group in ('p','m','v','age') for k in KEYS}
                arrays['reps'] = reps
                np.savez_compressed(OUT / f'{prefix}.npz', **arrays)
                cases.append({'case':prefix, 'original_width':a.width(base), 'duplicate_width':len(rr),
                              'arms':{arm:{'max_logit_error':max(v['max_logit_error'] for v in case_rows if v['arm']==arm),
                                           'max_state_error':max(v[f'max_{g}_error'] for v in case_rows if v['arm']==arm for g in ('p','m','v')),
                                           'final_ce_difference':next(v['ce_difference'] for v in reversed(case_rows) if v['arm']==arm),
                                           'clipped_updates':sum(v['arm_clip_multiplier']<1 for v in case_rows if v['arm']==arm)} for arm in ARMS}})
    with (OUT / 'trajectories.csv').open('w') as f:
        writer=csv.DictWriter(f, fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    result={'status':'passed', 'protocol_sha256':sha(ROOT/'DUPLICATION_PROTOCOL.md'), 'script_sha256':sha(__file__),
            'reference_source_sha256':refhash, 'inputs_sha256':inputs, 'cases':cases, 'rows':len(rows),
            'work':work, 'total_declared_work':sum(work.values()), 'elapsed_seconds':time.perf_counter()-start,
            'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            'artifacts_bytes_before_summary':sum(p.stat().st_size for p in OUT.iterdir() if p.is_file()),
            'scope':'Previously exposed fit/structure rows only; local intervention and numerical equivalence, no predictive superiority inference.',
            'cost_scope':'Declared dense operations plus optimizer/copy/forward proxies; Python/serialization overhead in wall time, not literal FLOPs.'}
    (OUT/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','rows','total_declared_work','elapsed_seconds','peak_rss_bytes','artifacts_bytes_before_summary')},indent=2))

if __name__ == '__main__':
    main()
