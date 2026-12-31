"""Readable per-score certificate. Exact comparisons use bounds209.py."""
import sys
from bounds209 import report, Path, csv, MILLION, NAMES

root = Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
r, lower, upper, gaps = report(root)
with (root/'scores.csv').open('w') as stream:
    w = csv.writer(stream, lineterminator='\n')
    w.writerow(['score']+[n+'_lower' for n in lower[50]]+
               [n+'_upper' for n in NAMES]+
               [n+'_'+a+'_millionths' for n in gaps[50] for a in ('lo','hi')])
    for i in range(1, 100):
        p = max(i, 100-i)
        w.writerow([i]+[f'{float(v):.12f}' for v in lower[p].values()]+
                   [f'{float(upper[p][k]):.12f}' for k in NAMES]+
                   [f'{float(x*MILLION):.8f}' for v in gaps[p].values() for x in v])
