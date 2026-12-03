"""Synthetic-only fair-kernel checks; never opens a research dataset."""
import os
for key in ('OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[key] = '1'
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import copy
import hashlib
import importlib.util
import json
import math
import time

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent/'code/kernel.py'
spec = importlib.util.spec_from_file_location('r4_kernel_smoke', SOURCE)
k = importlib.util.module_from_spec(spec)
spec.loader.exec_module(k)
A = k.legacy
REPORT = dict(synthetic_only=True, real_dataset_reads=0, test_dataset_reads=0,
              kernel_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
              inherited_source_sha256=k.SOURCE_SHA256, checks=[], trials=[])
started = time.perf_counter()


def check(condition, name):
    if not condition:
        raise AssertionError(name)
    REPORT['checks'].append(name)


def state_equal(left, right):
    return all(np.array_equal(left[g][p], right[g][p])
               for g in ('p','m','v','age') for p in ('w','b','v','c')) and all(
        np.array_equal(left[p], right[p]) for p in ('ids','born','step','next_id'))


def validate_trial(result, state, arrays, x, y, xgate, ygate):
    label = f"{result['arm']}/{result['schedule']}/h{result['config']['initial_width']}/e{result['terminal_epoch']}"
    h = result['history']
    check([v['epoch'] for v in h] == list(range(0,result['terminal_epoch']+1,5)), label+' checkpoint epochs')
    best = min(h, key=lambda v:(v['ce'],v['epoch']))
    check(result['selected_epoch'] == best['epoch'] and result['selected_gate_ce'] == best['ce'], label+' minimum gate selection')
    check(state_equal(state,k.load_checkpoint(arrays,best['epoch'])),label+' exact full-state selection')
    check(result['terminal']['state_sha256'] == k.full_state_digest(k.load_checkpoint(arrays,result['terminal_epoch'])),label+' terminal full state')
    check(result['terminal']['step'] == math.ceil(len(y)/k.DEFAULT['batch'])*result['terminal_epoch'],label+' full selected-path horizon')
    check(state['p']['c'].shape == (6,) and state['p']['v'].shape[1] == 6,label+' six outputs')
    check(result['cost']['total_work'] == sum(result['cost']['work'].values()),label+' work ledger sum')
    for checkpoint in h:
        saved = k.load_checkpoint(arrays,checkpoint['epoch'])
        check(A.metrics(saved,xgate,ygate)['ce'] == checkpoint['ce'],label+f" recomputed checkpoint {checkpoint['epoch']}")
        check(all(np.isfinite(saved[g][p]).all() for g in ('p','m','v','age') for p in ('w','b','v','c')),label+f" finite state {checkpoint['epoch']}")
    for stream in result['epoch_streams']:
        epoch = stream['epoch']
        bs = A.batches(result['seed'],epoch,len(y),k.DEFAULT['batch'])
        check(np.array_equal(arrays[f'stream_e{epoch}_ids'],np.concatenate(bs)),label+f' epoch {epoch} batch identity')
        check(stream['learning_rate'] == k.epoch_learning_rate(result['lr'],result['schedule'],epoch),label+f' epoch {epoch} LR')
    candidate_calls = 0
    for event in result['events']:
        rows = event['candidates']
        first_rows = event['screen']['midpoint'] if event['screen'] else rows
        candidate_calls += 2*len(first_rows) + (len(rows) if event['screen'] else 0)
        amounts = sorted({row['amount'] for row in first_rows if row['kind']=='grow'})
        headroom = k.DEFAULT['max_width']-event['width_before']
        check(amounts == sorted({min(4,headroom),min(5,headroom)}-{0}),label+f" event {event['event']} physical birth amounts")
        for row in rows:
            check(row['refit_epochs'] == [event['epoch']-2,event['epoch']-1],label+f" event {event['event']} two refit epochs order {row['order']}")
            check(row['learning_rates'] == [result['epoch_streams'][e]['learning_rate'] for e in row['refit_epochs']],label+' refit epoch LR')
            check(row['epoch_minibatch_sha256'] == [result['epoch_streams'][e]['minibatch_sha256'] for e in row['refit_epochs']],label+' refit epoch batches')
        if event['screen']:
            expected = [0]+[v['order'] for v in sorted(first_rows[1:],key=lambda v:(v['ce']+k.DEFAULT['width_penalty']*v['width'],v['width'],v['order']))[:1]]
            check(event['screen']['survivor_orders'] == expected,label+' q1 independent shortlist')
        independent_rows = copy.deepcopy(rows)
        for row in independent_rows:
            row['losses'] = np.asarray(row['losses'])
        reconstructed = A.select_candidate(independent_rows,k.DEFAULT)
        check(reconstructed['order'] == event['selected_order'],label+' reconstructed structural choice')
    g = result['gate_queries']
    check(g['calls'] == len(h)+candidate_calls and g['rows'] == g['calls']*len(ygate),label+' gate logical queries')
    check(g['forward_calls'] == 2*len(h)+candidate_calls and g['forward_rows'] == g['forward_calls']*len(ygate),label+' charged gate forwards')
    check(g['by_purpose']['checkpoint']['calls'] == len(h),label+' equal checkpoint access')
    check(result['checkpoint_state_bytes'] == sum(v['state_bytes'] for v in h),label+' saved state bytes')
    check(result['archived_stream_bytes'] == result['terminal_epoch']*len(y)*np.dtype(np.int64).itemsize,label+' saved batch bytes')
    json.dumps(result,allow_nan=False)
    REPORT['trials'].append(dict(arm=result['arm'],schedule=result['schedule'],initial_width=result['config']['initial_width'],
        epochs=result['terminal_epoch'],selected_epoch=result['selected_epoch'],selected_width=result['width'],terminal_width=result['terminal_width'],
        total_work=result['cost']['total_work'],gate_calls=g['calls'],seconds=result['learner_seconds'],events=len(result['events'])))


def main():
    k.check_control()
    check(all(k.DEFAULT[name] == value for name,value in A.DEFAULT.items()
              if name not in ('epochs','growth')), 'all other inherited thresholds and settings unchanged')
    check(k.DEFAULT['growth'] == [4,5] and k.DEFAULT['nominal_growth'] == [4,8], 'prospective residual rank adaptation')
    check(k.epoch_learning_rate(.01,'cosine',0) == .01 and k.epoch_learning_rate(.01,'cosine',119) == .001, 'cosine 120 endpoints')
    rng = np.random.default_rng(731)
    x = rng.normal(size=(145,7)); y = rng.integers(0,6,size=len(x))
    xgate = rng.normal(size=(23,7)); ygate = rng.integers(0,6,size=len(xgate))
    originals = [a.copy() for a in (x,y,xgate,ygate)]
    runs = {}
    for schedule in ('constant','cosine'):
        for arm in k.ARMS:
            k.check_control()
            result,state,arrays = k.run(907,arm,.01,schedule,x,y,xgate,ygate,epochs=10)
            validate_trial(result,state,arrays,x,y,xgate,ygate)
            runs[(arm,schedule)] = (result,state,arrays)
    for schedule in ('constant','cosine'):
        reference = runs[('fixed',schedule)][0]['epoch_streams']
        check(all(runs[(arm,schedule)][0]['epoch_streams'] == reference for arm in k.ARMS),schedule+' identical cross-arm epoch streams')
    check(all(np.array_equal(a,b) for a,b in zip(originals,(x,y,xgate,ygate))), 'caller arrays unchanged')
    check(runs[('cached','cosine')][0]['events'][0]['candidates'][0]['learning_rates'][0] != runs[('cached','cosine')][0]['events'][0]['candidates'][0]['learning_rates'][1], 'refit uses two distinct absolute-epoch cosine rates')

    # Independent simple fixed-width loop across the full horizon.
    for schedule in ('constant','cosine'):
        result,state,arrays = k.run(901,'fixed',.01,schedule,x,y,xgate,ygate,epochs=120)
        reference = A.init(901,8,d=7,c=6)
        check(state_equal(reference,k.load_checkpoint(arrays,0)),schedule+' independent initial state')
        for epoch in range(120):
            rate = .01 if schedule == 'constant' else .01*(.1+.9*(1+math.cos(math.pi*epoch/119))/2)
            for ids in A.batches(901,epoch,len(y),128):
                A.adam(reference,A.gradients(reference,x[ids],y[ids]),rate,5.)
            if (epoch+1)%5 == 0:
                check(state_equal(reference,k.load_checkpoint(arrays,epoch+1)),schedule+f' independent full state epoch {epoch+1}')
        validate_trial(result,state,arrays,x,y,xgate,ygate)

    # Label maximum is intentionally zero; output classes must remain six.
    zx = np.zeros((16,5)); zy = np.zeros(16,dtype=int); zgate = np.ones(16,dtype=int)
    result,state,arrays = k.run(20,'fixed',.03,'constant',zx,zy,zx,zgate,epochs=10)
    validate_trial(result,state,arrays,zx,zy,zx,zgate)
    check(result['selected_epoch'] == 0 and result['terminal']['step'] == 10 and state['step'] == 0, 'gate may select initialization while full horizon remains charged')

    # An exact tie fixture exercises the strict-earlier rule without data use.
    original_losses = A.losses
    try:
        A.losses = lambda state,features,labels: np.full(len(labels),2.,dtype=np.float64)
        result,state,arrays = k.run(20,'fixed',.03,'constant',zx,zy,zx,zgate,epochs=10)
        check(result['selected_epoch'] == 0 and sum(v['is_new_best'] for v in result['history']) == 1, 'exact equal gate CE chooses earliest checkpoint')
    finally:
        A.losses = original_losses

    for h,expected in ((46,[2]),(47,[1]),(48,[])):
        result,state,arrays = k.run(901,'grow_only',.01,'constant',x,y,xgate,ygate,initial_width=h,epochs=5)
        validate_trial(result,state,arrays,x,y,xgate,ygate)
        check([r['amount'] for r in result['events'][0]['candidates'] if r['kind']=='grow'] == expected,f'headroom clipping/dedup at width {h}')

    s = A.init(81,8,d=7,c=6)
    for ids in A.batches(81,0,len(y),128):
        A.adam(s,A.gradients(s,x[ids],y[ids]),.01,5.)
    out,info = A.proposal(s,x,y,5,1,81,False,A.Ledger())
    grown = A.grow(s,out,1)
    check(np.array_equal(A.forward(s,x)[0],A.forward(grown,x)[0]), 'zero-incoming birth exactly preserves logits')
    check(np.count_nonzero(grown['p']['w'][:,-5:]) == 0 and np.count_nonzero(grown['p']['b'][-5:]) == 0, 'new incoming weights and biases zero')
    check(np.array_equal(grown['p']['v'][-5:],out), 'SVD outgoing initialization retained')
    check(all(np.count_nonzero(grown[g][p][...,-5:] if p=='w' else grown[g][p][-5:]) == 0
              for g in ('m','v','age') for p in ('w','b','v')), 'new optimizer moments and coordinate ages zero')
    check(grown['step'] == s['step'] and np.array_equal(grown['ids'][-5:],np.arange(8,13)), 'birth preserves step and allocates fresh unit IDs')
    kept = A.remove(grown,[0,3])
    mask = np.ones(13,bool); mask[[0,3]] = False
    check(all(np.array_equal(kept[g][p],grown[g][p][:,mask] if p=='w' else grown[g][p][mask] if p in ('b','v') else grown[g][p])
              for g in ('p','m','v','age') for p in ('w','b','v','c')), 'deletion slices complete parameter optimizer and age state')
    flat = k.flatten_state(grown,'e5_'); restored = k.load_checkpoint(flat,5)
    restored['p']['w'][0,0] += 1
    check(not np.array_equal(restored['p']['w'],flat['e5_p_w']) and np.array_equal(flat['e5_p_w'],grown['p']['w']), 'checkpoint and restored arrays do not alias')

    # Guard checks operate on a fixture within this script's owned directory.
    fixture = HERE/'control_fixture'; fixture.mkdir(exist_ok=True)
    actual_control = k.CONTROL_DIR
    try:
        k.CONTROL_DIR = fixture
        (fixture/'CONTROL.json').write_text(json.dumps({'mode':'inactive','round':'round04'}))
        try:
            k.check_control()
            raise AssertionError('inactive control did not stop')
        except k.ResearchStopped:
            check(True,'inactive control blocks execution')
        (fixture/'CONTROL.json').write_text(json.dumps({'mode':'active','round':'round03'}))
        try:
            k.check_control()
            raise AssertionError('wrong round did not stop')
        except k.ResearchStopped:
            check(True,'wrong round blocks execution')
        (fixture/'CONTROL.json').write_text(json.dumps({'mode':'active','round':'round04'}))
        (fixture/'STOP.json').write_text(json.dumps({'synthetic_fixture':True}))
        try:
            k.check_control()
            raise AssertionError('stop override did not stop')
        except k.ResearchStopped:
            check(True,'STOP overrides active control')
        (fixture/'STOP.json').unlink()
    finally:
        k.CONTROL_DIR = actual_control
    k.check_control()

    # Fail after an actual completed checkpoint, during a partially-mutated
    # candidate's update. No predictions are needed to retain failure evidence.
    original_train = A.train
    train_calls = 0
    def interrupted_train(state,*args,**kwargs):
        nonlocal train_calls
        train_calls += 1
        if train_calls == 13:
            state['p']['c'][0] += .125
            raise RuntimeError('synthetic forced numerical interruption')
        return original_train(state,*args,**kwargs)
    try:
        A.train = interrupted_train
        try:
            k.run(901,'cached',.01,'cosine',x,y,xgate,ygate,epochs=10)
            raise AssertionError('forced interruption did not fire')
        except RuntimeError as exc:
            check('synthetic forced' in str(exc),'forced exception re-raised without substitution')
            partial = exc.round4_partial; partial_arrays = exc.round4_partial_arrays
            check(partial['last_completed_checkpoint'] == 5 and partial['cost']['total_work'] > 0,'partial completed checkpoint and ledger retained')
            check(partial['cost_lower_bound'] and partial['failed_inflight_work_unknown'],'partial uncharged work explicitly unknown')
            check(len(partial['live_candidates']) > 0 and partial['inflight']['operation'] == 'train_epoch','live branch and in-flight metadata retained')
            check('e5_p_w' in partial_arrays and 'partial_current_age_w' in partial_arrays and 'partial_candidate0_m_c' in partial_arrays,'checkpoint/current/candidate complete arrays retained')
            json.dumps(partial,allow_nan=False)
            (HERE/'forced_interruption.json').write_text(json.dumps(partial,indent=2,allow_nan=False))
            np.savez_compressed(HERE/'forced_interruption.npz',**partial_arrays)
    finally:
        A.train = original_train
    REPORT.update(status='passed',check_count=len(REPORT['checks']),seconds=time.perf_counter()-started)


try:
    main()
except BaseException as exc:
    REPORT.update(status='failed',error=repr(exc),seconds=time.perf_counter()-started)
    (HERE/f'synthetic_smoke_failure_{time.time_ns()}.json').write_text(json.dumps(REPORT,indent=2,allow_nan=False))
    raise
else:
    (HERE/'synthetic_smoke.json').write_text(json.dumps(REPORT,indent=2,allow_nan=False))
    print(json.dumps({key:REPORT[key] for key in ('status','check_count','seconds','kernel_sha256')}))
