"""Independent R04 orchestration fault audit; all task data/review I/O replaced."""
import os
for name in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']: os.environ[name]='1'
import sys,json,pathlib,hashlib,signal,time,copy
sys.dont_write_bytecode=True
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'code'))
import study as s
import kernel as k
CONTROL=ROOT.parents[1]/'research/continuous_20261012'
assert not (CONTROL/'STOP.json').exists()
assert json.loads((CONTROL/'CONTROL.json').read_text())['mode']=='active'
DEST=ROOT/'review/guard_fixtures_v2'; DEST.mkdir(exist_ok=False)
original={name:getattr(s,name) for name in ['ROOT','data','reviewed','signature','TOTAL_CAP','write','stage_rows','choices']}
original_run=k.run; original_grad=k.legacy.gradients
rng=np.random.default_rng(20114999)
arrays=((rng.normal(0,.25,(129,36)),np.zeros(129,dtype=int)),(rng.normal(0,.25,(37,36)),np.full(37,5,dtype=int)),(rng.normal(0,.25,(31,36)),np.arange(31)%6))
s.data=lambda:arrays
s.reviewed=lambda:None
sig={'synthetic_fixture':'v1'}
s.signature=lambda:copy.deepcopy(sig)
records=[]; start=time.perf_counter(); gradients=0; failed_proxy=0

def fixture(name):
 s.ROOT=DEST/name;s.ROOT.mkdir();(s.ROOT/'results').mkdir();s.TOTAL_CAP=original['TOTAL_CAP']

def failure(call,typ=AssertionError,contains=''):
 try:call()
 except typ as exc:
  assert contains in str(exc),(contains,str(exc))
  return str(exc)
 else:raise AssertionError('Expected rejection did not happen')
 finally:signal.alarm(0)

def impossible(*args,**kwargs):raise AssertionError('Kernel called after rejected preflight')

try:
 # A: stage and total ceilings must reject before the numerical kernel.
 for kind in ['stage_budget','total_budget']:
  fixture(kind);k.run=impossible;c=s.config('fixed',.01,'constant');bound=s.trial_upper_bound(c)
  if kind=='total_budget':s.TOTAL_CAP=bound-1
  error=failure(lambda:s.execute('batch',[(c,20114990)],bound-1 if kind=='stage_budget' else bound+1),contains='reserve')
  reservation=s.read(s.ROOT/'results/batch/budget_reservations.json')
  assert len(reservation)==1 and reservation[0]['reserved_upper_work']==bound and not reservation[0]['affordable']
  assert not list((s.ROOT/'results/batch').glob('*_s*.npz')) and s.all_work()==0
  records.append({'check':kind,'passed':True,'kernel_calls':0,'reserved_bound':bound,'error':error})
 # B: failure during branch work preserves all live states and nonzero completed work.
 fixture('kernel_partial');k.run=original_run;c=s.config('screened',.01,'constant');calls=0
 def broken_grad(*args,**kwargs):
  global calls,gradients
  calls+=1
  if calls==11:raise RuntimeError('synthetic injected gradient failure')
  gradients+=1
  return original_grad(*args,**kwargs)
 k.legacy.gradients=broken_grad
 failure(lambda:s.execute('batch',[(c,20114990)],10**12),RuntimeError,'synthetic injected')
 k.legacy.gradients=original_grad
 path=s.ROOT/'results/batch'/('partial_'+s.ident(c,20114990)+'.json');p=s.read(path);part=p['partial']
 assert p['segment_work']==part['cost']['total_work']>0 and s.all_work()==p['segment_work'];failed_proxy+=p['segment_work']
 assert part['cost_lower_bound'] and part['failed_inflight_work_unknown'] and part['last_completed_checkpoint']==0
 assert part['live_candidates'] and part['inflight'] is not None and part['test_access'] is False
 with np.load(path.with_suffix('.npz')) as ar:
  assert int(ar['partial_current_step'])==6
  assert all('e0_'+g+'_w' in ar for g in ['p','m','v','age'])
  assert all('partial_current_'+g+'_w' in ar for g in ['p','m','v','age'])
  for candidate in part['live_candidates']:
   assert all(candidate['array_prefix']+g+'_w' in ar for g in ['p','m','v','age'])
 retry=failure(lambda:s.begin('batch',{'requests':[]}),contains='partial trial')
 # Main CLI failure record additionally blocks *other* stages.
 s.write(s.ROOT/'results/failure_fixture.json',{'stage':'batch','error':'synthetic injected gradient failure'})
 global_retry=failure(lambda:s.begin('unrelated_stage'),contains='prior failure')
 records.append({'check':'kernel_partial_and_retries','passed':True,'completed_gradient_calls':gradients,'recorded_work_lower_bound':p['segment_work'],'live_states_retained':len(part['live_candidates'])+1,'same_stage_retry':retry,'other_stage_retry':global_retry})
 # C: post-kernel serialization failure keeps returned state/checkpoints/cost.
 fixture('post_kernel_partial');c=s.config('fixed',.01,'constant');stem=s.ident(c,20114990)
 result=json.loads((ROOT/'review/synthetic_kernel/fixed_constant.json').read_text())
 with np.load(ROOT/'review/synthetic_kernel/fixed_constant.npz') as ar:cp={name:ar[name].copy() for name in ar.files}
 state=k.load_checkpoint(cp,result['selected_epoch'])
 k.run=lambda *a,**kw:(result,copy.deepcopy(state),copy.deepcopy(cp))
 def broken_write(path,value):
  if path.name==stem+'.json':raise OSError('synthetic record serialization failure')
  return original['write'](path,value)
 s.write=broken_write
 failure(lambda:s.execute('batch',[(c,20114990)],10**12),OSError,'synthetic record serialization')
 s.write=original['write'];p=s.read(s.ROOT/'results/batch'/('partial_'+stem+'.json'))
 assert p['segment_work']==result['cost']['total_work']+s.metric_work(state,31)>0
 assert p['partial']['failure_phase']=='post-kernel evaluation/serialization'
 with np.load(s.ROOT/'results/batch'/('partial_'+stem+'.npz')) as ar:
  assert 'partial_selected_age_w' in ar and 'e10_p_w' in ar
 records.append({'check':'post_kernel_serialization_preserves_work_and_state','passed':True,'fixture_reuses_previous_synthetic_result':True,'retained_work':p['segment_work']})
 # D: downstream stage reuse must validate original signature and all file hashes.
 fixture('stale_completion');dest,t=s.begin('batch');s.finish(dest,t,[]);s.validate_stage('batch')
 sig={'synthetic_fixture':'v2'}
 stale=failure(lambda:s.stage_rows('batch'),contains='original freeze signature differs')
 sig={'synthetic_fixture':'v1'};s.write(dest/'summary.json',[{'tampered':True}])
 mutated=failure(lambda:s.stage_rows('batch'),contains='completed artifacts changed')
 records.append({'check':'completed_stage_signature_and_hash_guards','passed':True,'stale_error':stale,'mutated_error':mutated})
 # E: even self-consistent hashes cannot excuse an incomplete requested cohort.
 fixture('incomplete_cohort');c=s.config('fixed',.01,'constant')
 dest,t=s.begin('batch',{'requests':[{'config':c,'seed':20114990}]});s.finish(dest,t,[])
 cohort=failure(lambda:s.stage_rows('batch'),contains='request cohort incomplete')
 records.append({'check':'completed_stage_cohort_guard','passed':True,'error':cohort})
 # F: known selector work is reserved before score-based choices.
 for name,selection,cost in [('dynamic_selector',s.select_dynamic,648),('fixed_selector',s.select_fixed,2880)]:
  fixture(name);s.TOTAL_CAP=cost-1
  s.stage_rows=lambda stage:[{'request':{'width':h}} for h in [8,12,16,24,32]] if stage=='tune_fixed' else []
  s.choices=impossible
  rejection=failure(selection,contains='cannot reserve selection')
  folder='select_dynamic' if name=='dynamic_selector' else 'select_fixed'
  reservation=s.read(s.ROOT/'results'/folder/'selection_reservation.json')
  assert reservation['reserved_work']==cost and reservation['affordable'] is False
  assert not (s.ROOT/'results'/folder/'selections.json').exists()
  records.append({'check':name+'_preflight','passed':True,'selection_choices':0,'reserved_work':cost,'error':rejection})
 s.stage_rows=original['stage_rows'];s.choices=original['choices']
 # G: freeze and evaluation must reject a prior root failure before any file unlock/test access.
 fixture('failure_blocks_freeze_evaluation')
 s.write(s.ROOT/'results/failure_fixture.json',{'error':'retained synthetic failure'})
 s.reviewed=original['reviewed']
 for name,fn in [('freeze',s.freeze),('evaluate',s.evaluate)]:
  rejection=failure(fn,contains='prior failure')
  assert not (s.ROOT/'EVALUATION_LOCK.json').exists() and not (s.ROOT/'results/evaluation').exists()
  records.append({'check':name+'_prior_failure_guard','passed':True,'error':rejection,'test_access':False})
 s.reviewed=lambda:None
 # F: current public-task 120-epoch bound dominates all eight generated 10-epoch executions.
 bounds=[]
 for row in json.loads((ROOT/'review/synthetic_kernel_audit.json').read_text())['rows']:
  bound=s.trial_upper_bound(s.config(row['arm'],.01,row['schedule']))
  assert bound>row['work']
  bounds.append({'arm':row['arm'],'schedule':row['schedule'],'actual_10_epoch_129fit_37gate_work':row['work'],'reserved_120_epoch_3102fit_662gate_671dev_work':bound})
 records.append({'check':'all_eight_normal_runs_below_upper_bound','passed':True,'comparison_is_not_proof_of_bound':True,'rows':bounds})
finally:
 signal.alarm(0)
 k.run=original_run;k.legacy.gradients=original_grad
 for name,value in original.items():setattr(s,name,value)
out={'study_sha256':hashlib.sha256((ROOT/'code/study.py').read_bytes()).hexdigest(),'kernel_sha256':hashlib.sha256((ROOT/'code/kernel.py').read_bytes()).hexdigest(),'data':'generated only; no real-task training or predictive test access','reviewed_hook':'replaced by no-op inside synthetic review fixtures only','checks':records,'actual_new_gradient_calls':gradients,'actual_failed_run_work_lower_bound':failed_proxy,'failed_inflight_work_unknown':True,'seconds':time.perf_counter()-start,'test_access':False}
(ROOT/'review/synthetic_guard_audit_v2.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
