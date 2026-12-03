"""Prepare and clean-build a minimal proposed source archive, without publishing."""
from pathlib import Path
import hashlib,json,shutil,subprocess,zipfile,re
ROOT=Path(__file__).resolve().parents[1]
def main():
    dest=ROOT/'output/source';dest.mkdir(parents=True,exist_ok=True)
    files=[ROOT/'manuscript'/n for n in ['main.tex','sharp_source_mass.tex','general_losses.tex','numerical_table.tex','references.bib','main.bbl','author.tex']]
    files += [ROOT/'figures'/f'{n}.pdf' for n in ['crossing_partitions_schematic','hierarchy_scaling','sensitivity_and_loss','sharp_source_mass']]
    archive=dest/'finite_source.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in files:z.write(p,p.relative_to(ROOT))
    manifest={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    (dest/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    check=ROOT/'qa/source_build';check.mkdir(parents=True,exist_ok=True)
    for p in files:
        target=check/p.relative_to(ROOT);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
    # Remove previous build products to exercise only the archived dependency set.
    for suffix in ['aux','log','out','toc','fls','fdb_latexmk','pdf']:(check/'manuscript'/f'main.{suffix}').unlink(missing_ok=True)
    r=subprocess.run(['latexmk','-pdf','-interaction=nonstopmode','-halt-on-error','main.tex'],cwd=check/'manuscript',text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (ROOT/'qa/source_build.log').write_text(r.stdout)
    log=(check/'manuscript/main.log').read_text()
    problems=[x for x in log.splitlines() if re.search('undefined|Overfull|Missing character|LaTeX Error',x,re.I)]
    record=dict(archive=str(archive.relative_to(ROOT)),files=list(manifest),returncode=r.returncode,latex_problems=problems,archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest())
    (dest/'clean_build.json').write_text(json.dumps(record,indent=2)+'\n')
    assert r.returncode==0 and not problems,record
    print(json.dumps(record,indent=2))
if __name__=='__main__':main()
