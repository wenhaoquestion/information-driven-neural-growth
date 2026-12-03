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
old=read(W/'RUNTIME_BINDINGS.json');policy=read(E/'ENVIRONMENT_POLICY.json');raw=E/'runs/001_inspector/stdout.log';fresh=read(raw)
assert read(E/'runs/001_inspector/RECEIPT.json')['success']
assert dict(os.environ)==policy['effective_environment'],{'extra_keys':sorted(set(os.environ)-set(policy['effective_environment']))}
assert not any(k.startswith(('DYLD_','LD_')) for k in os.environ)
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
    outputs=[subprocess.run(c,capture_output=True,text=True,check=True,timeout=5).stdout for c in cmds]
    assert outputs[0].strip()==d['pinned_revision'] and not outputs[1].strip()
    deps.append({'name':d['name'],'commands':cmds,'outputs':outputs})
native=[x for x in old['identities'] if 'pinned_native_runtime_library' in x['kinds'] or 'resolved_executable' in x['kinds']]
linkage=[]
for x in native:
    cmd=['/usr/bin/otool','-L',x['path']];q=subprocess.run(cmd,capture_output=True,text=True,timeout=5,check=True)
    linkage.append({'path':x['path'],'sha256':x['sha256'],'command':cmd,'returncode':q.returncode,'stdout':q.stdout,'stderr':q.stderr})
native_record={'observed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'explicit_effective_environment_observed_by_python':dict(os.environ),'all_DYLD_and_LD_names_absent':True,'linked_binary_file_identities_and_MachO_dependency_commands':linkage,'scope':'Static Mach-O dependency load-command strings and pinned file hashes; does not enumerate every runtime-loaded image or resolve all system/dyld shared-cache dependencies. Exact child map alone is not such a certificate.','old_LD_LIBRARY_PATH_effect_claimed':False}
(E/'NATIVE_PROVENANCE.json').write_text(json.dumps(native_record,indent=2)+'\n')
record={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'prior_bindings_path':str((W/'RUNTIME_BINDINGS.json').relative_to(R)),'prior_bindings_sha256':sha(W/'RUNTIME_BINDINGS.json'),'prior_immutable_delta_manifest_sha256':sha(W/'DELTA/MANIFEST.json'),'prior_restart_bundle_reference':'Old DELTA/binary_bundle preserved and referenced, no recursive copy','environment_policy_sha256':sha(E/'ENVIRONMENT_POLICY.json'),'inspector_source_sha256':sha(E/'RuntimeInspect.lean'),'inspector_output_sha256':sha(raw),'inspector_receipt_sha256':sha(raw.parent/'RECEIPT.json'),'inspector_command':read(raw.parent/'RECEIPT.json')['command'],'observed_effective_environment':fresh['environment'],'same_runtime_cwd_search_paths_targets_imported_modules_as_prior':True,'actual_singleton_sets':{x['target']:x['matched_names'] for x in fresh['targets']},'serialized_imported_modules':len(fresh['imported_modules']),'complete_bound_file_count':len(old['identities']),'complete_unchanged_file_hash_size_mtime_recheck':True,'identity_recheck_nested_seconds':identity_seconds,'absence_paths_rechecked':len(old['absent_paths']),'dependency_revision_and_tracked_clean_checks':deps,'native_provenance_sha256':sha(E/'NATIVE_PROVENANCE.json'),'native_resolution_limit':native_record['scope'],'canonical_count_unchanged':32,'checker_launches':0,'proof_or_dependency_rebuild':False}
(E/'BINDINGS.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({'bound_files':len(old['identities']),'modules':len(fresh['imported_modules']),'native_files_with_static_linkage':len(linkage),'identities_unchanged':True,'bindings_sha256':sha(E/'BINDINGS.json')}))
