"""Preserve concrete training-side failures; no fitting or threshold selection."""
from pathlib import Path
import json,csv,hashlib
import numpy as np
R=Path(__file__).resolve().parents[1];D=R/'results'
s=json.loads((D/'diagnostic_summary.json').read_text())
rows=list(csv.DictReader((D/'allocation_events.csv').open()))
first=json.loads((D/'first_execution/diagnostic_summary.json').read_text())
for old,new in zip(first['summary'],s['summary']):
 for k in ('task','method','epsilon','events','refitted','discarded','missed_winners','regret_violations','candidate_enclosure_failures','example_enclosure_failures'):
  assert old[k]==new[k],(k,old[k],new[k])
 assert abs(old['max_local_regret']-new['max_local_regret'])<1e-12
witness=None;negative_upper=0;total_examples=0
for path in sorted((D/'replayed_states').glob('*.npz')):
 with np.load(path) as f:
  ids=sorted(int(k.split('_')[0][9:]) for k in f.files if k.endswith('_paired_curvature_pred'))
  for i in ids:
   name=f'candidate{i}_';pred=f[name+'paired_curvature_pred'];lo=f[name+'paired_curvature_lower'];hi=f[name+'paired_curvature_upper'];actual=f[name+'final_loss']
   negative_upper+=int((hi<0).sum());total_examples+=len(actual)
   bad=np.flatnonzero((actual<lo-1e-9)|(actual>hi+1e-9))
   if witness is None and len(bad):
    n=int(bad[0]);M=21 if path.name.startswith('optical') else 41;h1=M//2;h2=M-h1
    d0=float(f[name+'initial_loss'][n]-f['candidate0_initial_loss'][n]);dh=float(f[name+'half_loss'][n]-f['candidate0_half_loss'][n]);dm=float(f[name+'mid_loss'][n]-f['candidate0_mid_loss'][n]);df=float(actual[n]-f['candidate0_final_loss'][n])
    v1=(dh-d0)/h1;v2=(dm-dh)/h2;chat=2*abs(v2-v1)/M;r=M*(M+h2)*chat/2
    witness=dict(state_file=str(path.relative_to(R)),candidate_order=i,structure_row_index=n,T=M,K=M,h1=h1,h2=h2,
      paired_loss_at_0=d0,paired_loss_at_h1=dh,paired_loss_at_T=dm,paired_loss_at_T_plus_K=df,
      prefix_curvature_estimate=chat,paired_endpoint_prediction=dm+M*v2,proposed_remainder_radius=r,
      actual_remainder=abs(df-(dm+M*v2)),candidate_loss=float(actual[n]),interval_lower=float(lo[n]),interval_upper=float(hi[n]),
      implication='Endpoint violation disproves the required simultaneous curvature-bound hypothesis for this candidate/example. It is not a failure of the conditional theorem.')
miss=[]
for task in ('optical','pendigits'):
 rr=[r for r in rows if r['task']==task and r['method']=='paired_secant_point' and float(r['epsilon'])==0 and r['missed_winner']=='True']
 worst=max(rr,key=lambda r:float(r['local_regret']))
 miss.append({k:worst[k] for k in ('task','seed','event','winner','selected','local_regret','evaluated_orders','discarded_orders','drop_reasons')})
# Scientific work categories for this diagnostic, not deployed savings.
original_production=sum(r['original_production_work'] for r in s['runs'])
original_shadows=sum(r['original_shadow_work'] for r in s['runs'])
capture=sum(r['extra_capture_work'] for r in s['runs'])
cs=list(csv.DictReader((D/'candidate_diagnostics.csv').open()))
groups={}
for c in cs:groups.setdefault((c['task'],c['seed'],c['event'],c['order']),{})[c['method']]=int(c['diagnostic_work'])
# One replay surrogate serves universal+oracle intervals and point output.
# Curvature's half-gate forward was already charged in capture_work; charge
# arithmetic-only remainder/forecast instead of repeating that forward.
proxy_and_bounds=sum(v['coupled_point']+2*(v['coupled_universal']-v['coupled_point']) for v in groups.values())
curvature_arithmetic=sum(45*(571 if key[0]=='optical' else 1120) for key in groups)
policy_and_summary=sum(100*int(c['N']) for c in cs)+sum(80*(571 if r['task']=='optical' else 1120)*(int(r['candidates'])+1) for r in rows)
cost=dict(original_production_replay=original_production,original_shadow_replay=original_shadows,observational_copies_and_loss_evaluations=capture,
          surrogate_and_two_bound_routes=proxy_and_bounds,curvature_arithmetic=curvature_arithmetic,policy_and_summary_proxy=policy_and_summary)
report=dict(curvature_counterexample=witness,negative_upper_examples=negative_upper,total_structural_candidate_examples=total_examples,
 worst_secant_point_misses=miss,first_execution_scientific_counts_preserved=True,
 numerical_revision='First anchor now executes the original raw gradient so its Adam step is identical; residuals use actually applied clipped gradients. Added shared trace accounting. No formula, menu or threshold tuning.',
 research_cost_model=cost,total_research_declared_work=sum(cost.values()),final_run_wall_seconds=s['elapsed_seconds'],first_run_wall_seconds=first['elapsed_seconds'],
 combined_two_run_wall_seconds=s['elapsed_seconds']+first['elapsed_seconds'],peak_rss_bytes=s['peak_rss_bytes'],
 cost_limits='Declared conservative arithmetic proxies, not hardware FLOPs. Retained candidate refits restart at midpoint, so the paid anchor is not reused. Python, compressed snapshots and I/O appear in elapsed time. Oracle residuals require the full shadows and cannot provide operational savings.')
(D/'failure_witnesses_and_cost.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
