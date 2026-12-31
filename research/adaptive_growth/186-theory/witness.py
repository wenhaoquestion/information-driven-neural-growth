"""Exact warning reallocations. Rates zero and one suffice by interpolation."""
import csv
import sys
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product

if not __debug__:
    raise RuntimeError("Enable assertions")

K, BASE, H = Q(9, 128), Q(1, 8), Q(1, 16)
ALPHA, BETA = Q(1, 8), Q(3, 4)
DELTA = BETA-ALPHA
CAP = ALPHA*(BASE-K)
CELLS = tuple(product((1, -1, 0), repeat=2))
ZERO = Q(0)


def bounds(a, u, v):
    # Lower bound at rate zero and upper bound at rate one for three scores.
    low = BASE-a
    high = BASE-K
    return ((low, high+a),
            (DELTA*low-u-v, DELTA*high+min(CAP, u)+v),
            ((1-ALPHA)*low-u, (1-ALPHA)*high+min(CAP, u)+(1-BETA)*a))


def required(a, v):
    """Least unchanged reallocation per law for a given changed allowance."""
    assert K/2 <= a <= H and v >= 0
    shift = min(v, (2*a-K)/8, DELTA*(K-a)/2)
    rest = DELTA*(K-a)-2*shift
    high = min(rest/2, CAP)
    return rest-high, high, shift


def source(r, c):
    x, y = c
    if not x*y:
        return Q(1, 8) if x or y else Q(1, 4)
    return (BASE+x*y*K*r)/2


def law(a, v, r):
    """Return masses indexed by (original cell, delivered cell, flag)."""
    low, high, change = required(a, v)
    keep = (low, high)[r]
    assert r in (0, 1)
    out = defaultdict(Q)
    dest = 2*r-1
    for c in CELLS:
        i, j = c
        take = a/2 if i*j == dest else ZERO
        left = source(r, c)-take
        flagged = ALPHA*left+i*j*dest*keep/2
        out[c, c, 0], out[c, c, 1] = left-flagged, flagged
        if take:
            for sign in (-1, 1):
                d = -i, -i*sign
                weight = (a-K/2 if sign == dest else K/2)/2
                flagged = BETA*weight+sign*dest*change/2
                out[c, d, 0], out[c, d, 1] = weight-flagged, flagged
    assert min(out.values()) >= 0 and sum(out.values()) == 1
    return out


def examples():
    for name, a, v in (("least", K/2, ZERO), ("unchanged", H, ZERO),
                       ("changed", H, H), ("changed_limit", Q(7, 128), H),
                       ("shared", H, Q(5, 4096))):
        for r in (0, 1):
            yield name, r, law(a, v, r)
    # A positive-price counterexample strictly below the erasure threshold.
    for r in (0, 1):
        small = law(K/2, ZERO, r)
        for key in list(small):
            small[key] *= Q(35, 36)
        for c in CELLS:
            for bit in (0, 1):
                small[c, c, bit] += source(r, c)*(ALPHA if bit else 1-ALPHA)/36
        yield "priced", r, small


def frontier(out):
    out.writerow(("a", "changed_cap", "unchanged_needed", "shift_at_one", "changed_used"))
    # Includes both sharp thresholds, all switch points and a uniform mesh.
    rates = {Q(i, 4096) for i in range(144, 257)}
    for v in (ZERO, Q(5, 4096), H):
        points = (K/2+4*v, K-2*v/DELTA, K-2*(CAP+v)/DELTA,
                  ((DELTA+Q(1, 4))*K-2*CAP)/(DELTA+Q(1, 2)), Q(7, 128))
        rates.update(a for a in points if K/2 <= a <= H)
    for a in sorted(rates):
        for v in (ZERO, Q(5, 4096), H):
            low, high, change = required(a, v)
            assert max(l-h for l, h in bounds(a, low, v)) <= 0
            if low:
                assert max(l-h for l, h in bounds(a, low/2, v)) > 0
            out.writerow((a, v, low, high, change))


if __name__ == "__main__":
    out = csv.writer(sys.stdout, lineterminator="\n")
    if sys.argv[1:] == ["frontier"]:
        frontier(out)
    else:
        assert len(sys.argv) == 1
        out.writerow(("case", "r", "clean1", "clean2", "sent1", "sent2", "flag", "mass"))
        for name, r, table in examples():
            for (c, d, flag), p in sorted(table.items()):
                if p:
                    out.writerow((name, r, *c, *d, flag, p))
