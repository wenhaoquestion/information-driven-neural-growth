"""Verify immutable F08 delta and exact retained acceptance boundary."""
import hashlib,json,datetime
from pathlib import Path
W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent;D=W/'DELTA'
read=lambda p:json.loads(p.read_text())
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
    return h.hexdigest()
manifest=read(D/'MANIFEST.json');files={x['path']:x for x in manifest['files']};assert len(files)==len(manifest['files'])
for name,x in files.items():assert (D/name).is_file() and (D/name).stat().st_size==x['bytes'] and sha(D/name)==x['sha256'],name
for ref in manifest['external_references']:assert sha(R/ref['path'])==ref['sha256']
bindings=read(D/'RUNTIME_BINDINGS.json');assert len(bindings['identities'])==25175 and bindings['serialized_imported_modules']==5036
assert len(bindings['absent_paths'])==92 and bindings['serialized_project_modules_including_wrapper']==23
for row in bindings['copied_project_bundle']:assert files[row['packaged_path']]['sha256']==row['sha256']
assert len(bindings['copied_project_bundle'])==68
assert files['helpers/003_runtime_inspector_repaired/stdout.log']['sha256']==bindings['runtime_inspector_output_sha256']
assert files['RuntimeInspect.lean']['sha256']==bindings['runtime_inspector_source_sha256']
summary=read(D/'RESULT.json');assert summary['canonical_counts_unchanged']['original_proofs']==32
attempts=[read(p) for p in sorted((D/'attempts').glob('*/RECEIPT.json'))]
for a in attempts:
    assert a['bindings_sha256']==files['RUNTIME_BINDINGS.json']['sha256']
    assert a['runner_sha256']==files['checker_runner.py']['sha256']
    assert a['process_reaped'] and a['process_group_absent_after_reap'] and a['within_attempt_cap']
    assert a['environment']['LEAN_NUM_THREADS']=='2'
    assert a['command'][0]==bindings['resolved_binaries']['leanchecker']
    assert a['cwd']==bindings['runtime_cwd']
assert sum(a['elapsed_seconds_including_reap'] for a in attempts if a['kind']=='diagnostic')<=180
assert sum(a['elapsed_seconds_including_reap'] for a in attempts if a['kind']=='fresh')<=1200
for p in (D/'guards').glob('*.json'):
    g=read(p);assert g['base_bindings_sha256']==files['RUNTIME_BINDINGS.json']['sha256']
    if summary['fresh_success']:assert g['complete_file_hash_recheck'] and not g['errors']
if summary['fresh_success']:
    assert len(attempts)==5 and all(a['normal_exit_zero'] and a['identity_after_passed'] for a in attempts)
    assert [a['target'] for a in attempts]==['Project.BirthWitness'+s for s in ['Geometry','Spectral','Model','Bounds']]+['VerifyBirthWitness']
    assert attempts[-1]['command'][-2:]==['--fresh','VerifyBirthWitness']
    proposal=read(D/'PROPOSED_INTEGRATION.json');assert proposal['actual_canonical_complete_original_count']==32 and not proposal['actual_registry_edited']
canonical=read(B/'audit/claim_registry.json');assert sum(c['status']=='kernel_checked_faithful' for c in canonical['claims'])==32
result={'verified_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'manifest':str((D/'MANIFEST.json').relative_to(R)),'manifest_sha256':sha(D/'MANIFEST.json'),'all_packaged_hashes_and_sizes_match':True,'files':len(files),'bytes':sum(x['bytes'] for x in files.values()),'prior_immutable_manifest_hashes_unchanged':True,'runtime_bound_files':25175,'runtime_modules':5036,'project_binary_source_bundle_files':68,'checker_attempts':len(attempts),'fresh_success':summary['fresh_success'],'canonical_original_proofs_unchanged':32,'no_promotion_performed':True,'same_kernel_not_independent_implementation':True,'verifier_sha256':sha(Path(__file__))}
(W/'DELTA_VERIFICATION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
