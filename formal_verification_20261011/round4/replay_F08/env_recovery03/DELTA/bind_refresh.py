"""Compare refreshed actual metadata to immutable prior closure, rehash unchanged files once."""
import datetime,hashlib,json,os,subprocess,time
from pathlib import Path
E=Path(__file__).resolve().parent;W=E.parent;B=W.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text())
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
    return h.hexdigest()
admission=read(E/'ADMISSION.json');reuse=admission['reused_inspector']
for name in ['output','receipt','source']:assert sha(R/reuse[name])==reuse[name+'_sha256']
for ref in admission['preserved_references']:assert sha(R/ref['path'])==ref['sha256']
old=read(W/'RUNTIME_BINDINGS.json');policy=read(E/'ENVIRONMENT_POLICY.json');raw=R/reuse['output'];fresh=read(raw)
assert sha(W/'RUNTIME_BINDINGS.json')==admission['original_runtime_bindings_sha256']
requested=policy['effective_environment'];observed=dict(os.environ)
missing=sorted(set(requested)-set(observed));changed=sorted(k for k in requested if k in observed and observed[k]!=requested[k]);extras=sorted(set(observed)-set(requested))
assert not missing and not changed and set(extras)<={'__CF_USER_TEXT_ENCODING'}, {'missing_requested_keys':missing,'changed_requested_keys':changed,'extra_keys':extras}
assert not any(k.startswith(('DYLD_','LD_')) for k in requested)
assert not any(k.startswith(('DYLD_','LD_')) for k in os.environ)
inspector_receipt=read(R/reuse['receipt'])
assert inspector_receipt['success'] and inspector_receipt['normal_exit_zero'] and inspector_receipt['process_reaped'] and inspector_receipt['group_absent'] and inspector_receipt['within_cap']
assert inspector_receipt['environment']==requested and inspector_receipt['cwd']==policy['runtime_cwd']
assert inspector_receipt['command']==[policy['pinned_binaries']['lean'],'--run',str(R/reuse['source'])]
assert sha(E/'RuntimeInspect.lean')==reuse['source_sha256']
role_observation={'role':'Python metadata binding helper after interpreter startup','requested_child_map':requested,'observed_python_map':observed,'all_requested_keys_present_and_exact':True,'missing_requested_keys':missing,'changed_requested_keys':changed,'extra_keys':extras,'allowed_exception':{'name':'__CF_USER_TEXT_ENCODING','present':'__CF_USER_TEXT_ENCODING' in observed,'value':observed.get('__CF_USER_TEXT_ENCODING')},'all_DYLD_and_LD_keys_absent':True,'static_subprocess_map':'Exact requested map, never observed_python_map','limitations':'No assertion of origin, general harmlessness or loader/native-resolution effect of the Python-role extra field.'}
(E/'PYTHON_ROLE_ENVIRONMENT.json').write_text(json.dumps(role_observation,indent=2)+'\n')
for n,v in policy['effective_environment'].items():assert fresh['environment'][n]==v,(n,fresh['environment'][n],v)
for n in policy['probe_absent_names']:assert fresh['environment'][n] is None,n
oldraw=read(W/'helpers/003_runtime_inspector_repaired/stdout.log')
for field in ['sysroot','cwd','search_path','targets','imported_modules']:
    assert fresh[field]==oldraw[field],field
expected=['Project.BirthWitness'+s for s in ['Geometry','Spectral','Model','Bounds']]+['VerifyBirthWitness']
assert [x['target'] for x in fresh['targets']]==expected
assert all(x['matched_names']==[x['target']] for x in fresh['targets'])
t=time.monotonic()
for x in old['identities']:
    p=Path(x['path']);s=p.stat();assert (s.st_size,s.st_mtime_ns,sha(p))==(x['bytes'],x['mtime_ns'],x['sha256']),str(p)
for p in old['absent_paths']:assert not Path(p).exists(),p
identity_seconds=time.monotonic()-t
deps=[]
for d in old['pinned_dependency_repositories']:
    repo=B/'lean/.lake/packages'/d['name'];cmds=[['git','-C',str(repo),'rev-parse','HEAD'],['git','-C',str(repo),'status','--porcelain','--untracked-files=no']]
    outputs=[subprocess.run(c,capture_output=True,text=True,check=True,timeout=5,env=requested,cwd=policy['runtime_cwd']).stdout for c in cmds]
    assert outputs[0].strip()==d['pinned_revision'] and not outputs[1].strip()
    deps.append({'name':d['name'],'commands':cmds,'outputs':outputs})
native=[x for x in old['identities'] if 'pinned_native_runtime_library' in x['kinds'] or 'resolved_executable' in x['kinds']]
linkage=[]
for x in native:
    cmd=['/usr/bin/otool','-L',x['path']];q=subprocess.run(cmd,capture_output=True,text=True,timeout=5,check=True,env=requested,cwd=policy['runtime_cwd'])
    linkage.append({'path':x['path'],'sha256':x['sha256'],'command':cmd,'returncode':q.returncode,'stdout':q.stdout,'stderr':q.stderr})
native_record={'observed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'requested_child_environment':requested,'observed_python_environment':observed,'python_role_exception':role_observation['allowed_exception'],'all_DYLD_and_LD_names_absent':True,'linked_binary_file_identities_and_MachO_dependency_commands':linkage,'scope':'Static Mach-O dependency load-command strings and pinned file hashes; does not enumerate every runtime-loaded image or resolve all system/dyld shared-cache dependencies. Exact child map alone is not such a certificate.','old_LD_LIBRARY_PATH_effect_claimed':False}
(E/'NATIVE_PROVENANCE.json').write_text(json.dumps(native_record,indent=2)+'\n')
record={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'prior_bindings_path':str((W/'RUNTIME_BINDINGS.json').relative_to(R)),'prior_bindings_sha256':sha(W/'RUNTIME_BINDINGS.json'),'prior_immutable_delta_manifest_sha256':sha(W/'DELTA/MANIFEST.json'),'prior_restart_bundle_reference':'Old DELTA/binary_bundle preserved and referenced, no recursive copy','environment_policy_sha256':sha(E/'ENVIRONMENT_POLICY.json'),'inspector_source_sha256':sha(E/'RuntimeInspect.lean'),'inspector_output_path':str(raw.relative_to(R)),'inspector_output_sha256':sha(raw),'inspector_reused_successfully_not_rerun':True,'python_role_environment_sha256':sha(E/'PYTHON_ROLE_ENVIRONMENT.json'),'inspector_receipt_sha256':sha(raw.parent/'RECEIPT.json'),'inspector_command':read(raw.parent/'RECEIPT.json')['command'],'requested_child_environment':requested,'observed_Lean_environment_fields':fresh['environment'],'observed_Python_environment_role':'PYTHON_ROLE_ENVIRONMENT.json','same_runtime_cwd_search_paths_targets_imported_modules_as_prior':True,'actual_singleton_sets':{x['target']:x['matched_names'] for x in fresh['targets']},'serialized_imported_modules':len(fresh['imported_modules']),'complete_bound_file_count':len(old['identities']),'complete_unchanged_file_hash_size_mtime_recheck':True,'identity_recheck_nested_seconds':identity_seconds,'absence_paths_rechecked':len(old['absent_paths']),'dependency_revision_and_tracked_clean_checks':deps,'native_provenance_sha256':sha(E/'NATIVE_PROVENANCE.json'),'native_resolution_limit':native_record['scope'],'canonical_count_unchanged':32,'checker_launches':0,'proof_or_dependency_rebuild':False}
(E/'BINDINGS.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({'bound_files':len(old['identities']),'modules':len(fresh['imported_modules']),'native_files_with_static_linkage':len(linkage),'identities_unchanged':True,'bindings_sha256':sha(E/'BINDINGS.json')}))
