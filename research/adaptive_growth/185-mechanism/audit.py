"""Integer fit test, independent risk checks and a second surplus integral."""
from fractions import Fraction
from itertools import product
import math
import sys
from pathlib import Path
import numpy as np
from circuit import decode, message
from bound import C, CODE, COST, anchor, dual, chords

grid = list(product(range(-5, 6, 2), repeat=2))


def output():
    masks = {tuple(sorted(t)) for t in product(range(16), repeat=4)
             if sum(bin(i).count('1') for i in t) == 4}
    weak = sum(sum(i >= 8 for i in t) <= 2 for t in masks)
    residual = sum(not {0, 9} <= set(t) and not set(t) <= {1, 8} for t in masks)
    print('sorted masks, weak direction, residual', len(masks), weak, residual)
    assert (weak, residual) == (126, 112)
    ties = 0
    for (a, b) in grid:
        exposed = [decode(a, b, z, i) for z in range(-5, 6, 2) for i in range(4)]
        assert len(set(exposed)) == 24
        want = [(x, y) for x, y in grid if abs(x*y) == 25 or
                (abs(x) < 5 and abs(y) < 5) or x*y == (15 if a*b > 0 else -15)]
        assert set(exposed) == set(want)
    for s in (-1, 1):
        for m, n in product(range(-32, 33), repeat=2):
            def loss(xy):
                x, y = xy
                return (4*x-m)**2+(4*y-n)**2
            full = min(grid, key=lambda u: (loss(u), abs(u[0]), -u[0], abs(u[1]), -u[1]))
            allowed = [decode(1, s, z, i) for z in range(-5, 6, 2) for i in range(4)]
            best = min(allowed, key=lambda u: (loss(u), u != full, u))
            ties += sum(loss(u) == loss(best) for u in allowed) > 1
            got = decode(1, s, *message(1, s, Fraction(m, 20), Fraction(n, 20)))
            assert best == got
    print('fits, ties', 2*65**2, ties)


def moments(n, p, ask, overflow):
    # Direct library functions and explicit probabilities of both clues.
    x = np.arange(n+1)*8/n
    if overflow:
        x[-1] = np.inf
    a, b = [np.diff(list(map(math.erf, x/s))) for s in (math.sqrt(3), 1)]
    d = -np.diff(np.exp(-x**2/3))*2/math.sqrt(3*math.pi)
    for t, h in ([(.72, .28), (.28, .72)] if ask else [(1, 1)]):
        for i in range(0, n, 32):
            k = np.arange(i, i+32)
            def mass(x, y, w):
                return np.outer(x[k], y).ravel()*w
            yield (mass(a, b, p*t), mass(b, a, (1-p)*h), mass(d, b, p*t),
                   mass(b, d, (1-p)*h), i, (1-p)*h/(p*t))


index = [CODE.tolist().index([max(abs(x), abs(y))/5,
                              (1 if x*y > 0 else -1)*min(abs(x), abs(y))/5])
         for x, y in grid]


def prices(P, Q, U, V, ref):
    for (x, y), k in zip(grid, index):
        fit = (x*x+y*y)/25*(P+Q)-.4*(x*(U+V)+y*(U-V))
        yield k, fit, fit+ref[k, 0]*P+ref[k, 1]*Q


def old():
    data = np.genfromtxt('program.csv', delimiter=',', names=True, dtype=None, encoding='utf-8')
    for i in [50, 95]:
        r = data[(data['class'] == 'Sign') & (data['p'] == i)]
        ref = np.c_[r['ref_pos'], r['ref_neg']]
        tally = np.zeros((12, 4))
        for P, Q, U, V, _, _ in moments(2048, i/100, r['clue'][0], True):
            best = np.full(len(P), np.inf)
            code = np.zeros(len(P), int)
            for k, _, cost in prices(P, Q, U, V, ref):
                pick = cost < best
                code[pick] = k
                best = np.minimum(cost, best)
            for j, row in enumerate((P, Q, U, V)):
                tally[:, j] += np.bincount(code, row, minlength=12)
        error = abs(tally-np.stack([r[t] for t in 'PQUV'], axis=1)).max()
        print('old moments', i, 'max error', 'below 1e-11' if error < 1.e-11 else error)
        assert error < 1.e-11
        # Test the new visit at three induced posteriors by midpoint
        # quadrature of a density, minimizing over all 24 legal messages.
        for k in (0, 6, 11):
            a, b = tally[k, :2]
            s = a/(a+b)
            sign = int(r['table'][k])
            t = s if sign > 0 else 1-s
            low = C.interp(C.base+4*C.sides[:, 8])(t)
            high = C.upper(C.pair[1])(t)
            approx = direct(s, sign)
            print('new fit', i, k, '%.9f <= %.9f <= %.9f' % (low, approx, high))
            assert low <= approx <= high


def direct(p, sign):
    n = 1536
    y = (np.arange(n)+.5)*8/n
    total = 0
    for x in np.array_split(y, 24):
        xx = x[:, None]**2
        plus = p*np.exp(-xx/3-y*y)
        minus = (1-p)*np.exp(-xx-y*y/3)
        u, v = (2/3)*x[:, None]*plus, (2/3)*y*minus
        best = np.full_like(plus, np.inf)
        for z, i in product(range(-5, 6, 2), range(4)):
            a, b = decode(1, sign, z, i)
            risk = (a*a+b*b)/50*(plus+minus)-(a*(u+v)+b*(u-v))/5
            best = np.minimum(best, risk)
        total += best.sum()
    return total*(8/n)**2*4/(math.sqrt(3)*math.pi)


def coarse(root):
    # No subdivision. Use every orientation, corner and chord explicitly.
    n, p = 64, .68
    ref, nominal = anchor(root/'cells.so', p, True)
    value, pen, _ = dual(root/'price.so', p, True, ref, nominal, n, n, [0])
    lines = [chords(s, COST[0])[0] for s in nominal]
    sums = [np.zeros(len(t)) for t in lines]
    total = 6.625
    for P, Q, U, V, i, odds in moments(n, p, True, False):
        full = np.stack([cost for _, _, cost in prices(P, Q, U, V, ref)])
        pick = np.argsort(full, axis=0)[:2]
        pay = np.take_along_axis(full, pick, axis=0).mean(axis=0)
        total += pay.sum()
        x, y = np.indices((32, n)).reshape(2, -1)*(8/n)
        x += i*8/n
        lo = 1/(1+odds*np.exp((2/3)*((y+8/n)**2-x*x)))-3.e-12
        hi = 1/(1+odds*np.exp((2/3)*(y*y-(x+8/n)**2)))+3.e-12
        corners = []
        for a, dx, dy in product((np.maximum(lo, 0), np.minimum(hi, 1)), (0, 8/n), (0, 8/n)):
            u, v = (2/3)*a*(x+dx), (2/3)*(1-a)*(y+dy)
            z = list(prices(a, 1-a, u, v, ref))
            midpoint = np.take_along_axis(np.stack([t[2] for t in z]), pick, 0).mean(axis=0)
            corners.append((a, midpoint-np.stack([t[1] for t in z])))
        for j, (k, fit, _) in enumerate(prices(P, Q, U, V, ref)):
            for h, (b, d) in enumerate(lines[k]):
                vals = np.array([z[j]-b*a-d*(1-a) for a, z in corners])
                l, u = vals.min(axis=0)-3.e-12, vals.max(axis=0)+3.e-12
                gain = pay-fit-b*P-d*Q
                crossing = u*(gain-l*(P+Q))/(u-l)
                sums[k][h] += np.where(l >= 0, gain, np.where(u <= 0, 0, crossing)).sum()
    terms = np.array([z.max() for z in sums])
    assert abs(total-terms.sum()-value[0]) < 1.e-10
    assert abs(terms-pen[:, 0]).max() < 1.e-10
    print('coarse dual at .68, ask', round(value[0], 9), 'all 12 penalties agree within 1e-10')


if __name__ == '__main__':
    output()
    if len(sys.argv) > 1:
        coarse(Path(sys.argv[1]))
        old()
