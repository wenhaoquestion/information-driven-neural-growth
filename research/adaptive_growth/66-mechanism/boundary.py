"""Exact separate check at small n, using direct binomial expansion."""
import csv
from collections import defaultdict
from fractions import Fraction as F
from math import comb
from pathlib import Path

from audit import c, central, costs, outer

EPS = F(1, 10**14)


def support(scores):
    y, z = defaultdict(int), defaultdict(int)
    baseline = without_premium = F(0)
    for i in scores:
        r = costs(i, F(0))
        s, x2, b, b2 = (r[k][0] for k in ('1', '2', '11', '22'))
        base = min(s, b)
        baseline += base
        without_premium += min(a+c*d for a, d in r.values())
        levels = sorted([((b-r[k][0])/r[k][1], r[k][1]) for k in ('12', '21')])
        (l, wt), (h, t) = levels
        assert t+wt == 1 and t*h+wt*l == b-b2
        pivot = base-min(x2, b2)
        high = max(pivot, h-(b-base)/t)
        low = (pivot-t*high)/wt
        # Enumerate the four gains from inspecting a fixed item conditional
        # on all other potential answers, plus the two skip actions.
        assert min(pivot, low) > 0
        assert h*t-(b-base) <= high*t and l*wt-(b-base) <= low*wt
        assert base-b2 <= pivot and base-x2 <= pivot
        if b < s:
            zh, zl = h, l
        elif high > pivot:
            assert l < s-x2 < high < h
            zh, zl = high, l
        else:
            zh = zl = s-x2
        for d, u, v in [(y, high, low), (z, zh, zl)]:
            d[u] += int(2500*t)
            d[v] += int(2500*wt)
    return (baseline-without_premium)/len(scores), y, z


def capped(n, k, d, a):
    return sum(min(j, k)*comb(n, j)*a**j*(d-a)**(n-j) for j in range(n+1))


def gap(n, k, base, atoms):
    # Sum each value times its own expected selected count. No rank
    # recurrences, scaling of value levels or truncation of the support.
    d = sum(atoms.values())
    a = previous = 0
    gross = F(0)
    for value, count in sorted(atoms.items(), reverse=True):
        a += count
        take = capped(n, k, d, a)
        gross += value*(take-previous)
        previous = take
    assert previous == k*d**n
    return base+(c*k-gross/d**n)/n


if __name__ == '__main__':
    rows = {int(r['n']): r for r in csv.DictReader(Path('batch.csv').read_text().splitlines())}
    regimes = [support(g) for g in (central, outer)]
    lower, upper = {}, {}
    for n in range(1, 30):
        # Giving the pool advance disclosure makes the lower test harder.
        parts = [min(gap(n, k, b, y) for k in range(n+1)) for b, y, z in regimes]
        lower[n] = (parts[0]+2*parts[1])/3
        assert abs(lower[n]-F(rows[n]['disclosed_lower'])) < EPS
    for n in range(30, 60):
        k = int(rows[n]['common_upper_k'])
        parts = [gap(n, k, b, z) for b, y, z in regimes]
        upper[n] = (parts[0]+2*parts[1])/3
        assert abs(upper[n]-F(rows[n]['common_upper'])) < EPS
    assert min(lower.values()) > F(1, 1000)+EPS
    assert max(upper.values()) < F(1, 1000)-EPS
    print('Smallest lower bound with disclosure, sizes 1..29:',
          min(lower, key=lower.get), float(min(lower.values())))
    print('Largest feasible gap before disclosure, sizes 30..59:',
          max(upper, key=upper.get), float(max(upper.values())))
    print('One common regime per batch, same decision for both reservation times.')
