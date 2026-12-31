"""Reintegrate the signed assignment surpluses with a toll on one code."""
import csv
from pathlib import Path
import sys
import numpy as np

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE/'233-mechanism'))
from reference import curves, OLD
from charges import BAND
from refine import Plan, axes, dense, compose, integral

ANCHOR = 128


def charged(root, i, functions, toll=ANCHOR, n=16384):
    p = i/100
    pilot = Plan(root, p, 'Score').fit(1)
    ref = np.ascontiguousarray(pilot[6][:, 2:])
    cuts, where, lines = [0], [0], []
    for s in pilot[8]:
        for family in functions[:2]:
            raw, nodes = dense((p+s)/2, family)
            idx = (nodes[1:] >= p/2) & (nodes[:-1] <= (1+p)/2)
            assert nodes[:-1][idx].min() <= p/2 and nodes[1:][idx].max() >= (1+p)/2
            # This shifts each candidate's own surplus separately. The
            # reference and all unchanged codes retain their original values.
            lines.append(compose(p, raw[idx])+toll*1e-6)
            cuts.append(cuts[-1]+idx.sum())
        where.append(cuts[-1])
    a = np.ascontiguousarray(np.vstack(lines))
    assert a.min() > -.61
    out = np.zeros(len(a)+1)
    terms = integral(root)(n,1024,axes(n),p,1,ref,np.array(where,dtype=np.int32),a,out)
    pay = np.maximum.reduceat(out[1:], cuts[:-1]).reshape(12,2)
    return [i,toll,terms,out[0],*pay.T.ravel()]


def run(root):
    fn = curves(OLD)
    with (BASE/'233-mechanism/prices.csv').open() as f:
        zero = list(csv.reader(f))[1:]
    with (root/'anchor.csv').open('w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['score','toll_micro','terms','price']+
                   [f'{s}_{j}' for s in ['plus','minus'] for j in range(12)])
        for i,row in zip(BAND,zero,strict=True):
            result = charged(root,i,fn)
            assert int(row[0])==i and float(row[7])==result[3]
            assert all(0 <= a <= float(b) for a,b in zip(result[4:],row[8:32],strict=True))
            w.writerow(result)
            f.flush()


if __name__=='__main__':
    run(Path(sys.argv[1]))
