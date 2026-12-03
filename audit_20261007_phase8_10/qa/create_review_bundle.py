from pathlib import Path
import datetime,hashlib,json,zipfile
r=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def included(p):
 rel=p.relative_to(r);s=rel.as_posix()
 if not p.is_file():return False
 assert not p.is_symlink(),str(p)
 if any(a in {'__pycache__','cache','texmf-config','texmf-var','matplotlib_cache'} for a in rel.parts):return False
 if s.startswith('qa/render_') or s.startswith('qa/contact_'):return False
 if s.startswith('qa/') and p.suffix=='.png':return False
 if s in {'qa/review_bundle_manifest.json','qa/release_manifest.json','qa/source_install_receipt.json','qa/library_delivery.json','qa/library_helper_attempt.txt','CROSS_STAGE_AUDIT_HANDOFF.json','FILE_INDEX.md'}:return False
 if s.startswith('output/') and not(p.suffix=='.pdf' and '/pdf/' in s):return False
 if p.suffix in {'.aux','.out','.toc','.synctex.gz'}:return False
 return True
assert (r/'qa/FINAL_CONTENT_QA.md').is_file(),'Wait for final content adjudication'
paths=[p for p in sorted(r.rglob('*')) if included(p)]
(r/'FILE_INDEX.md').write_text('# Cross-stage audit file index\n\nArchive paths are listed; historical_snapshot files map to sibling phase directories for replay. Original files are copied byte-for-byte. Raw logs, exact results and primary-source access records are retained.\n\n'+'\n'.join('- `'+(str(p.relative_to(r/'historical_snapshot')) if 'historical_snapshot' in p.relative_to(r).parts else 'cross_stage_audit_work/'+p.relative_to(r).as_posix())+'` — '+str(p.stat().st_size)+' bytes' for p in paths)+'\n')
paths.append(r/'FILE_INDEX.md')
files={}
for p in paths:
 rel=p.relative_to(r).as_posix();archive=rel.removeprefix('historical_snapshot/') if rel.startswith('historical_snapshot/') else 'cross_stage_audit_work/'+rel
 assert archive not in files
 files[archive]={'local_relative_path':rel,'bytes':p.stat().st_size,'sha256':sha(p)}
manifest={'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':files,'count':len(files),'total_bytes':sum(x['bytes'] for x in files.values()),'excluded':'Self manifest, bundle archive, later Library/install receipts, page rasterizations and build caches. Historical snapshots mapped to sibling phase directories. No old sources altered.'}
(r/'qa/review_bundle_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
out=r/'output/cross_stage_audit_sources_and_evidence.zip';assert not out.exists()
with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for arc,x in sorted(files.items()):z.write(r/x['local_relative_path'],arc)
 z.write(r/'qa/review_bundle_manifest.json','cross_stage_audit_work/qa/review_bundle_manifest.json')
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for arc,x in files.items():assert hashlib.sha256(z.read(arc)).hexdigest()==x['sha256']
print(json.dumps({'bundle':str(out),'bytes':out.stat().st_size,'sha256':sha(out),'members':len(files)+1,'all_member_hashes_verified':True}))
