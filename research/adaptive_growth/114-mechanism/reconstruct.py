"""Numerical cross-check by two-dimensional quadrature of prediction errors."""
import csv
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
END = 9.


def post(x, y, r):
    pos = r*np.exp(-x*x/3-y*y)
    neg = (1-r)*np.exp(-x*x-y*y/3)
    w = pos/(pos+neg)
    return w*2*x/3, (1-w)*2*y/3, w, 4*(pos+neg)/(np.pi*np.sqrt(3))


def root(func, start):
    low, high = start, start+END
    for _ in range(52):
        mid = (low+high)/2
        take = func(mid)
        high, low = np.where(take, mid, high), np.where(take, low, mid)
    return high


def mixed(r, order, rule):
    # Integrate over y first in the outer rule. Split at actual intersections
    # of the two cell edges and the bit boundary in the posterior plane.
    alpha, beta, diff = rule
    c = (alpha-beta)/(alpha+beta)
    t = 2/3-1.5*diff/(alpha+beta)
    nodes, weights = np.polynomial.legendre.leggauss(order)

    def crossing(u, v):
        def hit(y):
            x = u/max(2/3-v/y, u/END)
            return post(x, y, r)[0] < u
        return root(hit, 0.)

    def quad(a, b):
        a, b = a[..., None], b[..., None]
        return (a+b+(b-a)*nodes)/2, (b-a)*weights/2

    breaks = [crossing(1/3, 1/3), crossing(t/(1+c), t/(1+c))]
    if diff > 0:
        v = (2/3-t)/(1-c)
        breaks.append(crossing(2/3-v, v))
    z = np.sort(np.r_[np.arange(0, END+.25, .25), breaks])
    y, dy = quad(z[:-1], z[1:])
    y, dy = y.ravel(), dy.ravel()

    def edges(x):
        u, v, *_ = post(x, y, r)
        return (u+v > 2/3, u > v, u-v > 2/3,
                diff+alpha*(u+v-2/3)*2/3 > beta*(2/3-u+v)*2/3)

    g, h, right, md = [root(lambda x: edges(x)[j], np.zeros_like(y)) for j in range(4)]
    left = np.minimum(right, np.maximum(g, h))
    md = np.clip(md, left, right)
    rows = []
    for a, b in ((left, md), (md, right)):
        x, dx = quad(a, b)
        yy = y[:, None]
        u, v, p, pdf = post(x, yy, r)
        mass = pdf*dx*dy[:, None]

        def risk(z, f):
            # Direct prediction under each actual sign and A | sign, labels.
            plus = ((z-2*x/3)**2+(f-2*x/3)**2)/2
            minus = ((z-2*yy/3)**2+(f+2*yy/3)**2)/2
            return 1+1/3+p*plus+(1-p)*minus

        rows.append([np.sum(mass*val) for val in
                     (1, u, v, p*(2*x/3)**2+(1-p)*(2*yy/3)**2+1/3,
                      risk(1, 1/3), risk(1/3, 1/3), risk(1, 1))])
    return np.array(rows)


def run():
    # Reconstruct the actual joint score / reply masses from scratch.
    source = json.loads((HERE/'pool.json').read_text())
    bounds = np.array(source['cells'])
    k = source['log'][-2]['kept'].index([36, 20])
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow('order rule bit mass keep lower_large raise_small damage'.split())
    for order in (12, 20):
        for key, test in ((k, (6873/13750, 16807/24750, .00919946555)), (-1, (1., 1., 0.))):
            totals = np.zeros((2, 7))
            for i in range(1, 100):
                clues = [(72, 28), (28, 72)] if 19 <= i <= 81 else [(100, 100)]
                for a, b in clues:
                    yes, no = i*a, (100-i)*b
                    totals += (yes+no)/990000*mixed(yes/(yes+no), order, test)
            for bit, (p, u, v, q, keep, d, s) in enumerate(totals):
                expected = np.array([p, u, v, q, d-keep, s-keep])
                lo, hi = bounds[key, bit].T
                assert np.all((lo <= expected) & (expected <= hi))
                assert (d < s) == (bit == 0)
                writer.writerow([order, 'tilted' if key >= 0 else 'local', bit,
                                 *(f'{val:.10f}' for val in
                                   (p, keep/p, d/p, s/p, (min(d, s)-keep)/p))])


if __name__ == '__main__':
    run()
