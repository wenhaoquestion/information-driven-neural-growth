#!/usr/bin/env python3
"""Reconstruct saved test scores, summarize every prespecified seed and cost."""
import csv
import fcntl
import hashlib
import json
import statistics as stats
import time
import run

def main():
    run.check_control()
    lock=open(run.PIVOT/'TRAINING.lock','a+')
    try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:
        print('LOCK_BUSY: no numerical work started'); return 75
    start=time.perf_counter()
    import numpy as np
    batches=[json.loads(p.read_text()) for p in (run.ROOT/'batches').glob('*.json')]
    assert sum(b['numeric_seconds'] for b in batches)<299
    rows=[json.loads(p.read_text()) for p in sorted((run.ROOT/'runs').glob('eval_*.json'))]
    assert len(rows)==42 and len({r['run_id'] for r in rows})==42
    methods=sorted({r['method'] for r in rows}); errors=[]
    for r in rows:
        d=np.load(run.ROOT/f'data_{r["index"]}.npz'); p=run.ROOT/r['model_path']; m=np.load(p)
        assert hashlib.sha256(p.read_bytes()).hexdigest()==r['model_sha256']
        pred=np.tanh(d['test_x']@m['w'])@m['a']+m['c'][0]
        value=float(np.mean((pred-d['test_y'])**2)); errors.append(abs(value-r['test_mse']))
        assert abs(value-r['test_mse'])<1e-12
        assert len(m['a'])==r['width']==(4 if r['method']=='fixed4' else 16)
        assert r['index'] in range(200,206)
    mean=lambda a:sum(a)/len(a)
    summary={}
    for m in methods:
        rr=[r for r in rows if r['method']==m]
        assert sorted(r['index'] for r in rr)==list(range(200,206))
        summary[m]={k:mean([r[k] for r in rr]) for k in ('test_mse','train_mse','val_mse','fit_seconds','controller_seconds','checkpoint_seconds','steps','width','parameters','best_val_test_mse','update_training_rows','controller_training_rows')}
        summary[m]['best_val_steps']=[r['best_val_step'] for r in rr]
    paired={}
    for m in methods:
        if m=='residual_growth':continue
        diffs=[next(r['test_mse'] for r in rows if r['index']==i and r['method']=='residual_growth')-
               next(r['test_mse'] for r in rows if r['index']==i and r['method']==m) for i in range(200,206)]
        se=stats.stdev(diffs)/(6**.5); center=mean(diffs)
        paired[m]={'residual_minus_comparator_mean':center,'descriptive_t5_95_interval':[center-2.570581835636305*se,center+2.570581835636305*se],
                   'seed_differences':diffs,'residual_lower_count':sum(v<0 for v in diffs),
                   'relative_mean_improvement':1-summary['residual_growth']['test_mse']/summary[m]['test_mse']}
    allruns=[json.loads(p.read_text()) for p in (run.ROOT/'runs').glob('*.json')]
    cost={stage:{'count':len(rr:=[r for r in allruns if r['run_id'].startswith(stage+'_')]),
                 'fit_seconds':sum(r['fit_seconds'] for r in rr),
                 'scoring_seconds':sum(r['scoring_seconds'] for r in rr),
                 'storage_seconds':sum(r['storage_seconds'] for r in rr)} for stage in ('pilot','tune','eval')}
    cost['tuning_by_method']={m:sum(r['fit_seconds'] for r in allruns if r['run_id'].startswith('tune_') and r['method']==m) for m in (*run.METHODS,'fixed16_long')}
    cost['batch_numeric_seconds_before_analysis']=sum(b['numeric_seconds'] for b in batches)
    cost['peak_batch_rss_bytes']=max(b['peak_rss_bytes'] for b in batches if b.get('peak_rss_bytes') is not None)
    timed=[r for r in rows if r['time_budget'] is not None]
    cost['max_time_budget_overshoot_seconds']=max(r['budget_overshoot_seconds'] for r in timed)
    cost['max_time_budget_overshoot_fraction']=max(r['budget_overshoot_seconds']/r['time_budget'] for r in timed)
    cost['controller_fallbacks']=sum(b['fallback'] for r in allruns for b in r['births'])
    result={'namespace':run.NS,'n_seeds':6,'means':summary,'paired_residual_minus':paired,'cost':cost,
            'reconstruction_max_abs_error':max(errors),'source_hashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (run.ROOT/'run.py',run.ROOT/'protocol.md',run.ROOT/'selection.json')}}
    run.save_json(run.ROOT/'results.json',result)
    cols=['index','method','lr','steps','width','parameters','test_mse','train_mse','val_mse','fit_seconds','controller_seconds','checkpoint_seconds','time_budget','budget_overshoot_seconds','best_val_step','best_val_test_mse']
    with (run.ROOT/'results.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    batch={'stage':'analysis','state':'complete','numeric_seconds':time.perf_counter()-start,'peak_rss_bytes':None,
           'note':'Reconstruction and descriptive summaries; not a new training. Analysis RSS not separately measured.'}
    run.save_json(run.ROOT/'batches'/f'analysis_{time.time_ns()}.json',batch)
    fcntl.flock(lock,fcntl.LOCK_UN); lock.close()
    print(json.dumps(result,indent=2,ensure_ascii=False))
    return 0

if __name__=='__main__':raise SystemExit(main())
