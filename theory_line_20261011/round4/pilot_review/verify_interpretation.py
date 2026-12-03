"""R04-T02: bounded seed-summary and locked-selection interpretation audit.
No numerical learner/analyzer imports, predictions or official test-file access.
"""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
import json,hashlib,math,time,shutil
from pathlib import Path
from datetime import datetime,timezone
from statistics import mean,stdev
from scipy.stats import t
ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[2]
EXP=PROJECT/'experiment_line_20261011/round4'
RUN=PROJECT/'research/continuous_20261012'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert read(RUN/'CONTROL.json')['mode']=='active' and not (RUN/'STOP.json').exists()
tic=time.perf_counter()
lock=read(EXP/'EVALUATION_LOCK.json');assert sha(EXP/'EVALUATION_LOCK.json')=='fc01843f455a6b345603c95d64b98f82f2a94446de244609a4f47945fc16e776'
assert sha(EXP/'PROTOCOL.md')==lock['signature']['protocol_sha256']
assert sha(EXP/'code/analyze.py')==lock['signature']['sources']['experiment_line_20261011/round4/code/analyze.py']
assert read(EXP/'results/evaluation/completion.json')['lock_sha256']==sha(EXP/'EVALUATION_LOCK.json')
sources=['EVALUATION_LOCK.json','PROTOCOL.md','REPORT.md','code/analyze.py','code/kernel.py','results/analysis/summary.json','results/analysis/scenarios.json','results/analysis/seed_records.json','results/analysis/seed_metrics.csv','results/analysis/completion.json','results/evaluation/metrics.json','results/evaluation/completion.json','results/select_dynamic/selections.json','results/select_fixed/selections.json','results/pilot_dynamic/freeze.json','results/pilot_fixed/freeze.json','results/tune_conditional/freeze.json']
source_hashes={name:sha(EXP/name) for name in sources}
for name in sources:
 if name in lock['files']:assert sha(EXP/name)==lock['files'][name]
snap=ROOT/'sources';snap.mkdir(exist_ok=False)
for name in sources:
 p=snap/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(EXP/name,p)
summary=read(EXP/'results/analysis/summary.json');rows=read(EXP/'results/analysis/seed_records.json');evalrows={r['stem']:r for r in read(EXP/'results/evaluation/metrics.json')}
labels=['screened','cached','grow_only','scratch_same_width','fixed16','grid_compact','grid_best'];seeds=list(range(20114200,20114208))
bylabel={label:sorted([r for r in rows if label in r['labels']],key=lambda r:r['seed']) for label in labels}
for label,rs in bylabel.items():assert [r['seed'] for r in rs]==seeds
for r in rows:
 e=evalrows[r['stem']];assert r['fit_work']==e['fit_work'];assert r['width']==e['width'];assert r['model_sha256']==e['model_sha256']
 for k in ['ce','accuracy']:assert math.isclose(r['probability'][k],e['test'][k],abs_tol=1e-12)
 assert r['params']==43*r['width']+6
for a,b in zip(bylabel['scratch_same_width'],bylabel['screened']):assert a['width']==b['width'] and a['params']==b['params']
alpha=read(EXP/'results/pilot_fixed/freeze.json')['metadata']['aliases']
for item in alpha:assert item['label'] in next(r['labels'] for r in rows if r['stem']==item['stem'])
assert len(alpha)==32 and len({a['stem'] for a in alpha})==22
critical=float(t.ppf(.975,7))
def interval(vals):
 m=mean(vals);s=stdev(vals);se=s/math.sqrt(len(vals));return {'values':vals,'mean':m,'sd':s,'se':se,'lower':m-critical*se,'upper':m+critical*se,'n':len(vals),'df':7,'critical':critical}
def compare(a,b):
 rs,ss=bylabel[a],bylabel[b]
 return {'ce':interval([r['probability']['ce']-s['probability']['ce'] for r,s in zip(rs,ss)]),'accuracy':interval([r['probability']['accuracy']-s['probability']['accuracy'] for r,s in zip(rs,ss)]),'work_ratio':mean(r['fit_work'] for r in rs)/mean(s['fit_work'] for s in ss)}
primary=compare('scratch_same_width','screened');secondary={name:compare('screened',name) for name in labels if name not in ['screened','scratch_same_width']}
for q,saved in [(primary,summary['primary'])]+[(v,summary['secondary']['screened_minus_'+k]) for k,v in secondary.items()]:
 for endpoint in ['ce','accuracy']:
  for field in ['mean','sd','se','lower','upper']:assert math.isclose(q[endpoint][field],saved[endpoint][field],abs_tol=1e-12)
 assert math.isclose(q['work_ratio'],saved['work_ratio_of_means'],abs_tol=1e-12)
D=mean(r['fit_work'] for r in bylabel['screened']);S=mean(r['fit_work'] for r in bylabel['scratch_same_width']);threshold=1.15*S
assert summary['complete_failure_free_primary_cohort'] and not summary['failures']
gates={'scratch_quality':primary['ce']['upper']<=.005,'scratch_work':S/D<=.85,'dynamic_quality':primary['ce']['lower']>.005,'dynamic_work':D/S<=1.15}
assert gates=={'scratch_quality':False,'scratch_work':True,'dynamic_quality':False,'dynamic_work':False}
means={label:{'fit_work':mean(r['fit_work'] for r in rs),'width':mean(r['width'] for r in rs),'params':mean(r['params'] for r in rs),'gate_calls':mean(r['gate_calls'] for r in rs),'dense_forward':mean(r['dense_forward_work_per_row'] for r in rs)} for label,rs in bylabel.items()}
result={'task_id':'R04-T02','status':'passed','created_at_utc':datetime.now(timezone.utc).isoformat(),'source_hashes':source_hashes,'script_sha256':sha(Path(__file__)),'primary':primary,'secondary':secondary,'frozen_success_gate_checks':gates,'means':means,'deterministic_observed_cost_barrier':{'screened_mean':D,'scratch_mean':S,'screened_allowed_at_observed_scratch_cost':threshold,'required_absolute_saving':D-threshold,'required_fraction_of_screened':1-threshold/D,'screened_vs_scratch_ratio':D/S},'narrow_secondary_reference':{'screened_cached_ce_upper_below_005':secondary['cached']['ce']['upper']<=.005,'screened_cached_reduction':1-secondary['cached']['work_ratio'],'status':'descriptive prespecified secondary reference only; not multiplicity-adjusted confirmatory success'},'identity':{'labelled_records':sum(len(v) for v in bylabel.values()),'checkpoint_paths':len(rows),'fixed_aliases':len(alpha),'distinct_fixed_requests':len({a['stem'] for a in alpha})},'scope':'Seed aggregates reconstructed from saved seed/evaluator metadata, not a full prediction/weight audit. No official test read or evaluator/model invocation.','compute_seconds':time.perf_counter()-tic,'training_calls':0,'official_test_reads':0,'other_overhead':'Source reading, orchestration and human-style reasoning not fully metered.'}
p=ROOT/'INTERPRETATION_CALCULATIONS.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':'passed','gates':gates,'primary_ce':primary['ce'],'cost_barrier':result['deterministic_observed_cost_barrier'],'seconds':result['compute_seconds'],'snapshot_bytes':sum(p.stat().st_size for p in snap.rglob('*') if p.is_file())},indent=2))
