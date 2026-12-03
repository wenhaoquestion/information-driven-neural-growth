"""Resolve current evidence at its owning root; historical snapshots retain old hashes."""
import gzip,hashlib,json
from pathlib import Path
F=Path(__file__).resolve().parent;B=F.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
c=R/'research/continuous_20261012';assert read(c/'CONTROL.json')['mode']=='active' and not any((c/n).exists() for n in ('STOP','STOP.json'))
rows=[]
def check(p,h,origin,record):
 assert p.is_file() and sha(p)==h,str(p)
 rows.append({'record':record,'origin':origin,'resolved_path':str(p.relative_to(R)) if p.is_relative_to(R) else str(p),'sha256':h,'passed':True})
for x in read(F/'STRICT_AUDIT.json')['sources']:check(B/x['path'],x['sha256'],'formal root','STRICT_AUDIT.sources')
for x in read(F/'STRICT_AUDIT.json')['evidence']:check(F/x['path'],x['sha256'],'F17 task','STRICT_AUDIT.evidence')
runtime=read(F/'RUNTIME_BINDINGS.json');check(F/runtime['inspector_output'],runtime['inspector_output_sha256'],'F17 task','runtime inspector output')
for x in read(F/'semantic/MANIFEST.json')['files']:check(F/'semantic'/x['path'],x['sha256'],'F17 semantic folder','semantic files')
for x in read(F/'registration/MANIFEST.json')['files']:check(F/'registration'/x['path'],x['sha256'],'F17 registration folder','registration files')
for x in read(F/'metadata_repair/MANIFEST.json')['files']:check(F/'metadata_repair'/x['path'],x['sha256'],'F17 metadata repair','metadata repair immutable files')
for x in read(F/'BEFORE.json')['source_bindings']:check(R/x['path'],x['sha256'],'repository root','original frozen source')
for x in read(F/'BEFORE.json')['canonical']:
 assert hashlib.sha256(gzip.decompress((F/x['snapshot']).read_bytes())).hexdigest()==x['sha256']
 rows.append({'record':'historical canonical before','origin':'F17 task gzip snapshot','resolved_path':str((F/x['snapshot']).relative_to(R)),'decompressed_sha256':x['sha256'],'passed':True})
for x in read(F/'VERIFIED_THEOREMS.json')+read(F/'AUDITED_DEFINITIONS.json'):
 assert (B/x['type_log']).is_file() and (B/x['exact_export']).is_file()
prior=B/'round4/complete_F16'
check(prior/'DELTA/MANIFEST.json',read(F/'BEFORE.json')['F16_manifest_sha256'],'F16 DELTA','accepted prior manifest')
# Prior evidence is checked against its immutable accepted manifest, never a fresh self-hash.
pm=read(prior/'DELTA/MANIFEST.json');pt={x['path']:x for x in pm['external_task_artifacts']}
listed=[x['path'] for x in pm['files']];assert len(listed)==len(set(listed))
assert {str(p.relative_to(prior/'DELTA')) for p in (prior/'DELTA').rglob('*') if p.is_file()}==set(listed)|{'MANIFEST.json'}
for x in pm['files']:check(prior/'DELTA'/x['path'],x['sha256'],'F16 immutable DELTA','prior frozen payload')
for x in pm['external_immutable_references']:check(R/x['path'],x['sha256'],'repository root from accepted F16 manifest','prior external immutable reference')
for name in ('COMPOSITION.json','EVIDENCE_ORIGIN_RESOLUTION.json','source/supervisor.py'):
 p=prior/name;x=pt[str(p.relative_to(R))];check(p,x['sha256'],'F16 task bound by accepted DELTA manifest','prior immutable evidence')
 assert hashlib.sha256(gzip.decompress((prior/'DELTA'/x['snapshot']).read_bytes())).hexdigest()==x['sha256']
# F16 registry -> reviewed two-field metadata repair -> F17 before baseline.
before=read(F/'BEFORE.json');repair=F/'metadata_repair';rm=read(repair/'MANIFEST.json')
for key in ('metadata_repair_delta','metadata_repair_receipt'):
 x=before[key];check(F/x['path'],x['sha256'],'F17 task','postrepair baseline link')
for key,root in (('review',F),('source_finding',R)):
 x=rm[key];check(root/x['path'],x['sha256'],'F17 task' if root==F else 'repository root','metadata repair '+key)
rd=read(repair/'DELTA.json');rr=read(repair/'APPLICATION_RECEIPT.json');rv=read(F/rm['review']['path'])
assert rr['passed'] and rv['passed'] and rr['delta_sha256']==rv['delta_sha256']==sha(repair/'DELTA.json')
assert rr['review_sha256']==sha(F/rm['review']['path'])
prior_registry=next(x for x in pm['canonical_bindings'] if x['path']==rd['path'])
baseline_registry=next(x for x in before['canonical'] if x['path']==rd['path'])
assert prior_registry['sha256']==rd['before_sha256']==rr['registry_before_sha256']==rv['before_sha256']
assert baseline_registry['sha256']==rd['after_sha256']==rr['registry_after_sha256']==rv['after_sha256']
for side in ('before','after'):
 p=repair/rd[side+'_snapshot'];assert hashlib.sha256(gzip.decompress(p.read_bytes())).hexdigest()==rd[side+'_sha256']
for key in ('immutable_F16_manifest','coordinator_finding'):
 x=rd[key];check(R/x['path'],x['sha256'],'repository root','metadata repair '+key)
accepted=read(R/rm['source_finding']['path']);x=accepted['closure'];check(R/x['path'],x['sha256'],'repository root','coordinator-bound F16 closure')
out={'passed':True,'verifier_sha256':sha(Path(__file__)),'F16_immutable_payload_and_referenced_evidence_checked':True,'F16_to_metadata_repair_to_F17_baseline_chain_checked':True,'checked_references':len(rows),'references':rows,'rules':{'manifest_files_and_snapshot':'relative to F17 DELTA','manifest_path_refs':'repository root','strict_sources_and_export_type_log_and_exact_export':'formal_verification_20261011','strict_evidence_and_runtime_inspector_output':'complete_F17','semantic_manifest_files':'complete_F17/semantic','registration_manifest_files':'complete_F17/registration','metadata_repair_manifest_files':'complete_F17/metadata_repair','runtime_identity_paths':'absolute','prior_packages':'retain original owning roots; never remap earlier F13/F14/F15 evidence into F17','historical_mutable_canonical_hashes':'use BEFORE gzip snapshots and immutable accepted prior packages'},'no_path_rebasing_of_prior_packages':True}
(F/'EVIDENCE_ORIGIN_RESOLUTION.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'references':len(rows),'passed':True}))
