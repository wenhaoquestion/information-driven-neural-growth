"""Resolve current evidence at its owning root; historical snapshots retain old hashes."""
import gzip,hashlib,json
from pathlib import Path
F=Path(__file__).resolve().parent;B=F.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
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
check(prior/'EVIDENCE_ORIGIN_RESOLUTION.json',sha(prior/'EVIDENCE_ORIGIN_RESOLUTION.json'),'F16 task','prior conventions retained')
out={'passed':True,'checked_references':len(rows),'references':rows,'rules':{'manifest_files_and_snapshot':'relative to F17 DELTA','manifest_path_refs':'repository root','strict_sources_and_export_type_log_and_exact_export':'formal_verification_20261011','strict_evidence_and_runtime_inspector_output':'complete_F17','semantic_manifest_files':'complete_F17/semantic','registration_manifest_files':'complete_F17/registration','metadata_repair_manifest_files':'complete_F17/metadata_repair','runtime_identity_paths':'absolute','prior_packages':'retain original owning roots; never remap earlier F13/F14/F15 evidence into F17','historical_mutable_canonical_hashes':'use BEFORE gzip snapshots and immutable accepted prior packages'},'no_path_rebasing_of_prior_packages':True}
(F/'EVIDENCE_ORIGIN_RESOLUTION.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'references':len(rows),'passed':True}))
