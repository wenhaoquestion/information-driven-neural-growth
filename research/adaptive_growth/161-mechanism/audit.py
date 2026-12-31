"""Purchase audit by a change of variables to the posterior means."""
from pathlib import Path
import json
import sys
import numpy as np
from bounds import axes, ct, P
from check import PAIRS


def quadrature(prior, weight, n):
    # Integrate directly over the folded (b,f) purchase region.
    # Split at each change in the active alternative to purchase.
    g, w = np.polynomial.legendre.leggauss(n)
    f = np.r_[-.275+.075*g, -.125+.075*g]
    elbow = np.minimum(f+.35, -.05-f)
    k = 1.3+2*elbow
    blocks = []
    for l, h in ((1.3, k), (k, 2.), (2., 3.), (3., 6.)):
        b = l+np.outer((g+1)*.5, np.broadcast_to(h-l, f.shape))
        density = .075*np.outer(w, np.tile(w, 2))*(h-l)*.5
        fee = np.minimum(.4*(b-1.3), .8*elbow)
        blocks.append(np.stack((b, np.broadcast_to(f, b.shape), density, fee)).reshape(4, -1))
    b, f, area, gain = np.hstack(blocks)
    total = np.zeros(2)
    for start in range(0, len(prior), 32):
        p = prior[start:start+32, None]
        odds = np.log(p/(1-p))
        lo, hi = np.zeros((len(p), len(area))), np.ones((len(p), len(area)))
        for _ in range(46):
            a = (lo+hi)/2
            x, y = .75*(b+f)/a, .75*(b-f)/(1-a)
            lt = np.log(a/(1-a)) < odds+2*(x*x-y*y)/3
            lo, hi = np.where(lt, a, lo), np.where(lt, hi, a)
        jac = 9/(8*a*(1-a)*(1+(4/3)*((1-a)*x*x+a*y*y)))
        mass = 4/(np.pi*np.sqrt(3))*area*jac*(p*np.exp(-x*x/3-y*y)+(1-p)*np.exp(-y*y/3-x*x))
        total += weight[start:start+len(p)] @ np.c_[mass.sum(axis=1), mass @ gain]
    return total


def main(lib, folder):
    path = Path(folder)
    read = np.loadtxt(path/'ledger.csv', skiprows=1, delimiter=',')
    bills = json.loads((path/'bills.json').read_text())
    fn = ct.CDLL(str(Path(lib).resolve())).purchase
    fn.restype = None
    fn.argtypes = [ct.c_int, P, ct.c_double, P]
    n = 8192
    tab = axes(n)
    # Recover orbit signs directly from the 36 ordered codes.
    orbits = sorted(set((max(abs(a), abs(b)), min(abs(a), abs(b))*(1 if a*b > 0 else -1))
                        for a, b in PAIRS))
    result = {}
    for rows in np.split(read, 8):
        shared, indexed, buy = map(int, rows[0, :3])
        key = f'{shared}{indexed}{buy}'
        p = rows[:, 3]/100
        P0, Q0, U0, V0 = rows[:, 8:12].T
        W = P0+Q0
        assert np.max(abs(W.reshape(99, 12).sum(axis=1)-1)) < 1e-12
        z, t = np.array(orbits)[rows[:, 5].astype(int)].T/100
        old = 2+(.5*W*(z*z+t*t)-U0*(z+t)-V0*(z-t)).sum()/99
        assert abs(old-bills[key]['old_visit']) < 1e-12
        prior = P0/W if shared else p
        assert np.max(abs(prior-rows[:, 12])) < 2e-14
        assert np.all(rows[:, 4] == ((p >= (.15 if shared else .19)) &
                                     (p <= (.85 if shared else .81))))
        if not buy:
            continue
        if indexed:
            prior = np.where(t < 0, 1-prior, prior)
        v, idx = np.unique(prior, return_inverse=True)
        weight = np.bincount(idx, weights=W)/99
        a = np.zeros((len(v), 4))
        for r, row in zip(v, a):
            fn(n, tab, r, row)
        box = (weight @ a).reshape(2, 2)+np.array([-1., 1.])*1e-9
        estimates = np.array([quadrature(v, weight, m) for m in [6, 10]])
        assert np.all((estimates[1] >= box[:, 0]) & (estimates[1] <= box[:, 1]))
        result[key] = dict(mass=box[0].tolist(), savings_fixed_upstream=box[1].tolist(),
                           quadrature=estimates.tolist())
        print(key, result[key], flush=True)
    (path/'audit.json').write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    main(*sys.argv[1:])
