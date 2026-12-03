#!/usr/bin/env python3
"""Frozen G1 endpoints, diagnostics and resource gates; no retraining."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
import csv
import fcntl
import hashlib
import json
import time
from pathlib import Path
import numpy as np
import run

HERE=Path(__file__).resolve().parent
A=run.ACTIONS
def avg(x):return float(np.mean(x))
def mse(p,x,y):
    f=np.tanh(x.dot(p['w'])+p['b']).dot(p['v'])+p['c']
    return float(np.dot(f-y,f-y)/len(y))
def stats(x):
    return {'min':float(np.min(x)),'mean':avg(x),'median':float(np.median(x)),'max':float(np.max(x))}

def analyze():
    raws={mode:json.loads((HERE/mode/'results.json').read_text()) for mode in ('smoke','dev','eval')}
    executions={mode:json.loads((HERE/mode/'execution.json').read_text()) for mode in raws}
    audit={'final_metric_count':0,'initial_metric_count':0,'max_final_mse_error':0.,'max_initial_mse_error':0.,
           'max_budget_identity_error':0.,'max_grow_initial_prediction_change':0.,'hashes_match':True}
    for mode,raw in raws.items():
        run.controls()
        assert raw['metadata']['status']=='completed'
        assert raw['metadata']['code_sha256']==run.sha(HERE/'run.py')
        assert raw['metadata']['protocol_sha256']==run.sha(HERE/'protocol.md')
        recs={r['id']:r for r in raw['records']}
        with np.load(HERE/mode/'snapshots.npz',allow_pickle=False) as z:
            for r in raw['records']:
                rep,width,noise=r['world'];world=f'b{rep}_w{width}_n{noise}'
                pf={k:z[r['id']+'_p_'+k] for k in ('w','b','v','c')}
                pi={k:z[r['id']+'_initial_p_'+k] for k in ('w','b','v','c')}
                for split,saved in r['metrics'].items():
                    x=z[world+'_'+split+'_x'];y=z[world+'_'+split+'_y']
                    audit['max_final_mse_error']=max(audit['max_final_mse_error'],abs(mse(pf,x,y)-saved['mse']))
                    audit['max_initial_mse_error']=max(audit['max_initial_mse_error'],abs(mse(pi,x,y)-r['initial_metrics'][split]['mse']))
                    audit['final_metric_count']+=1;audit['initial_metric_count']+=1
                if r['action']=='grow8_reset':audit['max_grow_initial_prediction_change']=max(audit['max_grow_initial_prediction_change'],r['initial_parent_max_prediction_change'])
        for g in raw['groups']:
            anchor=recs[g['actions']['grow8_reset']]['complete_fit_seconds']
            for action in ('continue4','reset4','fixed8'):
                r=recs[g['actions'][action]]
                expected=anchor+(r['parent_prefix_seconds'] if action=='fixed8' else 0.)
                audit['max_budget_identity_error']=max(audit['max_budget_identity_error'],abs(expected-r['time_budget_seconds']))
    assert audit['max_final_mse_error']<1e-12 and audit['max_initial_mse_error']<1e-12 and audit['max_budget_identity_error']<1e-12

    raw=raws['eval'];records={r['id']:r for r in raw['records']};constant=raw['frozen']['constant_action']
    cells=[];rows=[];selection_start=time.perf_counter()
    for g in raw['groups']:
        rep,width,noise=g['world'];stage=g['checkpoint']
        risks={a:records[g['actions'][a]]['metrics']['eval']['mse'] for a in A}
        selections={a:records[g['actions'][a]]['metrics']['selection']['mse'] for a in A}
        conditional={a:records[g['actions'][a]]['metrics']['eval']['mean_mse_diagnostic'] for a in A}
        oracle=min(A,key=lambda a:risks[a]);selected=min(A,key=lambda a:selections[a])
        nongrow=min([a for a in A if a!='grow8_reset'],key=lambda a:risks[a])
        cell={'seedblock':rep,'teacher_width':width,'noise':noise,'checkpoint':stage,'risks':risks,'conditional_mean_risks':conditional,
              'selection_risks':selections,'oracle_action':oracle,'selection_action':selected,'oracle_no_grow_action':nongrow,
              'constant_risk':risks[constant],'oracle_risk':risks[oracle],'selection_eval_risk':risks[selected],
              'oracle_no_grow_risk':risks[nongrow]}
        cells.append(cell)
        for a in A:
            r=records[g['actions'][a]]
            rows.append({'seedblock':rep,'teacher_width':width,'noise':noise,'checkpoint':stage,'action':a,'lr':r['lr'],
               'eval_mse':risks[a],'mean_mse_diagnostic':conditional[a],'selection_mse':selections[a],
               'initial_eval_damage':r['initial_damage']['eval'],'updates':r['updates'],'row_accesses':r['row_accesses'],
               'parameters':r['parameters'],'parent_prefix_seconds':r['parent_prefix_seconds'],
               'complete_fit_seconds':r['complete_fit_seconds'],'time_budget_seconds':r['time_budget_seconds'],
               'overshoot_seconds':r['overshoot_seconds'],'program_fit_seconds':r['counterfactual_program_fit_seconds'],
               'record_id':r['id']})
    selection_time=time.perf_counter()-selection_start
    arm_means={a:avg([c['risks'][a] for c in cells]) for a in A}
    best_constant=min(A,key=lambda a:arm_means[a])
    block_summary={}
    for b in (2,3,4,5):
        cc=[c for c in cells if c['seedblock']==b]
        bm={a:avg([c['risks'][a] for c in cc]) for a in A}
        bm.update({name:avg([c[key] for c in cc]) for name,key in [('oracle','oracle_risk'),('independent_selection','selection_eval_risk'),('oracle_without_grow','oracle_no_grow_risk')]})
        bm['oracle_gain_vs_dev_constant']=bm[constant]-bm['oracle']
        bm['independent_selection_gain_vs_dev_constant']=bm[constant]-bm['independent_selection']
        block_summary[str(b)]=bm
    oracle=avg([c['oracle_risk'] for c in cells]);selected=avg([c['selection_eval_risk'] for c in cells]);base=arm_means[constant]
    oracle_gain=base-oracle;selected_gain=base-selected
    gate_oracle=oracle_gain>=.005 and oracle_gain/base>=.05 and sum(b['oracle_gain_vs_dev_constant']>0 for b in block_summary.values())>=3
    gate_selection=selected_gain>0 and sum(b['independent_selection_gain_vs_dev_constant']>=0 for b in block_summary.values())>=3

    states=[]
    for width in (2,12):
      for noise in (.05,.5):
       for stage in (80,1200):
        cc=[c for c in cells if (c['teacher_width'],c['noise'],c['checkpoint'])==(width,noise,stage)]
        means={a:avg([c['risks'][a] for c in cc]) for a in A}
        comparisons={a:{'grow_minus_control_mse':means['grow8_reset']-means[a],
                        'growth_relative_improvement':(means[a]-means['grow8_reset'])/means[a],
                        'blocks_growth_better':sum(c['risks']['grow8_reset']<c['risks'][a] for c in cc)} for a in ('continue4','reset4','fixed8')}
        simultaneous=sum(all(c['risks']['grow8_reset']<c['risks'][a] for a in comparisons) for c in cc)
        practical=all(d['grow_minus_control_mse']<=-.005 and d['growth_relative_improvement']>=.05 for d in comparisons.values()) and simultaneous>=3
        small={}
        for a in ('continue4','reset4'):
            wide=[min(c['risks']['grow8_reset'],c['risks']['fixed8']) for c in cc]
            delta=means[a]-avg(wide)
            n=sum(c['risks'][a]-w<=.005 and (c['risks'][a]-w)/w<=.05 for c,w in zip(cc,wide))
            small[a]={'mean_excess_vs_per_block_best_wide':delta,'relative_excess':delta/avg(wide),'blocks_within_tolerance':n,
                      'sufficient_descriptive':delta<=.005 and delta/avg(wide)<=.05 and n>=3}
        states.append({'teacher_width':width,'noise':noise,'checkpoint':stage,'mean_eval_risk':means,
           'mean_conditional_risk':{a:avg([c['conditional_mean_risks'][a] for c in cc]) for a in A},
           'growth_comparisons':comparisons,'growth_better_all_three_blocks':simultaneous,'growth_practical_gate':practical,
           'small_structure':small,'best_mean_action':min(A,key=lambda a:means[a]),
           'oracle_action_counts':{a:sum(c['oracle_action']==a for c in cc) for a in A},
           'selection_action_counts':{a:sum(c['selection_action']==a for c in cc) for a in A}})
    gate_structure=any(s['growth_practical_gate'] for s in states)
    state_actions={s['best_mean_action'] for s in states}
    gate_state_dependence=arm_means[best_constant]-oracle>1e-12 and len(state_actions)>1 and 'grow8_reset' in state_actions
    matched=[r for batch in raws.values() for r in batch['records'] if r['time_budget_seconds'] is not None]
    eval_arm_cost={a:{'fit_seconds':stats([r['complete_fit_seconds'] for r in rows if r['action']==a]),
                      'program_seconds':stats([r['program_fit_seconds'] for r in rows if r['action']==a]),
                      'updates':stats([r['updates'] for r in rows if r['action']==a])} for a in A}
    cost={'by_batch':{m:{**raws[m]['cost'],**executions[m]} for m in raws},
          'total_numerical_seconds_before_analysis':sum(r['metadata']['numerical_seconds'] for r in raws.values()),
          'total_wall_seconds_before_analysis':sum(e['wall_including_serialization_seconds'] for e in executions.values()),
          'actual_fit_seconds_all_batches':sum(r['cost']['actual_fit_seconds_no_prefix_double_count'] for r in raws.values()),
          'total_updates':sum(r['cost']['all_updates'] for r in raws.values()),
          'training_row_accesses':sum(r['cost']['all_training_row_accesses'] for r in raws.values()),
          'fits':sum(len(r['records']) for r in raws.values()),
          'matching_overshoot_seconds':stats([r['overshoot_seconds'] for r in matched]),
          'matching_overshoot_relative':stats([r['overshoot_seconds']/r['time_budget_seconds'] for r in matched]),
          'eval_arm_cost':eval_arm_cost,'selection_and_grouping_seconds':selection_time,
          'max_peak_rss_bytes':max(r['metadata']['peak_rss_bytes'] for r in raws.values())}
    result={'task':'P09-G1-ACTION-HEADROOM','frozen':raw['frozen'],'audit':audit,'constant_action_eval_means':arm_means,
      'dev_constant_action':constant,'eval_hindsight_best_constant':best_constant,
      'oracle_eval_mse':oracle,'independent_selection_eval_mse':selected,'oracle_without_growth_eval_mse':avg([c['oracle_no_grow_risk'] for c in cells]),
      'oracle_absolute_gain':oracle_gain,'oracle_relative_gain':oracle_gain/base,
      'independent_selection_absolute_gain':selected_gain,'independent_selection_relative_gain':selected_gain/base,
      'oracle_gain_vs_hindsight_best_constant':arm_means[best_constant]-oracle,
      'oracle_minus_independent_selection':oracle-selected,
      'blocks':block_summary,'states':states,'cells':cells,
      'gates':{'oracle_headroom':gate_oracle,'independent_selection':gate_selection,'structural_increment':gate_structure,'state_dependence':gate_state_dependence,
               'continue':gate_oracle and gate_selection and gate_structure and gate_state_dependence},'cost':cost}
    return result,rows

def main():
    run.controls(full=True);lock=open(HERE.parent/'TRAINING.lock','a+')
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:print('lock_busy; no analysis');return
    start=time.perf_counter()
    try:result,rows=analyze()
    finally:fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
    result['cost']['analysis_numerical_seconds']=time.perf_counter()-start
    result['analysis_sha256']=run.sha(__file__)
    (HERE/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    with open(HERE/'actions.csv','w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    wall=time.perf_counter()-start
    (HERE/'analysis_execution.json').write_text(json.dumps({'numerical_seconds':result['cost']['analysis_numerical_seconds'],'wall_including_serialization_seconds':wall},indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('constant_action_eval_means','oracle_eval_mse','independent_selection_eval_mse','oracle_without_growth_eval_mse','oracle_absolute_gain','oracle_relative_gain','independent_selection_absolute_gain','blocks','states','gates','audit','cost')},indent=2))

if __name__=='__main__':main()
