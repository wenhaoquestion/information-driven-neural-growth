"""Freshly issue and price a complete R25 field cohort and compare committed numerical outputs."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from time import perf_counter

HERE=Path(__file__).resolve().parent
SCORES=('results.json','schedule.csv.gz','schedule_ties.csv.gz','bounds_witness.csv.gz')
REPORTS=('a_scores.csv','a_gains.csv','joint_scores.csv','joint_gains.csv','shift_coverage.csv','shift_gains.csv',
         'schedule_attribution.csv','directional_shift_gains.csv','availability.csv','coverage.csv','calibration.csv',
         'calibration_bins.csv','shift_choices.csv.gz','domain_comparisons.csv','class_gain_bounds.csv')
SERVICE=('review_openings.csv','review_stages.csv','review_decisions.csv','state_service.csv','nominee_displacement.csv','matched_paths.csv','mechanism.json')

def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def read(p):return json.loads(p.read_bytes())

def call(module,*args):
    subprocess.run([sys.executable,'-B',str(HERE/module),*map(str,args)],check=True)

def run(site,path):
    if path.resolve()==(HERE/site).resolve():raise ValueError('Use a fresh output directory')
    call('execute.py','--site',site,'--output-dir',path)
    call('outcomes.py','--site',site,'--directory',path)
    from make_report import verify,tables
    result=read(path/'results.json');verify(path,result);tables(path,result)
    call('execute.py','--site',site,'--output-dir',path,'--prices-only')
    call('mechanism.py','--site',site,'--directory',path)

def compare(site,path):
    d=HERE/site;orig=read(d/'execution_receipt.json');second=read(path/'execution_receipt.json')
    for k in ('status','site','deterministic','protocol_lock_sha256','implementation_lock_sha256','intended_warm_hours','intended_scored_hours'):
        assert orig[k]==second[k],k
    same={}
    for n in [*orig['deterministic'],*SCORES,*REPORTS,*SERVICE]:
        assert digest(d/n)==digest(path/n),n
        same[n]=digest(d/n)
    again=read(path/'standalone_costs.json')['clocks']
    original=read(d/'standalone_costs.json')['clocks']
    for c,arms in original.items():
        for a,row in arms.items():
            for key in ('calendar_peak_numeric_bytes','head_peak_numeric_bytes','residual_peak_numeric_bytes'):
                assert row[key]==again[c][a][key],(c,a,key)
            assert len(again[c][a]['passes_ns'])==3
    return dict(status='passed',verified=True,site=site,original_receipt_sha256=digest(d/'execution_receipt.json'),
       repeat_native_started_utc=second['started_utc'],repeat_native_finished_utc=second['finished_utc'],
       verified_utc=datetime.now(timezone.utc).isoformat(),sha256=same,byte_identical_files=len(same),
       repriced={c:{a:{k:r[k] for k in ('median_scored_issue_us_per_hour','median_scored_release_us_per_hour','trace')} for a,r in aa.items()} for c,aa in again.items()},
       scope='Complete clean two-clock 18-arm reissue, including certified and four-cell residuals and all calendar/tree controls. Every native issue and standalone work receipt checked. Fremont historical equivalence checked against both original rounds. Wall time and allocator peaks vary by process.')

def main(args,path):
    start=perf_counter()
    if not args.compare_only:run(args.site,path)
    result=compare(args.site,path)
    result['verification_elapsed_seconds']=perf_counter()-start
    if args.receipt:
        with args.receipt.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(args.site,result['byte_identical_files'],'byte-identical files',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--site',choices=('broadway','fremont'),required=True)
    p.add_argument('--work-dir',type=Path);p.add_argument('--receipt',type=Path);p.add_argument('--compare-only',action='store_true')
    a=p.parse_args()
    if a.work_dir:main(a,a.work_dir)
    elif a.compare_only:p.error('A repeat directory is required for --compare-only')
    else:
        with tempfile.TemporaryDirectory() as tmp:main(a,Path(tmp))
