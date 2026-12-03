"""Check every old Fremont array at the original site, release clock, month and offset-aware hour."""
import csv
import gzip
import hashlib
from pathlib import Path
from itertools import zip_longest

HERE=Path(__file__).resolve().parent;SERIES=HERE.parents[1]
R23=('guarded','unguarded','root','immediate','base','pooled','month','rolling','bank')
R24=('direct','staged','fixed_pair','fixed_stump','global','bank')
KEYS=('scenario','clock','phase','block','month','issue_time','timestamp','cell')
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def compare(new):
    rows=0;by={}
    for n,arms in ((23,R23),(24,R24)):
        old=SERIES/f'round_{n}/evaluation/fremont/panels.csv.gz'
        keys=KEYS+tuple(d for arm in arms for d in ('m_'+arm,*('p_'+arm+'_'+s for s in ('00','10','01','11'))))
        count=0
        with gzip.open(new,'rt') as a,gzip.open(old,'rt') as b:
            left=csv.DictReader(a);right=csv.DictReader(b)
            for x,y in zip_longest(left,right):
                assert x is not None and y is not None
                for k in keys:
                    if x[k]!=y[k]:raise ValueError(f'Fremont transfer mismatch {n}, {x["clock"]}, {x["timestamp"]}, {k}')
                count+=1
        assert count==70112
        by[str(n)]=dict(site_clock_rows=count,fields=arms,verified_original_sha256=sha(old))
    return dict(verified=True,sha256=sha(new),unique_arm_count=14,unique_arm_site_clock_rows=70112*14,comparisons=by)
