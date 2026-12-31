"""Exact certificates for two observable rules. All CSV scales are 10**9."""
import csv
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product
from math import comb
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")

root = Path(__file__).resolve().parent
unit = 10**9
m = Q(24, 25)
L0, L1 = Q(".49266012844"), Q(".49266012845")
T0, T1 = Q("9.1073596612"), Q("9.1073596613")
assert 36*(1-m*L0)**2 > 10 > 36*(1-m*L1)**2 > 0
assert T0**2 < 90*m*m < T1**2
configs = {
    # Acquisition multipliers, zero-product installation weights, tilt.
    16: ((982314482, 1090111927), (244609424, 265151375), 15264226),
    14: ((967770400, 1164217484), (247864189, 283107283), 13839827),
    13: ((972239961, 1141444010), (209890685, 238474319), 20230325),
}
# Per endpoint: intact negative, intact positive, changed intercepts, slope.
lines = {
    16: [("3.70663", "-1.20683", "-.07799", "-.04927", ".19685"),
         ("-3.95712", "1.21597", "-.00005", "-.00005", "-.89469")],
    14: [("3.68081", "-1.24759", "-.07513", "-.03668", ".14651"),
         ("-3.93524", "1.25595", "-.02487", "-.00005", "-.82013")],
    13: [("3.76193", "-1.05888", "-.07205", "-.03883", ".15508"),
         ("-4.02312", "1.06670", "-.01299", "-.00005", "-.78613")],
}


def read():
    fits, buy = {}, defaultdict(dict)
    with (root/"fits.csv").open() as f:
        for row in list(csv.reader(f))[1:]:
            k, flag, sign, n, j, b, d, e = map(int, row)
            key = k, flag, sign, n, j
            assert key not in fits and 0 <= b <= unit
            fits[key] = Q(b, unit), Q(d, unit), Q(e, unit)
    with (root/"buy.csv").open() as f:
        for row in list(csv.reader(f))[1:]:
            k, flag, sign, a, j, l, weight = map(int, row)
            key = k, flag, sign
            assert 0 <= j <= a <= a+l <= k and (a or not l)
            assert k != 16 or a in (0, 3)
            if k == 14:
                assert a <= 3 and l in (0, 11)
                assert (a, j, 11-l) not in buy[key]
            assert (a, j, l) not in buy[key] and weight > 0
            buy[key][a, j, l] = Q(weight, unit)
    assert set(buy) == set(product(configs, range(2), (-1, 1)))
    return buy, fits


def lower_shift(r, shift):
    # Change in saving divided by the corresponding quadratic coefficient.
    return shift*(2*(r-(L1 if shift >= 0 else L0))-shift)


def coefficients(key, rows, fits, r, seen):
    k, flag, sign = key
    purchases, baseline, _ = configs[k]
    rate, base = Q(purchases[flag], unit), Q(baseline[flag], unit)
    assert 0 <= base <= rate < Q("1.17")
    initial = defaultdict(Q)
    prob = [Q(0)]*(k+1)
    lower = (L0-r)*(T1 if r else T0)
    upper = (L1-r)*(T0 if r else T1)
    coeff = [-base*upper]*(k+1)
    for (a, j, l), weight in rows.items():
        initial[a, j] += weight
        n = a+l
        for h in range(l+1):
            index = (*key, n, j+h)
            seen.add(index)
            b, d, e = fits[index]
            both = lower+18*m*m*lower_shift(r, d)
            one = 9*m*m*lower_shift(r, e)
            value = b*both+(1-b)*one-Q(n, 100)
            for w in range(k-n+1):
                total = j+h+w
                factor = weight*Q(comb(a, j)*comb(l, h)*comb(k-n, w), comb(k, total))
                prob[total] += factor
                coeff[total] += factor*value
    for a in {row[0] for row in rows}:
        assert all(initial[a, j] == initial[a, 0] > 0 for j in range(a+1))
    assert sum(w for (a, j), w in initial.items() if not j) == rate
    assert all(v == rate for v in prob)
    return coeff


def split(v):
    a, b = [], []
    while v:
        a.append(v[0])
        b.append(v[-1])
        v = [(x+y)/2 for x, y in zip(v, v[1:])]
    return a, b[::-1]


def certify(v, level=0):
    if min(v) >= 0:
        return 1, level
    assert level < 16
    (a, b), (c, d) = [certify(part, level+1) for part in split(v)]
    return a+c, max(b, d)


def verify():
    buy, fits = read()
    seen = set()
    for k, (rates, _, tilt) in configs.items():
        bill = Q(107*rates[0]+21*rates[1], 128*unit*100)
        assert 0 < Q(tilt, unit) < Q(".021")
        curvature = 0
        for r in (0, 1):
            a, d, c0, c1, e = map(Q, lines[k][r])
            assert (a > 0 > d) if not r else (d > 0 > a)
            assert max(c0, c1)+max(e/4, 0) <= 0
            for flag, c in enumerate((c0, c1)):
                for sign, intact in ((-1, a), (1, d)):
                    key = k, flag, sign
                    coeff = coefficients(key, buy[key], fits, r, seen)
                    for changed in (0, 1):
                        v = coeff[::-1] if changed else coeff
                        gap = [x-(c+e*Q(i, k) if changed else intact) for i, x in enumerate(v)]
                        pieces, depth = certify(split(split(gap)[0])[0])
                        print(k, r, flag, sign, changed, pieces, depth)
            gross = ((8-r)*a+(16+r)*d+2*c0+6*c1+Q(".8")*e)/128
            margin = gross-bill+Q(tilt, unit)*(T1 if not r else T0)*(r-L1)
            assert margin > Q(1 if k == 13 else 2, 100000)
            print("cap", k, "endpoint", r, "margin above", margin*10**6//1, "millionths")
            curvature += (1-2*r)*9*(a-d)/128
        assert 0 < curvature < Q(".72")
        print("cap", k, "curvature", curvature)
    assert set(fits) == seen


if __name__ == "__main__":
    print("cap endpoint warning sign changed pieces extra_depth")
    verify()
