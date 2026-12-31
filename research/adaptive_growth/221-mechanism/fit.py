"""Keep both published decoders and old reference prices. Refine encoders."""
import csv
import ctypes as ct
import sys
from functools import lru_cache
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent/'197-mechanism'
sys.path.insert(0, str(ROOT.parent/'161-mechanism'))
from bounds import axes, P


@lru_cache(None)
def axis(n, overflow):
    grid = axes(n)
    if overflow:
        grid[-1, :3] = 1., np.sqrt(3/np.pi), 1.
    return grid


def build(out):
    tally = ct.CDLL(str((out/'assign.so').resolve())).tally
    tally.argtypes = [ct.c_int, P, ct.c_double, ct.c_int, P, P]
    tally.restype = ct.c_long
    fit = ct.CDLL(str((out/'fit.so').resolve())).fit
    fit.argtypes = [ct.c_int, P, ct.c_double, ct.c_int, P]
    fit.restype = ct.c_long
    src = np.genfromtxt(OLD/'fixed.csv', names=True, delimiter=',', dtype=None, encoding='utf8')
    with (out/'policy.csv').open('w') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow('kind score ask code P Q U V table design new_pos new_neg old_cells new_cells'.split())
        for i in range(50,100):
            # The two programs coincide off the band. Store those rows once.
            for kind in (['Gate','Flag'] if 60 <= i <= 69 else ['Gate']):
                frame = 'Pair' if kind == 'Flag' else ('Sign' if i<=63 else 'Score')
                rows = src[(src['score']==i) & (src['kind']==frame)]
                assert list(rows['code']) == list(range(12))
                ref = np.ascontiguousarray(np.c_[rows['ref_pos'], rows['ref_neg']])
                ask = int(i<=82)
                assert np.all(rows['ask']==ask)
                moments = np.zeros((12,4))
                # Same reference and original assignments at depth 11.
                tally(2048,axis(2048,True),i/100,ask,ref,moments)
                saved = np.stack([rows[k] for k in 'PQUV'],axis=1)
                assert np.max(abs(saved-moments)) < 1.e-11
                cells = tally(16384,axis(16384,True),i/100,ask,ref,moments)
                assert np.max(abs(moments[:,:2].sum(axis=0)-[i/100,1-i/100])) < 1.e-11
                for k, (r, row) in enumerate(zip(rows, moments)):
                    s = int(r['table'])
                    t = (i/100+row[0]/(row[0]+row[1]))/2
                    pay = np.zeros(2)
                    leaves = fit(8192,axis(8192,False),t,s,pay)
                    w.writerow([kind,i,ask,k,*row,s,t,*pay,cells,leaves])
            if i%10 == 0:
                print('fit',i,flush=True)


if __name__ == '__main__':
    build(Path(sys.argv[1]))
