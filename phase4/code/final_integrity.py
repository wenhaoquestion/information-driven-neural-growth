"""Verify original preservation and record the current local deliverables."""
from pathlib import Path
import hashlib,json,platform,subprocess,sys
from datetime import datetime,timezone
import numpy,scipy,matplotlib,mpmath
ROOT=Path(__file__).resolve().parents[2]; P4=ROOT/'phase4'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
base=json.loads((P4/'baseline_manifest.json').read_text())
errors=[]
for rel,meta in base.items():
    p=ROOT/rel
    if not p.exists() or sha(p)!=meta['sha256']:errors.append(rel)
assert not errors,errors
pdfs={}
for p in sorted((P4/'output/pdf').glob('*.pdf')):
    info=subprocess.check_output(['pdfinfo',str(p)],text=True)
    pages=int(next(x.split(':',1)[1] for x in info.splitlines() if x.startswith('Pages:')))
    pdfs[str(p.relative_to(ROOT))]={'sha256':sha(p),'pages':pages,'bytes':p.stat().st_size}
authors={}
for rel in ['publication/finite/manuscript','publication/evidence/manuscript','new_research/evidence/manuscript']:
    p=P4/rel/'author.tex';authors[rel]=sha(p)==sha(ROOT/'author.tex')
assert all(authors.values())
record={'checked_at_utc':datetime.now(timezone.utc).isoformat(),'original_scientific_files_checked':len(base),'original_changes_or_missing':errors,'supplied_author_block_matches':authors,'final_pdfs':pdfs,'scope':'Original scientific-file hash preservation, supplied author block, and final PDF identities. Does not imply author proof verification.'}
(P4/'qa/final_integrity.json').write_text(json.dumps(record,indent=2))
env={'python':sys.version,'platform':platform.platform(),'machine':platform.machine(),'numpy':numpy.__version__,'scipy':scipy.__version__,'matplotlib':matplotlib.__version__,'mpmath':mpmath.__version__,'compute':'Existing local CPU environment; no paid remote compute.','tex':subprocess.check_output(['pdflatex','--version'],text=True).splitlines()[0],'latexmk':subprocess.check_output(['latexmk','-v'],text=True).strip(),'poppler':subprocess.run(['pdfinfo','-v'],text=True,capture_output=True).stderr.strip()}
(P4/'ENVIRONMENT.json').write_text(json.dumps(env,indent=2))
manifest={}
ignored={'.aux','.log','.out','.toc','.fdb_latexmk','.fls','.blg','.pyc','.synctex.gz'}
for p in sorted(P4.rglob('*')):
    if not p.is_file() or p.name=='ARTIFACT_MANIFEST.json':continue
    relative=p.relative_to(P4)
    if 'tmp' in relative.parts or 'qa' in relative.parts or '__pycache__' in relative.parts:continue
    if p.suffix in ignored:continue
    manifest[str(relative)]={'sha256':sha(p),'bytes':p.stat().st_size}
(P4/'ARTIFACT_MANIFEST.json').write_text(json.dumps({'scope':'Phase IV scientific/source/output files, excluding QA/temp trees and transient TeX/cache files. Original baseline is separate.','files':manifest},indent=2))
print(json.dumps(record,indent=2)); print('Manifest files:',len(manifest))
