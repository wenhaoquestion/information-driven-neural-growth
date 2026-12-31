"""Audit the path certificates, including proposed credits, without importing prices.py."""
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, product
from pathlib import Path
import json
import sys

sys.path.insert(0, 'prior/200-discovery')
import audit as v

B = (0, 1)
S = 10**12
EMPTY = (0,)*6


def law(s, r):
    return 7 if s == r else 1


@cache
def keys(n):
    return [(g, v.key(g, n)) for g in v.split(tuple(range(n)))]


@cache
def options(p, mode, later, lag, side):
    triple = mode != 'pair'
    rows = list(product(B if triple else (None,), B, B))
    w = [law(x, 0)*law(z, lag)*(law(y, side) if triple else 1) for y, x, z in rows]
    a, b = (1-p)/2, 3*p/8
    now = [a*(2*x-1)+b*(2*z-1+(2*y-1 if mode == 'even' else 0)) for y, x, z in rows]
    future = [b*(4*(2*x-1)+3*(2*y-1)) for y, x, z in rows] if triple else []

    @cache
    def error(cell, next_order=False):
        if len(cell) < 2:
            return 0
        target = future if next_order else now
        total = sum(w[i]*w[j]*(target[i]-target[j])**2 for i, j in combinations(cell, 2))
        return (S*total)//sum(w[i] for i in cell)

    vals = {}
    for groups, ids in keys(len(rows)):
        charge = 2*v.rate(groups, w, 3)+sum(error(g) for g in groups)
        if later and mode == 'odd':
            charge += sum(error(tuple(i for i in cell if rows[i][2] == z), True)
                          for z in B for cell in groups)//16
        erase = sum(w[i] for i in range(len(rows)) if ids[i] == ids[i ^ 2])
        denied = sum(w[i] for i in range(len(rows))
                     if all(ids[i ^ j] == ids[i ^ j ^ 1] for j in (0, 2)))
        label = (erase, denied)
        vals[label] = min(vals.get(label, charge), charge)
    return sum(w), [(c, d, e) for (d, e), c in vals.items()]


@cache
def verify(p, mode, t, missing, charge, credit):
    assert charge >= 0 and credit >= 0
    if missing:
        assert credit == 0
    if mode == 'innovation':
        assert missing
        return int(S*(3*p/8)**2*(1 if t == 1 else Q(7, 16)))
    refs = [None] if t == 1 else B
    summed = []
    for lag in refs:
        for side in ([None] if mode == 'pair' else refs):
            total, rows = options(p, mode, t < 3, lag, side)
            data = [(c+charge*d, e) for c, d, e in rows if not missing or e == total]
            best = min(c for c, e in data)
            # Check the proposed credit even for a single ignored side slice.
            assert all(c-credit*e >= best for c, e in data)
            summed.append(best//total)
    return sum(summed)//len(summed)


def reference(p, m):
    # For start A, march from each receiver to predecessors at each boundary.
    ans = 12+Q(m.bit_count(), 8)
    b = [3, 0, 5, 2, 1, 4]
    for j in range(6):
        left, right = {(j-1) % 6, (j-2) % 6}, {b[j], b[b[j]]}
        origins = {j}
        for d in range(4):
            seen = {(r-k) % 6 for r in origins for k in range(3)}
            for u in seen:
                q = (1-p)*(u in left)+p*(u in right)
                ans -= (4-d)*(Q(3, 4)**d*q/2)**2
            left -= seen
            right -= seen
            origins = {r for r in seen if m >> r & 1}
    return ans


def test_paths():
    assert len(keys(8)) == 4140
    source = json.loads(Path('prices.json').read_text())
    for name, report in source.items():
        p = Q(name)
        one = sum(verify(p, 'pair', t, False, 0, 0) for t in (1, 2, 3))
        minima = []
        assert len(report['cases']) == 64
        for m, case in enumerate(report['cases']):
            free = reference(p, m)
            assert free == Q(case['free'])
            assert free+Q(m.bit_count()*one, S) == Q(case['direct'])
            paid = {j for j in range(6) if m >> j & 1}
            risk = 12-12*Q(1, 4)-36*((1-p)/2)**2-27*(3*p/8)**2+Q(len(paid), 8)
            for method in ('reset', 'chain'):
                credits = [EMPTY, EMPTY]+(case['credits'][::-1] if method == 'chain'
                                          else [EMPTY]*2)+[EMPTY]
                total = 0
                for first in range(6):
                    for t in range(1, 4):
                        j = (first+2*(t-1)) % 6
                        missing = j not in paid
                        mode = 'pair'
                        if (j+1) % 6 not in paid:
                            mode = 'odd' if j % 2 else 'even'
                        if j % 2 == 0 and missing:
                            mode = 'innovation'
                        total += verify(p, mode, t, missing, credits[t+1][(j+2) % 6],
                                        credits[t][j])
                assert risk+Q(total, S) == Q(case[method])
            value = max(Q(case[k]) for k in ('chain', 'reset', 'direct'))
            assert value == Q(case['floor'])
            minima.append(value)
        assert min(minima) == Q(report['minima']['floor'])
        assert report['ties'] == [i for i, x in enumerate(minima) if x == min(minima)]
        print('Verified 64 masks and collision credits at', name)


if __name__ == '__main__':
    test_paths()
