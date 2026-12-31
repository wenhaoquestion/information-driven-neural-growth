"""A second check of the proof using exact arithmetic on the published decimals."""
import bisect
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from pathlib import Path
import numpy as np

from certificate import PREV, KNOTS, HEIGHTS, MULT, polygon, K, J

# Exact on the decimal inputs. These radii also exceed the main check's
# PAD + EXTRA. They do not replace the Gaussian integration assumptions.
BUDGET = Q(3, 10**7)
data = {v[0]: v[1:] for v in (list(map(Q, line.split()))
                             for line in (PREV/'knots.txt').read_text().splitlines())}
knots = sorted(data)
xj, yj = [Q(x, 100) for x in KNOTS], [Q(y, 100000) for y in HEIGHTS]


def interpolate(x, grid, value):
    j = max(1, bisect.bisect_left(grid, x))
    a, b = grid[j-1:j+1]
    return ((b-x)*value(a)+(x-a)*value(b))/(b-a)


def full(s):
    row = data[s]
    return s*row[0]+(1-s)*row[1]-row[12]-BUDGET


def query(s):
    # Even grant the full grid on both replies.
    val = Q(1, 50)
    for h in [Q(7, 25), Q(18, 25)]:
        a, b = s*h, (1-s)*(1-h)
        val += (a+b)*interpolate(max(a, b)/(a+b), knots, full)
    return val


@lru_cache(None)
def lower(s, buy, weak):
    # Dynamic program over four labeled sides and twenty individual
    # core points. For a missing core require a positive deletion when
    # weak. Do not allow the double counting relaxation of certificate.py.
    v = data[s]
    sides = v[21+16*buy:37+16*buy]
    table = {(0, 0): Q(0)}
    for _ in range(4):
        new = {}
        for (k, m), val in table.items():
            for i, gap in enumerate(sides):
                key = k+i.bit_count(), m+(i >= 8)
                new[key] = min(val+gap, new.get(key, Q(10)))
        table = new
    core = {(0, False): Q(0)}
    for i, count in enumerate([2, 4, 2, 2, 4, 2, 2, 2]):
        for _ in range(count):
            new = core.copy()
            for (k, pos), val in core.items():
                key = k+1, pos or i in (0, 1, 2, 6)
                new[key] = min(val+v[13+i], new.get(key, Q(10)))
            core = new
    bound = min(edge+lost for (slots, plus), edge in table.items()
                for (missing, positive), lost in core.items()
                if slots == 4+missing and
                (not weak or positive or (missing == 0 and plus <= 2)))
    return min(full(s)+bound, query(s))


def exact(buy):
    out = min(lower(max(x, 1-x), buy, False)-y for x, y in zip(xj, yj)
              if x <= Q('.52') or x >= Q('.99'))
    active = [s for s in knots if Q('.52') <= s <= Q('.99')]
    inside = gap = Q(10)
    for a, b in zip(active, active[1:]):
        for k in (a, b):
            for r in (k, (a+b)/2):
                lo = interpolate(r, [a, b], lambda t: lower(t, buy, True))
                j = interpolate(r, xj, lambda t: yj[xj.index(t)])
                l, h = data[k][6+2*buy:8+2*buy]
                delta = lo-(r*l+(1-r)*h+BUDGET)
                inside = min(inside, lo+MULT*delta-j)
                gap = min(gap, delta)
    assert out > Q('.00001') and inside > Q('.001') and gap > Q('.000004')
    print('Decimal DP', buy, len(active)-1, float(out), float(inside), float(gap))


def boxes():
    # In the old observation plane bracket J by chords and conditional
    # Jensen. Contrast with the polar implementation at all three
    # relevant priors for p=.5.
    from bounds import axes
    n = 512
    tab = axes(n)
    b, _, d, _ = np.diff(tab, axis=0).T
    ratio = tab[:, 3]
    for r in (.28, .5, .72):
        p, q = r*np.outer(b, d), (1-r)*np.outer(d, b)
        mass = p+q
        mid = np.divide(p, mass, out=np.zeros_like(p), where=mass > 0)
        def prob(x, y):
            return r*x[:, None]/(r*x[:, None]+(1-r)*y[None, :])
        lo = np.maximum(0, prob(ratio[:-1], ratio[1:])-2e-12)
        hi = np.minimum(1, prob(ratio[1:], ratio[:-1])+2e-12)
        w = np.clip((mid-lo)/(hi-lo), 0., 1.)
        bound = ((1-w)*np.interp(lo, K, J)+w*np.interp(hi, K, J))
        lower_j = (mass*bound).sum()-3e-8
        upper_j = (mass*np.interp(mid, K, J)).sum()+3e-8
        # Add at most the full upper-minus-lower rectangle width
        # per hinge to the downward polar result.
        polar = polygon(np.array(r), 32768)
        assert lower_j < polar+1/32768 and upper_j > polar
        print('Old information', r, lower_j, upper_j, polar)


def action():
    levels = (-100, -60, -20, 20, 60, 100)
    all_pairs = list(product(levels, repeat=2))
    T = [(x, y) for x, y in all_pairs if (abs(x) == 100) == (abs(y) == 100) or x*y == 6000]
    assert len(T) == 24
    ntie = nbuy = 0
    for b in range(0, 161):
        for f in range(-b, b+1):
            def best(options):
                return min((b-x)**2+(f-y)**2 for x, y in options)
            margin = best(T)-best(all_pairs)-4000
            assert (margin > 0) == (b > 130 and -35 < f < -5)
            ntie += margin == 0
            nbuy += margin > 0
    print('Folded enumeration', 161**2, ntie, nbuy)


if __name__ == '__main__':
    for buyer in [0, 1]:
        exact(buyer)
    boxes()
    action()
