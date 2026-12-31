"""Signed continuation lines on the off-band Gate and in-band Flag old fits."""
import csv
import ctypes as ct
from pathlib import Path
import sys
import numpy as np

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0,str(BASE/'161-mechanism'))
from bounds import axes, P

OLD = BASE/'221-mechanism/policy.csv'
BAND = range(60,70)


def build(root):
    fit = ct.CDLL(str((root/'fit.so').resolve())).fit
    fit.argtypes = [ct.c_int,P,ct.c_double,ct.c_int,P]
    fit.restype = ct.c_long
    grid = axes(8192)
    with OLD.open() as f, (root/'lines.csv').open('w') as g:
        w = csv.writer(g,lineterminator='\n')
        w.writerow(['kind','score','code','sign','pos','neg','leaves'])
        for r in csv.DictReader(f):
            for sign in (1,-1):
                cost = np.zeros(2)
                count = fit(8192,grid,float(r['design']),sign,cost)
                if sign==int(r['table']):
                    assert list(cost)==[float(r['new_pos']),float(r['new_neg'])]
                w.writerow([r[k] for k in ['kind','score','code']]+[sign,*cost,count])


if __name__=='__main__':
    build(Path(sys.argv[1]))
