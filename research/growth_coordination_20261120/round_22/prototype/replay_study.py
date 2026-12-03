"""Replay each controlled case from only the frozen sources, one stem on disk at a time."""
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from time import perf_counter

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
OUT=HERE/'results'
TIMERS={'construct_ns','warm_issue_ns','warm_release_ns','scored_issue_ns','scored_release_ns',
        'terminal_release_ns','first_scored_issue_ns','native_commission_ns'}


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    tic=perf_counter();manifest=json.loads((OUT/'controlled.json').read_text());runtime=json.loads((OUT/'runtime.json').read_text())
    frozen=HERE/'freeze.json';pins=json.loads(frozen.read_text())['sha256']
    assert sha(frozen)==runtime['freeze_sha256'] and sha(OUT/'controlled.json')==runtime['controlled_sha256']
    results={}
    with tempfile.TemporaryDirectory() as work:
        root=Path(work);env=dict(os.environ,**runtime['thread_environment'])
        for name,h in {**pins,frozen.relative_to(ROOT).as_posix():sha(frozen)}.items():
            target=root/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,target)
            assert sha(target)==h
        runner=root/HERE.relative_to(ROOT)/'study.py'
        for stem,meta in manifest['conditions'].items():
            with tempfile.TemporaryDirectory(dir=root) as directory:
                dst=Path(directory)
                subprocess.run([sys.executable,'-B',str(runner),str(runtime['workers']),'--stem',stem,'--output-dir',str(dst)],
                               cwd=root,env=env,check=True)
                rep=json.loads((dst/'controlled.json').read_text())
                assert rep['conditions']=={stem:meta}
                arc,log=meta['archive'],meta['events']
                assert sha(dst/arc)==sha(OUT/arc)==rep['ledgers'][arc]==manifest['ledgers'][arc]
                assert sha(dst/log)==rep['event_ledgers'][log] and sha(OUT/log)==manifest['event_ledgers'][log]
                digest=hashlib.sha256();timers=0
                with gzip.open(dst/log,'rt') as lhs,gzip.open(OUT/log,'rt') as rhs:
                    for seed,first,second in zip(manifest['seeds'],lhs,rhs,strict=True):
                        a,b=json.loads(first),json.loads(second)
                        assert a['seed']==b['seed']==seed
                        x,y=a.pop('timing'),b.pop('timing')
                        for d in ('2','1'):
                            assert set(x[d])==set(y[d])==set(manifest['native_policies'])
                            for m in x[d]:
                                assert set(x[d][m])==set(y[d][m])==TIMERS
                                timers+=len(TIMERS)
                        assert a==b,(stem,seed)
                        digest.update(json.dumps(a,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n')
                results[stem]=dict(case_archive_sha256=sha(dst/arc),original_event_sha256=sha(OUT/log),replay_event_sha256=sha(dst/log),
                                   deterministic_event_sha256=digest.hexdigest(),excluded_timing_values=timers)
                print('Clean staged case archive and event replay passed',stem,flush=True)
    receipt=dict(status='PASS',controlled_sha256=sha(OUT/'controlled.json'),freeze_sha256=sha(frozen),driver_sha256=sha(Path(__file__)),
                 sources_staged=len(pins)+1,elapsed_seconds=perf_counter()-tic,conditions=results,
                 comparison='Byte-identical NPZ, complete per-condition seed manifest equality, all original event fields except eight named elapsed timers.')
    (HERE/'reproduction.json').write_text(json.dumps(receipt,indent=2)+'\n')


if __name__=='__main__':main()
