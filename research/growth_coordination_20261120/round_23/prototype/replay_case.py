"""Cold replay of one previously adverse stream against every published deterministic record."""
import csv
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

from analysis_common import HERE, OUT, ROOT


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def records(path):
    opener=gzip.open if path.suffix=='.gz' else open
    with opener(path,'rt',newline='') as stream:
        if '.jsonl.' in path.name:
            yield from (json.loads(line) for line in stream)
        else:
            yield from csv.DictReader(stream)


def main():
    started=perf_counter()
    law,delay,seed='common_subgroup',2,92217
    manifest=json.loads((OUT/'controlled.json').read_text())
    key={'law':law,'delay':delay,'seed':seed}
    assert key in manifest['cohort']
    hashes=json.loads((HERE/'freeze.json').read_text())['sha256']
    checked={}
    with tempfile.TemporaryDirectory() as tmp:
        staging=Path(tmp);relative=HERE.relative_to(ROOT);runner=staging/relative/'study.py'
        for name,want in {**hashes,(relative/'freeze.json').as_posix():sha(HERE/'freeze.json')}.items():
            original=ROOT/name;target=staging/name;target.parent.mkdir(parents=True,exist_ok=True)
            if '/round_22/prototype/results/' in name:
                target.symlink_to(original)
            else:
                shutil.copy2(original,target)
            assert sha(target)==want
        dest=staging/'replay'
        env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1')
        subprocess.run([sys.executable,'-B',str(runner),'1','--law',law,'--delay',str(delay),'--seed',str(seed),
                        '--output-dir',str(dest)],check=True,cwd=staging,env=env)
        repl=json.loads((dest/'controlled.json').read_text())
        assert repl['cohort']==[key]
        for name,info in repl['files'].items():
            assert sha(dest/name)==info['sha256']
            assert sha(OUT/name)==manifest['files'][name]['sha256']
            def matches(r):return r['law']==law and int(r['delay'])==delay and int(r['seed'])==seed
            original=(v for v in records(OUT/name) if matches(v))
            checksum=hashlib.sha256();counter=0
            for a,b in zip(original,records(dest/name),strict=True):
                assert a==b,(name,key,counter)
                checksum.update(json.dumps(a,sort_keys=True,separators=(',',':')).encode()+b'\n');counter+=1
            assert counter==info['rows']
            checked[name]=dict(rows=counter,selected_records_sha256=checksum.hexdigest(),replay_file_sha256=info['sha256'])
        runtime=json.loads((dest/'runtime.json').read_text())
    (HERE/'reproduction.json').write_text(json.dumps(dict(status='PASS',cohort=key,
        controlled_sha256=sha(OUT/'controlled.json'),freeze_sha256=sha(HERE/'freeze.json'),files=checked,
        wall_seconds=perf_counter()-started,native_replay_wall_seconds=runtime['wall_ns']/1e9,
        replay_user_cpu_seconds=runtime['user_cpu_seconds'],replay_system_cpu_seconds=runtime['system_cpu_seconds'],
        scope='Independent fresh process with only staged frozen code and read-only links to the original R22 files. All six deterministic exports, including both complete orders and work counters, are compared against the matching original records. Timers are kept separately.'),indent=2)+'\n')


if __name__=='__main__':main()
