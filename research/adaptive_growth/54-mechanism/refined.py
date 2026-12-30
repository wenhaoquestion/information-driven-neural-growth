"""Refinement after the initial bounds straddled the premium at n=24."""
from fractions import Fraction as F
import csv
import sys

from law import (ALPHA, BASE, C, COMPUTE, D, FEE, LATE, PREMIUM, R, ROWS,
                 atoms, average, verify)
from pool import Q, SIZES, TOL, best, capped, curve, fmt, ranks, tails


def optional(r):
    return r.fee > 0 and r.high > r.pivot


def outcomes(r):
    if optional(r):
        return r.high, r.l
    if r.fee == 0:
        return r.h, r.l
    return r.x, r.x


def distribution():
    return [(x, int(w*2500*r.mult)) for r in ROWS
            for x, w in zip(outcomes(r), (r.t, 1-r.t))]


def check_law():
    verify()
    assert [r.i for r in ROWS if optional(r)] == list(range(10, 31))
    assert [r.i for r in ROWS if not r.fee] == list(range(31, 51))
    for r in ROWS:
        assert abs(r.h-r.fee/r.t-r.pivot) > 100*F(1, 10**20)
        if optional(r):
            assert r.l < r.pivot < r.high < r.h
            assert sum(x == r.high for x, _ in distribution()) == 1
            assert min(abs(x-r.high) for x, _ in distribution() if x != r.high) > TOL
        for b, z in zip((r.high, r.low), outcomes(r)):
            assert abs(z-C) > TOL and z <= b
    assert sum(w for x, w in distribution() if x > C) == ALPHA*D
    assert sorted((x, w) for x, w in distribution() if x > F(3, 20)) == sorted(
        (x, w) for x, w in atoms('bound') if x > F(3, 20))


def rate(n, k, dist):
    bought = average(lambda r: int(r.fee == 0))
    for r in ROWS:
        if optional(r):
            earlier = sum(w for x, w in dist if x > r.high)
            here = int(r.mult*r.t*2500)
            selected = capped(n, k, earlier+here)-capped(n, k, earlier)
            bought += selected/r.t
    return bought


def refined(n):
    tails.cache_clear()
    lo = curve(n, 'bound')
    dist = distribution()
    hi = [BASE]
    value = 0
    for rank in ranks(n, dist):
        value += Q*Q//5-rank
        hi.append(BASE+F(value, Q*Q*n))
    assert all(l <= h+TOL for l, h in zip(lo, hi))
    k = best(hi)
    lower, upper = min(lo)-LATE, hi[k]-LATE
    possible = [j for j, b in enumerate(lo) if b <= hi[k]+2*TOL]
    decision = ('late' if lower > PREMIUM+TOL else
                'pool' if upper < PREMIUM-TOL else 'open')
    bought = rate(n, k, dist)
    second = F(k, n)
    used = capped(n, k, int(ALPHA*D))
    clues = FEE*bought
    cap = C*(1+second)
    route = R*(1-second)
    mse = hi[k]-clues-cap-route-COMPUTE
    assert 1 < mse < 2 and 0 <= bought <= 1
    return dict(n=n, lower=lower, upper=upper, decision=decision,
                min_k=min(possible), max_k=max(possible), k=k,
                total=hi[k], mse=mse, clues=clues, route=route, compute=COMPUTE,
                capacity=cap, idle=0, missed=ALPHA-used, surplus=second-used)


if __name__ == '__main__':
    check_law()
    for n in SIZES:
        row = refined(n)
        if n == 1:
            writer = csv.DictWriter(sys.stdout, fieldnames=row.keys(), lineterminator='\n')
            writer.writeheader()
        writer.writerow({key: fmt(x) for key, x in row.items()})
