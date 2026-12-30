"""Exact row-wise replay. No Lean imports, generated constants or policy oracles."""

from fractions import Fraction


def matrix(d):
    """Build complete rows in lexicographic (i,j,b) order."""
    n = 1 << d
    m = 2*n
    threshold = d + n*d + n*n*m
    rows = []
    for i in range(n):
        for j in range(n):
            address = bytearray()
            for a in (i, *(j if u == i else 0 for u in range(n))):
                for k in range(d):
                    bit = (a >> k) & 1
                    address.extend((bit, 1-bit))
            for b in (0, 1):
                row = address.copy()
                row.extend(b"\0\1" * (i*n*m))
                for v in range(n):
                    if v == j:
                        row.extend(bytes([b, b]) * m)
                    else:
                        pos = j - int(v < j)
                        for tag in range(m):
                            bit = (tag >> pos) & 1
                            row.extend((bit, 1-bit))
                row.extend(b"\0\1" * ((n-i-1)*n*m))
                assert len(row) == 2*threshold
                assert sum(row) == threshold + (2*b-1)*m
                rows.append(bytes(row))
    assert len(set(rows)) == 2*n*n
    columns = set(map(bytes, zip(*rows)))
    assert len(columns) == 2*threshold
    assert all(set(c) == {0, 1} for c in columns)
    return rows, threshold


def probe(d, pair):
    n = 1 << d
    return 2*d*(1+n) + 4*n*pair


def decode(bits):
    return sum(b << k for k, b in enumerate(bits))


def plan(d, groups, skip):
    """Freeze the entire menu and the map from decoded prefixes to entries."""
    n = 1 << d
    groups = tuple(tuple(group) for group in groups)
    menu = tuple(tuple(probe(d, p) for p in group) for group in groups)
    lookup = {p: a for a, group in enumerate(groups) for p in group}
    assert len(set(map(frozenset, menu))) == len(menu)
    assert all(groups) and sum(map(len, groups)) == len(lookup) == n*n

    def play(ask, finish):
        i = decode(ask(range(0, 2*d, 2)))
        r = skip[i]
        prefix = decode(ask(2*d*(1+i) + 2*k for k in range(r, d)))
        return any(finish(lookup[n*i + (prefix << r)]))

    return menu, play


def cyclic(d, g, start):
    count = 1 << (2*d)
    order = [(start+p) % count for p in range(count)]
    return plan(d, (order[a:a+g] for a in range(0, count, g)), [0] * (1 << d))


def prefixes(d, skip):
    n = 1 << d
    groups = (range(n*i+j, n*i+j+(1 << r))
              for i, r in enumerate(skip) for j in range(0, n, 1 << r))
    return plan(d, groups, skip)


def scan(d):
    n = 1 << d

    def play(ask, finish):
        i = decode(ask(range(0, 2*d, 2)))
        return any(ask(probe(d, n*i+j) for j in range(n)))

    return (), play


class Overlap(ValueError):
    pass


def bill(row, delta, policy):
    menu, play = policy
    seen = set()
    sizes = []
    finished = False

    def buy(indices):
        qs = tuple(indices)
        assert all(0 <= q < len(row) for q in qs)
        if len(qs) != len(set(qs)) or not seen.isdisjoint(qs):
            raise Overlap
        sizes.append(len(qs))
        seen.update(qs)
        # Charge and materialize every reply before the terminal OR.
        return tuple(row[q] for q in qs)

    def ask(indices):
        assert not finished and len(sizes) < 2
        return buy(indices)

    def finish(a):
        nonlocal finished
        assert not finished and len(sizes) == 2 and 0 <= a < len(menu)
        finished = True
        return buy(menu[a])

    edit = play(ask, finish)
    return sum(sizes) + max(0, -delta if edit else delta)


def check(d):
    n = 1 << d
    count = n*n
    rows, threshold = matrix(d)
    delta = [sum(row) - threshold for row in rows]
    print(f"d={d} rows={len(rows)} columns={2*threshold} margin={2*n}")

    def run(name, plans, k, expected):
        plans = tuple(plans)
        assert all(len(menu) == k for menu, play in plans)
        totals = [0] * len(rows)
        for seed, policy in enumerate(plans):
            for h, row in enumerate(rows):
                cost = bill(row, delta[h], policy)
                assert cost == expected(seed, h//2, h % 2), (name, seed, h, cost)
                totals[h] += cost
        low, high = (Fraction(f(totals), len(plans)) for f in (min, max))
        assert all(count*high + k*u*u >= count*2*u for u in range(n//2+1))
        print(f"  {name} seeds={len(plans)} K={k} min={low} worst={high}")
        return low, high

    guess = [((), lambda ask, finish: False), ((), lambda ask, finish: True)]
    assert run("guess", guess, 0, lambda s, p, b: 2*n*(s != b)) == (n, n)
    run("scan", [scan(d)], 0, lambda s, p, b: d+n)
    for g in sorted({1, 2, 3, 4, d}):
        k = (count+g-1)//g
        _, worst = run(f"group-{g}", [cyclic(d, g, 0)], k,
                       lambda s, p, b: 2*d + min(g, count - (p//g)*g))
        assert worst == 2*d+g
        if d == 4 and g == 4:
            assert (k, worst) == (64, 12)
    for r in (0, 1, 2):
        run(f"skip-{r}", [prefixes(d, [r]*n)], count >> r,
            lambda s, p, b: 2*d-r+(1 << r))
    run("shift-3", [cyclic(d, 3, s) for s in (0, 1)], (count+2)//3,
        lambda s, p, b: 2*d + (1 if p == (s-1) % count else 3))

    def invalid(ask, finish):
        ask([0])
        ask([2])
        return any(finish(0))

    try:
        bill(rows[0], delta[0], (((0, probe(d, 0)),), invalid))
    except Overlap:
        print("  rejected overlapping entry")
    else:
        raise AssertionError("overlapping entry was accepted")

    if d == 4:
        policies = [prefixes(d, [2 if (i-s) % n < 6 else 3 for i in range(n)])
                    for s in range(n)]
        both = run("rotate-blocks", policies, 44,
                   lambda s, p, b: 10 if (p//n-s) % n < 6 else 13)
        assert both == (Fraction(95, 8),) * 2
        u = 8
        floor = 2*u - Fraction(15*u*u, count)
        assert floor == Fraction(49, 4) > 3*d
        print(f"  certificate K<=15 u={u} lower={floor} target={3*d}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without optimization to enable assertions")
    for dim in (3, 4):
        check(dim)
