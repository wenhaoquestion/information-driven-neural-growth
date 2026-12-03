"""Measure four fresh Broadway end-to-end policies independently using two closed forecast receipts."""
import argparse
from datetime import datetime,timezone
import fcntl
import gzip
import json
from pathlib import Path
import platform
import shutil
import sys
import tempfile
import numpy as np

from cohorts import ARMS,HERE,paths
from native import SITE,ROOT,invoke,read,sha,stage,write

OUTPUT = 'full_standalone.json'
LOCK = HERE/'full_prices_lock.json'
TRANSFORM = HERE.parent/'prototype/transform.py'
EXTRAS = (HERE/'full_price_worker.py',HERE/'field_transform.py',HERE/'cohorts.py',TRANSFORM)


def expectations(directory):
    native=directory/'native'
    nr=read(native/'execution_receipt.json')
    tr=read(directory/'transform_receipt.json')
    assert nr['site']==tr['site']==SITE and nr['status']==tr['status']=='passed'
    assert tr['native_receipt_sha256']==sha(native/'execution_receipt.json')
    for k in ('commitments.jsonl.gz','work.json'):
        assert sha(native/k)==nr['sha256'][k]
    assert sha(directory/'transform_issues.jsonl.gz')==tr['sha256']['transform_issues.jsonl.gz']
    clocks=('delayed','prompt')
    issued={c:[] for c in clocks}
    with gzip.open(native/'commitments.jsonl.gz','rt') as f:
        for row in map(json.loads,f):
            if row['kind']=='issue':
                assert len(issued[row['clock']])==row['block']
                values=row['sha256']
                issued[row['clock']].append(dict(bank=values['bank'],domain_direct=values['domain_direct'],protected={}))
    with gzip.open(directory/'transform_issues.jsonl.gz','rt') as f:
        for row in map(json.loads,f):
            block=issued[row['clock']][row['block']]['protected']
            assert row['arm'] not in block
            block[row['arm']]={k:row[k] for k in ('sha256','order_sha256','work')}
    assert all(len(blocks)==48 and all(set(r['protected'])==set(ARMS) for r in blocks) for blocks in issued.values())
    z=read(native/'work.json')['clocks']
    return dict(issues=issued,terminal_work={c:dict(calendars={'base':z[c]['calendars']['base']},native={},
                 arms={'domain_direct':z[c]['arms']['domain_direct']},shared_bank=z[c]['shared_bank']) for c in clocks})


def execute(directory,output):
    if output.exists():
        raise FileExistsError(output)
    stamp=datetime.now(timezone.utc).isoformat()
    lock=read(LOCK)
    for k,h in lock['sha256'].items():
        assert sha(ROOT/k)==h,k
    for lockfile,model in ((HERE/'transform_lock.json',TRANSFORM),(HERE.parent/'prototype/model_lock.json',TRANSFORM)):
        assert read(lockfile)['sha256'][str(model.relative_to(ROOT))]==sha(model)
    nr=read(directory/'native/execution_receipt.json')
    tr=read(directory/'transform_receipt.json')
    assert nr['native_lock_sha256']==sha(HERE/'native_lock.json')
    assert tr['implementation_lock_sha256']==sha(HERE/'transform_lock.json')
    refs={str(p.relative_to(directory)):sha(p) for p in (directory/'native/execution_receipt.json',
        directory/'native/commitments.jsonl.gz',directory/'native/work.json',directory/'transform_receipt.json',directory/'transform_issues.jsonl.gz')}
    prices_input=expectations(directory)
    with tempfile.TemporaryDirectory() as tmp,(ROOT/'research/pivot_20261024/TRAINING.lock').open('rb') as mutex:
        fcntl.flock(mutex,fcntl.LOCK_EX)
        work=Path(tmp)
        modules,_=stage(work,read(HERE/'native_lock.json'))
        for source in EXTRAS:
            k=str(source.relative_to(ROOT));dest=work/k
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source,dest)
            assert sha(dest)==lock['sha256'][k];modules.append(k)
        write(work/'expectations.json',prices_input)
        modules.append('expectations.json')
        invoke(work,dict(module=str(EXTRAS[0].relative_to(ROOT)),inputs=modules,arguments=[
            '--source',str(work/'site_inputs'),'--expectations',str(work/'expectations.json'),'--output-dir',str(work/'output')],
            scenario=SITE,action='four_standalone_protection_prices'))
        result=read(work/'output/full_prices.json')
        boundary=read(work/'output/boundary.json')
        assert boundary['unexpected_denials']==[] and boundary['isolated_interpreter']
        result.update(boundary=boundary,expectations_sha256=sha(work/'expectations.json'))
    result.update(original_sha256=refs,pricing_implementation_sha256=sha(LOCK),transform_lock_sha256=sha(HERE/'transform_lock.json'),
        native_lock_sha256=sha(HERE/'native_lock.json'),shared_model_lock_sha256=sha(HERE.parent/'prototype/model_lock.json'),
        started_utc=stamp,finished_utc=datetime.now(timezone.utc).isoformat(),platform=platform.platform(),
        python=platform.python_version(),numpy=np.__version__,math_thread_limit=1)
    write(output,result)
    print(output,sha(output),flush=True)


def compare(left,right):
    a,b=read(left),read(right)
    for k in ('site','intended_scored_hours','terminal_work','pricing_implementation_sha256','native_lock_sha256',
              'transform_lock_sha256','shared_model_lock_sha256','expectations_sha256'):
        assert a[k]==b[k],k
    for c,rows in a['clocks'].items():
        for arm,row in rows.items():
            other=b['clocks'][c][arm]
            for k in ('verified_issues','scored_sign_counts','native_work_sha256','numeric_peaks','transform_peak_output_bytes'):
                assert row[k]==other[k],(c,arm,k)
            assert len(other['passes_ns'])==len(other['passes_cpu_ns'])==3
            assert all(other[k]>0 for k in ('wall_issue_us_per_hour','cpu_issue_us_per_hour','wall_release_us_per_hour','cpu_release_us_per_hour'))
    print('Deterministic input commitments, work, signs, numeric peak fields and 384 protected issue receipts match.',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory',type=Path,default=paths(SITE)['directory'])
    parser.add_argument('--output',type=Path)
    parser.add_argument('--compare',type=Path,nargs=2,metavar=('ORIGINAL','REPLAY'))
    args=parser.parse_args()
    if args.compare:compare(*args.compare)
    else:execute(args.directory,args.output or args.directory/OUTPUT)
