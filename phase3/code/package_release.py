"""Package Phase III plus earlier reproducibility dependencies, without caches."""
from pathlib import Path
import hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'phase3'/'output';OUT.mkdir(exist_ok=True)
selected=[]
for p in ROOT.rglob('*'):
    if not p.is_file():continue
    parts=p.relative_to(ROOT).parts
    if any(v in {'.venv','__pycache__','.git','.DS_Store','tmp','replayed'} for v in parts):continue
    if p.suffix in {'.zip','.aux','.bbl','.blg','.fdb_latexmk','.fls','.log','.out','.toc','.pyc'}:continue
    if p.name in {'artifact_manifest.json'}:continue
    selected.append(p)
manifest={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(selected)}
(OUT/'artifact_manifest.json').write_text(json.dumps(manifest,indent=2))
with zipfile.ZipFile(OUT/'phase3_research_bundle.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in selected:z.write(p,p.relative_to(ROOT))
    z.write(OUT/'artifact_manifest.json','phase3/output/artifact_manifest.json')
print(json.dumps({'files':len(selected)+1,'bytes':(OUT/'phase3_research_bundle.zip').stat().st_size,'output':str(OUT/'phase3_research_bundle.zip')}))
