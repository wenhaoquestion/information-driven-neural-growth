"""Clean field replay from frozen inputs, with whole-file comparisons to original archives."""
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
SITES=('fremont','thomas')
SCORES=('results.json','schedule.csv.gz','schedule_ties.csv.gz','bounds_witness.csv.gz')
TABLES=('a_scores.csv','a_gains.csv','joint_scores.csv','joint_gains.csv','shift_coverage.csv',
        'shift_gains.csv','schedule_attribution.csv','directional_shift_gains.csv','availability.csv',
        'coverage.csv','calibration.csv','calibration_bins.csv','shift_choices.csv.gz')
SERVICE=('review_service.csv','stage_service.csv','state_runs.csv','split_parent.csv','fit_support.csv',
         'switch_opportunities.csv','issued_shadow_prices.csv','mechanism.json')
SWITCH=('paths.json.gz','switches.csv','horizons.csv','summary.json')

def read(path):
    return json.loads(path.read_bytes())

def digest(path):
    with path.open('rb') as file:return hashlib.file_digest(file,'sha256').hexdigest()

def call(module,*args):
    subprocess.run([sys.executable,'-B',str(HERE/module),*map(str,args)],check=True)

def verified_copy(site,scope,temp):
    original=HERE/site;temp.mkdir(exist_ok=True,parents=True)
    if original.resolve()==temp.resolve():raise ValueError('Use a clean directory for the repeat')
    if scope=='native':
        call('execute.py','--site',site,'--output-dir',temp)
        call('outcomes.py','--site',site,'--directory',temp)
        from make_report import check,export,memberships
        scored=read(temp/'results.json')
        check(temp,scored);export(temp,scored);memberships(temp,scored)
    if scope=='attribution':
        call('mechanism.py','--site',site,'--directory',temp,'--source',HERE/'source'/site)
        for c in ('delayed','prompt'):
            call('switches.py','--site',site,'--clock',c,'--directory',temp)
    if scope=='native':
        receipt=read(original/'execution_receipt.json');second=read(temp/'execution_receipt.json')
        for key in ('site','deterministic','scenario_receipts','forecast_fingerprints','implementation_lock_sha256','protocol_lock_sha256'):
            assert receipt[key]==second[key],key
        names=[*receipt['deterministic'],*SCORES,*TABLES]
    else:
        names=[*SERVICE,*[f'switches/{c}/{n}' for c in ('prompt','delayed') for n in SWITCH]]
    hashes={}
    for n in names:
        observed=digest(temp/n);wanted=digest(original/n)
        assert observed==wanted,(site,n,observed,wanted)
        hashes[n]=wanted
    return dict(site=site,scope=scope,verified=True,verified_utc=datetime.now(timezone.utc).isoformat(),sha256=hashes,
                repeated_native_start=read(temp/'execution_receipt.json')['started_utc'],
                original_native_receipt=digest(original/'execution_receipt.json'))

def main(site,scope,temp,save):
    start=perf_counter()
    if scope=='all':
        parts=[verified_copy(site,k,temp) for k in ('native','attribution')]
    else:parts=[verified_copy(site,scope,temp)]
    if save:
        with save.open('x') as f:json.dump(dict(verified=True,site=site,elapsed_seconds=perf_counter()-start,parts=parts),f,indent=2);f.write('\n')
    print(site,sum(len(part['sha256']) for part in parts),'byte-identical deterministic artifacts')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site',choices=SITES,required=True)
    parser.add_argument('--scope',choices=('native','attribution','all'),default='all')
    parser.add_argument('--work-dir',type=Path);parser.add_argument('--receipt',type=Path)
    args=parser.parse_args()
    if args.work_dir:main(args.site,args.scope,args.work_dir,args.receipt)
    else:
        with tempfile.TemporaryDirectory() as root:main(args.site,args.scope,Path(root),args.receipt)
