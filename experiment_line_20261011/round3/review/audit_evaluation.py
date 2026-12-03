"""After parent evaluation only: independent saved-model official-test reconstruction."""
import os
for k in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import hashlib,json,pathlib
import numpy as np
from scipy import stats
ROOT=pathlib.Path(__file__).resolve().parents[1];OLD=ROOT.parent/'round2';PILOT=ROOT/'results/pilot'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def metrics(path,x,y):
 with np.load(path) as f:
  z=np.tanh(x@f['p_w']+f['p_b'])@f['p_v']+f['p_c'];v=z-z.max(1,keepdims=True)
  return {'ce':float((np.log(np.exp(v).sum(1))-v[np.arange(len(y)),y]).mean()),'accuracy':float(np.mean(z.argmax(1)==y))}
def ci(values):
 values=np.asarray(values);m=float(values.mean());se=float(values.std(ddof=1)/np.sqrt(len(values)));t=float(stats.t.ppf(.975,len(values)-1))
 return {'mean':m,'descriptive_paired_t95':[m-t*se,m+t*se],'per_seed':values.tolist()}
assert (PILOT/'test_metrics.json').exists(),'Do not run before parent evaluator completes'
lock=read(PILOT/'evaluation_lock.json')
for p,h in lock['files'].items():assert sha(PILOT/p)==h
for p,h in lock['sources'].items():assert sha(pathlib.Path(p))==h
assert sha(ROOT/'selections.json')==lock['selections_sha256'] and sha(ROOT/'PROTOCOL.md')==lock['protocol_sha256']
raw=np.loadtxt(OLD/'data_provenance/pendigits.tes',delimiter=',');x=raw[:,:-1]/100;y=raw[:,-1].astype(int)
rows=read(PILOT/'test_metrics.json');error=0
for r in rows:
 m=metrics(PILOT/(r['stem']+'.npz'),x,y)
 for k,v in m.items():error=max(error,abs(v-r['test'][k]));assert v==r['test'][k]
 rj=read(PILOT/(r['stem']+'.json'));assert r['work']==rj['cost']['total_work'] and r['learner_seconds']==rj['cumulative_learner_seconds']
 h=r['width'];assert r['allocated_params']==27*h+10 and r['dense_forward_proxy_per_row']==57*h+50
# Reconstruct each reused dynamic reference from archived arrays, independent of stored test metrics.
oldrows=read(OLD/'results/transfer_pilot/test_metrics.json');references={a:{} for a in ['cached','screened','grow_only']}
for r in oldrows:
 if r['arm'] not in references:continue
 m=metrics(OLD/'results/transfer_pilot'/(r['stem']+'.npz'),x,y)
 assert m==r['test'];references[r['arm']][r['seed']]=r
by_stem={r['stem']:r for r in rows};aliases=read(PILOT/'freeze.json')['requests'];groups={}
for alias in aliases:groups.setdefault(alias['label'],{})[alias['seed']]=by_stem[alias['stem']]
contrasts={}
for label,group in groups.items():
 arm=label.removeprefix('scratch_') if label.startswith('scratch_') else 'screened'
 diff=[];sizes=[];fitwork=[];discovery_plus=[];accuracies=[]
 for seed in range(20112200,20112208):
  r=group[seed];d=references[arm][seed];diff.append(r['test']['ce']-d['test']['ce']);sizes.append(r['width']/d['width']);fitwork.append(r['work']/d['work']);discovery_plus.append(r['work']+d['work']);accuracies.append(r['test']['accuracy']-d['test']['accuracy'])
  if label.startswith('scratch_'):assert r['width']==d['width'] and r['allocated_params']==d['allocated_params'] and r['dense_forward_proxy_per_row']==d['dense_forward_proxy_per_row']
 contrasts[label+'_minus_'+arm]={'ce':ci(diff),'accuracy':ci(accuracies),'mean_width_ratio_individual':float(np.mean(sizes)),
  'ratio_mean_width':float(np.mean([r['width'] for r in group.values()])/np.mean([r['width'] for r in references[arm].values()])),
  'ratio_mean_standalone_fit_work':float(np.mean([r['work'] for r in group.values()])/np.mean([r['work'] for r in references[arm].values()])),
  'mean_discovery_plus_fit_work_excluding_tuning_and_development':float(np.mean(discovery_plus))}
assert all(groups['grid_primary'][seed]['stem']==groups['grid_secondary'][seed]['stem'] for seed in groups['grid_primary'])
evalcost=sum(32*(57*r['width']+50)*len(y)+43*len(y) for r in rows)
assert read(PILOT/'evaluation_timing.json')['work']==evalcost
out={'new_models':len(rows),'dynamic_reference_models':sum(map(len,references.values())),'metric_max_abs_error':error,'official_test_rows':len(y),'test_exposed_before_round3':True,'contrasts':contrasts,'evaluation_work':evalcost,'models_locked_before_parent_evaluation':True}
(ROOT/'review/evaluation_audit.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
