"""One scoped F10 fresh attempt, using the accepted ENV03 owned-process executor."""
import argparse,hashlib,importlib.util,json,math,subprocess,time,traceback
from pathlib import Path
W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
 return h.hexdigest()
def write(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2)+'\n')
def control():
 c=R/'research/continuous_20261012';assert read(c/'CONTROL.json')['mode']=='active'
 assert not any((c/n).exists() for n in ('STOP','STOP.json'))
def charges():
 # Full agent allocations also cover their unwrapped read/edit/review commands.
 n=330+330+30+50+30
 for p in (W/'runs').glob('*/RECEIPT.json'):
  x=read(p)
  if x.get('owner') in ('geometry','model','semantic','review'):continue
  n+=x.get('elapsed_seconds',x.get('elapsed_seconds_including_cleanup',0))
 n+=sum(read(p)['elapsed_seconds'] for p in (W/'guards').glob('*.json'))
 n+=sum(read(p)['uncovered_overhead_seconds'] for p in W.glob('DRIVER_*.json'))
 return n
old_runner=B/'round4/replay_F08/env_recovery03/runner.py'
assert sha(old_runner)=='70775006e24ae72a58a074b4cf4b30d0090dadad243ba61cb95674bc4fc2bcf2'
spec=importlib.util.spec_from_file_location('accepted_env03_executor',old_runner)
executor=importlib.util.module_from_spec(spec);spec.loader.exec_module(executor)
executor.E=W;executor.W=W;executor.B=B;executor.R=R

def strict_gate():
 a=read(W/'STRICT_AUDIT.json');assert a['passed']
 for x in a['sources']:assert sha(B/x['path'])==x['sha256']
 for x in a['evidence']:assert sha(W/x['path'])==x['sha256']
 before=read(W/'BEFORE.json')
 for x in before['lean_before']:assert sha(R/x['path'])==x['sha256']

def prior_receipt_gate(review):
 acknowledged=set(review['acknowledged_compile_failures'])
 recovery=read(W/'METADATA_RECOVERY.json')
 recovery2=read(W/'METADATA_RECOVERY02.json')
 old=recovery['failed_run'];assert sha(W/old['path'])==old['sha256']
 old2=recovery2['failed_run'];assert sha(W/old2['path'])==old2['sha256']
 assert read(W/'runs'/recovery['successful_recovery_run_required']/'RECEIPT.json')['success']
 assert read(W/'runs'/recovery2['successful_recovery_run_required']/'RECEIPT.json')['success']
 observed=set()
 for d in (W/'runs').iterdir():
  assert (d/'RECEIPT.json').exists(),('Missing terminal receipt',str(d))
  x=read(d/'RECEIPT.json')
  assert x['process_reaped'] and x['group_absent'],('Unknown cleanup',str(d))
  if 'cleanup_known' in x:assert x['cleanup_known'] and x['within_cap']
  else:assert x['elapsed_seconds']<=x['cap_seconds']
  if not x['success']:
   if str((d/'RECEIPT.json').relative_to(W))==old['path']:
    assert x['termination']=='execution_timeout' and x['cleanup_known']
    continue
   if str((d/'RECEIPT.json').relative_to(W))==old2['path']:
    assert x['returncode']==1 and x['cleanup_known'] and x['role']=='changed_scope_runtime_binding'
    continue
   assert x.get('owner') in ('geometry','model','root') and x.get('reason') is None
   observed.add(d.name)
 assert observed==acknowledged,(observed,acknowledged)
 expected={x['path']:x['sha256'] for x in recovery['failure_records']+recovery2['failure_records']}
 assert {p.name for p in W.glob('FAILURE_*.json')}==set(expected),'Unknown driver failure; no fresh admitted'
 for p,h in expected.items():assert sha(W/p)==h

def approved_gate(approved):
 mandatory={'replay_driver.py','bind_runtime.py','ENVIRONMENT_POLICY.json','RUNTIME_BINDINGS.json',
   'RuntimeInspect.lean','runs/runtime-inspector02/stdout.log','runs/runtime-inspector02/RECEIPT.json',
   'runs/runtime-binding02/RECEIPT.json','STRICT_AUDIT.json','ACTUAL_DECLARATIONS.json',
   'review/FINAL_FIDELITY.json','review/LAUNCH_INFRA_REVIEW.json','METADATA_RECOVERY.json','METADATA_RECOVERY02.json'}
 assert mandatory<=set(approved),mandatory-set(approved)
 for p,h in approved.items():assert sha(W/p)==h,p
 base=read(W/'RUNTIME_BINDINGS.json')
 assert sha(W/base['inspector_output'])==base['inspector_output_sha256']
 assert sha(W/'runs/runtime-inspector02/RECEIPT.json')==base['inspector_receipt_sha256']
 assert sha(W/'RuntimeInspect.lean')==base['inspector_source_sha256']
 assert sha(W/'NATIVE_PROVENANCE.json')==base['native_provenance_sha256']
 assert sha(W/'PYTHON_ROLE_ENVIRONMENT.json')==base['python_role_environment_sha256']
 strict_gate()

def guard(tag,approved):
 t=time.monotonic();errors=[];base=read(W/'RUNTIME_BINDINGS.json')
 try:
  control();approved_gate(approved)
  for x in base['identities']:
   p=Path(x['path']);s=p.stat()
   assert (s.st_size,s.st_mtime_ns,sha(p))==(x['bytes'],x['mtime_ns'],x['sha256']),str(p)
  for p in base['absent_paths']:assert not Path(p).exists(),p
  paths=[Path(p) if Path(p).is_absolute() else Path(base['runtime_cwd'])/p for p in base['search_path']]
  for x in base['targets']:
   target=x['target'];suffix=Path(*target.split('.'));found=set()
   for root in paths:
    if (root/suffix.with_suffix('.olean')).is_file():found.add(target)
    if (root/suffix).is_dir():
     for p in (root/suffix).rglob('*.olean'):
      owner=next((q.resolve() for q in paths if p.resolve().is_relative_to(q.resolve())),None)
      if owner is not None:found.add('.'.join(p.resolve().relative_to(owner).with_suffix('').parts))
   assert found=={target},(target,found)
  inspector=read(W/base['inspector_output']);roots={}
  for m in inspector['imported_modules']:
   name=m['module'];pkg=name.split('.')[0]
   if pkg not in roots:roots[pkg]=next((p for p in paths if (p/pkg).is_dir() or (p/(pkg+'.olean')).exists()),None)
   assert roots[pkg] is not None and (roots[pkg]/Path(*name.split('.')).with_suffix('.olean')).resolve()==Path(m['resolved']).resolve(),name
  for d in base['pinned_dependency_repositories']:
   repo=B/'lean/.lake/packages'/d['name']
   head=subprocess.run(['git','-C',str(repo),'rev-parse','HEAD'],capture_output=True,text=True,check=True,timeout=5,env=base['environment'],cwd=base['runtime_cwd']).stdout.strip()
   clean=subprocess.run(['git','-C',str(repo),'status','--porcelain','--untracked-files=no'],capture_output=True,text=True,check=True,timeout=5,env=base['environment'],cwd=base['runtime_cwd']).stdout.strip()
   assert head==d['pinned_revision'] and not clean,d['name']
  approved_gate(approved);control()
 except BaseException as e:errors.append(repr(e))
 x={'tag':tag,'passed':not errors,'elapsed_seconds':time.monotonic()-t,'errors':errors,'bound_files':len(base['identities']),'absence_paths':len(base['absent_paths']),'approved_hashes':approved}
 write(W/'guards'/f'{tag}.json',x);print(json.dumps({'guard':tag,'passed':not errors,'seconds':x['elapsed_seconds']}),flush=True)
 assert not errors,errors

def prepare():
 control();strict_gate();assert charges()+190+120<1800
 recovery=read(W/'METADATA_RECOVERY.json')
 assert not list((W/'runs').glob('fresh*'))
 assert sha(W/'RuntimeInspect.lean')==recovery['inspector_source_sha256']
 assert sha(W/recovery['failed_run']['path'])==recovery['failed_run']['sha256']
 assert read(W/recovery['failed_run']['path'])['cleanup_known']
 for x in recovery['failure_records']:assert sha(W/x['path'])==x['sha256']
 policy=read(B/'round4/replay_F08/env_recovery03/ENVIRONMENT_POLICY.json')
 assert read(W/'ENVIRONMENT_POLICY.json')==policy
 lean=policy['pinned_binaries']['lean']
 d=executor.execute('runtime-inspector02',[lean,'--run',str(W/'RuntimeInspect.lean')],72,75,'changed_scope_runtime_metadata_recovery')
 assert d['success']

def bind_recovery():
 control();strict_gate();assert charges()+105+150<1800
 r=read(W/'METADATA_RECOVERY02.json')
 assert sha(W/'runs/runtime-inspector02/RECEIPT.json')==r['reused_inspector_receipt_sha256']
 assert sha(W/'runs/runtime-inspector02/stdout.log')==r['reused_inspector_output_sha256']
 assert read(W/'runs/runtime-inspector02/RECEIPT.json')['success']
 assert sha(Path(r['python_interpreter']))==r['python_interpreter_sha256']
 assert sha(W/r['failed_run']['path'])==r['failed_run']['sha256']
 assert read(W/r['failed_run']['path'])['cleanup_known']
 d=executor.execute('runtime-binding02',[r['python_interpreter'],str(W/'bind_runtime.py')],100,105,'changed_scope_runtime_binding_recovery')
 assert d['success']

def fresh():
 control();strict_gate();assert not list((W/'runs').glob('fresh*'))
 review=read(W/'review/LAUNCH_REVIEW.json');assert review['launch_clearance']
 approved=review['approved_hashes']
 prior_receipt_gate(review);approved_gate(approved)
 fidelity=read(W/'review/FINAL_FIDELITY.json');assert fidelity['full_original_pass']
 guard('before_fresh',approved)
 cap=min(900,math.floor(1800-charges()-150));assert cap>=120,'Insufficient fresh budget; retain partial'
 assert sum(p.stat().st_size for p in W.rglob('*') if p.is_file())+128*1024**2<256*1024**2
 write(W/'FRESH_ADMISSION.json',{'one_attempt_only':True,'scope':'VerifyOrientationWitness actual import closure','charged_before':charges(),'cap_seconds':cap,'reserved_after_seconds':150,'post_guard_reserve_seconds':30,'finalization_reserve_seconds':120,'storage_forecast_scope':'Task logical bytes plus128MiB for canonical overwrites/bundles/logs/finalization; final census separately charges allocation,not an APFS physical-volume certificate','maximum_threads':2,'normal_diagnostics':0,'approved_hashes':approved,'accepted_executor_sha256':sha(old_runner),'driver_sha256':sha(Path(__file__)),'kernel':'same pinned Lean kernel, not a separate implementation'})
 policy=read(W/'ENVIRONMENT_POLICY.json')
 def immediate_gate():
  approved_gate(approved);control()
 d=executor.execute('fresh01',[policy['pinned_binaries']['leanchecker'],'-v','--fresh','VerifyOrientationWitness'],cap-5,cap,'fresh',immediate_gate)
 d.update(target='VerifyOrientationWitness',runtime_bindings_sha256=sha(W/'RUNTIME_BINDINGS.json'),fidelity_sha256=sha(W/'review/FINAL_FIDELITY.json'),driver_sha256=sha(Path(__file__)))
 if d['cleanup_known']:
  guard('after_fresh',approved);d['identity_after_passed']=True
 write(W/'runs/fresh01/RECEIPT.json',d)
 assert d['success'] and d['identity_after_passed'],'One fresh attempt failed; no retry'

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','bind_recovery','fresh']);a=p.parse_args()
 t=time.monotonic();before=charges();error=None
 try:{'prepare':prepare,'bind_recovery':bind_recovery,'fresh':fresh}[a.mode]()
 except BaseException as e:
  error=repr(e);write(W/f'FAILURE_{time.time_ns()}.json',{'mode':a.mode,'error':error,'traceback':traceback.format_exc(),'fresh_retry_permitted':False if a.mode=='fresh' else None});raise
 finally:
  elapsed=time.monotonic()-t;nested=charges()-before
  write(W/f'DRIVER_{time.time_ns()}.json',{'mode':a.mode,'elapsed_seconds':elapsed,'nested_already_charged_seconds':nested,'uncovered_overhead_seconds':max(0,elapsed-nested),'error':error})
