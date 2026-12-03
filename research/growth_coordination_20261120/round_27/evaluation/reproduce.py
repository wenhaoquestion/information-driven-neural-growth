"""Reissue and price the two protected forecasts, then repeat the retrospective field assessment."""
import argparse
from datetime import datetime,timezone
from pathlib import Path
import subprocess
import sys
import tempfile
from cohorts import ARMS,HERE,SITES,paths
from field_io import read,sha,write


def call(module,*args):
    subprocess.run([sys.executable,'-B',str(HERE/module),*map(str,args)],check=True)


def run(site,out,resume=False):
    if out.resolve()==paths(site)['directory'].resolve():raise ValueError('Use an independent output directory')
    out.mkdir(parents=True,exist_ok=True)
    if not resume and any(out.iterdir()):raise ValueError('The work directory must be empty')
    stages=[('allocation_receipt.json','issue.py',()),('results.json','outcomes.py',()),
            ('incremental_costs.json','issue.py',('--prices-only',)),('allocation_costs.json','issue.py',('--combine-costs',))]
    for target,module,args in stages:
        if not resume or not (out/target).exists():call(module,'--site',site,'--directory',out,*args)


def compare(site,out):
    d=paths(site)['directory'];a=read(d/'allocation_receipt.json');b=read(out/'allocation_receipt.json')
    for k in a:
        if k not in ('started_utc','finished_utc','elapsed_seconds'):assert a[k]==b[k],k
    scores=read(d/'results.json');same={}
    files=['results.json',*a['sha256'],*scores['artifacts']]
    for name in files:
        h=sha(d/name);assert sha(out/name)==h,(site,name);same[name]=h
    orig=read(d/'incremental_costs.json');new=read(out/'incremental_costs.json')
    assert orig['allocation_receipt_sha256']==sha(d/'allocation_receipt.json') and new['allocation_receipt_sha256']==sha(out/'allocation_receipt.json')
    assert orig['boundary']==new['boundary']
    for c in ('delayed','prompt'):
        for arm in ARMS:
            for phase in ('warm','scored'):
                rec=new['clocks'][c][arm][phase];first=orig['clocks'][c][arm][phase]
                assert rec['issues']==first['issues']==24 and rec['rows']==first['rows']
                assert len(rec['wall_ns'])==len(rec['cpu_ns'])==3 and min(rec['wall_ns']+rec['cpu_ns'])>0 and rec['peak_traced_bytes']>0
    return dict(site=site,verified=True,status='passed',verified_utc=datetime.now(timezone.utc).isoformat(),
                original_receipt_sha256=sha(d/'allocation_receipt.json'),sha256=same,byte_identical_files=len(same),repriced_policy_clock_cases=4,
                repeat_prices=read(out/'allocation_costs.json')['clocks'],
                scope='Clean isolated R27 issue, assessment and standalone pricing on immutable original R26 inputs. Original predictions, actions, class and missing bounds, risk envelopes and discrete decisions checked by file hash. Wall time and allocator peaks are measured separately.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--site',required=True,choices=SITES);p.add_argument('--work-dir',type=Path);p.add_argument('--receipt',type=Path);p.add_argument('--compare-only',action='store_true');p.add_argument('--resume',action='store_true');a=p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        folder=a.work_dir or Path(tmp)
        if not a.compare_only:run(a.site,folder,a.resume)
        result=compare(a.site,folder)
        if a.receipt:write(a.receipt,result)
        print(a.site,result['byte_identical_files'],'byte-identical files',flush=True)
