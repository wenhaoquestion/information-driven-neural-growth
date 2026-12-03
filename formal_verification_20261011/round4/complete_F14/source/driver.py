"""F14 recovery: retain F13 immutable bindings; one independently admitted new attempt."""
import argparse,hashlib,json,os,subprocess,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
from supervisor import execute,snapshot,write
F=Path(__file__).resolve().parents[1]; B=F.parents[1];R=B.parent;W=F.parent/'complete_F13'
read=lambda p:json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
 return h.hexdigest()
def control():
 c=R/'research/continuous_20261012';d=read(c/'CONTROL.json')
 assert d['mode']=='active' and not any((c/n).exists() for n in ['STOP','STOP.json'])
 assert any(x['role']=='formal' and x['thread_id']=='01a162e0-859c-7f10-8c1f-79677b26caab' for x in d['workers'])
def strict_gate():
 a=read(W/'STRICT_AUDIT.json');assert a['passed']
 for x in a['sources']:assert sha(B/x['path'])==x['sha256']
 for x in a['evidence']:assert sha(W/x['path'])==x['sha256']
 before=read(W/'BEFORE.json')
 for x in before['lean_before']:assert sha(R/x['path'])==x['sha256']
 for x in before['source_bindings']:assert sha(R/x['path'])==x['sha256']

def prior_receipt_gate(review):
 acknowledged=review['acknowledged_compile_failures'];observed={}
 for d in (W/'runs').iterdir():
  assert (d/'RECEIPT.json').exists(),('Missing terminal receipt',str(d))
  x=read(d/'RECEIPT.json')
  assert x['process_reaped'] and x['group_absent'],('Unknown cleanup',str(d))
  if 'cleanup_known' in x:assert x['cleanup_known'] and x['within_cap']
  else:assert x['elapsed_seconds']<=x['cap_seconds']
  if not x['success']:
   assert x.get('owner') in ('selector','ce','root','semantic')
   assert x.get('reason') in (None,'timeout')
   observed[d.name]=sha(d/'RECEIPT.json')
 assert observed==acknowledged,(observed,acknowledged)
 assert not list(W.glob('FAILURE_*.json')),'Unknown driver failure; no fresh admitted'

def approved_gate(approved):
 mandatory={'replay_driver.py','bind_runtime.py','ENVIRONMENT_POLICY.json','RUNTIME_BINDINGS.json','BEFORE.json',
   'RuntimeInspect.lean','runs/runtime-inspector/stdout.log','runs/runtime-inspector/RECEIPT.json',
   'runs/runtime-binding/RECEIPT.json','STRICT_AUDIT.json','ACTUAL_DECLARATIONS.json',
   'review/FINAL_FIDELITY.json','review/LAUNCH_INFRA_REVIEW.json','PYTHON_LAUNCH.json'}
 assert mandatory<=set(approved),mandatory-set(approved)
 for p,h in approved.items():assert sha(W/p)==h,p
 base=read(W/'RUNTIME_BINDINGS.json')
 assert sha(W/base['inspector_output'])==base['inspector_output_sha256']
 assert sha(W/'runs/runtime-inspector/RECEIPT.json')==base['inspector_receipt_sha256']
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
 write(F/'guards'/f'{tag}.json',x);print(json.dumps({'guard':tag,'passed':not errors,'seconds':x['elapsed_seconds']}),flush=True)
 assert not errors,errors


def immutable_checkpoint():
 m=W/'STOP05_PARTIAL/MANIFEST.json'
 assert sha(m)=='166a21efa845a7ee220682dce3a048e66a56b7d248de622d566de475eaaa2c13'
 files=read(m)['files']
 for x in files:assert sha(m.parent/x['path'])==x['sha256'],x['path']
 return len(files)
def reconcile():
 rows=snapshot();old=read(W/'STOP05_PROCESS_CLOSURE.json')['groups'];out=[]
 for g in old:
  candidates=[r for r in rows if r['pid']==g['pid'] or r['pgid']==g['pgid']]
  # A current matching numeric PID is NOT the old identity. No signals here.
  out.append({**g,'current_candidates':candidates,'old_identity_absent':not candidates,'signals_sent':0})
 assert all(x['old_identity_absent'] for x in out),'Numeric PID collision requires manual start-time reconciliation; never signal it'
 x={'all_old_identities_absent':True,'groups':out,'F13_exit_status':'unknown_preserved','signals_sent':0,'frozen_files_verified':immutable_checkpoint()}
 return x

def prepare():
 control();x=reconcile();write(F/'RECOVERY_PREFLIGHT.json',x)
 approved=read(W/'review/LAUNCH_REVIEW.json')['approved_hashes'];guard('recovery_preparation',approved)
 policy=read(W/'ENVIRONMENT_POLICY.json')
 write(F/'PROPOSED_EXECUTION.json',{'command':[policy['pinned_binaries']['leanchecker'],'-v','--fresh','VerifySelectorGauge'],'cwd':policy['runtime_cwd'],'environment':policy['effective_environment'],'cap_seconds':900,'execution_timeout_seconds':894,'maximum_attempts':1,'old_binding_path':str(W/'RUNTIME_BINDINGS.json'),'old_binding_sha256':sha(W/'RUNTIME_BINDINGS.json'),'preparation_guard_sha256':sha(F/'guards/recovery_preparation.json'),'supervisor_sha256':sha(F/'source/supervisor.py'),'driver_sha256':sha(__file__),'frozen_manifest_sha256':sha(W/'STOP05_PARTIAL/MANIFEST.json'),'same_pinned_kernel':True})

def fresh():
 control();launch=read(F/'LAUNCH_SPEC.json')
 assert Path(sys.executable).resolve()==Path(launch['interpreter']).resolve() and sha(Path(sys.executable))==launch['sha256']
 actual=dict(os.environ);native=launch['native_added_environment_allowed']
 assert all(actual.get(k)==v for k,v in launch['effective_environment'].items())
 assert all(k in launch['effective_environment'] or native.get(k)==v for k,v in actual.items())
 write(F/'LAUNCH_ACTUAL.json',{'interpreter':sys.executable,'argv':sys.argv,'environment':actual,'cwd':str(Path.cwd()),'matched_launch_spec':True})
 a=read(F/'FRESH_ADMISSION.json'); assert a['task_id']=='R04-F14-DG3-RECOVERY01'
 mandatory={'source/driver.py','source/supervisor.py','PROPOSED_EXECUTION.json','RECOVERY_PREFLIGHT.json','review/DG3_FIDELITY.json','review/SUPERVISOR_REVIEW.json','BUDGET.json','LAUNCH_SPEC.json','source/launch.sh'}
 assert mandatory<=set(a['approved_hashes'])
 budget=read(F/'BUDGET.json');assert sum(budget['allocations_charged_in_full_seconds'].values())<=1800
 assert budget['allocations_charged_in_full_seconds']['fresh']==900 and budget['allocations_charged_in_full_seconds']['finalization']>=120
 for rel,h in a['approved_hashes'].items():assert sha(F/rel)==h,rel
 assert read(F/'review/DG3_FIDELITY.json')['full_original_pass']
 review=read(F/'review/SUPERVISOR_REVIEW.json');assert review['passed']
 for rel,h in review['approved_hashes'].items():assert sha(F/rel)==h,rel
 assert {'source/driver.py','source/supervisor.py','PROPOSED_EXECUTION.json'}<=set(review['approved_hashes'])
 assert not (F/'CLAIM.json').exists() and not (F/'runs/fresh01').exists()
 x=read(F/'PROPOSED_EXECUTION.json');approved=read(W/'review/LAUNCH_REVIEW.json')['approved_hashes']
 reconcile();guard('before_fresh',approved)
 assert sha(F/'source/supervisor.py')==x['supervisor_sha256'] and sha(__file__)==x['driver_sha256']
 assert sum(p.stat().st_size for p in F.rglob('*') if p.is_file())+128*1024**2<256*1024**2
 control();write(F/'CLAIM.json',{'slot':'F14-fresh01','consumed':True,'retry_permitted':False,'admission_sha256':sha(F/'FRESH_ADMISSION.json')})
 d=execute(F/'runs/fresh01',x['command'],x['cwd'],x['environment'],control,x['cap_seconds'],x['execution_timeout_seconds'])
 if d['cleanup_known']:guard('after_fresh',approved)
 ok=d['success'] and (F/'guards/after_fresh.json').exists() and read(F/'guards/after_fresh.json')['passed']
 write(F/'FRESH_RESULT.json',{'passed':ok,'receipt_sha256':sha(F/'runs/fresh01/RECEIPT.json'),'post_guard_sha256':sha(F/'guards/after_fresh.json') if (F/'guards/after_fresh.json').exists() else None,'prior_F13_exit_unknown':True,'retry_permitted':False})
 assert ok,'F14 single attempt failed; preserve and do not retry'
if __name__=='__main__':
 t=time.monotonic()
 mode=sys.argv[1]
 try:{'prepare':prepare,'fresh':fresh}[mode]()
 finally:write(F/('DRIVER_'+mode+'_'+str(time.time_ns())+'.json'),{'elapsed_seconds':time.monotonic()-t,'mode':mode,'includes_nested_commands':True})
