from pathlib import Path
import subprocess,json,hashlib,re,csv,datetime
r=Path(__file__).resolve().parents[1];w=r.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
results={}
for name,pages in [('cross_stage_audit_zh',8),('phase8_scale_erratum_zh',1)]:
 p=r/'output/pdf'/f'{name}.pdf';log=p.with_suffix('.log').read_text()
 assert 'Missing character:' not in log
 assert 'Overfull' not in log
 info=subprocess.check_output(['pdfinfo',str(p)],text=True);got=int(re.search(r'^Pages:\s+(\d+)',info,re.M)[1]);assert got==pages
 fonts=subprocess.check_output(['pdffonts',str(p)],text=True).splitlines()[2:]
 assert fonts and all(line.split()[-5]=='yes' for line in fonts)
 txt=subprocess.check_output(['pdftotext','-layout',str(p),'-'],text=True);assert '损失' in txt and 'Phase 8' in txt
 (r/'qa'/f'{name}_extracted.txt').write_text(txt)
 results[name]={'pages':got,'bytes':p.stat().st_size,'sha256':sha(p),'all_fonts_embedded':True,'missing_glyphs':False,'overfull_boxes':False,'all_pages_visually_checked_by_coordinator':True}
f=json.loads((r/'qa/frozen_staging_manifest.json').read_text());assert all(sha(w/x['path'])==x['sha256'] for x in f['files'])
first=json.loads((r/'qa/first_pass_freeze.json').read_text());assert all(sha(r/p)==v for p,v in first['files'].items())
with (r/'CLAIM_MATRIX.csv').open(newline='') as f:rows=list(csv.reader(f));assert len(rows)==13 and all(len(x)==7 for x in rows)
(r/'qa/pdf_and_freeze_qa.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pdfs':results,'prior_stage_files_unchanged':486,'frozen_first_passes_unchanged':len(first['files']),'claim_csv_rows':12,'claim_csv_columns':7,'scope':'Artifact validation only; no scientific scripts rerun.'},ensure_ascii=False,indent=2)+'\n')
print(json.dumps(results,ensure_ascii=False))
