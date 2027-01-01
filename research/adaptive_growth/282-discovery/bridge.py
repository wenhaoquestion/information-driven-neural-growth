"""Exact replacement for two accounts when the even site 4 has no register."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import json

S = (-1, 1)
UNIT = 10**9


def labels(xs):
    ids = {}
    return tuple(ids.setdefault(x, len(ids)) for x in xs)


@cache
def codes(n):
    if n == 0:
        return [()]
    return [h+(a,) for h in codes(n-1) for a in range(min(4, max(h, default=-1)+2))]


def fee(h, weights):
    counts = [0]*(max(h)+1)
    for i, w in zip(h, weights):
        counts[i] += w
    paid = [0, 0, 0, sum(weights)-max(counts), sum(weights)][len(counts)]
    return Q(paid, 40*sum(weights))


def variance(h, weights, scores, scale):
    n, a, b = [[0]*4 for _ in range(3)]
    for i, w, z in zip(h, weights, scores):
        n[i] += w
        a[i] += w*z
        b[i] += w*z*z
    return sum(Q(k*j-x*x, k) for k, x, j in zip(n, a, b) if k)/(scale**2*sum(weights))


def merge(h, weights):
    return Q(sum(w for i, w in enumerate(weights) if h[i] == h[i ^ 2]), sum(weights))


def minimize(items):
    rows = list(items)
    best = min(c for c, _ in rows)
    return dict(minimum=best, checked=len(rows), ties=[x for c, x in rows if c == best])


def first_even():
    # Disclose W,Y. Partition the fresh sign at 2 and lag from 0.
    # Only f_2 can reach the relay. J_2 is a function of f_2.
    w = (1, 1, 7, 7)
    target = [4*x+27*u for x, u in product(S, repeat=2)]
    for f in codes(4):
        for q in codes(max(f)+1):
            j = tuple(q[k] for k in f)
            yield (fee(f, w)+fee(j, w)+Q(22, 1000)*merge(f, w)
                   +variance(j, w, target, 80)), (f, j)


def joint():
    # D = sign at (2,0), Y at (3,1), W at (1,0).
    # Fix preceding sign at 3 positive by global reflection.
    triples = list(product(S, repeat=3))
    weights = [7 if y == 1 else 1 for d, y, w in triples]
    now = [4*y+27*w for d, y, w in triples]
    later = [27*(3*d+4*y) for d, y, w in triples]
    for g in codes(8):
        # h from 3 refines g from 4, even if its finer distinction is useful at 4.
        yield (2*fee(g, weights)+variance(g, weights, now, 80)
               +variance(g, weights, later, 320)), g


def second_odd(x0, z0, v0, merged):
    # The block at i=4 also owns the odd output at site 1 on request two.
    # Its f_0 collision costs M in the adjacent account. Refund M here.
    states = list(product(S if merged else (x0,), S, S))
    w = [prod_mass((x, z, v), (x0, z0, v0)) for x, z, v in states]
    y = [40*x+4*z+27*v for x, z, v in states]
    for g in codes(len(states)):
        h = labels(tuple(g[k::4]) for k in range(4))
        cost = fee(h, w[:4])+fee(g, w)+variance(g, w, y, 80)
        yield cost+Q(42, 1000)*merge(g, w)-Q(14, 1000)*merged, (h, g)


def prod_mass(xs, refs):
    return 7**sum(i == j for i, j in zip(xs, refs))


def inherited():
    # Rebuild the other seven accounts with the published local tables.
    import sys
    sys.path.insert(0, 'prior/269-discovery')
    import service
    g = service.g
    prices = service.transfers(47)
    old = json.loads(Path('prior/269-discovery/service.json').read_text())['grouped']['47']
    assert [[t, i, *p[:5]] for (t, i), p in prices.items()] == old['transfer']
    assert (prices[1, 2].M, prices[1, 4].M, prices[2, 4].M,
            prices[2, 0].M, prices[3, 2].B, prices[3, 0].D) == (
                22000000, 0, 0, 14000000, 42000000, 1900000)
    totals = {(t, i): g.local(47, t, i, -1, -1, prices, service.SHIFT)
              for t, i in product((1, 2, 3), g.EVEN)}
    for t in (1, 2, 3):
        assert sum(totals[t, i] for i in g.EVEN) == Q(old['narrow'][t-1])
    base = service.BASE+Q(5, 8)
    assert base+sum(totals.values()) == Q(old['decline'])
    prior = totals.pop((1, 2))+totals.pop((2, 4))
    return base, prior, {str(k): v for k, v in totals.items()}


def main():
    base, prior, other = inherited()
    now = minimize(first_even())
    shared = minimize(joint())
    # It suffices to use a single lower bound over all reference signs.
    future = {str(params): minimize(second_odd(*params))
              for params in product(S, (1,), S, (False, True))}
    tail = min(item['minimum'] for item in future.values())
    innovation = Q(7, 16)*Q(27, 80)**2
    debit = Q(19, 10000)
    new = now['minimum']+shared['minimum']+tail+innovation-debit
    total = base+sum(other.values())+new
    cutoff = Q(json.loads(Path('prior/269-discovery/decision.json').read_text())
               ['sufficient_strict_floors'][1])
    for name, x in [('old pair', prior), ('first even', now['minimum']),
                    ('joint', shared['minimum']), ('tail', tail), ('new pair', new),
                    ('mask 47', total), ('required', cutoff)]:
        print(name, x, float(x))
    assert total > cutoff
    report = dict(base=base, earlier=prior, unchanged=other, first_even=now, joint=shared,
                  second_odd=future, tail=tail, innovation=innovation, debit=debit,
                  replacement=new, mask47=total, threshold=cutoff)
    Path('bridge.json').write_text(json.dumps(report, indent=2, default=str)+'\n')


if __name__ == '__main__':
    main()
