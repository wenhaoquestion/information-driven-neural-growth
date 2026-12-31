"""A legal pair of conditional risk lines for each old orbit and signed table."""
from pathlib import Path
import ctypes as ct
import csv
import sys
import numpy as np

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent/'221-mechanism'
sys.path.insert(0, str(ROOT.parent/'161-mechanism'))
from bounds import axes, P


def build(out):
    fit = ct.CDLL(str((out/'fit.so').resolve())).fit
    fit.argtypes = [ct.c_int, P, ct.c_double, ct.c_int, P]
    fit.restype = ct.c_long
    grid = axes(8192)
    with (SOURCE/'policy.csv').open() as old, (out/'lines.csv').open('w') as stream:
        w = csv.writer(stream,lineterminator='\n')
        w.writerow(['score','orbit','sign','pos','neg','leaves'])
        for row in csv.DictReader(old):
            if row['kind']!='Flag':
                continue
            for sign in [1,-1]:
                costs = np.zeros(2)
                leaves = fit(8192,grid,float(row['design']),sign,costs)
                if sign == int(row['table']):
                    assert list(costs)==[float(row['new_pos']),float(row['new_neg'])]
                w.writerow([row['score'],row['code'],sign,*costs,leaves])


if __name__=='__main__':
    build(Path(sys.argv[1]))
