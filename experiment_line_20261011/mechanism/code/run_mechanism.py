"""Paired Phase6 intervention; serial CPU, exact copied historical primitives.

Only this directory is writable. Teacher matrices enter evaluate(), never train().
Raw outputs are exclusive creations; a failed seed is recorded and not replaced.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import sys
import time
import traceback
import numpy as np
import frontier_reference as ref

ROOT = Path(__file__).resolve().parents[1]
ARMS = ('H', 'D', 'L', 'R')
BASE_GRAD = ref.grad


def write(path, value):
    ref.write_json_exclusive(path, value, compact=True)


def traced_fit(*args, **kwargs):
    """Run the copied fit unchanged, tracing actual batch contents outside math.

    Hashing time is removed from measured learner time. One serial worker only:
    temporarily replacing the reference module's gradient is not thread-safe.
    """
    h = hashlib.sha256()
    sizes = []
    overhead = 0.
    def traced_gradient(x, y, p):
        nonlocal overhead
        started = time.perf_counter()
        sizes.append(len(y))
        h.update(np.asarray(x.shape, dtype=np.int64).tobytes())
        h.update(x.tobytes())
        h.update(y.tobytes())
        overhead += time.perf_counter()-started
        return BASE_GRAD(x, y, p)
    ref.grad = traced_gradient
    try:
        account, counts = ref.fit(*args, **kwargs)
    finally:
        ref.grad = BASE_GRAD
    account['learner_seconds'] -= overhead
    account['instrumentation_seconds'] += overhead
    account['batch_sizes'] = sizes
    account['actual_batch_contents_sha256'] = h.hexdigest()
    return account, counts


def costs(arm, event, cfg, old_rows):
    historical = ref.nonfit_costs('historical_moment', event, cfg, 128, old_rows)
    historical['symmetric_random_candidate'] = 8*cfg['d'] if event else 0
    own = historical.copy() if arm in ('H', 'D') else ref.nonfit_costs('random_growth128', event, cfg, 128, old_rows)
    if arm not in ('H', 'D'):
        own['symmetric_random_candidate'] = 0
    return own, historical


def train(seed, arm, budget, cfg, xstream, ystream, deadline=None):
    """Complete learner without any teacher/evaluator input."""
    assert arm in ARMS
    task = cfg['task']
    d, block = cfg['d'], cfg['block']
    start = time.perf_counter()
    state = ref.new_state(seed, task, d, 1, cfg['age_mode'])
    replay = ref.Replay(128, d, ref.generator(seed, task, 'reservoir'))
    moment = np.zeros((d, d)) if arm in ('H', 'D') else None
    setup = time.perf_counter()-start
    initial = ref.pack(state['p'])
    initial_opt = ref.optimizer_snapshot(state)
    events = []
    cumulative_costs = {}
    elapsed = 0.
    for event in range(cfg['arrivals']):
        ref.check_deadline(deadline)
        left, right = event*block, (event+1)*block
        before = ref.pack(state['p'])
        before_opt = ref.optimizer_snapshot(state)
        own, historical = costs(arm, event, cfg, replay.size)
        nonfit = sum(own.values())
        allowed_fit = budget-(sum(historical.values()) if arm in ('H','D','L') else nonfit)
        assert allowed_fit > 0
        oldids = replay.ids[:replay.size].copy()
        started = time.perf_counter()
        xx, yy = xstream[left:right], ystream[left:right]
        ids = np.arange(left, right, dtype=np.int64)
        fitx = np.concatenate((replay.x[:replay.size], xx), axis=0)
        fity = np.concatenate((replay.y[:replay.size], yy))
        fitids = np.concatenate((oldids, ids))
        if moment is not None:
            moment += ((xx.T*yy) @ xx-yy.sum()*np.eye(d))/2
        proposal = None
        if event:
            random = ref.generator(seed, task, 'proposal', event).normal(size=d)
            random /= np.linalg.norm(random)
            direction = random
            proposal = {'random_direction': random.tolist(), 'estimator': 'independent random'}
            if moment is not None:
                matrix = moment/right-ref.effective(state['p'])
                vals, vectors = np.linalg.eigh(matrix)
                chosen = int(np.argmax(np.abs(vals)))
                candidate = vectors[:, chosen].copy()
                proposal.update(historical_direction=candidate.tolist(), selected_eigenvalue=float(vals[chosen]),
                                eigenvalues=vals.tolist(), historical_information_used=(arm=='H'))
                if arm == 'H':
                    direction = candidate
                    proposal['estimator'] = 'historical moment minus current effective matrix'
                else:
                    proposal['estimator'] = 'historical proposal computed then discarded'
            state = ref.grow(state, direction)
            proposal['used_direction'] = direction.tolist()
        replay.update(xx, yy, ids)
        account, counts = traced_fit(state, fitx, fity, fitids, allowed_fit,
                                    ref.generator(seed, task, 'fit', event), cfg, cfg['age_mode'], deadline)
        event_seconds = time.perf_counter()-started-account['instrumentation_seconds']+(setup if event==0 else 0.)
        elapsed += event_seconds
        own['fit_gradient_adam'] = account['gradient_adam_proxy']
        own['fit_permutation'] = account['permutation_proxy']
        for key, value in own.items():
            cumulative_costs[key] = cumulative_costs.get(key,0)+int(value)
        spent = sum(own.values())
        assert spent <= budget and fitids.max() < right
        assert np.isfinite(moment).all() if moment is not None else True
        events.append(dict(t=event, arrival_range=[left,right], action='birth' if event else 'initialize',
                           width=event+1, parameters=ref.parameter_count(d,event+1),
                           before_parameters=before, before_optimizer=before_opt,
                           after_parameters=ref.pack(state['p']), after_optimizer=ref.optimizer_snapshot(state),
                           proposal=proposal, fit=account, costs=own, nonfit_proxy=nonfit,
                           fit_budget=allowed_fit, total_event_proxy=spent, unused_event_proxy=budget-spent,
                           intentionally_withheld_proxy=budget-nonfit-allowed_fit,
                           fit_pool_ids=fitids.tolist(), fit_pool_access_counts=counts.tolist(),
                           retained_ids_before=oldids.tolist(), retained_ids_after=replay.ids[:replay.size].tolist(),
                           moment_label_accesses=block if moment is not None else 0,
                           retention_label_accesses=block,
                           learner_seconds=event_seconds, cumulative_learner_seconds=elapsed,
                           memory=ref.array_inventory(state,replay,moment,fitx,fity,fitids,block,cfg['batch'],proposal)))
    return dict(arm=arm, budget=budget, initial_parameters=initial, initial_optimizer=initial_opt,
                final_parameters=ref.pack(state['p']), final_optimizer=ref.optimizer_snapshot(state),
                events=events, total_proxy=sum(cumulative_costs.values()), cumulative_costs=cumulative_costs,
                learner_seconds=elapsed)


def assert_pairing(trajectories):
    comparisons = 0
    for budget in sorted(set(t['budget'] for t in trajectories)):
        arms={t['arm']:t for t in trajectories if t['budget']==budget}
        assert set(arms)==set(ARMS)
        for arm in ARMS:
            assert arms[arm]['initial_parameters']==arms['H']['initial_parameters']
        for index in range(len(arms['H']['events'])):
            ev={a:arms[a]['events'][index] for a in ARMS}
            for a in ('D','L'):
                for field in ('batch_sizes','actual_batch_contents_sha256','steps','total_fit_visits','proxy'):
                    assert ev['H']['fit'][field]==ev[a]['fit'][field], (a,index,field)
                assert ev['H']['after_optimizer']['age']==ev[a]['after_optimizer']['age']
                assert ev['H']['after_optimizer']['step']==ev[a]['after_optimizer']['step']
            assert ev['H']['costs']==ev['D']['costs']
            assert ev['D']['after_parameters']==ev['L']['after_parameters']
            assert ev['D']['after_optimizer']==ev['L']['after_optimizer']
            assert ev['R']['fit']['steps']>=ev['L']['fit']['steps']
            for a in ARMS:
                assert ev[a]['fit_pool_ids']==ev['H']['fit_pool_ids']
                assert ev[a]['retained_ids_after']==ev['H']['retained_ids_after']
                assert ev[a]['total_event_proxy']<=budget
                assert ev[a]['width']==index+1
            comparisons += 1
    return comparisons


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--config',required=True)
    ap.add_argument('--output',required=True)
    args=ap.parse_args()
    cfg=json.loads(Path(args.config).read_text())
    out=Path(args.output)
    out.mkdir(parents=True,exist_ok=False)
    (out/'data').mkdir(); (out/'results').mkdir()
    started=time.perf_counter(); deadline=time.monotonic()+cfg['hard_wall_seconds']
    sources={p.name:ref.digest(p.read_bytes()) for p in (Path(__file__),Path(ref.__file__),Path(ref.__file__).with_name('phase5_reference.py'))}
    freeze=dict(config=cfg,config_sha256=ref.jsonhash(cfg),code_sha256=sources,
                protocol_sha256=ref.digest((ROOT/'PROTOCOL.md').read_bytes()),timestamp_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()))
    write(out/'freeze.json',freeze)
    write(out/'environment.json',dict(python=sys.version,numpy=np.__version__,platform=platform.platform(),
          cpu_count=os.cpu_count(),command=sys.argv,threads={k:os.environ.get(k) for k in
          ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS')},
          cpu_worker_count=1,peak_rss_unit='bytes on macOS'))
    rows=[]
    for seed in cfg['seeds']:
        seed_start=time.perf_counter()
        try:
            ref.check_deadline(deadline)
            x,y,spec=ref.generate(seed,cfg['task'],cfg)
            data=out/'data'/f'{seed}.npz'
            ref.exclusive_commit(data,lambda handle:np.savez_compressed(handle,x=x,y=y,teacher_matrix=spec['matrix'],
                   teacher_rotation=spec['rotation'],teacher_spectrum=spec['spectrum'],noise=np.asarray(spec['noise'])))
            jobs=[(arm,budget) for budget in cfg['budgets'] for arm in ARMS]
            order=ref.generator(seed,cfg['task'],'mechanism_execution_order').permutation(len(jobs))
            jobs=[jobs[int(i)] for i in order]
            trajectories=[train(seed,arm,budget,cfg,x,y,deadline) for arm,budget in jobs]
            checks=assert_pairing(trajectories)
            # No teacher entered any learner. All arms/budgets finished first.
            for trajectory in trajectories:
                ref.evaluate(trajectory,spec)
            result=dict(complete=True,seed=seed,task=cfg['task'],config_sha256=freeze['config_sha256'],
                   code_sha256=sources,data_sha256=ref.digest(data.read_bytes()),execution_order=jobs,
                   trajectories=trajectories,pairing_checked_event_sets=checks,
                   learner_seconds=sum(t['learner_seconds'] for t in trajectories),
                   whole_seed_seconds=time.perf_counter()-seed_start)
            resultpath=out/'results'/f'{seed}.json'
            write(resultpath,result)
            row=dict(seed=seed,status='completed',learner_seconds=result['learner_seconds'],
                     whole_seed_seconds=result['whole_seed_seconds'],result_sha256=ref.digest(resultpath.read_bytes()))
        except Exception as error:
            row=dict(seed=seed,status='failed',error=repr(error),traceback=traceback.format_exc(),
                     whole_seed_seconds=time.perf_counter()-seed_start)
            write(out/'results'/f'{seed}.failure.json',row)
        rows.append(row)
        print(json.dumps(row),flush=True)
    summary=dict(runs=rows,planned=len(cfg['seeds']),completed=sum(r['status']=='completed' for r in rows),
                 failed=sum(r['status']=='failed' for r in rows),whole_seconds=time.perf_counter()-started,
                 process_high_water_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    write(out/'run_index.json',summary)
    print(json.dumps(summary),flush=True)
    if summary['failed']:
        raise SystemExit(1)


if __name__=='__main__':
    main()
