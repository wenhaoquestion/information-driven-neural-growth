"""Exact checks of the advice counts. Run with python3 -B check.py."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb


def prefix(loads, size):
    groups, current = [], []
    for i, width in enumerate(loads, 1):
        current.extend((i, j) for j in range(1, width + 1))
        if len(current) >= size:
            groups.append(current[:size])
            current = []
    return groups


def no_reuse(loads):
    # Allow every row assignment to the first group. All remaining rows
    # can be given to the second since surplus cells can be discarded.
    t = sum(loads)
    return any(4 <= sum(loads[i] for i in left) <= t - 4
               for k in range(7) for left in combinations(range(6), k))


def thresholds():
    failures = [Counter(), Counter()]
    first = [{}, {}]
    losses = 0
    for loads in product(range(4), repeat=6):
        t = sum(loads)
        consecutive = len(prefix(loads, 4)) >= 2
        free = no_reuse(loads)
        assert not consecutive or free
        assert t < 10 or consecutive
        losses += int(free and not consecutive)
        for k, success in enumerate((consecutive, free)):
            if not success:
                failures[k][t] += 1
                first[k].setdefault(t, loads)
    for k, name in enumerate(("prefix", "unrestricted")):
        t = max(failures[k])
        print(name, "threshold", t + 1, "worst failures", failures[k][t],
              "first", first[k][t])
        print("  failures by total", sorted(failures[k].items()))
    print("strict prefix losses out of 4096", losses)


def histogram(group, purchases):
    return Counter(sum(a == site and p in subset for a, p in purchases)
                   for site in group for subset in combinations(range(4), 2))


def by_overlap(group):
    hist = Counter()
    for i, j in group:
        h = (i + j) % 5
        # Zero is repeated if h>0. Of the other three, k occur once.
        k = max(h - 1, 0)
        for zero in (0, 1):
            for hits in range(3 - zero):
                hist[zero * (1 + (h > 0)) + hits] += (
                    comb(k, hits) * comb(3 - k, 2 - zero - hits))
    return +hist


def public_example():
    loads = (3, 2, 1, 3, 2, 2, 3, 1)
    groups = prefix(loads, 4)
    cells = [(i, j) for i, width in enumerate(loads, 1)
             for j in range(1, width + 1)]
    purchases = [(a, p) for a in cells for p in [0, *range(sum(a) % 5)]]
    assert len(purchases) == sum(1 + sum(a) % 5 for a in cells)
    assert [sorted({i for i, j in g}) for g in groups] == [
        [1, 2], [3, 4], [5, 6], [7, 8]]
    print("purchases", len(purchases))
    means = []
    for k, group in enumerate(groups, 1):
        hist = histogram(group, purchases)
        assert hist == by_overlap(group) and sum(hist.values()) == 24
        mu = Fraction(sum(x * n for x, n in hist.items()), 24)
        assert mu == Fraction(sum(1 + sum(a) % 5 for a in group), 8)
        print("group", k, group, "hist", sorted(hist.items()), "mean", mu)
        means.append(mu)
    print("overall", sum(means) / len(means), "largest", max(means),
          "at", [i for i, mu in enumerate(means, 1) if mu == max(means)])


def scales():
    # Exponent pairs (d, ln d) in units of 1/8. Products add exponents.
    def mul(*args):
        return tuple(map(sum, zip(*args)))

    def div(x, y):
        return tuple(a - b for a, b in zip(x, y))

    d, log, L = (8, 0), (0, 8), (6, 0)
    m, r = div(d, log), div(L, log)
    p, M = (4, 4), (1, 4)
    s, j = div(d, p), div(L, p)
    P, K = mul(L, M), mul(d, d, j)
    q, T = div(P, log), div(mul(m, d), M)
    assert mul(M, q) == d
    assert mul(r, d, p) == mul(m, d, j, log) == K
    assert div(mul(s, d, P), M) == K
    assert div(mul(j, d, d, d), mul(M, q)) == K
    assert div(mul(K, s), mul(m, d)) == L
    assert div(mul(K, j), mul(r, d)) == L
    assert div(mul(K, m), mul(s, T)) == P
    assert div(mul(K, m, q), mul(j, T, d)) == d
    print("eighth powers of d and ln d", "labels", M, "largest class", T,
          "reserve", K, "last exponent", P, "layer", q)


if __name__ == "__main__":
    thresholds()
    public_example()
    scales()
