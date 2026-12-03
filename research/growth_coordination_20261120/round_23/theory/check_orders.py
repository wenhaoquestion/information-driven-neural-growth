"""Exact discrete identities for every switch subset and every binary target on tiny tapes."""

from fractions import Fraction
from itertools import permutations, product
from math import fsum, isclose, log

T = 7
ALL = (1 << T) - 1
HALF, THREE_QUARTERS = Fraction(1, 2), Fraction(3, 4)
TAPES = ("interaction", "same_endpoints", "one_change")


def choices(case, interventions):
    """The first policy-dependent decision is carried in the fitted state until issue four."""
    p = HALF
    memory = False
    path = []
    for j in range(T):
        guard = bool(interventions & (1 << j))
        if j == 0:
            memory = guard
            if case == "one_change":
                p = THREE_QUARTERS if guard else HALF
        if j == 3 and case != "one_change":
            higher = (memory and guard) if case == "interaction" else (memory != guard)
            p = THREE_QUARTERS if higher else HALF
        path.append(p)
    return path


def endpoint_ratios(paths, outcomes):
    def mass(p, y):
        return p if y else 1 - p

    return [
        [mass(p, y) / mass(q, y) for p, q, y in zip(path, paths[0], outcomes)] for path in paths
    ]


def submasks(mask):
    candidate = mask
    while candidate:
        yield candidate
        candidate = (candidate - 1) & mask


def literal_switches(x):
    # x[S,s] is the probability of the realized observation relative to all U.
    # Multiplication performs exact addition of log-gain terms.
    g, u = [], []
    for j in range(T):
        before = (1 << j) - 1
        after = before | (1 << j)
        g.append([v / w for v, w in zip(x[after], x[before])])
        u.append([v / w for v, w in zip(x[ALL ^ before], x[ALL ^ after])])
    return g, u


def prod(values):
    value = Fraction(1)
    for a in values:
        value *= a
    return value


def check_groups(x, matrices):
    for s in range(T):
        for h in (1, 3, T):
            old = (1 << max(0, s + 1 - h)) - 1
            recent = ((1 << (s + 1)) - 1) ^ old
            all_through = old | recent
            g, u = matrices
            gn, un = (prod(m[t][s] for t in range(T) if recent & (1 << t)) for m in (g, u))
            gl, ul = (prod(m[t][s] for t in range(T) if old & (1 << t)) for m in (g, u))
            assert gn == x[all_through][s] / x[old][s] and gl == x[old][s]
            assert un == x[recent][s] and ul == x[all_through][s] / x[recent][s]
            assert gl * gn == un * ul == x[ALL][s]
            assert gn / un == x[ALL][s] / (x[old][s] * x[recent][s])


def check_dividends(paths, outcomes):
    x = endpoint_ratios(paths, outcomes)
    g, u = literal_switches(x)
    for s in range(T):
        # Multiplicative Mobius recursion. Divide out all strict-subset factors.
        factors = {0: Fraction(1)}
        for mask in range(1, ALL + 1):
            factors[mask] = x[mask][s] / prod(factors[b] for b in submasks(mask) if b != mask)
            if mask >> (s + 1):
                assert factors[mask] == 1
        for t in range(T):
            assert g[t][s] == prod(v for m, v in factors.items() if m.bit_length() == t + 1)
            assert u[t][s] == prod(v for m, v in factors.items() if m and (m & -m) == 1 << t)


def horizon(matrix, h=3):
    return tuple(
        log(
            prod(
                value
                for t, row in enumerate(matrix)
                for s, value in enumerate(row)
                if s >= t and (s - t < h) == near
            )
        )
        for near in (True, False)
    )


def two_orders_leave_other_histories_open():
    # All three choices are necessary to realize one benefit at the last target.
    value = [Fraction(mask == 7) for mask in range(8)]
    all_orders = []
    for perm in permutations(range(3)):
        seen = 0
        shares = [Fraction(0)] * 3
        for t in perm:
            following = seen | (1 << t)
            shares[t] = value[following] - value[seen]
            seen = following
        all_orders.append(shares)
    assert all_orders[0][1] == all_orders[-1][1] == 0
    assert [sum(row[t] for row in all_orders) / 6 for t in range(3)] == [Fraction(1, 3)] * 3
    # Two prefix chains cannot inspect a pure middle-time intervention in isolation.
    for m in range(1, 9):
        all_bits = (1 << m) - 1
        prefixes = {(1 << t) - 1 for t in range(m + 1)}
        covered = prefixes | {all_bits ^ prefix for prefix in prefixes}
        assert len(covered) == 2 * m
        if m >= 3:
            assert 2 not in covered
    print(
        "Three necessary gates, chronological shares",
        all_orders[0],
        "reverse",
        all_orders[-1],
        "all-order mean per gate",
        Fraction(1, 3),
    )


def main():
    two_orders_leave_other_histories_open()
    for case in TAPES:
        paths = [choices(case, s) for s in range(ALL + 1)]
        # Future choices have no effect on any original issue before they are available.
        for s in range(T):
            assert all(
                path[s] == paths[k & ((1 << (s + 1)) - 1)][s] for k, path in enumerate(paths)
            )
        check_dividends(paths, [0] * T)
        check_dividends(paths, [1] * T)
        theta = [Fraction(3, 4)] * T
        expected = [[0.0, 0.0], [0.0, 0.0]]
        for outcomes in product((0, 1), repeat=T):
            x = endpoint_ratios(paths, outcomes)
            matrices = literal_switches(x)
            check_groups(x, matrices)
            mass = prod(p if y else 1 - p for y, p in zip(outcomes, theta))
            for order, m in enumerate(matrices):
                assert all(m[t][s] == 1 for t in range(T) for s in range(t))
                for s in range(T):
                    assert prod(m[t][s] for t in range(T)) == x[ALL][s]
                n, l = horizon(m)
                expected[order][0] += float(mass) * n
                expected[order][1] += float(mass) * l
        rows = [1] * T if case != "one_change" else [1] * 3 + [0] * 4
        x = endpoint_ratios(paths, rows)
        g, u = literal_switches(x)
        gn, gl = horizon(g)
        un, ul = horizon(u)
        assert isclose(gn + gl, un + ul, abs_tol=2e-14)
        endpoint = fsum(
            float(p) * log(float(a / b)) + float(1 - p) * log(float((1 - a) / (1 - b)))
            for a, b, p in zip(paths[ALL], paths[0], theta)
        )
        assert all(isclose(sum(pair), endpoint, abs_tol=3e-14) for pair in expected)
        print(
            case,
            "observed near/later on G then U prefixes",
            *(f"{v:.8f}" for v in (gn, gl, un, ul)),
        )
        print("expected near/later", *(f"{v:.8f}" for a in expected for v in a))
        if case == "interaction":
            assert gl < gn and ul > un and gn > 0
        if case == "same_endpoints":
            assert paths[ALL] == paths[0] and gn < 0 and gl > 0 and un > 0 and ul < 0
        if case == "one_change":
            assert gn > 0 and gn + gl < 0 and isclose(gn, un)
    print(
        "Exact factors verified for 3 machines, 128 issue-rule subsets and 128 binary target sequences each."
    )


if __name__ == "__main__":
    main()
