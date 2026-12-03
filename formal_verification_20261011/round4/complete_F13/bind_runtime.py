"""F13 runtime binding: ENV03 allowlist, actual serialized closure, exact file identities."""
import datetime,hashlib,json,os,subprocess,time
from pathlib import Path
W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(4*1024**2),b''):h.update(chunk)
 return h.hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
policy=read(W/'ENVIRONMENT_POLICY.json');requested=policy['effective_environment'];observed=dict(os.environ)
missing=sorted(set(requested)-set(observed));changed=sorted(k for k in requested if observed.get(k)!=requested[k]);extras=sorted(set(observed)-set(requested))
assert not missing and not changed and set(extras)<={'__CF_USER_TEXT_ENCODING'},(missing,changed,extras)
assert '__CF_USER_TEXT_ENCODING' not in observed or observed['__CF_USER_TEXT_ENCODING']=='0x1F5:0x0:0x0'
assert not any(k.startswith(('DYLD_','LD_')) for k in observed)
write(W/'PYTHON_ROLE_ENVIRONMENT.json',{'requested':requested,'observed':observed,'extra_keys':extras,'allowed_role_exception':'Only __CF_USER_TEXT_ENCODING=0x1F5:0x0:0x0 in Python; never forwarded to checker','no_loader_keys':True})
raw=W/'runs/runtime-inspector/stdout.log';d=read(raw);receipt=read(raw.parent/'RECEIPT.json');assert receipt['success']
assert receipt['command']==[policy['pinned_binaries']['lean'],'--run',str(W/'RuntimeInspect.lean')]
assert receipt['environment']==requested and receipt['cwd']==policy['runtime_cwd']
assert receipt['normal_exit_zero'] and receipt['process_reaped'] and receipt['group_absent'] and receipt['within_cap']
assert d['cwd']==policy['runtime_cwd'];assert d['sysroot']==requested['LEAN_SYSROOT']
for k,v in requested.items():assert d['environment'][k]==v,(k,d['environment'][k],v)
for k in policy['probe_absent_names']:assert d['environment'][k] is None,k
targets=['Project.GaugeWitnessBasic','Project.RawNormWitness','Project.SixClassWitnessCE','Project.SelectorGaugeCounterexample','VerifySelectorGauge']
assert [x['target'] for x in d['targets']]==targets
for x in d['targets']:
 assert x['matched_names']==[x['target']]
 assert Path(x['resolved']).resolve()==(B/'lean/.lake/build/lib/lean'/Path(*x['target'].split('.')).with_suffix('.olean')).resolve()
mods={m['module']:m for m in d['imported_modules']};assert len(mods)==len(d['imported_modules'])
assert all(n in mods for m in mods.values() for n in m['imports'])
ids={};absent=[]
def bind(p,kind):
 p=p.resolve();k=str(p)
 if k not in ids:
  s=p.stat();ids[k]={'path':k,'sha256':sha(p),'bytes':s.st_size,'mtime_ns':s.st_mtime_ns,'kinds':[kind]}
 elif kind not in ids[k]['kinds']:ids[k]['kinds'].append(kind)
for m in mods.values():
 p=Path(m['resolved']);bind(p,'resolved_main')
 for ext,flag in [('.server','server_exists'),('.private','private_exists'),('ir.sig','ir_sig_exists'),('ir','ir_exists')]:
  q=Path(str(p)+ext) if ext.startswith('.') else p.with_suffix('.'+ext)
  assert q.is_file()==m[flag],str(q)
  if m[flag]:bind(q,'serialized_or_ir_part')
  else:absent.append(str(q.resolve()))
 if m['isModule']:assert m['server_exists'] and m['private_exists']
 if m['module'].startswith('Project.') or m['module']=='VerifySelectorGauge':
  bind(B/'lean'/Path(*m['module'].split('.')).with_suffix('.lean'),'project_source')
for x in d['targets']:
 for p in x['default_target_read_parts']:bind(Path(p),'default_target_read_part')
for p in policy['pinned_binaries'].values():bind(Path(p),'resolved_executable')
for p in (Path(requested['LEAN_SYSROOT'])/'lib/lean').glob('*.dylib'):bind(p,'pinned_native_runtime_library')
for n in ('lean-toolchain','lakefile.toml','lake-manifest.json'):bind(B/'lean'/n,'project_config')
for n in ('RuntimeInspect.lean','DECLARATIONS.json','ACTUAL_DECLARATIONS.json','STRICT_AUDIT.json','PRE_VERIFICATION_CLAUSE_MAP.json'):
 bind(W/n,'changed_scope_evidence')
deps=[]
for p in read(B/'lean/lake-manifest.json')['packages']:
 repo=B/'lean/.lake/packages'/p['name']
 commands=[['git','-C',str(repo),'rev-parse','HEAD'],['git','-C',str(repo),'status','--porcelain','--untracked-files=no']]
 outs=[subprocess.run(c,capture_output=True,text=True,check=True,timeout=5,env=requested,cwd=policy['runtime_cwd']).stdout for c in commands]
 assert outs[0].strip()==p['rev'] and not outs[1].strip()
 deps.append({'name':p['name'],'pinned_revision':p['rev'],'commands':commands,'outputs':outs})
native=[]
for x in ids.values():
 if set(x['kinds']).intersection({'resolved_executable','pinned_native_runtime_library'}):
  c=['/usr/bin/otool','-L',x['path']];q=subprocess.run(c,capture_output=True,text=True,check=True,timeout=5,env=requested,cwd=policy['runtime_cwd'])
  native.append({'path':x['path'],'sha256':x['sha256'],'command':c,'stdout':q.stdout,'stderr':q.stderr,'returncode':q.returncode})
write(W/'NATIVE_PROVENANCE.json',{'files':native,'scope':'Static Mach-O load-command strings and pinned file identities, not an exhaustive runtime-loaded image or dyld shared-cache certificate','prior_LD_effect_claimed':False})
write(W/'RUNTIME_BINDINGS.json',{'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'runtime_cwd':d['cwd'],'search_path':d['search_path'],'environment':requested,'targets':d['targets'],'inspector_source_sha256':sha(W/'RuntimeInspect.lean'),'inspector_output':str(raw.relative_to(W)),'inspector_output_sha256':sha(raw),'inspector_receipt_sha256':sha(raw.parent/'RECEIPT.json'),'serialized_imported_modules':len(mods),'serialized_project_modules':sum(n.startswith('Project.') or n=='VerifySelectorGauge' for n in mods),'identities':list(ids.values()),'absent_paths':sorted(set(absent)),'pinned_dependency_repositories':deps,'native_provenance_sha256':sha(W/'NATIVE_PROVENANCE.json'),'python_role_environment_sha256':sha(W/'PYTHON_ROLE_ENVIRONMENT.json'),'binding_method':'ENV03 exact child map and actual Lean runtime resolution/imported ModuleData; no dependency rebuild or old package copy','fresh_attempts':0})
print(json.dumps({'modules':len(mods),'bound_files':len(ids),'absences':len(set(absent)),'bindings_sha256':sha(W/'RUNTIME_BINDINGS.json')}))
