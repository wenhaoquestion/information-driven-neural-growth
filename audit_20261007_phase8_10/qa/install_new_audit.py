"""Exclusive new-directory archival; verifies every old file before and after."""
from pathlib import Path
import hashlib,json,datetime,subprocess
r=Path(__file__).resolve().parents[1];w=r.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=json.loads((r/'qa/preexisting_project_manifest.json').read_text());project=Path(base['project'])
frozen=json.loads((r/'qa/frozen_staging_manifest.json').read_text())
def unchanged():
 bad=[x['path'] for x in base['files'] if not (project/x['path']).is_file() or sha(project/x['path'])!=x['sha256']]
 badstage=[x['path'] for x in frozen['files'] if not (w/x['path']).is_file() or sha(w/x['path'])!=x['sha256']]
 assert not bad and not badstage,(bad,badstage)
unchanged()
dest=project/'audit_20261007_phase8_10';assert not dest.exists(),'Never overwrite an old audit'
bundle=json.loads((r/'qa/review_bundle_manifest.json').read_text())
paths={x['local_relative_path'] for x in bundle['files'].values()}
paths.update({'qa/review_bundle_manifest.json','output/cross_stage_audit_sources_and_evidence.zip','qa/library_delivery.json'})
assert all((r/x).is_file() for x in paths)
rows={x:{'bytes':(r/x).stat().st_size,'sha256':sha(r/x)} for x in sorted(paths)}
release={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'destination':str(dest),'files':rows,'excluded':'Release manifest self and post-copy receipt; caches and rasterizations excluded. Only new audit directory is written.'}
(r/'qa/release_manifest.json').write_text(json.dumps(release,ensure_ascii=False,indent=2)+'\n')
paths.add('qa/release_manifest.json');dest.mkdir()
for rel in sorted(paths):
 src=r/rel;dst=dest/rel;dst.parent.mkdir(parents=True,exist_ok=True)
 with dst.open('xb') as f:f.write(src.read_bytes())
 assert sha(src)==sha(dst)
metadata=[]
for item in json.loads((r/'qa/library_delivery.json').read_text())['items']:
 rel=Path(item['local_path']).relative_to(r);rec=item['record'];p=dest/rel
 proc=subprocess.run(['python3',str(w/'tmp/audit_library_helpers_20261007/library_file_transfer.py'),'apply-xattrs',str(p),rec['library_file_id']],input=json.dumps(rec.get('xattrs',[])),text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 if proc.returncode:metadata.append({'file':str(rel),'exit_code':proc.returncode})
unchanged()
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'installed_directory':str(dest),'copied_files_with_hash_verification':len(paths),'all_copied_hashes_match':True,'preexisting_files_checked':len(base['files']),'preexisting_files_changed':[],'frozen_staging_files_checked':len(frozen['files']),'frozen_staging_changed':[],'non_replacing_copy':True,'metadata_copy_issues':metadata,'release_manifest_sha256':sha(r/'qa/release_manifest.json'),'note':'Identical post-copy receipt excluded from its own inventory. No old stage or source file overwritten.'}
text=json.dumps(receipt,ensure_ascii=False,indent=2)+'\n'
(r/'qa/source_install_receipt.json').write_text(text)
with (dest/'qa/source_install_receipt.json').open('x') as f:f.write(text)
print(text)
