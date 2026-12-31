"""Reintegrate risks by maximizing over actual levels on each truncated segment."""
from fractions import Fraction as F
from math import erf, sqrt
import csv
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parent
LEVELS = np.array([-1., -1/3, 1/3, 1.])
LIMIT = 10.


def posteriors():
    return sorted({F(i*a, i*a+(100-i)*b)
                   for i in range(1,100) for a,b in ((1,1),(18,7),(7,18))})


def integrate(prior, n):
    # x,y are the absolute half-sum and half-difference of calibration labels.
    # For x fixed, split at every change of any rounded action. The outer
    # integral changes shape where U(x,0)=2/3. Square the distance on its right.
    r = float(prior)
    lo, hi = 1., LIMIT
    for _ in range(55):
        mid = (lo+hi)/2
        if (mid-1)*r*np.exp(2*mid*mid/3) > 1-r:
            hi = mid
        else:
            lo = mid
    root = (lo+hi)/2
    t, weight = np.polynomial.legendre.leggauss(n)
    t, weight = (t+1)/2, weight/2
    nodes = []
    for left,right in ((0.,1.), (1.,root), (root,4.), (4.,7.), (7.,LIMIT)):
        assert left < right
        u, w = (t*t,2*t*weight) if left == root else (t,weight)
        nodes.append((left+(right-left)*u,(right-left)*w))
    x, w = [np.concatenate(col)[:,None] for col in zip(*nodes)]

    # The six boundaries are U=k, V=k, U+V=k, U-V=k, V-U=k and U=V.
    a = r*np.exp(2*x*x/3)
    targets = a*np.hstack((x-1, np.ones_like(x), 1-x, x-1, x+1, x))
    shift = np.array([1., -1., -1., 1., -1., 0.])
    multiplier = np.array([0., 1., 1., 1., 1., 1.])
    l, h = np.zeros_like(targets), np.full_like(targets,LIMIT)
    for _ in range(53):
        y = (l+h)/2
        below = (1-r)*np.exp(2*y*y/3)*(multiplier*y+shift) < targets
        l,h = np.where(below,y,l),np.where(below,h,y)
    cuts = np.sort(np.column_stack((0*x,(l+h)/2,0*x+LIMIT)),axis=1)

    def density(d):
        return 2*np.exp(-x*x/d)/sqrt(d*np.pi)
    def masses(d):
        cdf = np.fromiter(map(erf,(cuts/sqrt(d)).flat),dtype=float).reshape(cuts.shape)
        return np.diff(cdf,axis=1)

    positive = w*r*density(3)*masses(1)
    negative = w*(1-r)*density(1)*masses(3)
    mass = positive+negative
    u = (2/3)*x*positive
    v = (2/3)*w*(1-r)*density(1)*sqrt(3/np.pi)*(-np.diff(np.exp(-cuts**2/3),axis=1))
    assert abs(mass.sum()-1) < 2e-11

    def gain(moment):
        # The maximizing level is constant on each segment, so score exact
        # integrated first moments before summing, with no hinge formula.
        return np.maximum.reduce([2*z*moment-z*z*mass for z in LEVELS]).sum()

    return np.array((2-gain(u), 2-gain(v), 2-(gain(u+v)+gain(u-v))/2))


def main():
    with (ROOT/'../90-mechanism/cells.csv').open() as f:
        reference = {F(row['prior']):row for row in csv.DictReader(f) if row['levels']=='4'}
    output = csv.writer(sys.stdout, lineterminator='\n')
    output.writerow(['prior']+[f'{a}_{n}' for n in (48,96) for a in ('plus','minus','pair')])
    ps = posteriors()
    assert len(ps)==293
    for p in ps:
        estimates = [integrate(p,n) for n in (48,96)]
        diff = max(abs(estimates[0]-estimates[1]))
        assert diff < 1e-9, (p,diff)
        row = reference[min(p,1-p)]
        names = ('plus','minus','pair') if p<=F(1,2) else ('minus','plus','pair')
        for risk in estimates:
            for name,value in zip(names,risk):
                assert float(row[name+'_lo']) <= value <= float(row[name+'_hi']), (p,name,value)
        output.writerow([p]+[f'{v:.13f}' for v in np.hstack(estimates)])


if __name__ == '__main__':
    main()
