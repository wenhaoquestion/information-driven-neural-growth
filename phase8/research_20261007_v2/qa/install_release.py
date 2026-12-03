"""Non-replacing Phase8-v2 installation with original/import hash protection."""
from pathlib import Path
import datetime,hashlib,json,shutil,subprocess,sys
stage=Path(__file__).resolve().parents[1]
project=Path('/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应')
dest=project/'phase8/research_20261007_v2'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()
def write_new(p,obj):
    with p.open('x') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
baseline=json.loads((stage/'qa/preexisting_manifest.json').read_text())['files']
import_receipt=json.loads((stage/'qa/import_install_receipt.json').read_text())
import_dest=Path(import_receipt['destination'])
def protect():
    changed=[]
    for r in baseline:
        p=project/r['path']
        if not p.is_file() or p.stat().st_size!=r['bytes'] or sha(p)!=r['sha256']:changed.append(r['path'])
    for rel,v in import_receipt['files'].items():
        p=import_dest/rel
        if not p.is_file() or p.stat().st_size!=v['bytes'] or sha(p)!=v['sha256']:changed.append(str(p))
    if sha(import_dest/'IMPORT_RECEIPT.json')!=sha(stage/'qa/import_install_receipt.json'):changed.append('immutable import receipt')
    assert not changed,'Protected file drift; never overwrite: '+repr(changed)
    return changed
protect()
assert project.is_dir() and not project.is_symlink()
assert (project/'phase8').is_dir() and not (project/'phase8').is_symlink()
assert not dest.exists(),'Never overwrite another research release'
bundle_manifest=json.loads((stage/'qa/review_bundle_manifest.json').read_text())
files=dict(bundle_manifest['files'])
extras=['qa/review_bundle_manifest.json','output/phase8_v2_source_results_and_reviews.zip','qa/library_delivery.json','PHASE8_HANDOFF.json']
for rel in extras:
    p=stage/rel;assert p.is_file();files[rel]={'bytes':p.stat().st_size,'sha256':sha(p)}
for rel,v in files.items():assert sha(stage/rel)==v['sha256'],'Staging changed after freeze: '+rel
manifest={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'destination':str(dest),'files':files,'count':len(files),'bytes':sum(v['bytes'] for v in files.values()),'excluded':'Self manifest and post-copy receipt; local caches and rasterizations remain in staging.'}
write_new(stage/'qa/release_manifest.json',manifest)
dest.mkdir()
for rel in list(files)+['qa/release_manifest.json']:
    p=stage/rel;q=dest/rel;q.parent.mkdir(parents=True,exist_ok=True)
    with p.open('rb') as a,q.open('xb') as b:shutil.copyfileobj(a,b,1024*1024)
    shutil.copystat(p,q,follow_symlinks=False)
    assert sha(p)==sha(q),'Copy mismatch: '+rel
delivery=json.loads((stage/'qa/library_delivery.json').read_text())
helper=stage.parent/'tmp/phase8_research_library_helpers/library_file_transfer.py'
metadata_issues=[]
for item in delivery.get('items',[]):
    record=item['record'];rel=Path(item['local_path']).relative_to(stage)
    r=subprocess.run([sys.executable,str(helper),'apply-xattrs',str(dest/rel),record['library_file_id']],input=json.dumps(record.get('xattrs',[])),text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if r.returncode:metadata_issues.append({'file':str(rel),'error':r.stderr})
protect()
for rel,v in files.items():assert sha(stage/rel)==v['sha256'] and sha(dest/rel)==v['sha256']
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'installed_directory':str(dest),'copied_files_with_hash_verification':len(files)+1,'all_copied_hashes_match':True,'preexisting_files_checked':len(baseline),'preexisting_files_changed':[],'immutable_import_files_checked':len(import_receipt['files'])+1,'immutable_import_files_changed':[],'non_replacing_copy':True,'original_staging_preserved':True,'metadata_copy_issues':metadata_issues,'release_manifest_sha256':sha(stage/'qa/release_manifest.json'),'note':'Identical post-copy receipt, excluded from its own inventory.'}
write_new(stage/'qa/source_install_receipt.json',receipt)
write_new(dest/'qa/source_install_receipt.json',receipt)
assert sha(stage/'qa/source_install_receipt.json')==sha(dest/'qa/source_install_receipt.json')
print(json.dumps(receipt,ensure_ascii=False))
