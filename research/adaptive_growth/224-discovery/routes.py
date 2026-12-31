"""Check the remaining constant and one-change cases including exact terminal transfers."""
from functools import cache
from itertools import product
from fractions import Fraction as Q
from pathlib import Path
import json
import numpy as np

from groups import B, R, P, EVEN, S, MAX, BLIND, a, p, fee, partitions, risk, prices, local
from proof import SHIFT, SEQS, STEPS, UNIT, MOVE, scores, summarize, units

BASE = 6_835_937
M, A, D = 6_696_429, 50_371_443, 50_510_951


@cache
def terminal(y):
    # At fixed U and W, label the slice of J by (Y,X). Give the next
    # first hop three bits. The remaining second hop is narrow.
    best = {h: MAX for h in P}
    triples = list(product(B, repeat=3))
    for xi in B:
        weights = tuple(a.mass(z, y)*a.mass(x, 1)*a.mass(b, xi) for z, x, b in triples)
        means = [81*(z+x)+4*b for z, x, b in triples]
        stats = p.stats(weights, means)
        for f, _ in partitions(8):
            first = fee(f, weights, 3)+M*sum(n for i, n in enumerate(weights) if f[i] == f[i ^ 1])
            req = a.key(tuple(zip(f[::2], f[1::2])))
            for labels in a.parts(1+max(f)):
                j = tuple(labels[k] for k in f)
                v = (first+fee(j, weights, 2)+risk(stats, p.cells(j)))//sum(weights)
                best[req] = min(best[req], v)
    # A J slice finer than req can implement this pair of f slices.
    result = {h: min(best[k] for k in P if a.allows(h, k))-BASE for h in P}
    assert min(result.values()) >= 0
    return result


def final():
    from groups import odd
    for u in B:
        wt = a.weights(1, u)
        stats = p.stats(wt, [4*x+81*r for x, r in R])
        assert BASE == min((fee(f, wt, 3)+fee(j, wt, 3)+risk(stats, p.cells(j))
                           + M*a.lost(f, wt))//64 - A*a.blind(f) for j in P for f in a.choices(j))
    values = []
    for v, x in R:
        # Both caps can safely be widened for this check.
        sep, merge = odd(v, x, 3, 3, 0)
        values.append(min(min(s, k-M)-D*b for s, k, b in zip(sep, merge, BLIND)))
    assert values == [139508, 84925, 84925, 139508]
    return 3*(Q(BASE, S)+Q(sum(values), 4*S))


def special(seq, new_m, replace):
    rows = prices(63)
    rows[1, 2] = rows[1, 2]._replace(M=new_m)
    assert all(rows[3, i][:3] == (M, A, D) for i in EVEN)
    test = []
    for t in (1, 2, 3):
        if replace and t == 3:
            assert seq[-1] % 2 == 1
            test.append(final())
        else:
            test.append(sum(local(63, t, i, *seq[2*t-2:2*t], rows, SHIFT,
                                  terminal if t == 2 and replace else None) for i in EVEN))
    return test


def main():
    main = json.loads(Path('proof.json').read_text())
    costs = scores({int(m): np.array(v) for m, v in main['phases'].items()})
    even = Q(json.loads(Path('prior/212-discovery/search.json').read_text())['3']['winners']['even']['bill'])
    needs_check = set()
    for j in np.flatnonzero(STEPS == 1):
        for m in np.flatnonzero(costs[j] <= units(Q(6605357562, 10**9))):
            assert m == 63
            needs_check.add(tuple(map(int, SEQS[j])))
    tests = {}
    for pattern, m, use in [('333333', 16_000_000, False), ('333444', 16_000_000, False),
                            ('233333', 18_000_000, True)]:
        seq = tuple(map(int, pattern))
        phases = special(seq, m, use)
        low = Q(6357, 1024)+sum(phases)
        tests[pattern] = dict(M=m, terminal=use, phases=phases, low=low)
        print(pattern, float(low), 'with moves', float(low+MOVE*(pattern != '333333')))
        for d in EVEN:
            rot = tuple((k+d) % 6 for k in seq)
            if pattern != '333333':
                needs_check.remove(rot)
            idx = int(''.join(map(str, rot)), 6)
            assert tuple(SEQS[idx]) == rot
            costs[idx, 63] = max(int(costs[idx, 63]), units(low))
    assert not needs_check
    rows = summarize(costs)
    margin = min(rows[str(i)]['with_moves'] for i in range(1, 6))-even
    print('All changes lose by at least', float(margin))
    assert margin > 0
    excess = {str(y): {''.join(map(str, h)): v for h, v in terminal(y).items()} for y in B}
    obj = dict(tests=tests, extra=excess, margin=margin, rows=rows)
    Path('routes.json').write_text(json.dumps(obj, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
