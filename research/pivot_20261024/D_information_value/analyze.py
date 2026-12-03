#!/usr/bin/env python3
"""Read-only numerical checks of saved endpoints; writes a compact analysis."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[k]='1'
import fcntl
import hashlib
import json
import time
from pathlib import Path
import numpy as np
import run

here=Path(__file__).resolve().parent
run.check_control()
lock=open(here.parent/'TRAINING.lock','a+')
try:
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
except BlockingIOError:
    print('lock_busy; no computation'); raise SystemExit(75)
started=time.perf_counter()
try:
    raw=json.loads((here/'pilot_v1/results.json').read_text())
    groups=raw['groups']; archive=np.load(here/'pilot_v1/snapshots.npz',allow_pickle=False)
    max_endpoint_error=0.; n_endpoints=0
    for group in groups:
        run.check_control()
        name=group['group']; prefix=name.rsplit('_s',1)[0]
        x=archive[prefix+'_eval_x']; y=archive[prefix+'_eval_y']
        for suffix,expected in [('noop',group['noop_loss'])]+[(f'action{j}',v) for j,v in enumerate(group['action_losses'])]:
            p={k:archive[name+'_'+suffix+'_final_'+k] for k in ('w','b','v','c')}
            f=np.tanh(x.dot(p['w'])+p['b']).dot(p['v'])+p['c']
            observed=float(np.dot(f-y,f-y)/(2*len(y)))
            max_endpoint_error=max(max_endpoint_error,abs(observed-expected)); n_endpoints+=1
    sensitivity={}
    for scale in ('0.25','4.0'):
        base=[g['sensitivity']['scale']['1.0'] for g in groups]
        transformed=[g['sensitivity']['scale'][scale] for g in groups]
        sensitivity[scale]={
          'fixed_entropy_selection_changes':sum(int(np.argmin(a['fixed_entropy']))!=int(np.argmin(b['fixed_entropy'])) for a,b in zip(base,transformed)),
          'fixed_entropy_mean_rank_correlation':float(np.mean([run.spearman(a['fixed_entropy'],b['fixed_entropy']) for a,b in zip(base,transformed)])),
          'fixed_label_mi_selection_changes':sum(int(np.argmin(a['fixed_label_mi']))!=int(np.argmin(b['fixed_label_mi'])) for a,b in zip(base,transformed)),
          'max_function_error':max(b['function_error'] for b in transformed),
          'max_invariant_score_error':max(abs(x-y) for a,b in zip(base,transformed) for key in ('standardized_entropy','quantile_label_mi','quantile_residual_mi') for x,y in zip(a[key],b[key]))}
    resolution={}
    for bins in ('4','16'):
        resolution[bins]={key:sum(int(np.argmin(g['sensitivity']['resolution'][bins][key]))!=int(np.argmin(g['sensitivity']['resolution']['8'][key])) for g in groups)
                          for key in ('fixed_entropy','quantile_label_mi','quantile_residual_mi')}
    summary=raw['summary']; ev=summary['evaluation']; rep=summary['evaluation_by_replicate']
    evgroups=[g for g in groups if g['replicate']>=4]
    improvements={r:rep[r]['baseline_ridge']['normalized_regret']-rep[r]['hybrid_invariant']['normalized_regret'] for r in rep}
    avg_improvement=ev['baseline_ridge']['normalized_regret']-ev['hybrid_invariant']['normalized_regret']
    utility_difference=ev['hybrid_invariant']['utility']-ev['baseline_ridge']['utility']
    continue_gate=avg_improvement>=.02 and sum(v>0 for v in improvements.values())>=3 and utility_difference>=0
    report={
      'endpoint_check':{'endpoints':n_endpoints,'max_loss_error':max_endpoint_error},
      'source_hash_matches':hashlib.sha256((here/'run.py').read_bytes()).hexdigest()==raw['metadata']['code_sha256'],
      'protocol_hash_matches':hashlib.sha256((here/'protocol.md').read_bytes()).hexdigest()==raw['metadata']['protocol_sha256'],
      'scale_sensitivity_all_48_groups':sensitivity,
      'resolution_selection_changes_all_48_groups':resolution,
      'quantile_entropy_range_bits':[min(v for g in groups for v in g['sensitivity']['quantile_entropy']),max(v for g in groups for v in g['sensitivity']['quantile_entropy'])],
      'evaluation_hybrid_improvement_by_replicate':improvements,
      'evaluation_hybrid_mean_normalized_regret_improvement':avg_improvement,
      'evaluation_hybrid_mean_utility_difference':utility_difference,
      'continuation_gate_passed':continue_gate,
      'evaluation_selected_positive_count':{name:sum(g['measures'][name]['utility']>0 for g in evgroups) for name in ev},
      'evaluation_selection_same_baseline_vs_hybrid':sum(g['measures']['baseline_ridge']['chosen']==g['measures']['hybrid_invariant']['chosen'] for g in evgroups),
      'total_pretrain_updates':24*160,'total_branch_updates':48*9*40,
      'evaluation_mean_oracle_gain':float(np.mean([max(g['utility']) for g in evgroups])),
      'analysis_numerical_seconds':time.perf_counter()-started}
    assert max_endpoint_error<1e-12 and report['source_hash_matches'] and report['protocol_hash_matches']
finally:
    archive.close()
    fcntl.flock(lock,fcntl.LOCK_UN); lock.close()
(here/'pilot_v1/analysis.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
