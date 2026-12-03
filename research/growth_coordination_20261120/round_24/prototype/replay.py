"""Regenerate every law, masked case and measured forecast from only the frozen sources."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from time import perf_counter
from release import HERE, ROOT, doc, sha


def main():
    tic=perf_counter()
    out=HERE/'results';manifest=doc(out/'controlled.json');original=doc(out/'runtime.json')
    freeze=HERE/'freeze.json';frozen=sha(freeze)
    assert original['freeze_sha256']==manifest['freeze_sha256']==frozen
    pins=doc(freeze)['sha256'];parts={}
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp)
        for name,h in {**pins,freeze.relative_to(ROOT).as_posix():frozen}.items():
            dest=base/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,dest);assert sha(dest)==h
        prog=base/HERE.relative_to(ROOT)/'study.py'
        env=dict(os.environ,OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',OMP_NUM_THREADS='1')
        for stem,condition in manifest['conditions'].items():
            with tempfile.TemporaryDirectory(dir=base) as work:
                target=Path(work)
                subprocess.run([sys.executable,'-B',str(prog),str(original['workers']),'--stem',stem,'--output-dir',str(target)],
                               env=env,cwd=base,check=True)
                actual=doc(target/'controlled.json');runtime=doc(target/'runtime.json')
                assert actual['conditions']=={stem:condition}
                for name in ('freeze_sha256','fields','policies','residual_policies','roles','role_policies','grid','seeds'):
                    assert actual[name]==manifest[name],(stem,name)
                files={}
                for key in ('ledgers','event_ledgers'):
                    assert len(actual[key])==1
                    for name,h in actual[key].items():
                        assert sha(target/name)==sha(out/name)==manifest[key][name]==h,name
                        files[name]=h
                parts[stem]=dict(files=files,wall_ns=runtime['wall_ns'],user_cpu_seconds=runtime['user_cpu_seconds'],
                                 system_cpu_seconds=runtime['system_cpu_seconds'])
                print('Clean source replay passed',stem,flush=True)
    receipt=dict(status='PASS',freeze_sha256=frozen,controlled_sha256=sha(out/'controlled.json'),driver_sha256=sha(Path(__file__)),
                 elapsed_seconds=perf_counter()-tic,sources_staged=len(pins)+1,conditions=parts,
                 scope='All 96 registered runs regenerated in a separate project tree from frozen sources, one stratum at a time. Every original case archive and complete event archive compares byte for byte. Nondeterministic runtime records are stored separately.')
    (HERE/'reproduction.json').write_text(json.dumps(receipt,indent=2)+'\n')

if __name__=='__main__':main()
