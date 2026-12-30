"""Check witnesses directly, with no import of the rule generator."""
import csv
import json
import sys
from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import isqrt
from pathlib import Path

M = 2**50
N = 2**20
R = list(map(Q, '0 1/2 1 3/2 5/3 17/10 2 47/16 3 4 5'.split()))
AUDITS = (0, 1, 2, 8, 32, 64)
K = 10**18
VOTES = list(product((-1, 1), repeat=3))
B = 4 - Q(isqrt(40*10**60), 3*10**30)


def gain(x):
    """Exact gain at the q-aware oracle, in original bill units."""
    q = (4+x)/8
    return max(36*q*q, 36*(1-q)**2, 36*(q*q+(1-q)**2)-Q(5, 2))


def radius(a, b):
    if a == b:
        return Q(0)
    slope = (gain(b)-gain(a))/(b-a)
    # Maximize chord minus each active quadratic at stationary points or joins.
    points = (a, b, -B, B, slope*Q(4, 9), slope*Q(8, 9)-4, slope*Q(8, 9)+4)
    return max(gain(a)+slope*(x-a)-gain(x) for x in points if a <= x <= b)


def law(triple, q):
    x, z, y = triple
    return ((7 if y == x else 1)*q + (7 if y == z else 1)*(1-q))/32


@cache
def histories(n):
    if n <= 2:
        # No vote reduction for these cases. Use raw observations.
        def mass(seq, p):
            out = Q(64**n)
            for t in seq:
                out *= law(t, p)
            return out
        cells = [(mass(z, Q(5, 8)), mass(z, Q(7, 8)))
                 for z in product(VOTES, repeat=n)]
    else:
        table = {(0, 0): (1, 1)}
        for _ in range(n):
            updated = {}
            for (j, k), (l, h) in table.items():
                for key, a, b in [((j+1, k), 19, 25), ((j, k+1), 13, 7), ((j, k), 32, 32)]:
                    u, v = updated.get(key, (0, 0))
                    updated[key] = (u+l*a, v+h*b)
            table = updated
        cells = list(table.values())
    assert tuple(map(sum, zip(*cells))) == (64**n, 64**n)
    return cells


def posterior(x, prior, l, h):
    wt = [a*b for a, b in zip(prior, (l, l, h, h))]
    return sum(wt), sum(a*b for a, b in zip(wt, x))/sum(wt)


def action(u):
    # Select with exact mean, charge reading the port even at a zero coefficient.
    buy = 36*(4-abs(u))**2 > 64*Q(5, 2)
    t = Q((u*N+Q(1, 2))//1, N)
    return ((4+t)*Q(3, 32) if buy or u >= 0 else 0,
            (4-t)*Q(3, 32) if buy or u < 0 else 0, buy)


@cache
def service(x, act, raw):
    a, b, buy = act
    q = (x+4)/8
    saving = 64*(Q(3, 2)*(a*q+b*(1-q)) - a*a-b*b) - buy*Q(5, 2)
    if raw:
        loss = sum(law(t, q)*(t[2]-a*t[0]-b*t[1])**2 for t in VOTES)
        assert saving == 64*(1-loss)-buy*Q(5, 2)
    return gain(x)-saving


def bounds(rec, x):
    n, prior, mix = rec['n'], rec['prior'], rec['mix']
    for weights, size in [(prior, 4), ([w for w, _ in mix], len(mix))] + [
            (v, 4) for _, v in mix]:
        assert len(weights) == size and sum(weights) == M
        assert all(type(w) is int and w >= 0 for w in weights)
    total = M * 64**n
    prior_best = sum(w*gain(t) for w, t in zip(prior, x))/M
    lower = (prior_best*K)//1
    costs = [Q(0)]*4
    for l, h in histories(n):
        mass, u = posterior(x, prior, l, h)
        # Round each subtracted term up. Avoid huge common denominators.
        lower += (-K*mass*gain(u)/total)//1
        for freq, beliefs in mix:
            act = action(posterior(x, beliefs, l, h)[1])
            for i in range(4):
                costs[i] += freq*(l if i < 2 else h)*service(x[i], act, n <= 2)
    return Q(lower, K), max(costs)/total


def fmt(v, up=False):
    mult = 10**11
    j = -((-v*mult)//1) if up else (v*mult)//1
    return f"{j//mult}.{j%mult:011d}"


if __name__ == '__main__':
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow("r delta n L_floor H_floor disclosed no_audit lower upper".split())
    path = Path(__file__).with_name('certificates.jsonl')
    records = [json.loads(line) for line in path.read_text().splitlines()]
    assert [(Q(z['r']), z['n']) for z in records] == list(product(R, AUDITS))
    for rec in records:
        r, n = Q(rec['r']), rec['n']
        x = tuple(min(Q(4), max(Q(-4), c+j)) for c in (1, 3) for j in (-r, r))
        left, right = radius(*x[:2]), radius(*x[2:])
        floor, blind = max(left, right), radius(x[0], x[3])
        lo, hi = bounds(rec, x)
        assert 0 <= hi-lo < Q(1, 10**6)
        assert floor <= hi and lo <= blind+Q(1, 10**25)
        if n == 0 or r >= 3:
            assert lo <= blind+Q(1, 10**25) and blind <= hi
        if 0 < r < 3:
            assert left > right and floor < blind
        if n > 0 and r < 3:
            assert hi < blind
        writer.writerow((r, r/8, n, *map(fmt, (left, right, floor, blind, lo)), fmt(hi, True)))
