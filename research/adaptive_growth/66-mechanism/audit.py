"""Independent two-price certificate. Only Python's standard library."""
from fractions import Fraction as F
from pathlib import Path
import csv
import hashlib
import json

raw = Path('../41-mechanism/variance.csv').read_bytes()
assert hashlib.sha256(raw).hexdigest() == (
    '3bfaad93a4d7d51ee76b34f063b93a083887f754a404c9918d4c07c315bf718a')
v = {F(int(a), int(b)): F(2*int(k)+1, 2*10**20)
     for a, b, k in list(csv.reader(raw.decode().splitlines()))[1:]}
E = F(1, 10**20)
c = F(1, 5)
delta = v[F(217, 559)]+F(1, 1000)-c
central = set(range(34, 67))
outer = set(range(1, 100))-central
m, o = F(548, 4125), F(3057, 27500)
assert (c+delta)+2*(c-delta/2) == 3*c


def losses(a, b):
    # Conditional MSE for either precommitted sign or for two free gains,
    # with the first scalar, lookup, routing and refit, before pricing the spare.
    u, w = v[F(a, a+b)], v[F(b, a+b)]
    return min(F(2203, 1000)-u, F(2203, 1000)-w), F(2202, 1000)-u-w


def costs(i, price):
    z = ((25*i, 25*(100-i)), (18*i, 7*(100-i)), (7*i, 18*(100-i)))
    result = {}
    for use in ('1', '2', '11', '12', '21', '22'):
        bill = F(1, 50) if len(use) == 2 else F(0)
        expected = 0
        for char, (a, b) in zip(use, z[:1] if len(use) == 1 else z[1:], strict=True):
            extra = int(char)-1
            prob = F(a+b, 2500)
            expected += prob*extra
            bill += prob*(losses(a, b)[extra]+extra*price)
        result[use] = (bill, expected)
    return result


def certify(group, rate):
    totals = [F(0)]*4
    margins = []
    for i in sorted(group):
        free = costs(i, c)
        code = min(free, key=free.get)
        expected = ('21' if 25 <= i <= 38 else '12' if 62 <= i <= 75
                    else '11' if 39 <= i <= 61 else '1')
        assert code == expected
        targeted = costs(i, c+delta if group == central else c-delta/2)
        tie = i in (38, 62)
        best = {code, '11'} if tie else {code}
        if tie:
            assert targeted[code][0] == targeted['11'][0]
        for table, winners in [(free, {code}), (targeted, best)]:
            margins.extend(val[0]-table[code][0] for k, val in table.items()
                           if k not in winners)
        # Symmetric thinning of both edge scores, distinct from the
        # asymmetric choice of tied plans in the hull calculation.
        prob = F(1789, 2236) if tie else 0
        totals[0] += free[code][1]
        totals[1] += (1-prob)*free[code][1]
        totals[2] += prob*(free['11'][0]-free[code][0])
        totals[3] += targeted[code][0]-free[code][0]
    assert min(margins) > 100*E
    demand, actual, gap, dual = [x/len(group) for x in totals]
    assert demand == rate and actual == o
    assert dual == (delta*m if group == central else -delta*o/2)
    return gap, dual, min(margins)


if __name__ == '__main__':
    assert all(F(1, 3)*F(i in central, 33)+F(2, 3)*F(i in outer, 66) == F(1, 99)
               for i in range(1, 100))
    a, u, x = certify(central, m)
    b, w, y = certify(outer, o)
    gap = (a+2*b)/3
    assert gap == (u+2*w)/3 == delta*(m-o)/3
    assert 100*E < gap < F(1, 1000)-100*E
    primal = json.loads(Path('limit.json').read_text())
    assert F(primal['spares']) == o
    assert abs(F(primal['gap'])-gap) < E
    assert F(primal['central']['demand']) == m and F(primal['outer']['demand']) == o
    print('Marginal 1/99. Conditional spare rates', m, o)
    print('Unconditional', (m+2*o)/3, 'limiting common variance', 2*(m-o)**2/9)
    print('Prices', float(c+delta), float(c-delta/2))
    print('Minimum separation outside exact ties', float(min(x, y)))
    print('Common advance gap', float(gap), 'net saving', float(F(1, 1000)-gap))
    print('Independent and disclosed limits: zero gap by matching expected demand.')
