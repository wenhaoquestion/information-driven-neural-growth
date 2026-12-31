"""Check code frequencies and absolute losses by direct Gaussian quadrature."""
import csv
from itertools import product
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
K, RATE, ALPHA = 2/3, 15421/41250, .026155016925
STOP = 9.
NAMES = ['low', 'lowered', 'mixed', 'raised', 'high']


def density(x, y, r):
    pos = r*np.exp(-x*x/3-y*y)
    neg = (1-r)*np.exp(-y*y/3-x*x)
    prob = pos/(pos+neg)
    return prob, (pos+neg)*4/(np.sqrt(3)*np.pi)


def solve(test, shape):
    l, h = np.zeros(shape), np.full(shape, STOP)
    for _ in range(51):
        mid = (l+h)/2
        ge = test(mid)
        l, h = np.where(ge, l, mid), np.where(ge, mid, h)
    return h


def rule(r, order):
    nodes, weights = np.polynomial.legendre.leggauss(order)

    def intervals(a, b):
        a, b = a[..., None], b[..., None]
        return .5*(a+b+(b-a)*nodes), .5*(b-a)*weights

    def crossing(u, v):
        def above(y):
            x = u/max(K-v/y, u/STOP)
            w, _ = density(x, y, r)
            return K*w*x < u
        return solve(above, ())

    # Extra splits where the index of a limiting x edge can change.
    shift = ALPHA/(K*(2-RATE))
    ends = np.sort(np.r_[np.arange(0, STOP+.25, .25), crossing(1/3, 1/3),
                          crossing((K+shift)/2, (K+shift)/2),
                          crossing(K, shift), crossing(K, K)])
    y, dy = (v.ravel() for v in intervals(ends[:-1], ends[1:]))

    def edges(x):
        w, _ = density(x, y, r)
        b, f = K*(x*w+y*(1-w)), K*(x*w-y*(1-w))
        # Differences of output losses relative to the (1,1/3) code.
        d = ((b-1/3)**2-(b-1)**2)/2
        a = ((f-1)**2-(f-1/3)**2)/2
        return f>0, d>0, a<0, d>a, 2*d>ALPHA+RATE*d, 2*a<ALPHA+RATE*d

    sign, small, high, side, left, right = [
        solve(lambda x: edges(x)[i], y.shape) for i in range(6)]
    first = np.maximum(sign, small)
    last = np.minimum(high, np.maximum(sign, np.maximum(side, right)))
    middle = np.clip(np.minimum(side, left), first, last)
    cuts = [sign, first, middle, last, high, high*0+STOP]
    assert np.min(np.diff(cuts, axis=0)) >= -1e-10
    result = []
    for idx, (a, b) in enumerate(zip(cuts, cuts[1:])):
        x, dx = intervals(a, b)
        yy = y[:, None]
        w, pdf = density(x, yy, r)
        mass = pdf*dy[:, None]*dx

        def risk(p, q):
            yes = (p-K*x)**2+(q-K*x)**2
            no = (p-K*yy)**2+(q+K*yy)**2
            return 1+1/3+.5*(w*yes+(1-w)*no)

        low, mix, big = risk(1/3, 1/3), risk(1, 1/3), risk(1, 1)
        nearest = [low, mix, mix, mix, big][idx]
        actual = [low, low, mix, big, big][idx]
        convert = low if idx <= 2 else big
        result.append([np.sum(mass*z) for z in (1., nearest, actual, convert, low-mix, big-mix)])
    return np.array(result)


def enumerate_codes():
    # Independent stage comparison for a grid of calibration means.
    from policy import install
    levels = [-1., -1/3, 1/3, 1.]
    grid = np.linspace(-1.96, 1.96, 99)
    x, y = np.meshgrid(grid, grid)
    def risk(a, b):
        return ((x-a)**2+(y-b)**2)/2
    scores = []
    for a, b in product(levels, repeat=2):
        keep = risk(a, b)
        if abs(a) == abs(b):
            scores.append(2*keep)
        else:
            scores.append((2-RATE)*keep+RATE*risk(np.sign(a)/3, np.sign(b)/3)+ALPHA)
    answers = np.array([list(map(float, install(p, q))) for p, q in zip(x.flat, y.flat)])
    actual = np.array([(levels.index(a)*4+levels.index(b)) for a, b in answers])
    table = np.array(scores).reshape(16, -1)
    assert np.all(table[actual, np.arange(actual.size)] <= table.min(axis=0)+1e-12)


def main():
    enumerate_codes()
    bounds = json.loads((HERE/'cells.json').read_text())
    accounts = json.loads((HERE/'accounts.json').read_text())
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow('order region probability nearest initial converted'.split())
    for order in (12, 20):
        total = np.zeros((5, 6))
        for i in range(1, 100):
            branches = [(72, 28), (28, 72)] if 19 <= i <= 81 else [(100, 100)]
            for a, b in branches:
                yes, no = i*a, (100-i)*b
                total += 2*(yes+no)/990000*rule(yes/(yes+no), order)
        assert abs(sum(total[:, 0])-1) < 2e-8
        for region, (p, q, serve, conv, d, a) in zip(NAMES, total):
            row = bounds[region]
            for key, val in [('p', p), ('d', d), ('a', a)]:
                assert row[key][0] <= val <= row[key][1], (order, region, key, val, row[key])
            writer.writerow([order, region, *(f'{v:.10f}' for v in (p, q/p, serve/p, conv/p))])
        initial = sum(total[:, 2])
        returning = initial+RATE*(total[2, 3]-total[2, 2])
        for name, val in [('initial', initial), ('returning', returning)]:
            low, high = accounts['service'][name]
            assert low <= val <= high


if __name__ == '__main__':
    main()
