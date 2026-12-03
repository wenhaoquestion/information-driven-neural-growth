"""Package new pilot evidence without modifying any frozen source file."""
from pathlib import Path
import hashlib,json,zipfile,datetime
r=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
omit={'RELEASE_MANIFEST.json','library_delivery.json','source_install_receipt.json',
      'PILOT_HANDOFF.json','BUNDLE_RECEIPT.json'}
dirs={'__pycache__','texmf-var','texmf-config','cache','render_pilot'}
files=[]
for p in sorted(r.rglob('*')):
    if not p.is_file() or any(x in dirs for x in p.relative_to(r).parts):continue
    if p.name in omit or p.suffix in {'.zip','.aux','.out','.log'}:continue
    if p.suffix=='.png':continue
    # Keep genuine scientific stdout logs, exclude LaTeX's generated log only.
    files.append(p)
for p in sorted(r.rglob('*.log')):
    if 'output/pdf' not in str(p.relative_to(r)) and not any(x in dirs for x in p.relative_to(r).parts):files.append(p)
files=sorted(set(files))
rows={str(p.relative_to(r)):{'bytes':p.stat().st_size,'sha256':sha(p)} for p in files}
manifest={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':rows,
          'count':len(rows),'exclusions':'Self, ZIP, post-packaging receipts/identities, caches, rasterizations, generated LaTeX auxiliary files. Scientific logs included.'}
mp=r/'qa/RELEASE_MANIFEST.json';mp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
archive=r/'output/additive_pilot_sources_and_evidence.zip'
assert not archive.exists(),'Never overwrite an existing release'
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for p in files+[mp]:z.write(p,'additive_pilot_work/'+str(p.relative_to(r)))
    historical=json.loads((r/'qa/HISTORICAL_INPUTS.json').read_text())['copies']
    for x in historical:z.write(r/x['copy_path'],x['original_workspace_path'])
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for rel,d in rows.items():assert hashlib.sha256(z.read('additive_pilot_work/'+rel)).hexdigest()==d['sha256']
    count=len(z.namelist())
receipt={'archive':str(archive),'bytes':archive.stat().st_size,'sha256':sha(archive),
         'zip_members':count,'payload_files':len(rows),'all_payload_hashes_verified':True,
         'manifest_sha256':sha(mp)}
(r/'qa/BUNDLE_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
