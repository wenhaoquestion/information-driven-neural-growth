"""F18 one scoped fresh attempt; exact new component and reviewed runtime bindings."""
import hashlib,json,os,subprocess,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
from supervisor import execute,write
F=Path(__file__).resolve().parents[1];B=F.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
 return h.hexdigest()
def control():
 c=R/'research/continuous_20261012';x=read(c/'CONTROL.json')
 assert x['mode']=='active' and not any((c/n).exists() for n in ('STOP','STOP.json'))
 assert any(w['role']=='formal' and w['thread_id']=='01a162e0-859c-7f10-8c1f-79677b26caab' and w['task_id']=='R04-F18-CU4-ENVELOPE01' for w in x['workers'])
def strict_gate():
 x=read(F/'STRICT_AUDIT.json');assert x['passed']
 for d in x['sources']:assert sha(B/d['path'])==d['sha256']
 for d in x['evidence']:assert sha(F/d['path'])==d['sha256']
 before=read(F/'BEFORE.json')
 for d in before['lean_before']+before['source_bindings']:assert sha(R/d['path'])==d['sha256']
 originals={x['id']:x for x in read(F/'ORIGINAL_RECORDS.json')}
 selected=read(F/'FROZEN_COMPONENTS.json')['component_ids']
 assert 'F09-round4-CU4' in selected and set(selected)<={'F09-round4-CU4','F09-round4-CU3'}
 for name in selected:
  assert originals[name]['status']=='pending_formalization' and not originals[name]['original_component_relationship']['independent_original_completion_eligible']


def approved_gate(approved):
 mandatory={'source/driver.py','source/supervisor.py','RuntimeInspect.lean','ENVIRONMENT_POLICY.json','RUNTIME_BINDINGS.json','STRICT_AUDIT.json','ACTUAL_DECLARATIONS.json','PRE_VERIFICATION_CLAUSE_MAP.json','BEFORE.json','LAUNCH_SPEC.json','source/launch.sh','ADMISSION.json','bind_runtime.py','runs/root-runtime-binding/RECEIPT.json','runs/root-runtime-inspector/RECEIPT.json','runs/root-runtime-inspector/stdout.log','source/proof_notes.json','ORIGINAL_RECORDS.json','FROZEN_COMPONENTS.json','review/SOURCE_MODEL_BRIDGE.json','PRIOR_RUN_DISPOSITIONS.json'}
 assert mandatory<=set(approved),mandatory-set(approved)
 for p,h in approved.items():assert sha(F/p)==h,p
 x=read(F/'RUNTIME_BINDINGS.json')
 assert sha(F/x['inspector_output'])==x['inspector_output_sha256']
 assert sha(F/'runs/root-runtime-inspector/RECEIPT.json')==x['inspector_receipt_sha256']
 assert sha(F/'RuntimeInspect.lean')==x['inspector_source_sha256']
 assert sha(F/'NATIVE_PROVENANCE.json')==x['native_provenance_sha256']
 assert sha(F/'PYTHON_ROLE_ENVIRONMENT.json')==x['python_role_environment_sha256']
 strict_gate()
def guard(tag,approved):
 t=time.monotonic();errors=[];base=read(F/'RUNTIME_BINDINGS.json')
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
  inspector=read(F/base['inspector_output']);roots={}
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

def fresh():
 control();launch=read(F/'LAUNCH_SPEC.json')
 assert Path(sys.executable).resolve()==Path(launch['interpreter']).resolve() and sha(sys.executable)==launch['sha256']
 assert sys.argv==launch['argv'][1:] and str(Path.cwd())==launch['cwd']
 actual=dict(os.environ);native=launch['native_added_environment_allowed']
 assert all(actual.get(k)==v for k,v in launch['effective_environment'].items())
 assert all(k in launch['effective_environment'] or native.get(k)==v for k,v in actual.items())
 write(F/'LAUNCH_ACTUAL.json',{'interpreter':sys.executable,'argv':sys.argv,'environment':actual,'cwd':str(Path.cwd()),'matched_launch_spec':True})
 a=read(F/'FRESH_ADMISSION.json');assert a['task_id']=='R04-F18-CU4-ENVELOPE01' and a['genuine_new_unresolved_component']=='F09-round4-CU4' and a['independent_original_completion_credit']==0
 mandatory={'review/FINAL_FIDELITY.json','review/LAUNCH_REVIEW.json','PROPOSED_EXECUTION.json'}
 assert mandatory<=set(a['approved_hashes'])
 approved_gate(a['approved_hashes'])
 budget=read(F/'ADMISSION.json');assert sum(budget['allocations_charged_in_full_seconds'].values())<=1800 and budget['allocations_charged_in_full_seconds']['finalization']>=120
 review=read(F/'review/LAUNCH_REVIEW.json');assert review['passed']
 fidelity=read(F/'review/FINAL_FIDELITY.json');assert fidelity['full_component_pass']
 assert set(a['component_ids'])==set(read(F/'FROZEN_COMPONENTS.json')['component_ids'])
 assert all(fidelity['claims'][name]['full_component_pass'] for name in a['component_ids'])
 for p,h in review['approved_hashes'].items():assert sha(F/p)==h,p
 assert {'source/driver.py','source/supervisor.py','PROPOSED_EXECUTION.json'}<=set(review['approved_hashes'])
 assert sha(F/'source/supervisor.py')=='d0d3a9cb4880fdd3b42635889e3355823634f3f01cb156f02c943aa872ae96a8'
 assert not (F/'CLAIM.json').exists() and not (F/'runs/fresh01').exists()
 dispositions=read(F/'PRIOR_RUN_DISPOSITIONS.json');observed={}
 for d in [p for p in list((F/'runs').iterdir())+list((F/'source/author_runs').iterdir()) if p.is_dir()]:
  rp=d/'RECEIPT.json';assert rp.exists(),str(d)
  q=read(rp);key=str(rp.relative_to(F));observed[key]=sha(rp)
  assert key in dispositions['runs'] and dispositions['runs'][key]['receipt_sha256']==sha(rp)
  assert q['process_reaped'] and (q.get('elapsed_seconds_including_cleanup',q.get('elapsed_seconds'))<=q['cap_seconds'])
  assert q['group_absent'] and q.get('cleanup_known',True)
  if not q['success']:assert dispositions['runs'][key]['acknowledged_failure'] and dispositions['runs'][key]['failure_does_not_receive_proof_credit']
  if 'within_cap' in q:assert q['within_cap']
 assert set(observed)==set(dispositions['runs'])
 x=read(F/'PROPOSED_EXECUTION.json');p=read(F/'ENVIRONMENT_POLICY.json')
 assert x['command']==[p['pinned_binaries']['leanchecker'],'-v','--fresh','VerifyCenteredUtilityEnvelope']
 assert x['environment']==p['effective_environment'] and x['cwd']==p['runtime_cwd']
 assert x['cap_seconds']==900 and x['execution_timeout_seconds']==894
 guard('before_fresh',a['approved_hashes'])
 assert sum(p.stat().st_size for p in F.rglob('*') if p.is_file())+128*1024**2<256*1024**2
 control();write(F/'CLAIM.json',{'slot':'F18-fresh01','consumed':True,'retry_permitted':False,'admission_sha256':sha(F/'FRESH_ADMISSION.json')})
 d=execute(F/'runs/fresh01',x['command'],x['cwd'],x['environment'],control,x['cap_seconds'],x['execution_timeout_seconds'])
 if d['cleanup_known']:guard('after_fresh',a['approved_hashes'])
 ok=d['success'] and (F/'guards/after_fresh.json').exists() and read(F/'guards/after_fresh.json')['passed']
 write(F/'FRESH_RESULT.json',{'passed':ok,'receipt_sha256':sha(F/'runs/fresh01/RECEIPT.json'),'post_guard_sha256':sha(F/'guards/after_fresh.json') if (F/'guards/after_fresh.json').exists() else None,'retry_permitted':False,'independent_original_completion_credit':0})
 assert ok,'F18 single fresh failed; preserve and no retry'
if __name__=='__main__':
 t=time.monotonic()
 try:fresh()
 finally:write(F/('DRIVER_fresh_'+str(time.time_ns())+'.json'),{'elapsed_seconds':time.monotonic()-t,'includes_nested_commands':True})
