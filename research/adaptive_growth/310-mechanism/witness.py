"""Feasible ways to avoid a named code on score 86. Freeze the new policies."""
from fractions import Fraction as F
from pathlib import Path
import csv
import ctypes as ct
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent/'221-mechanism'
sys.path.insert(0,str(HERE.parent/'161-mechanism'))
from bounds import axes, P

LEVELS = [(a,b) for a in (1,3,5) for b in range(-a,a+1,2)]
SIZE = [2 if a==abs(b) else 4 for a,b in LEVELS]
PRIOR = F(86,100)
MICRO = 10**6
FIX = F('6.605')
UPPER = F('0.0000002')


def lines():
    with (SOURCE/'policy.csv').open() as f:
        gate = [r for r in csv.DictReader(f) if r['score']=='86' and r['kind']=='Gate']
    assert [int(r['code']) for r in gate]==list(range(12))
    assert all((r['ask'],r['table'])==('0','1') for r in gate)
    pairs,moments = [],[]
    for r in gate:
        x,y = F(r['new_pos']),F(r['new_neg'])
        avg = PRIOR*x+(1-PRIOR)*y
        pairs.append(((x+avg)/2,(y+avg)/2))
        moments.append(tuple(F(r[k]) for k in 'PQUV'))
    return pairs,moments


def bill(ref,moments):
    cost = FIX
    for (a,b),(x,y),(p,q,u,v) in zip(LEVELS,ref,moments,strict=True):
        cost += (p+q)*F(a*a+b*b,25)-F(2,5)*((a+b)*u+(a-b)*v)
        cost += p*x+q*y
    return cost


def gate_upper():
    ref,moments = lines()
    return bill(ref,moments)+UPPER


def fit(folder,ref):
    fn = ct.CDLL(str((folder/'assign.so').resolve())).tally
    fn.argtypes = [ct.c_int,P,ct.c_double,ct.c_int,P,P]
    fn.restype = ct.c_long
    n = 16384
    axis = axes(n)
    axis[-1,:3] = 1.,np.sqrt(3/np.pi),1.
    def choose(j,charge):
        # A fee in bill units biases both conditional costs. For exclusion
        # add a large penalty, verify no hit, and use a permitted default
        # for zero numerical masses. The penalty is never in the bill.
        bias = np.array(ref,dtype=float)
        if j>=0:
            bias[j] += charge
        m = np.zeros((12,4))
        cells = fn(n,axis,.86,0,bias,m)
        assert max(abs(m[:,:2].sum(0)-[.86,.14]))<1e-11
        if charge==100:
            assert m[j,0]+m[j,1]==0
        return cells,[[F(str(v)) for v in row] for row in m]
    return choose


def run(folder):
    ref,_ = lines()
    choose = fit(folder,ref)
    cells,standard = choose(-1,0)
    cost = bill(ref,standard)
    print('Unrestricted reference cells and bill',cells,round(float(cost),12))
    with (folder/'avoid.csv').open('w') as f:
        wr = csv.writer(f,lineterminator='\n')
        wr.writerow(['orbit','a','b','size','base_mass','cells','no_hit_bill','partial_mass','partial_bill'])
        for j,((a,b),n) in enumerate(zip(LEVELS,SIZE)):
            # Only sign sectors mapping this representative to the named
            # code change. Their total probability is 1/n.
            count,omit = choose(j,100)
            free = cost+(bill(ref,omit)-cost)/n
            _,move = choose(j,4e-6)
            raw = cost+(bill(ref,move)-cost)/n
            before = sum(standard[j][:2])/n
            after = sum(move[j][:2])/n
            assert 0<after<=before
            wr.writerow([j,a,b,n,before,count,free,after,raw+4*after/MICRO])
    print('All 12 singleton classes rebuilt including both old visits')


if __name__=='__main__':
    run(Path(sys.argv[1]))
