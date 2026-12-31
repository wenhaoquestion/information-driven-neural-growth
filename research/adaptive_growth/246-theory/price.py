"""Upper bounds in the common paid experiment. All arithmetic rational."""
from fractions import Fraction as Q
from math import isqrt

from laws import W, channel, simple


def upper(k, f):
    # Upper posterior variance terms and optimal branch saving over
    # both inputs fitted at the test prior. All probe magnitudes <= m.
    m = Q(24, 25)
    scale = 10**20
    root = isqrt(10*scale**2)
    lo, hi = [(1-Q(i, 6*scale))/m for i in (root+1, root)]
    assert Q(".492") < lo < hi < Q(".493")
    a, b = [channel(simple(r, True), k, True) for r in (0, 1)]
    assert set(a) == set(b)
    cost = Q(0)
    for key, x in a.items():
        if key[1] != f:
            continue
        y = b[key]
        mass = min(x+(y-x)*t for t in (lo, hi))
        h = hi*(1-hi)
        cost += 18*m*(1-m*lo)*h*max(0, y-x)
        cost += (9 if y > x else 18)*m*m*h*h*(y-x)**2/mass
    return cost/W[f]


def tail():
    # Bound conditional TV of (D, true status, replies) by separating
    # unmatched mass and comparing flips on the common intact mass.
    for f in (0, 1):
        full = []
        for r in (0, 1):
            dct = {}
            for (c, d, flag), (w, u) in simple(r, True).items():
                if flag == f:
                    assert (d, c != d) not in dct and Q(".09") <= u <= Q(".11")
                    dct[d, c != d] = w/W[f], u
            full.append(dct)
        a, b = full
        assert set(a) == set(b)
        assert sum(abs(a[j][0]-b[j][0]) for j in a)/2 < Q(".0125")
        assert sum(min(a[j][0], b[j][0])*abs(a[j][1]-b[j][1])
                   for j in a) <= Q(".0016")
    assert 16*Q(".09")*Q(".89") > 1
    # A unit of TV can buy at most 6 units of conditional value.
    assert Q("9.2")/4+3*Q(".52")/Q(".49") < 6
    # sqrt(k) <= k/4 from k = 16.
    assert 6*(Q(".0125")+Q(".0032")*4) < Q(".17")
    assert 6*Q(".0032")/4 < Q(".01")


if __name__ == "__main__":
    print("first,last,fee_at_first,clear_upper,warn_upper")
    for low, high in [(0, 0), (1, 1), (2, 2), (3, 4), (5, 8), (9, 16)]:
        fees = (low+1)*10000
        vals = []
        for f in (0, 1):
            x = upper(high, f)
            cap = -(-x*10**6//1)
            assert 0 < cap < fees
            vals.append(cap)
        print(low, high, fees, *vals, sep=",")
    tail()
