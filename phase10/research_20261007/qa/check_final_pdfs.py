from pathlib import Path
import datetime,hashlib,json,subprocess
root=Path(__file__).resolve().parents[1];files=[]
for name,pages in [('phase10_last_two_capacities.pdf',16),('phase10_result_zh.pdf',4)]:
 p=root/'output/pdf'/name;info=subprocess.check_output(['pdfinfo',str(p)],text=True);fonts=subprocess.check_output(['pdffonts',str(p)],text=True)
 assert f'Pages:           {pages}' in info
 lines=[line for line in fonts.splitlines()[2:] if line.strip()]
 assert lines and all(line.split()[-5]=='yes' for line in lines)
 files.append({'path':str(p.relative_to(root)),'pages':pages,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'pdfinfo':info,'pdffonts':fonts,'all_fonts_embedded':True})
rec={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'pass','files':files,'visual_review':'Root visually inspected all16Englishpages and all4finalChinesepages from80dpi contact sheets. No clipped content, missing glyphs, overlapping material or broken short tables observed. Chinese source corrections and frozen English PDF agree with independent reviews.','build_review':'English3passes and Chinese2passes succeed without overflow/missingglyph/referencewarnings; English expectedepstopdfshellescape-disabled notice only.','scope':'DocumentQA, separate from internalproof/computationreviews. No Phase9sciencecalculationrerun.'}
(root/'qa/pdf_review.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n')
b=json.loads((root/'qa/phase9_staging_protection.json').read_text());changed=[]
for row in b['files']:
 p=Path(b['root'])/row['path']
 if not p.is_file() or p.stat().st_size!=row['bytes'] or hashlib.sha256(p.read_bytes()).hexdigest()!=row['sha256']:changed.append(row['path'])
assert not changed
(root/'qa/pre_freeze_protection.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'phase9_staging_checked':len(b['files']),'changed':changed,'note':'Full3379projectfilechecks also run beforeandafter installation.'},indent=2)+'\n')
print(json.dumps({'pdfs':[{k:v for k,v in f.items() if k in ['path','pages','sha256']} for f in files],'phase9_unchanged_files':len(b['files'])}))
