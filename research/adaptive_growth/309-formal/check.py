"""Two names before or after disclosure. Exact scores and all deterministic ties."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import prod

SITES = tuple(range(1, 7))
PAIRS = tuple(product(SITES, repeat=2))


def partitions(items, k):
    if not items:
        if k == 0:
            yield ()
        return
    x = items[-1]
    if k:
        for blocks in partitions(items[:-1], k - 1):
            yield blocks + ((x,),)
        for blocks in partitions(items[:-1], k):
            for i, block in enumerate(blocks):
                yield blocks[:i] + (block + (x,),) + blocks[i+1:]


def best(scores):
    top = max(scores.values())
    return top, tuple(key for key, val in scores.items() if val == top)


def enumerate_rules(blocks, cover):
    # Joint law with the diagonal included. No identity is forced to differ.
    weights = {(g, f): F(1, 6 * len(c)) for c in blocks for g in c for f in c}
    for f in SITES:
        assert sum(w for (g, x), w in weights.items() if x == f) == F(1, 6)
    points = {}
    for g in SITES:
        for pair in PAIRS:
            points[g, pair] = sum(weights.get((g, f), 0) *
                                  ((f in pair) if cover else pair.count(f))
                                  for f in SITES)
    # Sum maxima over independent decisions by g. Multiply numbers of ties.
    def optimize(choices):
        rows = [best({p: points[g, p] for p in choices}) for g in SITES]
        return sum(v for v, _ in rows), prod(len(t) for _, t in rows)

    early = optimize(PAIRS)
    options = {u: optimize([p for p in PAIRS if p[0] == u]) for u in SITES}
    v, first = best({u: options[u][0] for u in SITES})
    middle = v, sum(options[u][1] for u in first)
    v, pairs = best({p: sum(points[g, p] for g in SITES) for p in PAIRS})
    late = v, len(pairs)
    return early, middle, late, first


def size_rule(blocks, cover):
    # Independent calculation using class sizes alone for scores and ties.
    sizes = {g: len(c) for c in blocks for g in c}
    if cover:
        early = (F(sum(min(2, len(c)) for c in blocks), 6),
                 prod(11 if n == 1 else n * (n - 1) for n in sizes.values()))
        first = tuple(u for u in SITES if sizes[u] > 1)
        ties = sum(prod((len(c) - (u in c)) ** len(c) for c in blocks)
                   for u in first)
        return early, (F(4, 6), ties), (F(2, 6), 30), first
    ways = prod(sizes.values())
    return (F(1), ways**2), (F(4, 6), 6 * ways), (F(2, 6), 36), SITES


def finite():
    public = ((1,), (2, 3), (4, 5, 6))
    seen = set()
    shapes = Counter()
    for blocks in partitions(SITES, 3):
        assert blocks not in seen
        seen.add(blocks)
        shape = tuple(sorted(map(len, blocks)))
        shapes[shape] += 1
        for cover in (False, True):
            exact = enumerate_rules(blocks, cover)
            assert exact == size_rule(blocks, cover)
            if blocks == public:
                print("coverage" if cover else "count")
                for mode, (value, ties) in zip(("early", "middle", "late"), exact[:3]):
                    print(mode, value, "ties", ties)
                print("optimal first", *exact[-1])
    assert public in seen and len(seen) == (3**6 - 3 * 2**6 + 3) // 6
    print("partitions", len(seen))
    for shape, count in sorted(shapes.items()):
        print(*shape, "partitions", count, "early coverage",
              F(sum(min(2, x) for x in shape), 6))


def scales():
    # Pairs denote the exponents of d and ln d. Ignore fixed multipliers.
    class Power(tuple):
        def __mul__(self, other):
            return Power(a+b for a, b in zip(self, other))

        def __truediv__(self, other):
            return Power(a-b for a, b in zip(self, other))

        def __pow__(self, power):
            return Power(a*power for a in self)

    d, log, one = Power((1, 0)), Power((0, 1)), Power((0, 0))
    L, M = d**F(3, 4), d**F(1, 8) * log**F(1, 2)
    m, p = d/log, (d*log)**F(1, 2)
    j, r, s = L/p, L/log, d/p
    K = d*d*j
    assert K == m*d*j*log == r*d*p
    assert M*M*L == d*log and M < j and M*M < L
    assert K/(d*r) == p < L
    # The fifth list buys a search over S. The sixth buys rough words on U.
    for search, gates in ((M, M), (one, M*M)):
        P = search*L
        assert s*d*P/search == K == j*d*d*(d*log/P)/gates
        assert d*log/P == gates and P < d
    # Difficult row group after two, arbitrary message after five,
    # and full disclosure after six (one class for the first six purchases).
    for shrink, factor in ((M, one), (one, M*M), (one, one)):
        pool, diagnostic = m/shrink, s/shrink
        assert j < diagnostic < r < pool
        assert d*d*r/(m*d) == K*diagnostic/(pool*d) == K*j/(r*d) == L
        P = K/(d*diagnostic)
        assert P == shrink*L
        assert K*factor/(j*d*d) == factor < L
        exposure = K*factor*(P/log)/(j*d*d)
        assert exposure <= d and (exposure == d) == (factor == M*M)
    print("All exponent checks match")


if __name__ == "__main__":
    finite()
    scales()
