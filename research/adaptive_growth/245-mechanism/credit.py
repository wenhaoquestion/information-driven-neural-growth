"""Auxiliary lower bills at a negative multiplier, for slope bounds only."""
import csv
from pathlib import Path
import sys
from anchor import ANCHOR, BAND, BASE, OLD, charged, curves


def build(root):
    fn = curves(OLD)
    with (BASE/'233-mechanism/prices.csv').open() as f:
        zero = list(csv.reader(f))[1:]
    with (root/'credit.csv').open('w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['score','multiplier','signed_terms','other_terms','price']+
                   [f'{s}_{j}' for s in ['plus','minus','small','missing'] for j in range(12)])
        for i,row in zip(BAND,zero,strict=True):
            a = charged(root,i,fn,-ANCHOR)
            b = charged(root,i,fn[2:],-ANCHOR,8192)
            assert a[3]==b[3]==float(row[7])
            pay = a[4:]+b[4:]
            assert all(v>=float(z) for v,z in zip(pay,row[8:],strict=True))
            w.writerow([i,-ANCHOR,a[2],b[2],a[3],*pay])
            f.flush()


if __name__=='__main__':
    build(Path(sys.argv[1]))
