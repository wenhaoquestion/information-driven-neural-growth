"""Deterministic proof challenges for issue 11. Standard library, no inputs."""
import argparse
import json
from fractions import Fraction as F
from itertools import accumulate, product
from math import ceil


def require(test, witness):
    if not test:
        raise AssertionError(witness)


def sse(x, w, block):
    mass = sum(w[i] for i in block)
    first = sum(w[i] * x[i] for i in block)
    second = sum(w[i] * x[i] ** 2 for i in block)
    return second - F(first ** 2, mass)


def partitions(n):
    """Tuples of blocks in order of first occurrence, no interval restriction."""
    if not n:
        yield ()
        return
    for p in partitions(n - 1):
        yield p + ((n - 1,),)
        for j, block in enumerate(p):
            yield p[:j] + (block + (n - 1,),) + p[j + 1:]


def refinements(p, finer):
    owners = {item: j for j, block in enumerate(p) for item in block}
    return [q for q in finer if all(len({owners[i] for i in b}) == 1 for b in q)]


def grid(n):
    cuts = {}
    for mask in range(1 << (n - 1)):
        ends = [0] + [i for i in range(1, n) if mask & (1 << (i - 1))] + [n]
        cuts[mask] = tuple(tuple(range(a, b)) for a, b in zip(ends, ends[1:]))
    levels = [[m for m in cuts if len(cuts[m]) == k] for k in range(n + 1)]
    extra = {m: [m | (1 << j) for j in range(n - 1) if not m & (1 << j)]
             for m in cuts}
    arbitrary = list(partitions(n)) if n <= 5 else []
    next_sets = {p: refinements(p, [q for q in arbitrary if len(q) == len(p) + 1])
                 for p in arbitrary}
    blocks = {b for p in [*cuts.values(), *arbitrary] for b in p}
    count = tied = opts = tries = 0
    worst = F(0)
    for gaps in product((1, 2), repeat=n - 1):
        x = list(accumulate(gaps, initial=0))
        for w in product((1, 3), repeat=n):
            count += 1
            costs = {b: sse(x, w, b) for b in blocks}
            loss = {m: sum(costs[b] for b in cuts[m]) for m in cuts}
            value = [None] + [min(loss[m] for m in level) for level in levels[1:]]
            free = {p: sum(costs[b] for b in p) for p in arbitrary}
            for k in range(1, n):
                best = [m for m in levels[k] if loss[m] == value[k]]
                tied += len(best) > 1
                if free:
                    v = min(free[p] for p in free if len(p) == k)
                    require(v == value[k] and {p for p in free if len(p) == k
                            and free[p] == v} == {cuts[m] for m in best}, (x, w, k))
                for m in best:
                    opts += 1
                    tries += len(extra[m])
                    b = value[k] - min(loss[t] for t in extra[m])
                    d = value[k] - value[k + 1]
                    require(0 < b <= d < 5 * b, (x, w, k, m, d, b))
                    if free:
                        require(b == value[k] - min(free[q] for q in next_sets[cuts[m]]),
                                (x, w, k, m, b))
                    if d / b > worst:
                        worst = d / b
                        witness = dict(x=x, weights=w, blocks_zero_based=cuts[m],
                                       D=d, B=b, k=k)
    return dict(n=n, laws=count, interval_partitions=count * len(cuts),
                arbitrary_partitions=count * len(arbitrary), tied_law_budgets=tied,
                optima=opts, attempted_splits=tries, maximum=worst, witness=witness)


def sharp(target):
    """Use all pairwise distances on triples, independently of the barrier proof."""
    s = (5 - target) / (2 * (target + 3))
    k = 1 + ceil(2 * (target - 1) / s)
    e = (target - 1) / (k - 1)
    weights, h = [], []
    for i in range(k):
        d = 1 + i * e
        z = (d - 1) / (d + 1) + s
        require(0 < z < 1, (target, i, z))
        weights.extend((F(1), z / (1 - z)))
        h.extend((target + 1 - d, d))
    for i, allocation in enumerate(h):
        require(allocation == target if i in (0, 2*k-1) else allocation < target,
                (target, i, allocation))
    squared_gaps, pair = [], []
    for i, (a, b) in enumerate(zip(weights, weights[1:])):
        g2 = (1 if i % 2 == 0 else 1 - e) * (1 / a + 1 / b)
        cost = a * b * g2 / (a + b)
        require(g2 > 0 and h[i] + h[i+1] == target + cost, (target, i, cost))
        squared_gaps.append(g2)
        pair.append(cost)
    for i in range(2*k - 2):
        a, b, c = weights[i:i+3]
        u, v = squared_gaps[i:i+2]
        # Mass times SSE is the sum of weighted pairwise squared distances.
        # The omitted term on the RHS is 2*a*c*sqrt(u*v), strictly positive.
        rhs = a*b*u + b*c*v + a*c*(u+v)
        diff = (a+b+c) * (sum(h[i:i+3]) - target) - rhs
        require(diff < 0 or diff**2 < 4*a*a*c*c*u*v, (target, i, diff))
    old, new = sum(pair[::2]), sum(pair[1::2])
    require(sum(h) == old + k*target == new + (k+1)*target, (target, k))
    require(old == k and max(pair[::2]) == 1 and old - new == target, target)
    return dict(k=k, sites=2*k, triples=2*k-2, D_over_B=target, old=old, new=new,
                e=e, s=s)


def stable(k):
    # Express positions in units of 1/k. Convert costs back before reporting.
    n = 2*k
    x = [j*(k+1) + r*k for j in range(k) for r in range(2)]
    centers2 = [a+b for a, b in zip(x[::2], x[1::2])]
    for i, point in enumerate(x):
        require(all(abs(2*point-c) > k for j, c in enumerate(centers2) if j != i//2)
                and abs(2*point-centers2[i//2]) == k, (k, i))
    cost = {(i, j): sse(x, [1]*n, range(i, j)) / k**2
            for i in range(n) for j in range(i+1, n+1)}
    old = sum(cost[i, i+2] for i in range(0, n, 2))
    b = max(cost[i, i+2] for i in range(0, n, 2))
    dp = {0: F(0)}
    for groups in range(1, k+2):
        dp = {j: min(v + cost[i, j] for i, v in dp.items() if i < j)
              for j in range(groups, n+1)}
    ratio = (old - dp[n]) / b
    return dict(k=k, old=old, new=dp[n], B=b, gain_over_B=ratio, below_five=ratio < 5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only', choices=['grid', 'sharp', 'stable'])
    mode = parser.parse_args().only
    results = {}
    if mode in (None, 'grid'):
        results['grid'] = [grid(n) for n in range(2, 8)]
    if mode in (None, 'sharp'):
        results['sharp'] = [sharp(t) for t in map(F, ('3', '4', '9/2', '49/10', '499/100'))]
    if mode in (None, 'stable'):
        results['stable'] = [stable(k) for k in (2, 5, 10, 50)]
    print(json.dumps(results, indent=2, default=str))


if __name__ == '__main__':
    main()
