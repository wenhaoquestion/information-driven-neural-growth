"""Exact finite coverage test and power bookkeeping. No simulations."""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, prod


def score(hist):
    return sum(F(count, 7**x) for x, count in hist.items())


def numeric():
    pairs = list(product(range(1, 4), range(8)))
    layer = list(combinations(range(4), 2))
    ordered = []
    for i, j in pairs:
        for k in range((i+2*j) % 5):
            ordered.append((i, j, k))
        ordered.append((i, j, 0))

    hist, residual = Counter(), Counter()
    ties = []
    for i, j in pairs:
        values = [sum(a == i and b == j and k in subset for a, b, k in ordered)
                  for subset in layer]
        hist.update(values)
        # Every possible seventh list of two distinct targets.
        options = []
        for x, y in combinations(range(6), 2):
            rest = Counter(v for z, v in enumerate(values) if z not in (x, y))
            options.append((score(rest), rest))
        low = min(v for v, _ in options)
        winners = [rest for v, rest in options if v == low]
        assert all(x == winners[0] for x in winners)
        ties.append(len(winners))
        residual.update(winners[0])
    return len(ordered), hist, residual, ties


def overlaps():
    # Condition on inclusion of position zero. Count choices in the
    # single-copy part of the prefix and in its complement.
    n = 0
    hist, residual = Counter(), Counter()
    ties = []
    for i, j in product(range(1, 4), range(8)):
        h = (i+2*j) % 5
        n += h+1
        single = max(h-1, 0)
        rows = Counter()
        for zero in (0, 1):
            for other in range(3-zero):
                count = comb(single, other)*comb(3-single, 2-zero-other)
                if count:
                    rows[zero*(1+(h > 0))+other] += count
        assert sum(rows.values()) == 6
        hist.update(rows)
        # Remove the largest weights first. Count every cutoff tie.
        slots = 2
        ways = 1
        for v, count in sorted(rows.items()):
            used = min(slots, count)
            ways *= comb(count, used)
            slots -= used
            if used < count:
                residual[v] += count-used
        ties.append(ways)
    return n, hist, residual, ties


def example():
    n, hist, residual, ties = numeric()
    assert (n, hist, residual, ties) == overlaps()
    assert sum(hist.values()) == 144 and sum(residual.values()) == 96
    assert sum(x*y for x, y in hist.items()) == n*comb(3, 1)
    print("purchases", n, "histogram", *(hist[i] for i in range(4)))
    print("remaining", *(residual[i] for i in range(4)))
    print("mean", F(n*3, 144), "weight", score(hist)/144,
          "after removal", score(residual)/144)
    print("ties by pair in row order", *ties)
    print("minimizing rules", prod(ties))


def check_scales():
    # Pairs record powers of d and ln d. This checks algebra only.
    def mul(*xs):
        return tuple(map(sum, zip(*xs)))

    def power(x, a, b=1):
        return tuple(v*F(a, b) for v in x)

    def div(x, y):
        return mul(x, power(y, -1))

    d, log = (1, 0), (0, 1)
    m, L = div(d, log), power(d, 3, 4)
    first = div(L, log)
    k = power(div(power(L, 3), mul(d, log)), 1, 4)
    p0 = mul(k, log)
    p1 = div(mul(k, d), first)
    second = div(L, p0)
    third = div(L, p1)
    p2 = div(mul(k, d), second)
    q = div(p2, log)
    b = div(d, q)
    assert mul(first, log) == mul(second, p0) == mul(third, p1) == L
    assert mul(m, p0) == mul(first, p1) == mul(second, p2) == mul(k, d)
    assert mul(third, b) == k and mul(q, div(k, third)) == d
    assert p0 < p1 < L < p2 < d and third < second < first < m
    # Disclosed schedule.
    p = power(mul(d, log), 1, 2)
    j = div(L, p)
    assert mul(first, p) == mul(j, d)
    assert j < k < power(m, 1, 2)
    for name, x in (("r", first), ("s", second), ("u", third), ("p0", p0),
                    ("p1", p1), ("p2", p2), ("q", q), ("b", b),
                    ("given K", mul(d, d, j)), ("hidden K", mul(d, d, k))):
        print(name, *x)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    example()
    check_scales()
    print("All exact counts, removal ties and power identities agree")
