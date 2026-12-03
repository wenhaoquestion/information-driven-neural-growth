"""Synthetic durable-intent audit. Does not execute models or load task data."""
import sys,pathlib,json,hashlib,signal,time,copy
sys.dont_write_bytecode=True
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'code'))
import study as s
import numpy as np
assert not (s.CONTROL/'STOP.json').exists() and s.read(s.CONTROL/'CONTROL.json')['mode']=='active'
DEST=ROOT/'review/crash_residue_fixtures';DEST.mkdir(exist_ok=False)
old={name:getattr(s,name) for name in ['ROOT','data','reviewed','begin','signature']}
old_run=s.k.run;old_load=np.loadtxt;old_sync=s.os.fsync;old_replace=s.os.replace
c=s.config('fixed',.01,'constant');seed=20114990;stem=s.ident(c,seed);records=[];calls={'model':0,'decode':0};tic=time.perf_counter()
def model(*a,**kw):
 calls['model']+=1;raise RuntimeError('Forbidden model call in residue test')
def decode(*a,**kw):
 calls['decode']+=1;raise RuntimeError('Forbidden data decode in residue test')
s.k.run=model;np.loadtxt=decode;s.data=lambda:None

def fixture(name):
 s.ROOT=DEST/name;s.ROOT.mkdir();(s.ROOT/'results').mkdir();d=s.ROOT/'results'/'interrupted';d.mkdir();return d

def rejection(fn,contains=None):
 try:fn()
 except (AssertionError,KeyError,ValueError,FileNotFoundError) as exc:
  if contains is not None:assert contains in str(exc),(contains,str(exc))
  return {'type':type(exc).__name__,'message':str(exc)}
 else:raise AssertionError('Expected refusal')
 finally:signal.alarm(0)

def intent(d):
 value={'stem':stem,'request':c,'seed':seed,'inflight_work_status':'unknown until verified terminal receipt','reserved_upper_work':1000,'actual_stage_work_before':0,'actual_total_work_before':0,'stage_cap':10000,'total_cap':10000,'affordable':True}
 s.write(d/'budget_reservations.json',[value]);return value

def receipt(d):
 for name in [stem+'.npz',stem+'_checkpoints.npz']:
  np.savez_compressed(d/name,synthetic=np.array([1,2,3]));s.sync_file(d/name)
 value={'stem':stem,'request':c,'seed':seed,'segment_work':500,'state_file_sha256':s.sha(d/(stem+'.npz')),'checkpoint_file_sha256':s.sha(d/(stem+'_checkpoints.npz'))}
 s.write(d/(stem+'.json'),value);return value

try:
 d=fixture('bare_affordable_trial_intent');intent(d)
 assert not list((s.ROOT/'results').glob('failure_*.json')) and not list((s.ROOT/'results').glob('*/partial_*.json'))
 operations=[('same_stage_begin',lambda:s.begin('interrupted')),('same_stage_execute',lambda:s.execute('interrupted',[(c,seed)],10000)),('other_stage_begin',lambda:s.begin('other')),('other_stage_execute',lambda:s.execute('other',[(c,seed)],10000)),('freeze',s.freeze),('evaluate',s.evaluate)]
 for name,fn in operations:records.append({'check':name,'rejection':rejection(fn,'unresolved affordable intent')})
 assert not (s.ROOT/'EVALUATION_LOCK.json').exists() and not (s.ROOT/'results/evaluation').exists()
 # Explicitly exercise execute's pre-new-trial check even if begin is bypassed by a synthetic harness.
 target=s.ROOT/'results/other';target.mkdir();s.begin=lambda *a,**kw:(target,time.perf_counter())
 records.append({'check':'before_new_trial_after_begin','rejection':rejection(lambda:s.execute('other',[(c,seed)],10000),'unresolved affordable intent')});s.begin=old['begin']
 # A valid success receipt resolves only its own matching intent.
 d=fixture('successful_terminal_receipt');intent(d);good=receipt(d);s.require_resolved_work()
 records.append({'check':'matching_synced_terminal_receipt_resolves_own_intent','passed':True})
 d2=s.ROOT/'results/another';d2.mkdir();intent(d2)
 records.append({'check':'one_success_does_not_resolve_another_intent','rejection':rejection(s.require_resolved_work,'unresolved affordable intent')})
 # Corrupted, malformed or mismatched receipt does not resolve prior work.
 changes={'stem':lambda v:v.update(stem='wrong'),'request':lambda v:v.update(request=s.config('fixed',.03,'constant')),'seed':lambda v:v.update(seed=seed+1),'model_hash':lambda v:v.update(state_file_sha256='0'*64),'checkpoint_hash':lambda v:v.update(checkpoint_file_sha256='0'*64),'zero_work':lambda v:v.update(segment_work=0),'over_reserved_work':lambda v:v.update(segment_work=1001),'missing_field':lambda v:v.pop('checkpoint_file_sha256')}
 for name,change in changes.items():
  d=fixture('bad_receipt_'+name);intent(d);value=receipt(d);change(value);s.write(d/(stem+'.json'),value)
  records.append({'check':'bad_receipt_'+name,'rejection':rejection(s.require_resolved_work)})
 d=fixture('malformed_json_receipt');intent(d);(d/(stem+'.json')).write_text('{')
 records.append({'check':'malformed_json_receipt','rejection':rejection(s.require_resolved_work)})
 # Partials must be globally blocking even without a top-level caught-failure record.
 d=fixture('orphan_partial');s.write(d/('partial_'+stem+'.json'),{'segment_work':1})
 for name,fn in [('other_stage',lambda:s.begin('other')),('freeze',s.freeze),('evaluate',s.evaluate)]:records.append({'check':'orphan_partial_'+name,'rejection':rejection(fn,'retained partial work')})
 # The analogous non-training selection intent blocks until its own durable completion.
 d=fixture('interrupted_selector');s.reserve_selection(d,648)
 for name,fn in [('same_stage',lambda:s.begin('interrupted')),('other_stage',lambda:s.begin('other')),('freeze',s.freeze),('evaluate',s.evaluate)]:records.append({'check':'selection_residue_'+name,'rejection':rejection(fn,'unresolved selection intent')})
 s.write(d/'selections.json',{'synthetic':True});s.finish(d,time.perf_counter(),[],selection_work=648);s.require_resolved_work()
 records.append({'check':'synced_selection_completion_resolves_own_intent','passed':True})
 complete=s.read(d/'completion.json');complete['selection_work']=647;s.write(d/'completion.json',complete)
 records.append({'check':'wrong_selection_charge','rejection':rejection(s.require_resolved_work,'selection receipt does not match intent')})
 complete['selection_work']=648;s.write(d/'completion.json',complete);s.write(d/'selections.json',{'mutated':True})
 records.append({'check':'changed_selection_artifact','rejection':rejection(s.require_resolved_work,'selection terminal artifacts invalid')})
 # Observe atomic write ordering while allowing the real filesystem calls to execute.
 d=fixture('durable_json_order');events=[]
 def trace_sync(fd):events.append('fsync');return old_sync(fd)
 def trace_replace(a,b):events.append('replace');return old_replace(a,b)
 s.os.fsync=trace_sync;s.os.replace=trace_replace;s.write(d/'atomic.json',{'complete':True});s.os.fsync=old_sync;s.os.replace=old_replace
 assert events==['fsync','replace','fsync'] and s.read(d/'atomic.json')=={'complete':True}
 assert not list(d.glob('.*.tmp'))
 records.append({'check':'atomic_json_file_fsync_replace_directory_fsync_order','passed':True,'events':events})
 assert calls=={'model':0,'decode':0}
finally:
 signal.alarm(0);s.k.run=old_run;np.loadtxt=old_load;s.os.fsync=old_sync;s.os.replace=old_replace
 for name,value in old.items():setattr(s,name,value)
result={'study_sha256':s.sha(ROOT/'code/study.py'),'kernel_sha256':s.sha(ROOT/'code/kernel.py'),'test_predictive_access':False,'real_data_access':False,'model_calls':calls['model'],'data_decode_calls':calls['decode'],'checks':records,'status':'passed','seconds':time.perf_counter()-tic,'scope':'Synthetic crash residues and actual durable filesystem writes; no operating-system crash/power-loss was injected. Unknown interrupted numerical work is blocked, not counted as zero.'}
(ROOT/'review/crash_residue_audit.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
