#!/usr/bin/env python3
"""Post-process frozen diagnostics; no fitting, test data, or threshold tuning."""
from pathlib import Path
import csv,json,hashlib
import numpy as np
import finite_refit_diagnostic as d

R=d.ROOT
rows=list(csv.DictReader((R/'results/finite_refit_rows.csv').open()))
for row in rows:
    for k in ('K','candidate','removed','width','declared_bound_work'):row[k]=int(row[k])
    for k in ('difference','competitive_threshold','interval_width','lower','upper','train_then_delete_difference','immediate_difference'):row[k]=float(row[k])
endpoint=[r for r in rows if r['K']==42]
prefix={(r['case'],r['candidate']):r for r in rows if r['K']==21}
for r in endpoint:r['one_epoch_difference']=prefix[r['case'],r['candidate']]['difference']
summary=json.loads((R/'results/finite_refit_summary.json').read_text())
# Supplemental forecasts were requested by the counterpart interface after the
# frozen primary run; label as descriptive, not an independent confirmation.
ranking=[]
for case in summary['cases']:
    rr=[r for r in endpoint if r['case']==case['case']]
    # Common continuation CE cancels from width-penalized score differences.
    full=sorted([r for r in rr if r['difference']<=.002],key=lambda r:(r['difference']-.001*r['removed'],-r['removed'],r['candidate']))
    winner=full[0] if full and full[0]['difference']-.001*full[0]['removed']<=0 else None
    early=sorted(rr,key=lambda r:(r['one_epoch_difference']-.001*r['removed'],-r['removed'],r['candidate']))
    ranking.append(dict(case=case['case'],full_winner=None if winner is None else winner['candidate'],
        midpoint_top_two=[r['candidate'] for r in early[:2]],
        final_winner_retained_q1=winner is None or winner in early[:1],
        final_winner_retained_q2=winner is None or winner in early[:2]))
false=[r for r in endpoint if r['train_then_delete_difference']>r['competitive_threshold'] and r['difference']<=r['competitive_threshold']]
smallest=min(false,key=lambda r:(r['removed'],r['width'],r['candidate']))
worst=max(false,key=lambda r:abs(r['train_then_delete_difference']-r['difference']))
post=dict(scope='Post-hoc descriptive supplement on the SAME 111 candidates; no new training or tuning.',
    one_epoch_forecast=d.summary_pred(endpoint,'one_epoch_difference'),delete_only_ranking=ranking,
    smallest_train_then_delete_false_rejection=smallest,largest_train_then_delete_false_rejection=worst,
    primary_rows_sha256=d.sha(R/'results/finite_refit_rows.csv'))
(R/'results/supplemental_diagnostics.json').write_text(json.dumps(post,indent=2)+'\n')
# Declared operation and memory-traffic audit of every scientific loop in the
# original diagnostic. This supplements (does not replace) its kernel ledger.
# All scalar ops including transcendental functions count as one; copies use
# the reference learner's conservative copy/allocation units. Python dispatch,
# hashing, serialization and disk I/O are represented by measured wall time,
# not converted to FLOPs. This is a cost MODEL, not a hardware-operation trace.
a=d.a
nfit=2672;ngate=571
cost=[]
for c in summary['cases']:
    path=d.EXPERIMENT/'results/development'/(c['case']+'.npz')
    s=d.load_state(path);rr=[r for r in endpoint if r['case']==c['case']]
    deleted=[a.remove(s,json.loads(r['removed_indices'])) for r in rr]
    work={
        'common_continuation_training':c['continuation_work'],
        'all_candidate_training':c['candidates_refit_work'],
        'fit_ranking_forward_and_base':(a.width(s)+1)*a.forward_work(s,nfit),
        'fit_ranking_contribution_ce_and_means':a.width(s)*(d.proxy_cached_work(s,nfit,1)+2*nfit),
        'all_five_checkpoint_gate_forwards':5*(a.forward_work(s,ngate)+sum(a.forward_work(t,ngate) for t in deleted)),
        'additional_checkpoint_ce_arithmetic':5*(1+len(rr))*6*ngate*len(s['p']['c']),
        'all_five_bounds':sum(r['declared_bound_work'] for r in rows if r['case']==c['case']),
        'cached_endpoint_proxy_including_forward':c['cached_proxy_work_including_shared_forward'],
        'load_state_array_copies':8*a.state_bytes(s)//8,
        'continuation_six_deepcopies':6*a.copy_work(s,s),
        'candidate_remove_deepcopy_resize':sum(a.copy_work(s,t) for t in deleted),
        'candidate_six_deepcopies':6*sum(a.copy_work(t,t) for t in deleted),
        'array_invariant_containment_and_summary_operations':sum(5*(20*a.params(t)+30*ngate) for t in deleted),
        'minibatch_permutation_and_index_materialization':4*nfit,
        'candidate_ordering_comparison_upper_proxy':a.width(s)**2,
    }
    copybytes=7*a.state_bytes(s)+sum(a.state_bytes(s)+6*a.state_bytes(t)+2*(a.state_bytes(t)-4*t['p']['c'].nbytes) for t in deleted)
    # The final term is a modeled copied-byte count for boolean-index allocation
    # then .copy(), including ids/born conservatively twice. Not peak memory.
    visits={'continuation_fit':2*nfit,'candidate_fit':len(rr)*2*nfit,
        'ranking_fit':(a.width(s)+1)*nfit,
        'checkpoint_gate':5*(1+len(rr))*ngate,
        'bound_gate':5*len(rr)*ngate,'proxy_gate_shared':ngate,'proxy_gate_scoring':len(rr)*ngate}
    cost.append(dict(case=c['case'],declared_work=work,total_declared_work=sum(work.values()),
        example_visits_by_use=visits,modeled_array_copy_bytes=copybytes,
        timing_note='Original training timers also include checkpoint copies/evaluations; bound and proxy timers are kernels only. Do not form end-to-end speedup ratios.'))
audit=dict(scope='Complete scientific-work categories for original diagnostic under a declared cost model; no production speedup measurement.',
    cases=cost,total_declared_work=sum(c['total_declared_work'] for c in cost),
    original_total_wall_seconds=summary['elapsed_seconds'],original_peak_rss_bytes=summary['peak_rss_bytes'],
    nonconverted_overhead='Python dispatch, hashing, CSV/JSON serialization, disk I/O and plotting are not scalar-operation counts; original elapsed time includes original-run overhead. This postprocessor has separate overhead.',
    comparability='Inherited train/forward formulas and conservative new bound/copy formulas are declared work proxies, not literal hardware FLOPs.',
    source_script_sha256=d.sha(R/'code/finite_refit_diagnostic.py'),supplement_script_sha256=d.sha(Path(__file__)))
(R/'results/cost_audit.json').write_text(json.dumps(audit,indent=2)+'\n')
print(json.dumps(post,indent=2))
print('Complete diagnostic declared work:',audit['total_declared_work'])
