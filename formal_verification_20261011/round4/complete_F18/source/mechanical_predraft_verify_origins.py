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
for x in read(F/'STRICT_AUDIT.json')['evidence']:check(F/x['path'],x['sha256'],'F18 task','STRICT_AUDIT.evidence')
runtime=read(F/'RUNTIME_BINDINGS.json');check(F/runtime['inspector_output'],runtime['inspector_output_sha256'],'F18 task','runtime inspector output')
for x in read(F/'semantic/MANIFEST.json')['files']:check(F/'semantic'/x['path'],x['sha256'],'F18 semantic folder','semantic files')
for x in read(F/'BEFORE.json')['source_bindings']:check(R/x['path'],x['sha256'],'repository root','original frozen source')
for x in read(F/'BEFORE.json')['canonical']:
 assert hashlib.sha256(gzip.decompress((F/x['snapshot']).read_bytes())).hexdigest()==x['sha256']
 rows.append({'record':'historical canonical before','origin':'F18 task gzip snapshot','resolved_path':str((F/x['snapshot']).relative_to(R)),'decompressed_sha256':x['sha256'],'passed':True})
for x in read(F/'VERIFIED_THEOREMS.json')+read(F/'AUDITED_DEFINITIONS.json'):
 assert (B/x['type_log']).is_file() and (B/x['exact_export']).is_file()
prior=B/'round4/complete_F17'
check(prior/'DELTA/MANIFEST.json',read(F/'BEFORE.json')['F17_manifest_sha256'],'F17 DELTA','accepted prior manifest')
# Prior evidence is checked against its immutable accepted manifest, never a fresh self-hash.
pm=read(prior/'DELTA/MANIFEST.json');pt={x['path']:x for x in pm['external_task_artifacts']}
listed=[x['path'] for x in pm['files']];assert len(listed)==len(set(listed))
assert {str(p.relative_to(prior/'DELTA')) for p in (prior/'DELTA').rglob('*') if p.is_file()}==set(listed)|{'MANIFEST.json'}
for x in pm['files']:check(prior/'DELTA'/x['path'],x['sha256'],'F17 immutable DELTA','prior frozen payload')
for x in pm['external_immutable_references']:check(R/x['path'],x['sha256'],'repository root from accepted F17 manifest','prior external immutable reference')
for name in ('COMPOSITION.json','EVIDENCE_ORIGIN_RESOLUTION.json','source/supervisor.py'):
 p=prior/name;x=pt[str(p.relative_to(R))];check(p,x['sha256'],'F17 task bound by accepted DELTA manifest','prior immutable evidence')
 assert hashlib.sha256(gzip.decompress((prior/'DELTA'/x['snapshot']).read_bytes())).hexdigest()==x['sha256']
# Accepted F17 canonical bytes are exactly the F18 starting snapshots.
before=read(F/'BEFORE.json');beforeby={x['path']:x for x in before['canonical']}
for x in pm['canonical_bindings']:
 assert beforeby[x['path']]['sha256']==x['sha256']
 assert hashlib.sha256(gzip.decompress((prior/'DELTA'/x['snapshot']).read_bytes())).hexdigest()==x['sha256']
accepted_ref=before['F17_coordinator_acceptance'];check(R/accepted_ref['path'],accepted_ref['sha256'],'repository root','F17 coordinator acceptance')
accepted=read(R/accepted_ref['path'])
for name in ('FINAL_CLOSURE.json','DELTA/MANIFEST.json','COMPOSITION.json'):
 x=accepted['evidence'][name];check(R/x['path'],x['sha256'],'repository root','accepted F17 '+name)
# Recursively retain the earlier repair/source/failed-attempt chain at its own roots.
for x in read(prior/'EVIDENCE_ORIGIN_RESOLUTION.json')['references']:
 p=R/x['resolved_path']
 if 'sha256' in x:check(p,x['sha256'],'inherited immutable F17 origin: '+x['origin'],'inherited '+x['record'])
 else:
  assert hashlib.sha256(gzip.decompress(p.read_bytes())).hexdigest()==x['decompressed_sha256']
  rows.append({**x,'record':'inherited '+x['record']})
out={'passed':True,'verifier_sha256':sha(Path(__file__)),'prior_immutable_payload_and_reference_chain_checked':True,'accepted_baseline_snapshot_chain_checked':True,'checked_references':len(rows),'references':rows,'rules':{'manifest_files_and_snapshot':'relative to F18 DELTA','manifest_path_refs':'repository root','strict_sources_and_export_type_log_and_exact_export':'formal_verification_20261011','strict_evidence_and_runtime_inspector_output':'complete_F18','semantic_manifest_files':'complete_F18/semantic','runtime_identity_paths':'absolute','prior_packages':'retain original owning roots and metadata repair snapshots; never remap older evidence into F18','historical_mutable_canonical_hashes':'use BEFORE gzip snapshots and immutable accepted prior packages'},'no_path_rebasing_of_prior_packages':True}
(F/'EVIDENCE_ORIGIN_RESOLUTION.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'references':len(rows),'passed':True}))
