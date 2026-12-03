"""Independent arithmetic check for work, means, contrasts and amortization regimes."""
import json,pathlib
import numpy as np
from scipy.stats import t
ROOT=pathlib.Path(__file__).resolve().parents[1];OLD=ROOT.parent/'round2'
def read(p):return json.loads(p.read_text())
r=read(ROOT/'RESULTS.json');pilot=ROOT/'results/pilot';select=read(ROOT/'selections.json');new={z['stem']:z for z in read(pilot/'test_metrics.json')};groups={}
for a in read(pilot/'freeze.json')['requests']:groups.setdefault(a['label'],[]).append(new[a['stem']])
for arm in ['cached','screened','grow_only','fixed32']:
 groups[arm]=[]
 for z in read(OLD/'results/transfer_pilot/test_metrics.json'):
  if z['arm']!=arm:continue
  archived=read(OLD/'results/transfer_pilot'/(z['stem']+'.json'));z['work']+=archived['development_evaluation']['work'];z['learner_seconds']+=archived['development_evaluation']['seconds'];z['end_epoch']=60;groups[arm].append(z)
for g in groups.values():g.sort(key=lambda z:z['seed'])
def mean(label,key):return float(np.mean([z[key] for z in groups[label]]))
for label,rows in groups.items():
 for key in ['width','allocated_params','nonzero_params','work','learner_seconds','dense_forward_proxy_per_row','inference_seconds_full_test','end_epoch','ce','accuracy']:
  values=[z['test'][key] if key in ['ce','accuracy'] else z[key] for z in rows];res=r['groups'][label][key];m=float(np.mean(values));half=float(t.ppf(.975,7)*np.std(values,ddof=1)/np.sqrt(8))
  assert res['mean']==m and res['values']==values and np.allclose(res['ci95'],[m-half,m+half],rtol=0,atol=1e-15)
for label,base in [('scratch_cached','cached'),('scratch_screened','screened'),('scratch_grow_only','grow_only'),('fixed16','screened'),('grid_primary','screened'),('grid_secondary','screened')]:
 res=r['contrasts'][label+'_minus_'+base];diff=[x['test']['ce']-y['test']['ce'] for x,y in zip(groups[label],groups[base])]
 assert res['values']==diff
 for k in ['work','width','dense_forward_proxy_per_row','learner_seconds']:assert res[k+'_ratio']==mean(label,k)/mean(base,k)
 assert res['mean_within_ce_margin']==(res['mean']<=.005) and res['upper_below_ce_margin']==(res['ci95'][1]<.005)
 assert res['compact_size_pass']==(res['width_ratio']<=1.1 and res['dense_forward_proxy_per_row_ratio']<=1.1)
a=r['accounting'];tuning={}
for folder in ['transfer_development','transfer_development_extension']:
 for z in read(OLD/'results'/folder/'summary.json'):tuning[z['arm']]=tuning.get(z['arm'],0)+z['work']+z['development_evaluation']['work']
assert a['historical_pendigits_tuning_by_arm']==tuning and a['historical_all_56_tuning_work']==sum(tuning.values())
assert tuning['screened']==22309159085
add={(z['stage'],z['run']):z['development_evaluation_work'] for z in read(OLD/'development_eval_accounting_addendum.json')['runs']}
optical=sum(z['work']+add[('development',z['stem'])] for z in read(OLD/'results/development/summary.json'))
assert optical==a['screen_development_conservative_all_8_optical_trials']
selectionwork=select['scratch_tuning_selection_work'];perwidth={h:v['tuning_work']+selectionwork/6 for h,v in select['same_width'].items()}
assert a['width_conditional_tuning_including_selection']==perwidth and a['full_six_width_tuning_suite']==sum(perwidth.values())
grid=read(ROOT/'results/budget_search/completion.json')['executed_work'];assert a['budget_grid_cost']==grid
scenario_expected={}
for arm in ['cached','screened','grow_only']:
 fit=mean(arm,'work');sf=mean('scratch_'+arm,'work');method=optical if arm=='screened' else 0;widths=[z['width'] for z in groups[arm]]
 scenario_expected[arm]=(tuning[arm],method,0,fit)
 scenario_expected['discover_once_then_scratch_'+arm]=(tuning[arm]+float(np.mean([perwidth[str(h)] for h in widths])),method,fit,sf)
 scenario_expected['rediscover_then_scratch_'+arm]=(tuning[arm]+sum(perwidth[str(h)] for h in set(widths)),method,0,sf+fit)
scenario_expected['screened_task_only']=(tuning['screened'],0,0,mean('screened','work'))
scenario_expected['grid_primary']=(grid,0,0,mean('grid_primary','work'))
scenario_expected['fixed16']=(perwidth['16'],0,0,mean('fixed16','work'))
assert set(scenario_expected)==set(a['scenarios'])
for name,(search,method,discovery,fit) in scenario_expected.items():
 s=a['scenarios'][name];assert s['task_search_work']==search and s['historical_method_development_work']==method and s['once_discovery_work']==discovery and s['mean_fit_work']==fit
 for m in [1,10,100]:
  assert s['costs'][str(m)]['total']==search+method+discovery+m*fit
  assert s['costs'][str(m)]['per_model']==(search+method+discovery)/m+fit
stages={p.parent.name:read(p) for p in (ROOT/'results').glob('*/completion.json')};evaluation=read(pilot/'evaluation_timing.json')
execution=sum(s['executed_work'] for s in stages.values())+selectionwork+evaluation['work'];assert r['execution']['new_executed_work']==execution
assert r['execution']['new_training_and_selection_work']==execution-evaluation['work']
assert r['execution']['new_stage_wall_seconds']==sum(s['seconds'] for s in stages.values())
assert r['execution']['unique_pilot_models']==24 and r['execution']['pilot_aliases']==48
# Reconstruct task-only/sunk-method sensitivity without concealing historical actual cost.
task_only={}
for name,s in a['scenarios'].items():
 task_only[name]={str(m):{'total':s['task_search_work']+s['once_discovery_work']+m*s['mean_fit_work'],'per_model':(s['task_search_work']+s['once_discovery_work'])/m+s['mean_fit_work']} for m in [1,10,100]}
out={'all_report_means_intervals_ratios_reconstructed':True,'all_scenario_arithmetic_reconstructed':True,'new_metered_research_work':execution,'new_execution_segments':sum(s['executed_segments'] for s in stages.values()),'new_training_starts':128,'historical_tuning':tuning,'screen_method_development_work':optical,'task_only_scenarios_reconstructed':task_only,'raw_vs_harmonized_scratch_screened_work_ratio':{'harmonized_includes_old_external_development':r['primary_q1']['work_ratio'],'raw_training_only_denominator':read(ROOT/'review/evaluation_audit.json')['contrasts']['scratch_screened_minus_screened']['ratio_mean_standalone_fit_work']}}
(ROOT/'review/accounting_audit.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='task_only_scenarios_reconstructed'},indent=2))
