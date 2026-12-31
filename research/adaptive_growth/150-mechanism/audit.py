"""Repeat the price decisions via conditional Gaussian integration and code search."""
import ctypes as ct
import csv
from fractions import Fraction as F
import json
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parent
TABLE = json.loads((ROOT/'bills.json').read_text())
P = np.ctypeslib.ndpointer(dtype=np.float64, flags='C_CONTIGUOUS')
PRICES = ['.001','.041','.081','.121','.161']


def views(i):
    for a,b in ((100,100),(72,28),(28,72)):
        s,t = i*a,(100-i)*b
        yield (s+t)/10000, min(F(s,s+t),F(t,s+t))


def run(lib,panels):
    f = ct.CDLL(str(Path(lib).resolve())).slices
    f.argtypes=[ct.c_double,ct.c_int,P,P,ct.c_int,P,P]
    f.restype=None
    nodes,weights = np.polynomial.legendre.leggauss(8)
    x = (np.arange(panels)[:,None]+(nodes+1)/2).ravel()*(9/panels)
    w = np.tile(weights,panels)*(4.5/panels)
    histories = [list(views(i)) for i in range(1,100)]
    keys = sorted({r for branches in histories for _,r in branches})

    def evaluate(old,price):
        rows = np.zeros((len(keys),63))
        for r,row in zip(keys,rows):
            f(float(r),len(x),x,w,int(old),price,row)
        assert np.max(abs(rows[:,1]-1))<1e-10
        records = dict(zip(keys,rows))
        skip = np.array([records[r] for (_,r),_,_ in histories])
        ask = np.array([a*records[s]+b*records[t] for _,(a,s),(b,t) in histories])
        return skip,ask

    new,other = evaluate(False,np.zeros((5,3)))
    agg = new.mean(axis=0)
    premium = np.ascontiguousarray(agg[3:].reshape(5,12)[:,:3])
    original,asked = evaluate(True,premium)
    for k,price in enumerate(PRICES):
        off = 3+12*k
        for j in range(3):
            assert np.all(new[:,0]+new[:,off+j] <
                          .02+other[:,0]+other[:,off+j])
        query = original[:,off]>asked[:,off]+.02
        old = np.where(query[:,None],asked,original).mean(axis=0)
        kept = old[off+1:off+4]
        buy = kept@agg[off+3:off+6]
        single = kept@agg[off+6:off+9]+(1-kept.sum())*agg[2]
        bill = .605+6+old[off]+.02*query.mean()+agg[0]
        data = TABLE['buyer'][price]
        def inside(name,v,interval):
            assert interval[0]-2e-12<=v<=interval[1]+2e-12,(panels,price,name,v,interval)
        l,h = data['first_clues']
        assert list(np.nonzero(query)[0]+1)==list(range(l,h+1))
        for j in range(3):
            inside('premium',premium[k,j],data['premium'][j])
            inside('retention',kept[j],data['kept'][j])
        stats = dict(bill=bill,old_visit=2+old[0]+old[off+5],
                     new=2+agg[0]+kept@premium[k]-.04*k*buy,
                     changed=old[off+4],purchase=buy,single=single,copy=1-buy-single,
                     old_distortion_per_visit=old[off+5])
        for key,v in stats.items():
            inside(key,v,data[key])
        yield [panels,price]+[f'{v:.11f}' for v in stats.values()]


if __name__=='__main__':
    writer = csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow('panels price bill old new changed purchase single copy distortion'.split())
    for n in map(int,sys.argv[2:]):
        writer.writerows(run(sys.argv[1],n))
