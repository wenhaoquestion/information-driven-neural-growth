"""Domain enumeration and fixed-table checks. Inputs are only the two registered feature grammars."""

from collections import Counter, defaultdict
from itertools import combinations, product
from math import exp, expm1, fsum, log, log1p, perm

GRID = (0, -0.125, 0.125, -0.25, 0.25, -0.5, 0.5, -1, 1, -1.5, 1.5)


def calendar():
    return [
        tuple(int(h >= k) for k in range(1, 24)) + tuple(int(d == j) for j in range(3))
        for h, d in product(range(24), range(3))
    ]


def synthetic():
    return [(x, z, *u) for x, z in ((0, 0), (1, 0), (1, 1)) for u in product(range(2), repeat=10)]


def cells(domain, axes):
    return bytes(sum(row[j] << (len(axes) - 1 - i) for i, j in enumerate(axes)) for row in domain)


def normalize(code):
    """A partition key invariant to cell names, retaining alignment of all domain points."""
    order = dict.fromkeys(code)
    renaming = bytes.maketrans(bytes(order), bytes(range(len(order))))
    return code.translate(renaming)


def coarsenings(r):
    # Restricted growth strings enumerate groupings of the r original cells exactly once.
    for group in product(range(r), repeat=r):
        if tuple(dict.fromkeys(group)) == tuple(range(max(group) + 1)):
            yield bytes(group)


def union_functions(keys):
    patterns = set()
    for raw in keys:
        r = len(set(raw))
        for mapping in coarsenings(r):
            patterns.add(raw.translate(bytes.maketrans(bytes(range(r)), mapping)))
    by_size = Counter(len(set(k)) for k in patterns)
    return by_size, sum(count * perm(len(GRID), r) for r, count in by_size.items())


def catalogue(domain):
    width = len(domain[0])
    entries = {a: cells(domain, a) for k in (0, 1, 2) for a in combinations(range(width), k)}
    return entries


def enumerate_domain(title, domain):
    entries = catalogue(domain)
    assert len(domain) == len(set(domain))
    sizes = Counter(len(set(raw)) for axes, raw in entries.items() if len(axes) == 2)
    original = {a: code for a, code in entries.items() if len(a) < 2 or len(set(code)) == 4}
    aware = {a: code for a, code in entries.items() if len(a) < 2 or len(set(code)) >= 3}
    by_size_and_alias = {}
    for mode, active in (("original", original), ("aware", aware)):
        aliases = defaultdict(list)
        for axes, code in active.items():
            aliases[normalize(code)].append(axes)
        patterns, count = union_functions(aliases)
        by_size_and_alias[mode] = dict(patterns=patterns, functions=count, partitions=len(aliases))
        print(
            title,
            mode,
            "raw topologies, distinct, fibre patterns, functions",
            len(active),
            len(aliases),
            sorted(patterns.items()),
            count,
        )
        duplicates = [group for group in aliases.values() if len(group) > 1]
        if title == "calendar" and mode == "aware":
            assert duplicates == [[(23, 24), (23, 25), (24, 25)]]
        else:
            assert not duplicates
    print(title, "pair projection sizes", dict(sorted(sizes.items())))
    band_ids = [
        a for a in aware if len(a) == 2 and (a[-1] < 23 if title == "calendar" else a == (0, 1))
    ]
    band_keys = {normalize(aware[a]) for a in band_ids}
    _, band_functions = union_functions(band_keys)
    assert (len(band_keys), band_functions) == ((253, 280841) if title == "calendar" else (1, 1331))
    print(title, "restricted band partitions and functions", len(band_keys), band_functions)
    conditional = defaultdict(set)
    for j in range(len(domain[0])):
        kind = (
            ("hour" if j < 23 else "day")
            if title == "calendar"
            else ("threshold" if j < 2 else "independent")
        )
        pair = []
        for active in (original, aware):
            keys = {normalize(v) for a, v in active.items() if j in a}
            _, functions = union_functions(keys)
            pair.append(functions)
        conditional[kind].add(tuple(pair))
    print(title, "feature already admitted, original/aware function counts", dict(conditional))
    if title == "calendar":
        assert sizes == {3: 256, 4: 69}
        assert [v["functions"] for v in by_size_and_alias.values()] == [997161, 1276451]
        assert conditional == {"hour": {(43681, 70301)}, "day": {(334081, 335291)}}
        for j in range(26):
            legal = {a: c for a, c in aware.items() if len(a) == 2 and j in a}
            assert len(legal) == 25
            assert len({normalize(c) for c in legal.values()}) == (25 if j < 23 else 24)
            assert sum(a in original for a in legal) == (3 if j < 23 else 23)
    else:
        assert sizes == {3: 1, 4: 65}
        assert [v["functions"] for v in by_size_and_alias.values()] == [937981, 939081]
        assert conditional == {"threshold": {(145321, 146531)}, "independent": {(159841, 159841)}}
        for j in range(12):
            legal = {a: c for a, c in aware.items() if len(a) == 2 and j in a}
            assert len(legal) == len({normalize(c) for c in legal.values()}) == 11
            assert sum(a in original for a in legal) == (10 if j in (0, 1) else 11)
    return by_size_and_alias


def stable(z):
    return max(0, z) + log1p(exp(-abs(z)))


def row_loss(b, offset, k, n):
    eta = log(b) - log1p(-b) + offset
    return n * stable(eta) - k * eta


def fit(domain, axes, busy, n, base):
    raw = cells(domain, axes)
    chosen = {}
    optimum = []
    for k in sorted(set(raw)):
        take = [i for i, x in enumerate(raw) if x == k]
        score = {d: fsum(row_loss(base[i], d, busy[i], n[i]) for i in take) + d * d / 2 for d in GRID}
        d = min(GRID, key=lambda d: (score[d], abs(d), d))
        chosen[k] = d
        optimum.append(score[d])
    return [chosen[k] for k in raw], fsum(optimum)


def alias_tests():
    # Three indicator bits are mutually exclusive and exhaustive on the training domain.
    days = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    axes = [a for n in (0, 1, 2) for a in combinations(range(3), n)]
    ff = {a: fit(days, a, [55, 9, 22], [64] * 3, [0.5] * 3) for a in axes}
    pairs = axes[-3:]
    assert all(ff[a] == ff[pairs[0]] for a in pairs)
    ranked = min(axes[1:], key=lambda a: (ff[a][1], len(set(cells(days, a))), a))
    assert ranked == (0, 1) and ff[ranked][1] + 2 < min(ff[(j,)][1] for j in range(3))
    assert ff[ranked][0] == [1.5, -1.5, -0.5]
    assert min(a for a in pairs if 2 in a) == (0, 2)
    # Four heterogeneous original bases and released count triples; no head is run.
    panels = [(0.5, (14, 3, 3)), (0.6, (13, 2, 3)), (0.4, (14, 3, 2)), (0.55, (13, 3, 3))]

    def loss(d):
        return fsum(row_loss(base, off, k, 16) for base, yy in panels for off, k in zip(d, yy))

    v = {a: loss(d) for a, (d, obj) in ff.items()}
    i = loss([0, 0, 0])
    p = v[ranked]
    print(
        "day-alias historical objectives (global, three stumps, pair)",
        [round(ff[a][1], 6) for a in axes[:5]],
    )
    print(
        "day-alias forward gains over I, refit, weekday/Saturday/Sunday",
        [round(val - p, 6) for val in (i, v[()], v[(0,)], v[(1,)], v[(2,)])],
    )
    assert i - p > log(20) and v[()] - p > log(10)
    passed = [a for a in pairs if all(v[(j,)] - p >= log(10) for j in a)]
    assert passed == [(1, 2)]
    # The new all-zero category uses an already reached pair cell for every pair.
    full = days + [(0, 0, 0)]
    assert all(len(set(cells(full, a))) == 3 for a in pairs)
    assert len({normalize(cells(full, a)) for a in pairs}) == 3
    for a, expected in [((0, 1), -0.5), ((1, 2), 1.5)]:
        lookup = dict(zip(cells(days, a), ff[a][0]))
        off = lookup[cells(full, a)[-1]]
        assert off == expected
        print("new 000 row at common b=.7, pair,offset,prob", a, off, 0.7 / (0.7 + 0.3 * exp(-off)))
    # Different known bank bases with identical y counts change the fitted offsets.
    f1 = fit(days, (), [32] * 3, [64] * 3, [0.5] * 3)
    f2 = fit(days, (), [32] * 3, [64] * 3, [0.75] * 3)
    assert f1[0] == [0] * 3 and f2[0] == [-1] * 3
    return


def domain_membership(public, controlled):
    # Every two-coordinate projection accepts the all-zero day encoding.
    adj = catalogue(public)
    pairsets = {a: set(v) for a, v in adj.items() if len(a) == 2}
    count = 0
    for h in range(24):
        row = tuple(int(h >= k) for k in range(1, 24)) + (0, 0, 0)
        assert row not in public and all(cells([row], a)[0] in s for a, s in pairsets.items())
        count += 1
    assert count == 24
    # The two encodings agree in 00/11 and have different possible middle cells.
    above = {(0, 0), (1, 0), (1, 1)}
    below = {(0, 0), (0, 1), (1, 1)}
    assert above - below == {(1, 0)} and below - above == {(0, 1)}
    assert above & below == {(0, 0), (1, 1)}
    assert len(controlled) == 3 * 2**10
    assert {x for x in product((0, 1), repeat=12) if not x[1] or x[0]} == set(controlled)
    q = 1e-4
    n = 256
    quiet = exp(n * log1p(-q))
    print("rare possible fourth cell, n=256, epsilon=.0001, no witness", round(quiet, 9))
    assert quiet > 0.974 and -expm1(n * log1p(-q)) < 0.026


if __name__ == "__main__":
    public, controlled = calendar(), synthetic()
    for title, domain in (("calendar", public), ("synthetic", controlled)):
        enumerate_domain(title, domain)
    alias_tests()
    domain_membership(public, controlled)
