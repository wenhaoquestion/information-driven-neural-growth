from pathlib import Path
import datetime
import hashlib
import json
import re
import subprocess

p9 = Path(__file__).resolve().parents[2]
manuscript = p9 / 'manuscript'
qa = p9 / 'qa/paper_build'
main = manuscript / 'phase9_weighted_quartet.tex'
texts = {p.name:p.read_text() for p in manuscript.glob('*.tex')}
all_tex = '\n'.join(texts.values())
labels = re.findall(r'\\label\{([^}]+)\}', all_tex)
refs = re.findall(r'\\(?:eqref|ref)\{([^}]+)\}', all_tex)
cites = [x.strip() for group in re.findall(r'\\cite(?:\[[^]]*\])?\{([^}]+)\}', all_tex) for x in group.split(',')]
bibitems = re.findall(r'\\bibitem\{([^}]+)\}', all_tex)
inputs = re.findall(r'\\input\{([^}]+)\}', all_tex)
log = (qa / 'pass_3.log').read_text()
failures = {
    'undefined_references': sorted(set(refs)-set(labels)),
    'undefined_citations': sorted(set(cites)-set(bibitems)),
    'duplicate_labels': sorted({x for x in labels if labels.count(x)>1}),
    'missing_inputs': [x for x in inputs if not (manuscript/(x+'.tex')).exists()],
    'control_characters': [name for name,s in texts.items() if any(ord(c)<32 and c not in '\r\n\t' for c in s)],
    'build_diagnostics': re.findall(r'^.*(?:Overfull|Underfull|Missing character|undefined|multiply defined|^!).*$',log,re.M),
}
assert not any(failures.values()),failures
pdf = manuscript / 'phase9_weighted_quartet.pdf'
info = subprocess.check_output(['pdfinfo',str(pdf)],text=True)
fonts = subprocess.check_output(['pdffonts',str(pdf)],text=True)
(qa/'pdfinfo.txt').write_text(info)
(qa/'pdffonts.txt').write_text(fonts)
hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(manuscript.iterdir()) if p.is_file()}
reviewed = {
    'research/degree_gap/weighted_four_state_upper.tex':'6da98f955a6cbea3c61f9771a6df3005687826bbe56465522a78b8d6aebaf6f8',
    'research/adversarial/coordinate_obstructions.tex':'2b7556bea8f30f567c14450f4600664c47421b052a43ca3abaf8eeaeeb6f016e',
}
for rel, expected in reviewed.items():
    assert hashlib.sha256((p9/rel).read_bytes()).hexdigest()==expected,rel
receipt={
    'status':'pass',
    'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'main':str(main),
    'pdf':str(pdf),
    'pages':int(re.search(r'^Pages:\s+(\d+)',info,re.M).group(1)),
    'build':'sh build.sh ../qa/paper_build; three pdflatex passes, -no-shell-escape -interaction=nonstopmode -halt-on-error',
    'tex_version':subprocess.check_output(['pdflatex','--version'],text=True).splitlines()[0],
    'failures':failures,
    'expected_notice':'epstopdf: Shell escape feature is not enabled. Included figure is already PDF; no conversion required.',
    'source_review_hashes_confirmed':reviewed,
    'label_count':len(labels),'reference_count':len(refs),'citation_count':len(cites),'bibliography_entries':len(bibitems),
    'manual_visual_spot_check_pages':[1,16],
    'full_visual_qa':'delegated to parent/root after this assembly receipt',
    'manuscript_hashes':hashes,
    'scope':'Build and editorial assembly QA, not a formal mathematical verification or external peer review.',
}
(qa/'build_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({k:receipt[k] for k in ['status','pages','label_count','reference_count','citation_count','bibliography_entries']}))
