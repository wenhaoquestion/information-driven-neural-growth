"""Exclusive Phase10 installation with all preexisting project file protection."""
from pathlib import Path
import datetime,hashlib,json,shutil,subprocess,sys
stage=Path(__file__).resolve().parents[1]
project=Path('/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应')
dest=project/'phase10/research_20261007'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def write_new(p,obj):
 with p.open('x') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
phase9_staging=json.loads((stage/'qa/phase9_staging_protection.json').read_text())
baseline=json.loads((stage/'qa/preexisting_manifest.json').read_text())['files']
def protect():
 changed=[]
 for row in baseline:
  p=project/row['path']
  if not p.is_file() or p.stat().st_size!=row['bytes'] or sha(p)!=row['sha256']:changed.append(row['path'])
 for row in phase9_staging['files']:
  p=Path(phase9_staging['root'])/row['path']
  if not p.is_file() or p.stat().st_size!=row['bytes'] or sha(p)!=row['sha256']:changed.append('Phase9 staging/'+row['path'])
 assert not changed,'Protected file drift; never overwrite: '+repr(changed)
 return changed
protect()
assert project.is_dir() and not project.is_symlink()
assert not dest.exists(),'Never overwrite another release'
if dest.parent.exists():assert dest.parent.is_dir() and not dest.parent.is_symlink()
manifest=json.loads((stage/'qa/review_bundle_manifest.json').read_text())
files=dict(manifest['files'])
for rel in ['qa/review_bundle_manifest.json','output/phase10_source_results_and_reviews.zip','qa/library_delivery.json','PHASE10_HANDOFF.json']:
 p=stage/rel;assert p.is_file();files[rel]={'bytes':p.stat().st_size,'sha256':sha(p)}
for rel,v in files.items():assert sha(stage/rel)==v['sha256'],'Staging changed after freeze: '+rel
release={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'destination':str(dest),'files':files,'count':len(files),'bytes':sum(v['bytes'] for v in files.values()),'excluded':'Self manifest and post-copy receipt; caches and rasterizations stay in staging.'}
write_new(stage/'qa/release_manifest.json',release)
dest.parent.mkdir(exist_ok=True)
dest.mkdir()
for rel in list(files)+['qa/release_manifest.json']:
 p=stage/rel;q=dest/rel;q.parent.mkdir(parents=True,exist_ok=True)
 with p.open('rb') as a,q.open('xb') as b:shutil.copyfileobj(a,b,1024*1024)
 shutil.copystat(p,q,follow_symlinks=False)
 assert sha(p)==sha(q),'Copy mismatch: '+rel
helper=stage.parent/'tmp/phase9_delivery_helpers_2121/library_file_transfer.py'
issues=[]
for item in json.loads((stage/'qa/library_delivery.json').read_text())['items']:
 record=item['record'];rel=Path(item['local_path']).relative_to(stage)
 r=subprocess.run([sys.executable,str(helper),'apply-xattrs',str(dest/rel),record['library_file_id']],input=json.dumps(record.get('xattrs',[])),text=True,capture_output=True)
 if r.returncode:issues.append({'file':str(rel),'error':r.stderr})
protect()
for rel,v in files.items():assert sha(stage/rel)==v['sha256'] and sha(dest/rel)==v['sha256']
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'installed_directory':str(dest),'copied_files_with_hash_verification':len(files)+1,'all_copied_hashes_match':True,'preexisting_files_checked':len(baseline),'preexisting_files_changed':[],'phase9_staging_files_checked':len(phase9_staging['files']),'phase9_staging_changed':[],'non_replacing_copy':True,'original_staging_preserved':True,'metadata_copy_issues':issues,'release_manifest_sha256':sha(stage/'qa/release_manifest.json'),'note':'Identical post-copy receipt excluded from its own inventory. Includes Phase8 v2 and Phase9 in preexisting-file protection.'}
write_new(stage/'qa/source_install_receipt.json',receipt)
write_new(dest/'qa/source_install_receipt.json',receipt)
assert sha(stage/'qa/source_install_receipt.json')==sha(dest/'qa/source_install_receipt.json')
print(json.dumps(receipt,ensure_ascii=False))
