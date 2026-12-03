"""Package only research artifacts, raw evidence, and the preserved baseline."""
from pathlib import Path
import hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[1]

def main():
    out=ROOT/'output';out.mkdir(exist_ok=True)
    archive=out/'phase2_research_bundle.zip'
    skip_suffix={'.pyc','.aux','.blg','.fls','.fdb_latexmk','.out','.toc','.bbl'}
    paths=[]
    for p in sorted(ROOT.rglob('*')):
        if not p.is_file():continue
        rel=p.relative_to(ROOT)
        if any(q in {'tmp','__pycache__','replayed'} for q in rel.parts):continue
        if p.suffix in skip_suffix or p.name=='.DS_Store':continue
        if p.name in ['phase2_research_bundle.zip','artifact_manifest.json']:continue
        if rel==Path('manuscript/main.pdf'):continue
        paths.append(p)
    entries={str(Path('phase2')/p.relative_to(ROOT)):{'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in paths}
    manifest={'format':'sha256','entries':entries,'excluded':'runtime/dependency caches, PDF QA scratch, redundant replay data, TeX auxiliaries; no external papers copied'}
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in paths:z.write(p,Path('phase2')/p.relative_to(ROOT))
        z.writestr('phase2/output/artifact_manifest.json',json.dumps(manifest,indent=2))
    manifest['archive_sha256']=hashlib.sha256(archive.read_bytes()).hexdigest()
    manifest['archive_bytes']=archive.stat().st_size
    (out/'artifact_manifest.json').write_text(json.dumps(manifest,indent=2))
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        inside=json.loads(z.read('phase2/output/artifact_manifest.json'))
        for name,meta in inside['entries'].items():assert hashlib.sha256(z.read(name)).hexdigest()==meta['sha256']
    print(json.dumps({'files':len(paths),'archive_bytes':archive.stat().st_size,'sha256':manifest['archive_sha256']},indent=2))
if __name__=='__main__':main()
