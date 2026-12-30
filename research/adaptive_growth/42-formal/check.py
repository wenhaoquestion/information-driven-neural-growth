"""Exact minimax from explicit worlds. All checks use unit disclosure fees."""

from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
from math import perm


def solve(rows, threshold, controls=False):
    n = len(rows[0])
    assert n >= 3 and len(set(rows)) == len(rows)
    assert all(len(row) == n for row in rows)
    width = 1 if controls else 6
    assert all(set(column) == set(range(width + 1)) for column in zip(*rows))
    universe = tuple(range(len(rows)))
    unread = tuple(range(n))
    delta = tuple(sum(row) - threshold for row in rows)

    @cache
    def stop(state):
        # False = keep, with keep preferred on equal bills.
        return min((max(max(0, -delta[i] if edit else delta[i]) for i in state), edit)
                   for edit in (False, True))

    @cache
    def replies(state, q):
        groups = {}
        for i in state:
            groups.setdefault(rows[i][q], []).append(i)
        return tuple(map(tuple, groups.values()))

    @cache
    def fixed(state, order):
        value = stop(state)[0]
        if order:
            q, tail = order[0], order[1:]
            buy = 1 + max(fixed(group, tail) for group in replies(state, q))
            if buy < value:
                return buy
        return value

    @cache
    def adaptive(state, left):
        best = (stop(state)[0], -1)  # stop before any tied purchase
        if n - len(left) < 3:
            for j, q in enumerate(left):
                rest = left[:j] + left[j+1:]
                buy = 1 + max(adaptive(group, rest)[0] for group in replies(state, q))
                best = min(best, (buy, q))
        return best

    def compare(state):
        # At n=3 this is the full order. Otherwise a fourth buy already
        # costs at least as much as stopping at the root. Count each prefix
        # once, including distinct positions carrying the same information.
        h = stop(state)[0]
        assert n == 3 or h <= 4
        histogram = Counter(fixed(state, p) for p in permutations(unread, 3))
        assert sum(histogram.values()) == perm(n, 3)
        value, first = adaptive(state, unread)
        assert value <= min(histogram) <= h
        return h, value, first, min(histogram), dict(sorted(histogram.items()))

    h, value, first, ordered, counts = compare(universe)
    abc = fixed(universe, (0, 1, 2))
    assert abc == ordered
    print(f"n={n} worlds={len(rows)} T={threshold} stop={h} adaptive={value} "
          f"first={'stop' if first == -1 else first} fixed={ordered} prefix_bills={counts}")

    if controls:
        # Evaluate the specified two-step policy, even when buying loses.
        bills = []
        for row, d in zip(rows, delta):
            edit = row[1 if row[0] == 0 else 2] == 1
            bills.append(2 + max(0, -d if edit else d))
        assert bills == [2] * 4
        assert first == (-1 if value == h else 0)
        by_size = Counter()
        for size in (1, 2, 3):
            for subset in combinations(universe, size):
                _, a, _, f, _ = compare(subset)
                assert a == f, (subset, a, f)
                by_size[size] += 1
        assert by_size == {1: 4, 2: 6, 3: 4}
        print(f"  proper subset ties by size={dict(by_size)}")
    return h, value, ordered


def main():
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    triples = ((0, 0, 1), (0, 1, 1), (1, 0, 0), (1, 0, 1))
    for m in range(1, 5):
        rows = tuple(row * (2 * m) for row in triples)
        result = solve(rows, 3 * m, controls=True)
        assert result == (m, min(m, 2), min(m, 3))

    restricted = ([(0, b, 6) for b in range(7)] + [(6, 0, c) for c in range(7)]
                  + [(a, 0, 0) for a in range(1, 6)])
    assert len(restricted) == 19
    assert solve(restricted, 9) == (3, 2, 3)
    assert solve(tuple(product(range(7), repeat=3)), 9) == (9, 3, 3)


if __name__ == "__main__":
    main()
