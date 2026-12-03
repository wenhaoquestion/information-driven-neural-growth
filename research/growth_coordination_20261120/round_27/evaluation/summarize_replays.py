"""Check all R27 duplicate outputs and bind the three field reissuances in a single receipt."""
import argparse
from datetime import datetime,timezone
from pathlib import Path
from cohorts import HERE,SITES,paths
from field_io import read,sha,write
from make_report import generate

EXPORTS=('policy_scores.csv.gz','paired_gains.csv.gz','primary_by_period.csv','shift_comparisons.csv.gz',
         'absolute_class_bounds.csv.gz','budget_totals.csv.gz')


def summarize(work):
    sites={}
    for name in SITES:
        original=paths(name)['directory'];repeat=work/name
        if repeat.resolve()==original.resolve():raise ValueError('Use an independent replay directory')
        rec=read(original/'reproduction.json');assert rec['verified'] and rec['site']==name
        assert rec['byte_identical_files']==len(rec['sha256'])
        for n,h in rec['sha256'].items():assert sha(original/n)==sha(repeat/n)==h,(name,n)
        generate(name,repeat)
        exports={n:sha(repeat/n) for n in EXPORTS}
        for n,h in exports.items():assert sha(original/n)==h,(name,n)
        sites[name]=dict(separately_rebuilt_exports=exports,receipt_sha256=sha(original/'reproduction.json'),byte_identical_artifacts=len(rec['sha256']),
                         repriced_policy_clock_cases=rec['repriced_policy_clock_cases'])
    return dict(verified=True,verified_utc=datetime.now(timezone.utc).isoformat(),sites=sites,
                byte_identical_artifacts=sum(z['byte_identical_artifacts'] for z in sites.values()),
                separately_rebuilt_exports=sum(len(z['separately_rebuilt_exports']) for z in sites.values()),
                repriced_policy_clock_cases=sum(z['repriced_policy_clock_cases'] for z in sites.values()),
                implementation_lock_sha256=sha(HERE/'implementation_lock.json'),driver_sha256=sha(HERE/'reproduce.py'),
                indexer_sha256=sha(Path(__file__)))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--work-dir',required=True,type=Path);p.add_argument('--output',required=True,type=Path);args=p.parse_args();write(args.output,summarize(args.work_dir))
