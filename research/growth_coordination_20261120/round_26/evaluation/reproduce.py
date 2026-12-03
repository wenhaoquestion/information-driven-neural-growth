"""Reissue public forecasts from pinned inputs and verify deterministic outputs and resource scope."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
import tempfile
from cohorts import ARMS,HERE,SITES,paths
from native import read,sha,write

SCORED=('results.json','score_groups.json.gz','schedules.csv.gz','schedule_ties.csv.gz','bounds_witness.csv.gz',
        'same_set_budgets.csv.gz','exposure.csv.gz','issue_risk.csv.gz')
TRANSFORMS=('transformed.csv.gz','transform_issues.jsonl.gz','transform_boundary.json')

def call(module, *args):
    subprocess.run([sys.executable,'-B',str(HERE/module),*map(str,args)],check=True)

def run(site,out,resume):
    if out.resolve()==paths(site)['directory'].resolve():raise ValueError('Use a separate replay directory')
    out.mkdir(parents=True,exist_ok=True)
    if not resume and any(out.iterdir()):raise ValueError('Use an empty directory, or specify --resume for this same replay')
    def step(target,module,*args):
        if not resume or not (out/target).exists():call(module,*args)
    fresh=site=='broadway_2019'
    if fresh:step('native/execution_receipt.json','native.py','--output-dir',out/'native')
    step('transform_receipt.json','issue.py','--site',site,'--directory',out)
    step('results.json','outcomes.py','--site',site,'--directory',out)
    if fresh:step('native/standalone_costs.json','native.py','--output-dir',out/'native','--prices-only')
    step('incremental_costs.json','issue.py','--site',site,'--directory',out,'--prices-only')
    step('transform_costs.json','issue.py','--site',site,'--directory',out,'--combine-costs')
    if fresh:step('full_standalone.json','full_prices.py','--directory',out)

def compare(site,out):
    original=paths(site)['directory'];files=[*SCORED,*TRANSFORMS]
    first=read(original/'transform_receipt.json');again=read(out/'transform_receipt.json')
    for field in ('site','sha256','native_panel_sha256','native_commitments_sha256','projected_inputs_sha256',
                  'protocol_lock_sha256','implementation_lock_sha256','issues','arm_issues'):
        assert first[field]==again[field],field
    fresh=site=='broadway_2019'
    if fresh:
        a=read(original/'native/execution_receipt.json');b=read(out/'native/execution_receipt.json')
        for key in ('native_lock_sha256','protocol_lock_sha256','deterministic','intended_warm_hours','intended_scored_hours'):
            assert a[key]==b[key],key
        files.extend('native/'+n for n in a['deterministic'])
        call('full_prices.py','--compare',original/'full_standalone.json',out/'full_standalone.json')
        p=read(original/'native/standalone_costs.json');r=read(out/'native/standalone_costs.json')
        for c,arms in p['clocks'].items():
            for arm,z in arms.items():
                for k in ('calendar_peak_numeric_bytes','head_peak_numeric_bytes','residual_peak_numeric_bytes'):
                    assert z[k]==r['clocks'][c][arm][k],(c,arm,k)
    same={}
    for name in files:
        original_hash=sha(original/name);assert sha(out/name)==original_hash,(site,name)
        same[name]=original_hash
    costs=read(original/'incremental_costs.json');repriced=read(out/'incremental_costs.json')
    for c in ('delayed','prompt'):
        for arm in ARMS:
            for phase in ('warm','scored'):
                r=repriced['clocks'][c][arm][phase];a=costs['clocks'][c][arm][phase]
                assert r['rows']==a['rows'] and r['issues']==a['issues']==24
                assert all(len(r[key])==3 and min(r[key])>0 for key in ('wall_ns','cpu_ns'))
                assert r['peak_traced_bytes']>0
    rep=read(out/'transform_costs.json')
    return dict(status='passed',verified=True,site=site,verified_utc=datetime.now(timezone.utc).isoformat(),
                original_transform_receipt_sha256=sha(original/'transform_receipt.json'),sha256=same,
                byte_identical_files=len(same),repriced_incremental=rep['clocks'],repriced_native_policy_clock_cases=36 if fresh else 0,
                repriced_live_wrapper_clock_cases=8 if fresh else 0,scope='All original predictions, actions, ranks, budgets, missing outcomes and raw operation counts compared by SHA-256. Timing and allocator observations vary; their commitments, horizons and resource scopes were rechecked.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--site',required=True,choices=SITES);p.add_argument('--work-dir',type=Path);p.add_argument('--receipt',type=Path);p.add_argument('--resume',action='store_true');p.add_argument('--compare-only',action='store_true');a=p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        folder=a.work_dir or Path(tmp)
        if not a.compare_only:run(a.site,folder,a.resume)
        result=compare(a.site,folder)
        if a.receipt:write(a.receipt,result)
        print(a.site,result['byte_identical_files'],'byte-identical files',flush=True)
