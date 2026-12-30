"""Primal convexification of complete plans, with exact rational support checks."""
from collections import defaultdict
from fractions import Fraction as F
import json

from plans import (ALL, C, COMPUTE, LATE, MENU, MID, OUT, PREMIUM, REGIMES,
                   WEIGHTS, average_bill, demand)


def hull(row):
    # Lower hull of (expected second slots, all other costs).
    result = []
    for a in sorted(row, key=lambda a: (a.extra, a.fixed)):
        if result and result[-1].extra == a.extra:
            continue
        while len(result) >= 2 and gain(result[-2], result[-1]) <= gain(result[-1], a):
            result.pop()
        result.append(a)
    return result


def gain(a, b):
    return (a.fixed-b.fixed)/(b.extra-a.extra)


def segments(group):
    # Each segment is an available expected fraction at a fixed marginal saving.
    steps = []
    for i in group:
        chain = hull(MENU[i])
        assert chain[0].extra == 0 and chain[-1].extra == 1
        for a, b in zip(chain, chain[1:]):
            steps.append((gain(a, b), (b.extra-a.extra)/len(group), i, a, b))
    return sorted(steps, key=lambda step: (-step[0], step[2]))


def ranges(steps):
    tiers = defaultdict(F)
    for value, size, *_ in steps:
        tiers[value] += size
    lo = F(0)
    for v in sorted(tiers, reverse=True):
        yield lo, lo+tiers[v], v
        lo += tiers[v]
    assert lo == 1


def mix(group, steps, k):
    policies = {i: {hull(MENU[i])[0]: F(1)} for i in group}
    remaining = k
    for value, amount, i, a, b in steps:
        if not remaining:
            break
        assert policies[i] == {a: 1}
        f = min(remaining/amount, F(1))
        policies[i] = {a: 1-f, b: f} if f < 1 else {b: F(1)}
        remaining -= amount*f
    assert remaining == 0
    return policies


def budget(group, policies):
    def avg(fn):
        return sum(weight*fn(a) for i in group for a, weight in policies[i].items())/len(group)
    return dict(mse=avg(lambda a: a.mse), clues=avg(lambda a: a.clue),
                route=avg(lambda a: a.route), capacity=C*(1+avg(lambda a: a.extra)),
                compute=COMPUTE, total=avg(lambda a: a.bill(C)))


def changes(policies):
    return {i: {a.code: str(w) for a, w in dist.items()}
            for i, dist in policies.items() if dist != {LATE[i]: 1}}


def frontier():
    inside, outside = [list(ranges(segments(group))) for group in REGIMES]
    prices = []
    for a, b, x in inside:
        for d, e, y in outside:
            if min(b, e) > max(a, d):
                prices.append((max(a, d), min(b, e), x, y))
    prices.sort()
    assert prices[0][0] == 0 and prices[-1][1] == 1
    assert all(left[1] == right[0] for left, right in zip(prices, prices[1:]))
    return prices


def solve():
    pieces = frontier()
    def slope(item):
        return C-(item[2]+2*item[3])/3
    assert all(abs(slope(row)) > F(1, 10**14) for row in pieces)
    k = next(lo for lo, hi, x, y in pieces if (x+2*y)/3 < C)
    adjacent = [piece for piece in pieces if k in piece[:2]]
    assert len(adjacent) == 2 and slope(adjacent[0]) < 0 < slope(adjacent[1])
    data = {}
    for group, name in zip(REGIMES, ('central', 'outer')):
        policies = mix(group, segments(group), k)
        costs = budget(group, policies)
        assert costs['capacity'] == C*(1+k)
        direct = {i: {LATE[i]: F(1)} for i in group}
        data[name] = dict(demand=str(demand(group)), changed=changes(policies),
                          pool=costs, late=budget(group, direct))
    total = (data['central']['pool']['total'] + 2*data['outer']['pool']['total'])/3
    gap = total-average_bill(ALL)
    data.update(spares=str(k), pool=total, late=average_bill(ALL), premium=PREMIUM,
                gap=gap, slopes=list(map(slope, adjacent)),
                comparison='pool' if gap < PREMIUM else 'tie' if gap == PREMIUM else 'late')
    return data


if __name__ == '__main__':
    print(json.dumps(solve(), indent=2, default=float))
