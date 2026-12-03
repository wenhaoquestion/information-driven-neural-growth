"""Recheck the completed receipts and rebuild the public score exports in separate clean directories."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
from cohorts import HERE, SITES, paths
from make_report import normalized, absolute_class_bounds, aggregate_budgets, rows, read as read_report
from native import read, sha, write

EXPORTS=('policy_scores.csv.gz','paired_gains.csv.gz','primary_by_period.csv','shift_comparisons.csv.gz',
         'absolute_class_bounds.csv.gz','budget_totals.csv.gz')

def summarize(work):
    sites={}
    for name in SITES:
        folder=paths(name)['directory']; repeat=work/name
        if repeat.resolve()==folder.resolve():raise ValueError('Use the clean work root')
        receipt=read(folder/'reproduction.json')
        assert receipt['verified'] and receipt['site']==name
        assert receipt['byte_identical_files']==len(receipt['sha256'])
        for file,h in receipt['sha256'].items():assert sha(folder/file)==sha(repeat/file)==h,(name,file)
        scores=read_report(repeat/'score_groups.json.gz')['scenarios']['permanent']['clocks']
        normalized(repeat,read(repeat/'results.json'),scores)
        absolute_class_bounds(name,repeat,scores,repeat)
        aggregate_budgets(rows(repeat/'same_set_budgets.csv.gz'),repeat)
        exports={file:sha(repeat/file) for file in EXPORTS}
        for file,h in exports.items():assert h==sha(folder/file),(name,file)
        sites[name]=dict(receipt_sha256=sha(folder/'reproduction.json'),byte_identical_artifacts=len(receipt['sha256']),
                         separately_rebuilt_exports=exports,standalone_transform_clock_cases=8,
                         native_policy_clock_cases=receipt['repriced_native_policy_clock_cases'],
                         full_wrapper_clock_cases=receipt['repriced_live_wrapper_clock_cases'])
    return dict(verified=True,verified_utc=datetime.now(timezone.utc).isoformat(),sites=sites,
                byte_identical_artifacts=sum(z['byte_identical_artifacts'] for z in sites.values()),
                separately_rebuilt_exports=sum(len(z['separately_rebuilt_exports']) for z in sites.values()),
                summarizer_sha256=sha(Path(__file__)),cohort_replay_sha256=sha(HERE/'reproduce.py'))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--work-dir',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();write(a.output,summarize(a.work_dir))
