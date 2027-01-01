"""Replay the released cap-16 controls from three CSV files, without solver code."""
import csv
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from math import comb, isqrt

from audit import (add, ceiling, loss, loss_scale, parse, prefixes, quote, root,
                   subtract, times)

previous = root.parent/"270-theory"
digests = {
    "tests.csv": "f8e70f9f9c84c0a598560fad899cdadf1c9d10071137a4f712d5b4682e63d61c",
    "buy.csv": "8c35268ceda2a32eb1d4d1a467a5d278d6148e3a841f54134d1ec9f0d0169ad1",
    "fits.csv": "d423dd5fe60a711966ab60885bbb6eebb6dee4365e82cbc9ad5165adcdc4efc4",
}
unit = 10**9
kappa = [982314482, 1090111927]
base = [244609424, 265151375]
tilt = Q(15264226, unit)
bounds = [("3.70663", "-1.20683", "-.07799", "-.04927", ".19685"),
          ("-3.95712", "1.21597", "-.00005", "-.00005", "-.89469")]


def inputs():
    for name, digest in digests.items():
        assert sha256((previous/name).read_bytes()).hexdigest() == digest
    buy, fits = defaultdict(list), {}
    with (previous/"buy.csv").open() as f:
        for row in list(csv.reader(f))[1:]:
            k, flag, s, a, j, l, w = map(int, row)
            if k == 16:
                assert a in (0, 3) and 0 <= j <= a <= a+l <= 16 and w > 0
                assert a or not l
                buy[flag, s].append((a, j, l, w))
    with (previous/"fits.csv").open() as f:
        for row in list(csv.reader(f))[1:]:
            k, flag, s, n, i, b, d, e = map(int, row)
            if k == 16:
                assert 0 <= b <= unit
                fits[flag, s, n, i] = Q(b, unit), Q(d, 10**6), Q(e, 10**6)
    return buy, fits


def lower(a):
    # Convert signed loss difference from raw outcomes to a rational lower bound.
    z = isqrt(10**41)
    return (a[0]+a[1]*Q(z+int(a[1] < 0), 10**20))/loss_scale


def power(rows, fits, r, f, sign, changed):
    # Direct expansion in powers of u. Do not append any unused replies.
    old = loss(r, 0, False)
    gain = [Q(0)]*17
    gain[0] = Q(base[f], unit)*lower(subtract(loss(r, 0, True), old))
    lengths = defaultdict(int)
    for a, j, l, w in rows:
        lengths[a, j] += w
        n = a+l
        for h in range(l+1):
            b, d, e = fits[f, sign, n, j+h]
            cost = add(times(b, loss(r, d, True)), times(1-b, loss(r, e, False)))
            value = lower(subtract(old, cost))-Q(n, 100)
            c = Q(w*comb(a, j)*comb(l, h), unit)*value
            count = n-j-h if changed else j+h
            for v in range(n-count+1):
                gain[count+v] += (-1)**v*comb(n-count, v)*c
    assert all(lengths[3, j] == lengths[3, 0] for j in range(4))
    assert lengths[0, 0]+lengths[3, 0] == kappa[f]
    return gain


def check_segments(poly):
    # On each u=(i+z)/256, 0<=z<=1, convert the power basis to
    # degree-16 Bernstein coefficients using factorial moments.
    a = [x/256**j for j, x in enumerate(poly)]
    minimum = None
    for i in range(64):
        powers = [sum(a[j]*comb(j, h)*i**(j-h) for j in range(h, 17))
                  for h in range(17)]
        v = min(sum(powers[h]*Q(comb(j, h), comb(16, h)) for h in range(j+1))
                for j in range(17))
        assert v > 0
        minimum = min(v, minimum) if minimum is not None else v
    return minimum


def verify():
    buy, fits = inputs()
    for source, path in [("previous", previous), ("current", root)]:
        atoms = parse(path/"tests.csv")
        for f in (0, 1):
            rows, den = prefixes(atoms, f)
            for p, q in [(0, 0), (0, 80)]:
                value, total, first = quote(rows, den, f, p, q)
                upper = ceiling(times(10**6, value), total)
                if source == "previous" and not q:
                    assert upper == (9921, 9911)[f]
                if source == "previous" and q and not f:
                    assert upper == 12145
                print(source, "warning", f, "offsets", p, q, "first", *first,
                      "ceiling millionths", upper)
    curvature = 0
    for r in (0, 1):
        a, d, c0, c1, slope = map(Q, bounds[r])
        gaps = []
        for f, c in enumerate((c0, c1)):
            assert c+max(0, slope/4) <= 0
            for sign, intact in [(-1, a), (1, d)]:
                for changed in (0, 1):
                    g = power(buy[f, sign], fits, r, f, sign, changed)
                    g[0] -= c if changed else intact
                    g[1] -= slope if changed else 0
                    gaps.append(check_segments(g))
        gross = ((16-9*r)*a+(16+9*r)*d-8*max(a, d, 0)+2*c0+6*c1+Q(".8")*slope)/128
        price = Q(107*kappa[0]+21*kappa[1], 12800*unit)
        shift = lower(subtract(loss(r, 0, True), loss(r, 0, False)))
        margin = gross-price+tilt*shift
        assert margin > Q(24, 10**6)
        print("Unrestricted cap 16, endpoint", r, "conditional gap floor in billionths",
              min(gaps)*unit//1, "margin floor in millionths", margin*10**6//1)
        curvature += (1-2*r)*9*(a-d)/128
    assert 0 < curvature < Q(".72")
    print("Curvature", curvature)


if __name__ == "__main__":
    verify()
