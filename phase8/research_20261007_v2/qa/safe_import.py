from pathlib import Path,PurePosixPath
import hashlib,json,zipfile,stat,shutil,datetime,os
root=Path('/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应')
stage=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
files=[]
for base,dirs,names in os.walk(root,followlinks=False):
 dirs[:]=[d for d in dirs if d not in {'.venv','__pycache__'}]
 for name in names:
  p=Path(base)/name
  if name=='.DS_Store':continue
  if p.is_symlink():raise RuntimeError('Unexpected source symlink '+str(p))
  if p.is_file():
   st=p.stat();digest=sha(p);now=p.stat()
   assert (st.st_size,st.st_mtime_ns)==(now.st_size,now.st_mtime_ns),'File changed during baseline'
   files.append({'path':p.relative_to(root).as_posix(),'bytes':st.st_size,'sha256':digest})
baseline={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'project':str(root),'files':files,'file_count':len(files),'total_bytes':sum(x['bytes'] for x in files),'exclusions':['.venv','__pycache__','.DS_Store']}
with (stage/'qa/preexisting_manifest.json').open('x') as f:json.dump(baseline,f,ensure_ascii=False,indent=2)
reports=[]
for version,name in [('v0','curvature_hierarchy_source_and_review.zip'),('v1','curvature_hierarchy_v1_source_and_review.zip')]:
 p=root/name;archive=stage/'imports/archives'/name
 assert not archive.exists();shutil.copy2(p,archive);assert sha(p)==sha(archive)
 out=stage/'imports'/version;out.mkdir(exist_ok=False)
 with zipfile.ZipFile(archive) as z:
  assert len(z.infolist())<=1000 and sum(i.file_size for i in z.infolist())<=20_000_000
  seen=set();members=[]
  for i in z.infolist():
   name=i.filename;pp=PurePosixPath(name)
   assert name and not pp.is_absolute() and '..' not in pp.parts and '\\' not in name and ':' not in name and '\x00' not in name
   key=name.rstrip('/').casefold();assert key not in seen;seen.add(key)
   mode=i.external_attr>>16;assert stat.S_IFMT(mode) in {0,stat.S_IFREG,stat.S_IFDIR};assert not(i.flag_bits&1)
   target=out.joinpath(*pp.parts);assert target.resolve().is_relative_to(out.resolve())
   if i.is_dir():target.mkdir(parents=True,exist_ok=True);continue
   target.parent.mkdir(parents=True,exist_ok=True)
   data=z.read(i)
   with target.open('xb') as f:f.write(data)
   members.append({'path':target.relative_to(stage).as_posix(),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
  assert z.testzip() is None
 lists=list(out.rglob('SHA256SUMS.txt'));assert len(lists)==1
 checks=[]
 for line in lists[0].read_text().splitlines():
  if not line.strip():continue
  digest,rel=line.split(None,1);rel=rel.strip().lstrip('*');target=lists[0].parent/rel
  assert target.resolve().is_relative_to(out.resolve()) and target.is_file()
  actual=sha(target);assert actual==digest,(version,rel,digest,actual)
  checks.append(rel)
 reports.append({'version':version,'original_path':str(p),'archive_path':str(archive),'bytes':p.stat().st_size,'sha256':sha(p),'member_count':len(members),'members':members,'internal_sha256_checks_passed':len(checks)})
record={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'archives':reports,'zip_path_safety':'PASS: relative canonical paths, no traversal, symlinks, encrypted members or case-colliding duplicates; bounded sizes; exclusive writes.','handoff_comparison':'v0/v1 filenames and v1 scope match prior handoff. Final handoff JSON and separate prior-art-followup ZIP are absent locally; no external handoff archive digest was available to compare. Internal SHA256SUMS fully verified.','source_files_unchanged_during_import':all(sha(Path(x['original_path']))==x['sha256'] for x in reports)}
with (stage/'qa/import_validation.json').open('x') as f:json.dump(record,f,ensure_ascii=False,indent=2)
print(json.dumps({'protected_files':len(files),'protected_bytes':baseline['total_bytes'],'archives':[{k:v for k,v in x.items() if k!='members'} for x in reports]},ensure_ascii=False))
