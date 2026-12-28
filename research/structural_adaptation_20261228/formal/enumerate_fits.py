"""Exact finite checks for Price.lean. A hinge is (site, signed a, signed b)."""

import sys
from itertools import combinations_with_replacement, groupby, product


def evaluate(net, n):
    """Evaluate actual ReLUs at all n+2 inputs, with zero initial line."""
    return tuple(
        sum((1 if a > 0 else -1) * max(0, (abs(a) + abs(b)) * (x-i-1) - abs(b))
            for i, a, b in net)
        for x in range(n + 2)
    )


def integrate(d):
    y = [0, 0]
    for value in d:
        y.append(value + 2*y[-1] - y[-2])
    return tuple(y)


def solve(d, c, g):
    """Store a backpointer per prefix. Take the gap only for a strict saving."""
    price = [0]
    paired = []
    for i, value in enumerate(d):
        best = price[i] + (c[i] if value else 0)
        use_gap = (i > 0 and d[i-1] * value > 0 and price[i-1] + g[i-1] < best)
        price.append(price[i-1] + g[i-1] if use_gap else best)
        paired.append(use_gap)
    net = []
    i = len(d) - 1
    while i >= 0:
        if paired[i]:
            net.append((i-1, d[i-1], d[i]))
            i -= 2
        else:
            if d[i]:
                net.append((i, d[i], 0))
            i -= 1
    return price[-1], tuple(reversed(net))


def exhaustive(d, c, g):
    """Enumerate all disjoint pair masks, pricing remaining sites separately."""
    for mask in range(1 << max(0, len(d)-1)):
        if mask & (mask << 1):
            continue
        edges = [i for i in range(len(d)-1) if mask & (1 << i)]
        if any(d[i] * d[i+1] <= 0 for i in edges):
            continue
        covered = mask | (mask << 1)
        rest = sum(c[i] for i, v in enumerate(d) if v and not covered & (1 << i))
        # Minimize mask second. The latest differing gap has the highest bit.
        yield rest + sum(g[i] for i in edges), mask


def cases(n):
    c = [1 + i % 3 for i in range(n)]
    yield "uniform", [1]*n, [1]*n
    yield "reuse_even", [i % 2 for i in range(n)], [1]*n
    yield "max", c, [max(a, b) for a, b in zip(c, c[1:])]
    yield "sum", c, [a + b for a, b in zip(c, c[1:])]


def check(rows):
    for name, _, _ in cases(0):
        wins = ties = count = 0
        for n in range(7):
            c, g = next((c, g) for key, c, g in cases(n) if key == name)
            for code, d in enumerate(product((-1, 0, 1), repeat=n)):
                count += 1
                price, net = solve(d, c, g)
                mask = sum(1 << i for i, _, b in net if b)
                assert (price, mask) == min(exhaustive(d, c, g)), (name, d)
                assert price == sum(g[i] if b else c[i] for i, _, b in net)
                assert evaluate(net, n) == integrate(d)
                grid = tuple((i, v, 0) for i, v in enumerate(d) if v)
                assert evaluate(grid, n) == integrate(d)
                baseline = sum(c[i] for i, _, _ in grid)
                expected = f"{name} {n} {code} {price} {baseline}"
                observed = next(rows).strip()
                assert observed == expected, (observed, expected, d)
                assert price <= baseline
                wins += price < baseline
                ties += price == baseline
                if name == "uniform":
                    assert price == sum((len(list(run))+1)//2 for v, run in groupby(d) if v)
                if name in ("reuse_even", "sum"):
                    assert net == grid
        assert count == sum(3**n for n in range(7)) == wins + ties
        assert ties and (wins > 0) == (name in ("uniform", "max"))
        print(f"{name}  cases {count}  strict savings {wins}  grid ties {ties}")


def outside():
    """Include the right boundary, where only a gap's first jump is observed."""
    units = [(i, s*u, s*v) for i, s, u, v in product(range(3), (1, -1), (1, 2), (1, 2))]
    witness = None
    tested = 0
    for k in range(3):
        for net in combinations_with_replacement(units, k):
            tested += 1
            y = evaluate(net, 3)
            d = tuple(z - 2*b + a for a, b, z in zip(y, y[1:], y[2:]))
            price, _ = solve(d, [3]*3, [1]*3)
            # Require genuine interior cancellation, independent of truncation.
            if (witness is None and k == 2 and price > k and d[1] == 0
                    and net[0][0] == 0 and net[1][0] == 1):
                witness = (net, y, d, price)
    assert witness is not None
    net, y, d, price = witness
    assert integrate(d) == y and price == min(exhaustive(d, [3]*3, [1]*3))[0]
    print(f"outside premise  multisets {tested}  gaps {net}")
    print(f"samples {y}  jumps {d}  paid {len(net)}  partition {price}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    check(sys.stdin)
    assert not sys.stdin.read()
    outside()
