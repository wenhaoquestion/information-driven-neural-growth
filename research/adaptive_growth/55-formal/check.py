"""Exact checks from expanded binary matrices. Run with Python 3.10+."""

from fractions import Fraction
from functools import cache
from itertools import permutations, product
from math import factorial


def matrix(d, m):
    n = 1 << d
    assert d >= 3 and 1 <= m <= 2*n
    rows = []
    for i, b in product(range(n), (0, 1)):
        row = bytearray()
        for k in range(d):
            x = (i >> k) & 1
            row.extend((x, 1-x))
        for j in range(n):
            if i == j:
                row.extend([b] * (2*m))
            else:
                # Zero-based position of i in the list with j removed.
                pos = i - int(j < i)
                for t in range(m):
                    x = (t >> pos) & 1
                    row.extend((x, 1-x))
        rows.append(bytes(row))
    return rows


def regret(delta, edit):
    return max(0, -delta if edit else delta)


def check_matrix(rows, d, m):
    n = 1 << d
    width = 2*d + 2*n*m
    assert len(rows) == len(set(rows)) == 2*n
    assert all(len(row) == width for row in rows)
    columns = set(map(bytes, zip(*rows)))
    assert len(columns) == width
    assert all(set(col) == {0, 1} for col in columns)
    for i in range(n):
        x, y = rows[2*i:2*i+2]
        diff = [k for k, (a, b) in enumerate(zip(x, y)) if a != b]
        start = 2*d + 2*m*i
        assert diff == list(range(start, start + 2*m))
    threshold = d + n*m
    delta = [sum(row) - threshold for row in rows]
    assert delta == [-m, m] * n
    return delta


def policies(rows, delta, d, reps):
    # Decode from observations only. Each fixed prefix is completed by appending
    # the unused columns in increasing order. None is reached.
    n = len(reps)
    prefix = tuple(range(0, 2*d, 2))
    assert len(set(prefix + reps)) == d + n
    adaptive, fixed, cyclic, guess = [], [], [], []
    for row, diff in zip(rows, delta):
        i = sum(row[k] << bit for bit, k in enumerate(prefix))
        adaptive.append(d + 1 + regret(diff, row[reps[i]]))
        costs = []
        for start in range(n):
            for step, q in enumerate(reps[start:] + reps[:start], 1):
                reply = row[q]
                if q == reps[i]:
                    costs.append(d + step + regret(diff, reply))
                    break
        assert len(costs) == n
        fixed.append(costs[0])
        cyclic.append(Fraction(sum(costs), n))
        guess.append(Fraction(regret(diff, 0) + regret(diff, 1), 2))
    assert all(len(set(v)) == 1 for v in (adaptive, cyclic, guess))
    return tuple(max(v) for v in (adaptive, fixed, cyclic, guess))


def first_hit_relaxation(rows, delta, reps):
    # Give the address away after commitment. Delete all but the first hit
    # per target and retain the order of those hits. Within an address pair,
    # the retained measurements have identical partitions for all tag choices.
    n = len(reps)
    cost = {}
    for i in range(n):
        x, y = rows[2*i:2*i+2]
        u, v = delta[2*i:2*i+2]
        stop = min(regret(u, a) + regret(v, a) for a in (0, 1))
        paid = 0
        for rank in range(1, n+1):
            # Back up one more step before the separating query. The first
            # iteration is the hit, after which each row can act perfectly.
            paid = min(stop, 2 + paid)
            cost[i, rank] = paid
        assert [j for j, q in enumerate(reps) if x[q] != y[q]] == [i]
    totals = {}
    for order in permutations(range(n)):
        bill = sum(cost[i, r] for r, i in enumerate(order, 1))
        totals[bill] = totals.get(bill, 0) + 1
    assert sum(totals.values()) == factorial(n)
    assert len(totals) == 1
    return sum(totals.values()), Fraction(min(totals), 2*n)


def adaptive_average(rows, delta):
    # Minimize the sum of bills under equal row weights. At a history every
    # previously read column is constant. Constant tests cost 1 and add no
    # information, so the surviving rows alone suffice as the state.
    masks = [sum(x << i for i, x in enumerate(col)) for col in zip(*rows)]
    keep = [regret(z, 0) for z in delta]
    edit = [regret(z, 1) for z in delta]

    @cache
    def solve(state):
        ids = [i for i in range(len(rows)) if (state >> i) & 1]
        best = min(sum(cost[i] for i in ids) for cost in (keep, edit))
        if best > len(ids):
            for col in masks:
                hit = state & col
                if hit != 0 and hit != state:
                    paid = len(ids) + solve(hit) + solve(state ^ hit)
                    if paid < best:
                        best = paid
        return best

    value = solve((1 << len(rows)) - 1)
    return Fraction(value, len(rows))


def check(d, m):
    n = 1 << d
    rows = matrix(d, m)
    delta = check_matrix(rows, d, m)
    reps = tuple(2*d + 2*m*j for j in range(n))
    a, f, mix, fair = policies(rows, delta, d, reps)
    low = Fraction(n+1, 2)
    assert (a, f, mix, fair) == (d+1, d+n, d+low, Fraction(m, 2))
    print(f"d={d} M={m} rows={2*n} columns={len(rows[0])} T={d+n*m} "
          f"sums={sum(rows[0])},{sum(rows[1])}")
    print(f"  query policies adaptive={a} ordered={f} cyclic={mix} fair_guess={fair}")
    if m == 2*n:
        assert 0 < a < low <= mix < f
        print(f"  fixed_lower={low} ratio_lower={low/a}")
        if d == 3:
            count, relaxed = first_hit_relaxation(rows, delta, reps)
            avg = adaptive_average(rows, delta)
            assert relaxed == low and 0 < avg <= a
            print(f"  relaxed_orders={count} uniform_fixed_relaxed={relaxed} "
                  f"uniform_adaptive={avg}")
    else:
        # A common initial action costs M across the pair, and buying costs
        # at least 2 across it. This holds separately for each private seed.
        lower = min(Fraction(m, 2), 1)
        assert lower == fair == adaptive_average(rows, delta)
        print(f"  both_optimal={fair}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for depth in range(3, 7):
        check(depth, 2 << depth)
    for margin in (1, 2):
        check(3, margin)
