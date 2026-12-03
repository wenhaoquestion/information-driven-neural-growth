"""Independent certificates for a Bernoulli allocation under the largest-K risk constraint.

For any nonnegative lambda and prices h_i <= lambda with sum(h_i) <= K*lambda,
sum(h_i*x_i) <= lambda*K*e on the entire feasible polytope. With marginal utility
v_i at the issued c_i, the remaining possible gain is at most
lambda*K*e + sum((v_i-h_i)*d_i - v_i*c_i), for 0 <= h_i <= v_i.
Choose h greedily in decreasing d_i, then bound each term by directed decimal intervals.
"""

from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
import math

import numpy as np

CAP = Fraction(21, 20)
ONE = Fraction(1)
EPS = math.log1p(0.05)


@lru_cache(maxsize=32768)
def fraction(x):
    return Fraction.from_float(float(x))


@lru_cache(maxsize=32768)
def log_interval(r):
    """Enclose log(r) for an exact rational r >= 1 with correctly rounded operations."""
    assert r >= 1
    if r == 1:
        return Decimal(0), Decimal(0)
    with localcontext() as ctx:
        ctx.prec = 78
        middle = Decimal(r.numerator) / Decimal(r.denominator)
        return max(
            Decimal(0), middle.next_minus().ln().next_minus()
        ), middle.next_plus().ln().next_plus()


def product_interval(n, r):
    assert n >= 0
    if not n or r == 1:
        return Decimal(0), Decimal(0)
    z = Decimal(n.numerator) / Decimal(n.denominator)
    a, b = log_interval(r)
    return max(Decimal(0), (z.next_minus() * a).next_minus()), (
        z.next_plus() * b
    ).next_plus()


def risk_case(x, y, p):
    q, g, p = fraction(x), fraction(y), fraction(p)
    assert 0 < min(q, g) <= p <= max(q, g) < 1
    a, b, h = (1 - q, 1 - g, 1 - p) if g > q else (q, g, p)
    return a / b, a / h, (h - b) / (1 - h)


def certify(q, g, p, k, *, multipliers=()):
    if not len(q) or len(q) != len(g) or len(q) != len(p) or not 1 <= k <= len(q):
        raise ValueError("Expect a nonempty panel and K in 1..N")
    cells = Counter(zip(q, g, p, strict=True))
    terms = sorted(
        ((n, *risk_case(x, y, z)) for (x, y, z), n in cells.items()),
        key=lambda z: z[1],
        reverse=True,
    )
    # Rates d_i, c_i are logarithms. A monotone exact rational suffices to rank.
    ratios = sorted(((c, n) for n, _, c, _ in terms), reverse=True)
    remaining = k
    product = Fraction(1)
    for r, n in ratios:
        used = min(remaining, n)
        product *= r**used
        remaining -= used
        if not remaining:
            break
    assert product <= CAP**k, "Emitted top-K budget exceeded"
    if all(c == r for n, r, c, w in terms):
        return dict(
            gap_upper=0.0,
            topk=float(log_interval(product)[1]),
            lambda_independent=0.0,
            unique_groups=len(terms),
        )
    vec = np.array(
        [[float(n), float(log_interval(r)[1]), float(w)] for n, r, c, w in terms]
    )
    count, d, w = vec.T

    def dual_for(lam):
        # The remaining budget buys capped tangent prices first on the largest d.
        residual = k * lam
        total = k * EPS * lam
        for num, di, vi in zip(count, d, w):
            m = min(residual, num * min(vi, lam))
            residual = max(0.0, residual - m)
            total += (num * vi - m) * di
        return total

    maximum = max(max(w), math.fsum(count * w) / k)
    left = 0.0
    right = math.log1p(maximum)
    # Minimize the convex dual in lambda. Log coordinates retain resolution across rate scales.
    for _ in range(112):
        x = (2 * left + right) / 3
        y = (left + 2 * right) / 3
        if dual_for(math.expm1(x)) <= dual_for(math.expm1(y)):
            right = y
        else:
            left = x
    candidates = {
        0.0,
        maximum,
        min(maximum, float(np.sum(count * w)) / k),
        *(math.expm1(z) for z in (left, right, (left + right) / 2)),
    }
    candidates.update(
        z for z in multipliers if z is not None and math.isfinite(z) and z >= 0
    )
    ranked = sorted(candidates, key=dual_for)
    with localcontext() as ctx:
        ctx.prec = 78

        def rigorous(lam):
            z = fraction(lam)
            remaining = k * z
            upper = product_interval(k * z, CAP)[1]
            for n, r, c, v in terms:
                price = min(remaining, n * min(v, z))
                remaining -= price
                upper = (upper + product_interval(n * v - price, r)[1]).next_plus()
                upper = (upper - product_interval(n * v, c)[0]).next_plus()
            assert upper >= 0
            return upper

        certified, lam = min((rigorous(lam), lam) for lam in ranked[:3])
        gap = float(certified)
        if Decimal.from_float(gap) < certified:
            gap = math.nextafter(gap, math.inf)
    return dict(
        gap_upper=gap,
        topk=float(log_interval(product)[1]),
        lambda_independent=float(lam),
        unique_groups=len(terms),
    )


def literal_solver(q, g, k):
    """Small-fixture solver with one linear inequality for every named K-subset."""
    from scipy.optimize import Bounds, LinearConstraint, minimize

    q = np.asarray(q)
    g = np.asarray(g)
    a = np.where(g > q, 1 - q, q)
    b = np.where(g > q, 1 - g, g)
    upper = np.log(a / b)
    matrix = np.asarray(
        [
            [float(i in group) for i in range(len(q))]
            for group in combinations(range(len(q)), k)
        ]
    )

    def value(c):
        actual = a * np.exp(-c)
        return -np.sum(b * np.log(actual) + (1 - b) * np.log1p(-actual))

    def gradient(c):
        actual = a * np.exp(-c)
        return (b - actual) / (1 - actual)

    start = np.minimum(upper, 0.5 * EPS)
    optimum = minimize(
        value,
        start,
        jac=gradient,
        method="SLSQP",
        bounds=Bounds(np.zeros(len(q)), upper),
        constraints=LinearConstraint(matrix, -np.inf, k * EPS),
        options={"ftol": 1e-14, "maxiter": 350},
    )
    assert optimum.success, optimum.message
    c = np.maximum(0, np.minimum(upper, optimum.x))
    c *= (
        min(1.0, (1 - 5e-13) * k * EPS / sum(sorted(c, reverse=True)[:k]))
        if np.any(c)
        else 1.0
    )
    adverse = a * np.exp(-c)
    sol = np.clip(
        np.where(g > q, 1 - adverse, adverse), np.minimum(q, g), np.maximum(q, g)
    )
    return sol


def fixtures():
    panels = [
        (
            "near_uniform",
            [0.35, 0.35, 0.35, 0.35, 0.35, 0.35],
            [0.58, 0.57, 0.59, 0.58, 0.57, 0.57],
            2,
        ),
        ("rare_correction", [0.35] * 6, [0.94, 0.38, 0.38, 0.38, 0.38, 0.35], 2),
        (
            "opposite_moves",
            [0.12, 0.66, 0.42, 0.71, 0.55, 0.31],
            [0.87, 0.22, 0.42, 0.59, 0.52, 0.81],
            2,
        ),
        ("neutral_and_small", [0.01, 0.5, 0.9, 0.33], [0.01, 0.501, 0.899, 0.33], 2),
        ("endpoints", [2**-23, 0.9997, 0.2, 0.6], [2**-20, 0.9981, 0.24, 0.5], 1),
    ]
    diagnostics = {}
    for name, q, g, k in panels:
        q = np.array(q)
        g = np.array(g)
        sol = literal_solver(q, g, k)
        proof = certify(q, g, sol, k)
        assert proof["gap_upper"] < 1e-6, (name, proof)
        baseline = certify(q, g, q, k)

        def loss(p):
            return float(np.sum(-g * np.log(p) - (1 - g) * np.log1p(-p)))

        gain = loss(q) - loss(sol)
        assert -1e-14 <= gain <= baseline["gap_upper"] + 1e-12
        diagnostics[name] = dict(
            n=len(q), k=k, gain=gain, certified_remaining_gain=proof["gap_upper"]
        )
    for invalid in (0, 7):
        try:
            certify(q, g, q, invalid)
        except ValueError:
            continue
        raise AssertionError("Accepted invalid K")
    q = np.full(6, 0.35)
    g = np.array([0.94, 0.38, 0.38, 0.38, 0.38, 0.35])
    truth = np.full(6, 0.2)
    sol = literal_solver(q, g, 2)
    assert np.sum(-truth * np.log(sol) - (1 - truth) * np.log1p(-sol)) > np.sum(
        -truth * np.log(q) - (1 - truth) * np.log1p(-q)
    )
    try:
        certify(q, g, g, 2)
    except AssertionError:
        pass
    else:
        raise AssertionError("Accepted over-budget uncapped growth")
    return diagnostics
