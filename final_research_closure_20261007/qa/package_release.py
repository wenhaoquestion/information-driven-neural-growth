"""Create an exclusive closure bundle, including immutable input archives."""
from pathlib import Path
import hashlib,json,zipfile,datetime
r=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
omit={'RELEASE_MANIFEST.json','BUNDLE_RECEIPT.json','library_delivery.json',
      'source_install_receipt.json','FINAL_CLOSURE_HANDOFF.json'}
dirs={'__pycache__','texmf-var','texmf-config','cache','render_final','remote_pdf_check'}
files=[]
for p in sorted(r.rglob('*')):
    if not p.is_file():continue
    rel=p.relative_to(r)
    if any(x in dirs for x in rel.parts) or p.name in omit or p.suffix in {'.png','.aux','.out'}:continue
    if rel.parts[:2]==('output','pdf') and p.suffix=='.log':continue
    if rel.parts[0]=='output' and p.suffix=='.zip':continue
    files.append(p)
rows={str(p.relative_to(r)):{'bytes':p.stat().st_size,'sha256':sha(p)} for p in files}
manifest={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':rows,'count':len(rows),
          'note':'Includes exact historical input ZIPs; excludes self, output ZIP, later identity/install receipts, caches and rasterizations.'}
mp=r/'qa/RELEASE_MANIFEST.json';mp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
archive=r/'output/final_research_closure_sources_and_evidence.zip'
assert not archive.exists(),'Do not overwrite a release'
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for p in files+[mp]:z.write(p,'final_statistical_closure_work/'+str(p.relative_to(r)))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for rel,d in rows.items():assert hashlib.sha256(z.read('final_statistical_closure_work/'+rel)).hexdigest()==d['sha256']
    members=len(z.namelist())
receipt={'archive':str(archive),'bytes':archive.stat().st_size,'sha256':sha(archive),
         'zip_members':members,'payload_files':len(rows),'all_payload_hashes_verified':True,
         'manifest_sha256':sha(mp)}
(r/'qa/BUNDLE_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
