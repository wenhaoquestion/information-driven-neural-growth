from pathlib import Path
import hashlib,json,shutil,datetime
stage=Path(__file__).resolve().parents[1]
project=Path('/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应')
base=project/'phase8'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
baseline=json.loads((stage/'qa/preexisting_manifest.json').read_text())
for r in baseline['files']:
 p=project/r['path'];assert p.is_file() and p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],'Preexisting file drift: '+r['path']
if not base.exists():base.mkdir()
assert base.is_dir() and not base.is_symlink()
dest=base/'import_20261007_2002'
assert not dest.exists(),'Never overwrite an existing import'
dest.mkdir()
files={}
for p in sorted((stage/'imports').rglob('*')):
 assert not p.is_symlink()
 if not p.is_file():continue
 rel=p.relative_to(stage/'imports').as_posix();q=dest/rel;q.parent.mkdir(parents=True,exist_ok=True)
 with p.open('rb') as a,q.open('xb') as b:shutil.copyfileobj(a,b)
 shutil.copystat(p,q)
 assert sha(p)==sha(q)
 files[rel]={'bytes':p.stat().st_size,'sha256':sha(p)}
for name in ['README.md','FILE_INDEX.md']:
 q=dest/name
 text=('''# Phase 8 immutable local imports\n\nUser-downloaded v0 and v1 source/review archives, imported 2026-10-07. Original archives in the parent project are preserved.\n\n- archives/: unchanged copies of the two user-provided ZIPs.\n- v0/curvature_hierarchy_source/: historical source and reviews.\n- v1/curvature_hierarchy_v1_source/: current source and reviews; its four-equal-mass degree-envelope claim is Theta(r/log r), pending this new local independent audit.\n- IMPORT_RECEIPT.json: per-file source identities, safe extraction result and original-file protection checks.\n\nNo imported source is edited. Further research is staged separately and will be delivered as a new sibling increment. The separate prior-art-followup ZIP and final cloud handoff JSON were not among the two local files; their contents and external handoff digests have not been verified. Internal SHA256SUMS checks pass for all 8 v0 and 15 v1 listed files. Classical localization/factorization tools are not claimed as original; internal reviews are not external peer review.\n''') if name=='README.md' else '# File index\n\n'+'\n'.join('- `'+s+'` — '+str(v['bytes'])+' bytes; SHA-256 `'+v['sha256']+'`' for s,v in files.items())+'\n'
 with q.open('x') as f:f.write(text)
 files[name]={'bytes':q.stat().st_size,'sha256':sha(q)}
changed=[]
for r in baseline['files']:
 p=project/r['path']
 if not p.is_file() or p.stat().st_size!=r['bytes'] or sha(p)!=r['sha256']:changed.append(r['path'])
assert not changed
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'destination':str(dest),'copied_import_files':len(files)-2,'generated_index_files':2,'files':files,'preexisting_files_checked':len(baseline['files']),'preexisting_files_changed':changed,'safe_zip_validation':json.loads((stage/'qa/import_validation.json').read_text()),'receipt_excluded_from_own_file_hashes':True}
for q in [dest/'IMPORT_RECEIPT.json',stage/'qa/import_install_receipt.json']:
 with q.open('x') as f:json.dump(receipt,f,ensure_ascii=False,indent=2)
print(json.dumps({'destination':str(dest),'copied_files':len(files)-2,'protected_files_unchanged':len(baseline['files']),'receipt_sha256':sha(dest/'IMPORT_RECEIPT.json')},ensure_ascii=False))
