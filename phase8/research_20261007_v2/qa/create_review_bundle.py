"""Create a reproducible review bundle from frozen deliverables; keep caches local."""
from pathlib import Path
import datetime,hashlib,json,zipfile
root=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def included(p):
    rel=p.relative_to(root);s=rel.as_posix()
    if not p.is_file():return False
    assert not p.is_symlink(),str(p)
    if any(a in {'__pycache__','cache','texmf-config','texmf-var','matplotlib_cache'} for a in rel.parts):return False
    if s.startswith('qa/render_') or s.startswith('qa/contact_'):return False
    if s.startswith('qa/') and p.suffix=='.png':return False
    if s.startswith('qa/v1_rebuild/'):return s.endswith('rebuild_receipt.json')
    if s in {'qa/review_bundle_manifest.json','qa/release_manifest.json','qa/source_install_receipt.json','qa/library_delivery.json','PHASE8_HANDOFF.json','FILE_INDEX.md'}:return False
    if s.startswith('output/') and not (p.suffix=='.pdf' and '/pdf/' in s):return False
    if p.suffix in {'.aux','.out','.toc','.synctex.gz'}:return False
    if s=='qa/paper_build/curvature_hierarchy.pdf':return False
    return True
paths=[p for p in sorted(root.rglob('*')) if included(p)]
index='# Phase 8 v2 file index\n\nGenerated from frozen scientific deliverables. Build caches and page rasterizations stay in the staging workspace; raw scientific logs and both initial experimental failures are included.\n\n'+'\n'.join('- `'+p.relative_to(root).as_posix()+'` — '+str(p.stat().st_size)+' bytes' for p in paths)+'\n'
(root/'FILE_INDEX.md').write_text(index)
paths.append(root/'FILE_INDEX.md')
files={p.relative_to(root).as_posix():{'bytes':p.stat().st_size,'sha256':sha(p)} for p in paths}
manifest={'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':files,'count':len(files),'total_bytes':sum(v['bytes'] for v in files.values()),'excluded':'Self manifest, bundle archive, later Library/install receipts, local rasterizations and build caches. No scientific source/raw data/result excluded.'}
(root/'qa/review_bundle_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
out=root/'output/phase8_v2_source_results_and_reviews.zip'
assert not out.exists(),'Do not overwrite a released bundle'
with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for rel in sorted(files):z.write(root/rel,'phase8_v2/'+rel)
    z.write(root/'qa/review_bundle_manifest.json','phase8_v2/qa/review_bundle_manifest.json')
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    for rel,v in files.items():assert hashlib.sha256(z.read('phase8_v2/'+rel)).hexdigest()==v['sha256']
print(json.dumps({'bundle':str(out),'bytes':out.stat().st_size,'sha256':sha(out),'members':len(files)+1,'all_member_hashes_verified':True}))
