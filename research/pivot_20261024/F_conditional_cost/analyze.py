#!/usr/bin/env python3
"""Check saved models and summarize fixed F1 gates without additional training."""
import csv
import fcntl
import hashlib
import json
import math
import resource
import statistics as st
import time
import run

def avg(values):return sum(values)/len(values)
def pair(values):
    center=avg(values);half=3.182446305284263*st.stdev(values)/2
    return {'mean':center,'seed_values':values,'descriptive_t3_95_interval':[center-half,center+half]}

def main():
    run.control();root=run.ROOT;out=root/'results.json'
    if out.exists():raise FileExistsError('Keep prior analysis evidence')
    batches=[json.loads(p.read_text()) for p in (root/'batches').glob('*.json')]
    consumed=sum(b['numeric_seconds'] for b in batches)
    if consumed>=294:raise RuntimeError('Analysis budget unavailable')
    lock=open(run.PIVOT/'TRAINING.lock','a+')
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:print('LOCK_BUSY');return 75
    start=time.perf_counter();batch={'stage':'analysis','state':'running','consumed_before_seconds':consumed}
    try:
        import model as md
        import numpy as np
        rows=[json.loads(p.read_text()) for p in sorted((root/'runs').glob('eval_*.json'))]
        allruns=[json.loads(p.read_text()) for p in (root/'runs').glob('*.json')]
        assert len(rows)==72 and len(allruns)==124
        errors=[]
        for r in rows:
            run.check(start+295-consumed)
            p=root/r['model_path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['model_sha256']
            net=md.Network(r['index'],r['method']).load(p);d=np.load(root/'data'/f'{r["condition"]}_{r["index"]}.npz')
            result=md.metrics(net,d['test_x'],d['test_y'])
            for k in ('soft_mse','hard_mse'):errors.append(abs(result[k]-r['test'][k]))
            assert net.parameter_count()==r['parameters']
        assert max(errors)<1e-12
        timingfiles=[json.loads(p.read_text()) for p in sorted((root/'timings').glob('*.json'))];assert len(timingfiles)==12
        timing_rows=[];breakdowns=[]
        for item in timingfiles:
            assert len(item['repetitions'])==108 and len(item['instrumented_breakdown'])==180
            for row in item['repetitions']:timing_rows.append({'condition':item['condition'],'index':item['index'],**row})
            for row in item['instrumented_breakdown']:
                assert sum(row['loads'])==row['batch']
                breakdowns.append({'condition':item['condition'],'index':item['index'],**row})
        lookup={(r['condition'],r['index'],r['method']):r for r in rows}
        lat={}
        for c in md.CONDITIONS:
            for i in range(200,204):
                for bs in (1,32,512):
                    for m in md.METHODS:
                        vals=[r['per_call_ns'] for r in timing_rows if r['condition']==c and r['index']==i and r['batch']==bs and r['method']==m]
                        assert len(vals)==9;ordered=sorted(vals)
                        lat[(c,i,bs,m)]={'median_ns':st.median(vals),'q25_ns':ordered[2],'q75_ns':ordered[6],'min_window_seconds':min(r['window_ns']/1e9 for r in timing_rows if r['condition']==c and r['index']==i and r['batch']==bs and r['method']==m)}
        summaries={};gates={};break_even={}
        for c in md.CONDITIONS:
            summary={}
            methods=sorted({r['method'] for r in rows if r['condition']==c})
            for m in methods:
                rr=[lookup[c,i,m] for i in range(200,204)]
                summary[m]={k:avg([r[k] for r in rr]) for k in ('fit_seconds','steps','parameters','active_parameters_per_sample')}
                summary[m].update({k:avg([r['test'][k] for r in rr]) for k in ('hard_mse','soft_mse','soft_hard_prediction_mse')})
                summary[m]['seed_hard_mse']=[r['test']['hard_mse'] for r in rr]
                if m in ('learned','frozen'):
                    summary[m]['test_expert1_fraction']=[r['test']['hard_loads'][1]/2048 for r in rr]
                    summary[m]['first_task_router_gradient_norm']=[r['first_task_router_gradient_norm'] for r in rr]
                    summary[m]['last_task_router_gradient_norm']=[r['last_task_router_gradient_norm'] for r in rr]
                base=m.removesuffix('_time')
                summary[m]['latency_by_batch']={str(bs):{
                    'mean_seed_median_us':avg([lat[c,i,bs,base]['median_ns']/1000 for i in range(200,204)]),
                    'seed_median_us':[lat[c,i,bs,base]['median_ns']/1000 for i in range(200,204)],
                    'seed_q25_us':[lat[c,i,bs,base]['q25_ns']/1000 for i in range(200,204)],
                    'seed_q75_us':[lat[c,i,bs,base]['q75_ns']/1000 for i in range(200,204)]} for bs in (1,32,512)}
            diag=[json.loads((root/'data'/f'{c}_{i}_diagnostics.json').read_text()) for i in range(200,204)]
            diagnostic={k:avg([d[k] for d in diag]) for k in diag[0]}
            paired={m:pair([lookup[c,i,'learned']['test']['hard_mse']-lookup[c,i,m]['test']['hard_mse'] for i in range(200,204)]) for m in methods if m!='learned'}
            speedratio=summary['learned']['latency_by_batch']['32']['mean_seed_median_us']/summary['dense_total']['latency_by_batch']['32']['mean_seed_median_us']
            improvement=1-summary['learned']['hard_mse']/summary['frozen']['hard_mse']
            wins=sum(v<0 for v in paired['frozen']['seed_values']);quality_count=sum(v<=.005 for v in paired['dense_total']['seed_values'])
            faster=sum(lat[c,i,32,'learned']['median_ns']<lat[c,i,32,'dense_total']['median_ns'] for i in range(200,204))
            veto=[]
            for m in methods:
                if not m.startswith('dense'):continue
                if summary[m]['hard_mse']<=summary['learned']['hard_mse']+.005 and summary[m]['latency_by_batch']['32']['mean_seed_median_us']<=summary['learned']['latency_by_batch']['32']['mean_seed_median_us']:veto.append(m)
            g={'learned_vs_frozen_relative_improvement':improvement,'learned_vs_frozen_wins':wins,
               'routing_quality_pass':improvement>=.05 and wins>=3,'dense_total_mse_delta':paired['dense_total']['mean'],
               'dense_quality_count':quality_count,'dense_quality_pass':paired['dense_total']['mean']<=.005 and quality_count>=3,
               'batch32_latency_ratio_to_dense_total':speedratio,'batch32_faster_seeds':faster,'speed_pass':speedratio<=.8 and faster>=3,
               'dominating_dense_vetoes':veto}
            g['all_condition_gates_pass']=g['routing_quality_pass'] and g['dense_quality_pass'] and g['speed_pass'] and not veto
            gates[c]=g;summaries[c]={'methods':summary,'generator_diagnostics':diagnostic,'paired_learned_minus':paired}
            break_even[c]={}
            for base in ('dense_total','dense_active'):
                devlearn=sum(r['fit_seconds'] for r in allruns if r['run_id'].startswith('tune_') and r['condition']==c and r['method']=='learned')
                devbase=sum(r['fit_seconds'] for r in allruns if r['run_id'].startswith('tune_') and r['condition']==c and r['method']==base)
                extra_fit=summary['learned']['fit_seconds']-summary[base]['fit_seconds'];extra_dev=devlearn-devbase
                for bs in (1,32,512):
                    gain=(summary[base]['latency_by_batch'][str(bs)]['mean_seed_median_us']-summary['learned']['latency_by_batch'][str(bs)]['mean_seed_median_us'])/1e6
                    break_even[c][f'{base}_batch{bs}']={'saved_seconds_per_batch_query':gain,'extra_fit_seconds':extra_fit,'extra_development_seconds':extra_dev,
                        'batch_queries_fit_only':math.ceil(max(0,extra_fit)/gain) if gain>0 else None,
                        'batch_queries_development_plus_fit':math.ceil(max(0,extra_dev+extra_fit)/gain) if gain>0 else None,
                        'quality_within_tolerance':summary['learned']['hard_mse']<=summary[base]['hard_mse']+.005,
                        'scope':'Arithmetic fitting/search-only scenario; excludes separately charged evaluation/storage and unmetered historical/human costs. Null denominator means no positive speed saving.'}
        sharedguard=gates['shared']['dense_total_mse_delta']<=.005
        proceed=sharedguard and any(gates[c]['all_condition_gates_pass'] for c in ('clear','ambiguous'))
        costs={'fitting_by_stage':{stage:{'count':len(rr:=[r for r in allruns if r['run_id'].startswith(stage+'_')]),
                    'fit_seconds':sum(r['fit_seconds'] for r in rr),'evaluation_seconds':sum(r['evaluation_seconds'] for r in rr),'storage_seconds':sum(r['storage_seconds'] for r in rr)} for stage in ('smoke','tune','eval')},
               'fitting_by_condition_method':{c:{m:{'tuning_fit_seconds':sum(r['fit_seconds'] for r in allruns if r['condition']==c and r['method']==m and r['run_id'].startswith('tune_')),
                   'evaluation_fit_seconds':sum(r['fit_seconds'] for r in rows if r['condition']==c and r['method']==m)} for m in md.METHODS} for c in md.CONDITIONS},
               'numeric_seconds_before_analysis':consumed,'peak_batch_rss_bytes':max(b['peak_rss_bytes'] for b in batches),
               'timing_window_seconds':sum(r['window_ns']/1e9 for r in timing_rows),
               'timing_forward_calls':sum(r['iterations'] for r in timing_rows),
               'warmup_seconds':sum(r['warmup_seconds'] for t in timingfiles for r in t['preparation']),
               'calibration_seconds':sum(r['calibration_seconds'] for t in timingfiles for r in t['preparation']),
               'instrumented_breakdown_calls':len(breakdowns),
               'max_training_budget_overshoot_seconds':max(r['budget_overshoot_seconds'] for r in rows if r['time_budget_seconds'] is not None)}
        result={'namespace':md.NAMESPACE,'n_seeds':4,'conditions':summaries,'gates':gates,'shared_quality_guard_pass':sharedguard,
                'continue_gate_pass':proceed,'decision':'continue_specific_condition' if proceed else 'close_specific_efficiency_claim',
                'break_even':break_even,'cost':costs,'reconstruction_max_abs_error':max(errors)}
        run.save(out,result)
        flat=[]
        for r in rows:flat.append({k:r[k] for k in ('condition','index','method','lr','steps','parameters','active_parameters_per_sample','fit_seconds','checkpoint_seconds','time_budget_seconds','budget_overshoot_seconds')}|r['test'])
        fields=list(dict.fromkeys(k for row in flat for k in row))
        with (root/'results.csv').open('w') as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(flat)
        with (root/'timing_repetitions.csv').open('w') as f:
            w=csv.DictWriter(f,fieldnames=list(timing_rows[0]));w.writeheader();w.writerows(timing_rows)
        run.save(root/'dispatch_breakdown.json',breakdowns)
        batch['state']='complete'
        print(json.dumps({'gates':gates,'shared_guard':sharedguard,'decision':result['decision'],'cost':costs},indent=2))
    except BaseException as exc:batch['state']='failed';batch['error']=repr(exc);raise
    finally:
        batch['numeric_seconds']=time.perf_counter()-start;batch['peak_rss_bytes']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        run.save(root/'batches'/f'analysis_{time.time_ns()}.json',batch);fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
    return 0

if __name__=='__main__':raise SystemExit(main())
