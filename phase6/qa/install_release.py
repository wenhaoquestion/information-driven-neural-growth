"""Non-replacing installation of this completed increment into the original project."""
from pathlib import Path
import datetime,hashlib,json,os,shutil,subprocess,sys

stage=Path(__file__).resolve().parents[1]
project=Path('/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应')
dest=project/'phase6'
stamp=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write_new(path,obj):
    with path.open('x') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
assert project.is_dir() and not project.is_symlink()
if dest.exists():
    assert dest.is_dir() and not dest.is_symlink()
    if any(dest.iterdir()):
        previous_path=stage/'qa/release_manifest_attempt1.json'
        previous=json.loads(previous_path.read_text()) if previous_path.exists() else {}
        existing=[p for p in dest.rglob('*') if p.is_file()]
        recover_owned=(previous.get('destination')==str(dest) and existing and all(not p.is_symlink() and (rel:=p.relative_to(dest).as_posix()) in previous.get('files',{}) and sha(p)==previous['files'][rel]['sha256']==sha(stage/rel) for p in existing))
        if not recover_owned:
            dest=dest/'run_20261007_064721'
            dest.mkdir(exist_ok=False)
else:dest.mkdir(exist_ok=False)
baseline=json.loads((stage/'qa/preexisting_manifest.json').read_text())['files']
def verify_original():
    return [s for s,v in baseline.items() if not (project/s).is_file() or (project/s).stat().st_size!=v['bytes'] or sha(project/s)!=v['sha256']]
before=verify_original()
assert not before,'Original project drift must be reviewed, never overwritten: '+repr(before)
files={}
for p in sorted(stage.rglob('*')):
    assert not p.is_symlink(),'Release has no symlinks: '+str(p)
    if not p.is_file():continue
    rel=p.relative_to(stage).as_posix()
    if rel in ['qa/release_manifest.json','qa/source_install_receipt.json']:continue
    files[rel]={'bytes':p.stat().st_size,'sha256':sha(p)}
manifest={'frozen_utc':stamp(),'stage':str(stage),'destination':str(dest),'files':files,'file_count':len(files),'total_bytes':sum(v['bytes'] for v in files.values()),'excluded_from_manifest':['qa/release_manifest.json (self)','qa/source_install_receipt.json (post-copy verification)'],'statement':'All research writers stopped before this snapshot; existing project content is not replaced.'}
write_new(stage/'qa/release_manifest.json',manifest)
copy_paths=list(files)+['qa/release_manifest.json']
xattr_issues=[]
for rel in copy_paths:
    src=stage/rel;dst=dest/rel;dst.parent.mkdir(parents=True,exist_ok=True)
    if dst.exists():
        assert dst.is_file() and not dst.is_symlink() and sha(dst)==sha(src),'Refuse to replace existing content: '+str(dst)
    else:
        with src.open('rb') as source,dst.open('xb') as target:shutil.copyfileobj(source,target,1024*1024)
    # Preserve timestamps; Mac Library identities use the current supplied helper below.
    shutil.copystat(src,dst,follow_symlinks=False)
delivery=json.loads((stage/'qa/library_delivery.json').read_text())
helper=stage.parent/'tmp/phase6_library_helpers/library_file_transfer.py'
for item in delivery['reports']+[delivery['bundle']]:
    rel=Path(item['local_path']).relative_to(stage);record=item['record']
    result=subprocess.run([sys.executable,str(helper),'apply-xattrs',str(dest/rel),record['library_file_id']],input=json.dumps(record.get('xattrs',[])),text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if result.returncode:xattr_issues.append({'path':str(rel),'error':result.stderr})
checks=[]
for rel in copy_paths:
    actual=sha(dest/rel);expected=sha(stage/rel) if rel=='qa/release_manifest.json' else files[rel]['sha256']
    assert actual==expected and sha(stage/rel)==expected,'Byte mismatch: '+rel
    checks.append(rel)
after=verify_original();assert not after,'Original project drift during installation: '+repr(after)
receipt={'verified_utc':stamp(),'stage':str(stage),'installed_directory':str(dest),'copied_files_with_hash_verification':len(checks),'release_manifest_sha256':sha(stage/'qa/release_manifest.json'),'release_manifest_file_count':manifest['file_count'],'release_manifest_bytes':manifest['total_bytes'],'all_copied_file_hashes_match':True,'source_stage_files_unchanged':True,'preexisting_files_checked':len(baseline),'preexisting_files_changed':after,'non_replacing_copy':True,'original_staging_preserved':True,'xattr_copy_issues':xattr_issues,'receipt_note':'This identical receipt is added to both directories after verifying all manifested bytes; it is excluded from its own file inventory.'}
write_new(stage/'qa/source_install_receipt.json',receipt)
write_new(dest/'qa/source_install_receipt.json',receipt)
assert sha(stage/'qa/source_install_receipt.json')==sha(dest/'qa/source_install_receipt.json')
print(json.dumps(receipt,ensure_ascii=False))
