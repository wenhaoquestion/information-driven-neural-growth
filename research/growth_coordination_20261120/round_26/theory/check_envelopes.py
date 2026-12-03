"""R26 finite envelope checks, using rational Bernoulli masses and products.

Run with python3 -B check_envelopes.py. No datasets, dependencies, or file output.
"""

import itertools
import math
from fractions import Fraction as F


RETENTION = F(20, 21)
ALLOWANCE = 1 - RETENTION
ONE = F(1)


def mass(p, y):
    return p if y else 1 - p


def issued(q, g, weight):
    return (1 - weight) * q + weight * g


def severity(q, g):
    return (g - q) / (1 - q) if g >= q else (q - g) / q


def capped(q, g):
    return min(max(g, RETENTION * q), 1 - RETENTION * (1 - q))


def check_one_row():
    grid = tuple(map(F, ("1/9", "1/4", "1/2", "3/4", "8/9")))
    tests = 0
    for q, g in itertools.product(grid, repeat=2):
        s = severity(q, g)
        p = capped(q, g)
        u = min(ONE, ALLOWANCE / s) if s else ONE
        assert p == issued(q, g, u)
        assert ALLOWANCE <= u <= 1
        for w in (F(0), ALLOWANCE, F(1, 3), u, (1 + u) / 2, ONE):
            endpoint = issued(q, g, w)
            ratio = min(mass(endpoint, y) / mass(q, y) for y in (0, 1))
            assert ratio == 1 - w * s
            assert (ratio >= RETENTION) == (w <= u)
            tests += 1
    for excess in (F(1, 1000), F(1, 10**12)):
        w = ALLOWANCE + excess
        s = (1 + ALLOWANCE / w) / 2
        q = F(1, 2)
        g = q + s * (1 - q)
        assert q < g < 1 and mass(issued(q, g, w), 0) / mass(q, 0) < RETENTION
    return tests


def top_product(scores, k, w):
    return math.prod(1 - w * s for s in sorted(scores, reverse=True)[:k])


def bracket(scores, k):
    if top_product(scores, k, ONE) >= RETENTION**k:
        return ONE, ONE
    lo, hi = F(0), ONE
    for _ in range(72):
        mid = (lo + hi) / 2
        if top_product(scores, k, mid) >= RETENTION**k:
            lo = mid
        else:
            hi = mid
    assert top_product(scores, k, lo) >= RETENTION**k > top_product(scores, k, hi)
    assert hi - lo == F(1, 2**72)
    return lo, hi


def check_joint_completions():
    panel = ((F(1, 2), F(19, 20)), (F(1, 2), F(1, 8)),
             (F(1, 5), F(4, 5)), (F(3, 4), F(21, 40)), (F(2, 3), F(2, 3)))
    n = len(panel)
    scores = [severity(q, g) for q, g in panel]
    assert scores == list(map(F, ("9/10", "3/4", "3/4", "3/10", "0")))
    roots = [bracket(scores, k) for k in range(1, n + 1)]
    assert all(roots[k][1] < roots[k + 1][0] for k in range(n - 1))
    assert bracket([F(0)] * n, 3) == (ONE, ONE)
    assert bracket([ALLOWANCE] * n, 3) == (ONE, ONE)

    checks = 0
    labels = list(itertools.product((0, 1), repeat=n))
    for w in (F(0), ALLOWANCE, roots[1][0], ONE):
        # Enumerate the actual label likelihood ratio for each panel completion.
        ratios = [[mass(issued(q, g, w), y) / mass(q, y)
                   for (q, g), y in zip(panel, ys)] for ys in labels]
        adverse = [int(g < q) for q, g in panel]
        for m in range(1, n + 1):
            at_size = []
            for subset in itertools.combinations(range(n), m):
                products = [math.prod(row[i] for i in subset) for row in ratios]
                lower = min(products)
                upper = max(products)
                at_size.append(lower)
                assert lower == math.prod(1 - w * scores[i] for i in subset)
                assert upper == math.prod(max(row[i] for row in ratios) for i in subset)
                ties = {ys for ys, product in zip(labels, products) if product == lower}
                expected_ties = {ys for ys in labels if all(
                    w * scores[i] == 0 or ys[i] == adverse[i] for i in subset)}
                assert ties == expected_ties
                checks += len(products)
            assert min(at_size) == top_product(scores, m, w)
    print("Five-row feasible root lower endpoints by exact subset size:",
          [round(float(lo), 12) for lo, _ in roots])
    return checks


def check_size_only():
    n = 30
    k = n // 10
    # Prices concentrated in one row exhaust Ke on even a one-row audit.
    scores = [F(3, 4)] + [F(0)] * (n - 1)
    w = (1 - RETENTION**k) / scores[0]
    assert 0 < w < 1 and top_product(scores, k, w) == RETENTION**k
    for m in range(1, k + 1):
        assert top_product(scores, m, w) == RETENTION**k
    # At homogeneous prices the largest sets attain me.
    scores = [F(3, 4)] * n
    w = ALLOWANCE / scores[0]
    for m in range(k, n + 1):
        assert top_product(scores, m, w) == RETENTION**m
    # The two issues together have at least the sum of their separate K values.
    # Selecting one costly hour on the first plus five on the second exceeds 6e.
    assert RETENTION**k * RETENTION**5 < RETENTION**6


def check_float_endpoints():
    step = 2.0**-53
    q, g = 1 - 11 * step, 1 - step
    exact_cap = capped(F(q), F(g))
    rounded = float(exact_cap)
    assert F(q) < exact_cap < F(rounded)
    ratio = (1 - F(rounded)) / (1 - F(q))
    assert ratio == F(10, 11) < RETENTION
    assert math.nextafter(rounded, q) == q
    q2 = 1 - 12 * step
    rounded_uniform = float(issued(F(q2), F(g), ALLOWANCE))
    assert (1 - F(rounded_uniform)) / (1 - F(q2)) == F(11, 12) < RETENTION
    tiny = 1e-300
    assert (0.5 - tiny) / 0.5 == 1.0
    assert math.isfinite(math.log(0.5) - math.log(tiny))
    print("Nearest-float casewise adverse excess:", math.log(11 / 10))
    print("Nearest-float uniform adverse excess:", math.log(12 / 11))


def check_shared_price():
    # Lift p on A using exactly the original bank's P(B=1 | A).
    q, p = F(3, 7), F(2, 3)
    cond = (F(1, 4), F(5, 6))
    lo = min(mass(p, a) / mass(q, a) for a in (0, 1))
    hi = max(mass(p, a) / mass(q, a) for a in (0, 1))
    for b in (0, 1):
        joint_p = [mass(p, a) * mass(cond[a], b) for a in (0, 1)]
        joint_q = [mass(q, a) * mass(cond[a], b) for a in (0, 1)]
        assert all(joint_p[a] / joint_q[a] == mass(p, a) / mass(q, a) for a in (0, 1))
        assert lo < sum(joint_p) / sum(joint_q) < hi
    q, g = F(1, 2), F(3, 4)
    p = capped(q, g)
    assert p == F(11, 21)
    assert 4 * p * (1 - p) == F(440, 441)
    print("Casewise expected excess when q is true:", math.log(441 / 440) / 2)


if __name__ == "__main__":
    print("Single-row rational weight checks:", check_one_row())
    print("Exact subset/outcome product checks:", check_joint_completions())
    check_size_only()
    check_float_endpoints()
    check_shared_price()
