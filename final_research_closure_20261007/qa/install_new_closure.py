"""New archive and dated root entry only, verifying all old protected files."""
from pathlib import Path
import hashlib,json,datetime,subprocess
r=Path(__file__).resolve().parents[1];w=r.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
b=json.loads((r/'qa/BASELINE.json').read_text());project=Path(b['source_project'])
def check_old():
    for root,rows in [(project,b['source_files']),(Path(b['workspace']),b['staging_files'])]:
        for x in rows:assert (root/x['path']).is_file() and sha(root/x['path'])==x['sha256'],x['path']
check_old()
dest=project/'final_research_closure_20261007';entry=project/'LATEST_RESEARCH_20261007.md'
assert not dest.exists() and not entry.exists(),'Never overwrite a previous archive or root entry'
release=json.loads((r/'qa/RELEASE_MANIFEST.json').read_text())
paths=set(release['files'])|{'qa/RELEASE_MANIFEST.json','qa/BUNDLE_RECEIPT.json','qa/library_delivery.json',
                           'output/final_research_closure_sources_and_evidence.zip'}
for rel,d in release['files'].items():assert sha(r/rel)==d['sha256'],rel
dest.mkdir()
for rel in sorted(paths):
    src=r/rel;dst=dest/rel;dst.parent.mkdir(parents=True,exist_ok=True)
    with dst.open('xb') as f:f.write(src.read_bytes())
    assert sha(src)==sha(dst)
with entry.open('xb') as f:f.write((r/'ROOT_ENTRY_TEMPLATE.md').read_bytes())
assert sha(entry)==sha(r/'ROOT_ENTRY_TEMPLATE.md')
library=json.loads((r/'qa/library_delivery.json').read_text());issues=[]
for item in library['items']:
    p=dest/Path(item['local_path']).relative_to(r);record=item['record']
    proc=subprocess.run(['python3',str(w/'tmp/final_closure_library_helpers_20261007/library_file_transfer.py'),
                         'apply-xattrs',str(p),record['library_file_id']],input=json.dumps(record.get('xattrs',[])),
                        text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    if proc.returncode:issues.append({'path':str(p),'exit_code':proc.returncode})
check_old()
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'installed_directory':str(dest),
         'new_root_entry':str(entry),'archive_payload_files_copied':len(paths),'all_copied_hashes_match':True,
         'source_files_checked':b['source_count'],'source_changes':[],
         'staging_files_checked':b['staging_count'],'staging_changes':[],
         'metadata_copy_issues':issues,'exclusive_new_writes':True,'manifest_sha256':sha(r/'qa/RELEASE_MANIFEST.json')}
data=json.dumps(receipt,ensure_ascii=False,indent=2)+'\n'
(r/'qa/source_install_receipt.json').write_text(data)
with (dest/'qa/source_install_receipt.json').open('x') as f:f.write(data)
handoff={'utc':receipt['utc'],'parent_thread':'01a0efac-ce07-7479-92b6-c43506a2202a',
         'status':'Final independent statistical closure completed; no new samples or expanded research.',
         'project_entry':str(entry),'installed_directory':str(dest),'workspace':str(r),
         'statistical_decision':'Two fresh independent reviews pass under stated known-p fixed-loss iid model. 335 standalone rational checks and 827 code-review assertions. Existing CI and power certificate exactly reproduced.',
         'limits':['Population optimal-refit Delta, not random trained-network performance.',
                   'Single preselected confirmation; deterministic ten-candidate screen adds no extra testing multiplicity.',
                   'Full-null size<=5%; reference-point power>=80%, not uniform alternative power.',
                   'Recorded single attempt and source-data-flow isolation, not external execution attestation.',
                   'Remote PDF byte downloads HTTP403; native pilot full-text and paper first-page reads succeeded.',
                   'Explicit gpt-6-astra ultra requests accepted; backend/root model not independently attested.'],
         'library':[{'local_path':x['local_path'],'library_file_id':x['record']['library_file_id'],
                     'file_id':x['record']['file_id'],'version':x['record']['current_version_number'],
                     'download_link':'https://chatgpt.com/api/library/files/'+x['record']['library_file_id']+'/download'} for x in library['items']],
         'source_install_receipt':receipt,'bundle':json.loads((r/'qa/BUNDLE_RECEIPT.json').read_text()),
         'next_action':'Human author review only. No automatic two-week execution, new training, paper submission or third-party contact.'}
data=json.dumps(handoff,ensure_ascii=False,indent=2)+'\n'
(r/'FINAL_CLOSURE_HANDOFF.json').write_text(data)
with (dest/'FINAL_CLOSURE_HANDOFF.json').open('x') as f:f.write(data)
print(json.dumps({'receipt':receipt,'archive_files_including_receipt_and_handoff':len(paths)+2,
                  'handoff':str(r/'FINAL_CLOSURE_HANDOFF.json')},ensure_ascii=False))
