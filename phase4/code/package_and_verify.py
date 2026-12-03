"""Build local, minimal source bundles; verify from clean extraction. No upload."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]
P4 = ROOT / 'phase4'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def run(args, cwd):
    return subprocess.run(args, cwd=cwd, check=True, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout

def package(name, directory, pdfname):
    source = P4 / directory / 'manuscript'
    destination = P4 / directory / 'output/source'
    destination.mkdir(parents=True, exist_ok=True)
    files = sorted(source.glob('*.tex'))
    files += sorted(source.glob('*.bib')) + sorted(source.glob('*.bbl'))
    # Every included figure is referenced by the compiled manuscript.
    files += sorted((source / 'figures').glob('*.pdf'))
    archive = destination / f'{name}_source.zip'
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
        for file in files:
            z.write(file, file.relative_to(source))
    clean = P4 / 'qa' / name / 'clean_source_build'
    if clean.exists():
        shutil.rmtree(clean)
    clean.mkdir(parents=True)
    with zipfile.ZipFile(archive) as z:
        z.extractall(clean)
    output = run(['latexmk', '-pdf', '-interaction=nonstopmode',
                  '-halt-on-error', 'main.tex'], clean)
    (clean.parent / 'clean_build.log').write_text(output)
    log = (clean / 'main.log').read_text()
    problems = [line for line in log.splitlines()
                if any(key in line for key in
                       ('LaTeX Warning', 'Package hyperref Warning',
                        'Overfull', 'Underfull', 'undefined', 'Missing character'))]
    # Same text is a stable comparison across different PDF build timestamps.
    original_text = run(['pdftotext', '-layout', str(source / 'main.pdf'), '-'], ROOT)
    clean_text = run(['pdftotext', '-layout', 'main.pdf', '-'], clean)
    assert original_text == clean_text, name + ': clean build text differs'
    assert not problems, problems
    assert (source / 'author.tex').read_bytes() == (ROOT / 'author.tex').read_bytes()
    info = run(['pdfinfo', str(source / 'main.pdf')], ROOT)
    assert 'Wenyu Huang' in info
    assert 'University of California San Diego' in original_text
    public_copy = P4 / 'output/pdf' / pdfname
    public_copy.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source / 'main.pdf', public_copy)
    record = {
        'scope': 'Local source packaging and isolated clean TeX build; no release',
        'source_directory': str(source.relative_to(ROOT)),
        'archive': str(archive.relative_to(ROOT)),
        'archive_sha256': sha(archive),
        'files': {str(file.relative_to(source)): sha(file) for file in files},
        'file_count': len(files),
        'clean_build_text_identical': True,
        'author_tex_identical': True,
        'reported_problems': problems,
        'pdf': str(public_copy.relative_to(ROOT)),
        'pdf_sha256': sha(public_copy),
        'pdfinfo': info,
    }
    (clean.parent / 'package_verification.json').write_text(json.dumps(record, indent=2))
    return record

if __name__ == '__main__':
    records = [
        package('evidence', 'publication/evidence', 'evidence_interfaces.pdf'),
        package('retained_evidence', 'new_research/evidence', 'retained_evidence_research.pdf'),
    ]
    finite = P4 / 'publication/finite/output/pdf/finite_representation_growth.pdf'
    shutil.copy2(finite, P4 / 'output/pdf' / finite.name)
    (P4 / 'qa/package_verification.json').write_text(json.dumps(records, indent=2))
    print(json.dumps([{k: r[k] for k in ('archive','file_count','pdf','reported_problems')}
                      for r in records], indent=2))
