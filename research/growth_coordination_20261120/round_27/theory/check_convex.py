"""Exact local geometric tests and an independent small-panel nonlinear program.

Run with the repository's .venv/bin/python -B. Reads no archive, writes no file.
"""

from decimal import Decimal, localcontext
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
import math

import numpy as np
from scipy.optimize import minimize


H = Q(20, 21)


def adverse(q, g):
    # On a neutral row choose label one. Its segment is fixed.
    return (1 - q, 1 - g) if g > q else (q, g)


def casewise(q, g):
    a, b = adverse(q, g)
    x = max(b, H * a)
    return x, (x - b) / (1 - x)


def determinant(matrix):
    (a, b, c), (d, e, f), (g, h, i) = matrix
    return a * (e * i - f * h) + b * (f * g - d * i) + c * (d * h - e * g)


@lru_cache(maxsize=None)
def three_dimensional_vertices(inequalities):
    """Enumerate vertices of {z: Az<=rhs} by exact Cramer's rule."""
    vertices = set()
    for chosen in combinations(inequalities, 3):
        matrix = [row for row, rhs in chosen]
        rhs = [value for row, value in chosen]
        det = determinant(matrix)
        if not det:
            continue
        point = []
        for axis in range(3):
            replaced = [list(row) for row in matrix]
            for n in range(3):
                replaced[n][axis] = rhs[n]
            point.append(Q(determinant(replaced), det))
        if all(sum(v * z for v, z in zip(row, point)) <= bound
               for row, bound in inequalities):
            vertices.add(tuple(point))
    assert vertices
    return vertices


def independent_local_gain(panel, k):
    # Enumerate every size-k subset condition and both box directions. This
    # direct test uses no prices, multipliers, or choice of improving direction.
    inequalities = []
    retention = []
    slopes = []
    for i, (q, g) in enumerate(panel):
        a, b = adverse(q, g)
        x, v = casewise(q, g)
        slopes.append(v)
        retention.append(x / a)
        for sign, at_end in ((1, x == b), (-1, x == a)):
            row = tuple(sign * int(i == j) for j in range(3))
            inequalities.append((row, 0 if at_end else 1))
    for group in combinations(range(3), k):
        retained = math.prod(retention[i] for i in group)
        assert retained >= H**k
        if retained == H**k:
            inequalities.append((tuple(int(i in group) for i in range(3)), 0))
    vertices = three_dimensional_vertices(tuple(inequalities))
    return max(sum(v * z for v, z in zip(slopes, point)) for point in vertices)


def pair_for_slope(v):
    q = Q(1, 2)
    x = H * q
    b = x - v * (1 - x)
    assert 0 < b <= x
    return q, 1 - b


def check_local_geometry():
    choices = [(Q(1, 2), Q(1, 2)), (Q(1, 2), Q(51, 100))]
    choices += [pair_for_slope(v) for v in (0, Q(1, 8), Q(1, 4), Q(1, 2))]
    counts = {True: 0, False: 0}
    for panels in product(choices, repeat=3):
        # Alternate original move signs. Both directions use their adverse mass.
        panel = (panels[0], tuple(1 - v for v in panels[1]), panels[2])
        slopes = [casewise(q, g)[1] for q, g in panel]
        for k in (1, 2, 3):
            certified = k * max(slopes) <= sum(slopes)
            assert (independent_local_gain(panel, k) == 0) == certified
            counts[certified] += 1
    return counts


def solve_probabilities(panel, k):
    """Minimize cross entropy in adverse probabilities under every K-product."""
    ab = [adverse(q, g) for q, g in panel]
    active = [i for i, (a, b) in enumerate(ab) if a > b]
    if not active:
        return 0.
    a = np.array([float(ab[i][0]) for i in active])
    b = np.array([float(ab[i][1]) for i in active])
    x0 = np.array([float(casewise(*panel[i])[0]) for i in active])
    # Build the full intended-hour collection, retaining neutral factors as one.
    membership = np.array([[i in group for i in active]
                           for group in combinations(range(len(panel)), k)], dtype=bool)
    threshold = float(H**k)

    def loss(x):
        return -np.sum(b * np.log(x) + (1 - b) * np.log1p(-x))

    def gradient(x):
        return (x - b) / (x * (1 - x))

    def products(x):
        return np.where(membership, x / a, 1.).prod(axis=1)

    def jacobian(x):
        return membership * products(x)[:, None] / x

    con = dict(type="ineq", fun=lambda x: products(x) - threshold, jac=jacobian)
    result = minimize(loss, a, method="SLSQP", jac=gradient,
                      bounds=list(zip(b, a)), constraints=[con],
                      options=dict(ftol=2e-13, maxiter=250))
    assert result.success, result.message
    assert min(products(result.x)) >= threshold - 5e-12
    return loss(x0) - loss(result.x)


def check_direct_program():
    neutral = (Q(3, 7), Q(3, 7))
    exact_e = pair_for_slope(0)
    strong = pair_for_slope(Q(2, 5))
    mild = pair_for_slope(Q(1, 19))
    panels = [
        ("raw feasible with one row beyond e", (pair_for_slope(Q(1, 100)), neutral, neutral), 3),
        ("hourly", (strong, mild, neutral, exact_e), 1),
        ("fewer positive slopes than k at tight budget", (strong, exact_e, exact_e, neutral), 3),
        ("tied prices, unequal slopes, certified", (strong, strong, mild, exact_e, neutral), 2),
        ("tied prices, unequal slopes, uncertified", (strong, mild, mild, exact_e, neutral), 2),
        ("full issue, equal slopes", (strong, strong, strong), 3),
        ("full issue, unequal slopes", (strong, mild, mild), 3),
        ("opposing moves", (strong, tuple(1 - v for v in mild), neutral, mild), 2),
    ]
    out = {}
    for name, panel, k in panels:
        slopes = [casewise(q, g)[1] for q, g in panel]
        certified = k * max(slopes) <= sum(slopes)
        gap = solve_probabilities(panel, k)
        if certified:
            assert abs(gap) < 1e-10
        else:
            assert gap > 1e-6
        out[name] = gap
    return out


def check_non_casewise_kkt():
    # Specify genuine non-casewise optima, their fractional selector weights,
    # and their scalar prices. Recover b from the chosen slope at each row.
    z = Q(49, 50)
    examples = [
        # One large cost, three threshold ties (one at its upper box), one
        # small full move. Only two fractional weights split the remaining unit.
        (2, (H**2 / z, z, z, z, Q(99, 100)),
         (1, Q(1, 4), Q(3, 4), 0, 0), (Q(1, 10), Q(1, 40), Q(3, 40), 0, 0)),
        # The threshold is zero. The lower boxes hold back two real moves;
        # one neutral row also shares the K-selector mass.
        (3, (H**3, 1, 1, 1), (1, Q(2, 5), Q(3, 5), 1),
         (Q(1, 10), Q(1, 25), Q(1, 50), 0)),
    ]
    errors = []
    for k, ratios, selector, slopes in examples:
        a = Q(1, 2)
        price = Q(1, 10)
        threshold = sorted(ratios)[k - 1]
        assert sum(selector) == k and math.prod(sorted(ratios)[:k]) == H**k
        panel = []
        known_gain = 0.
        for retained, w, v in zip(ratios, selector, slopes):
            x = a * retained
            b = x - v * (1 - x)
            assert 0 < b <= x <= a
            assert 0 <= w <= 1
            assert (retained >= threshold or w == 1) and (retained <= threshold or w == 0)
            if a != b:
                if x == a:
                    assert v <= price * w
                elif x == b:
                    assert v >= price * w
                else:
                    assert v == price * w
            panel.append((a, 1 - b))
            case_x, _ = casewise(*panel[-1])
            known_gain += float(b) * math.log(float(x / case_x))
            known_gain += float(1 - b) * math.log(float((1 - x) / (1 - case_x)))
        error = abs(solve_probabilities(panel, k) - known_gain)
        assert error < 2e-11 and known_gain > 1e-6
        errors.append(float(error))
    return errors


def decimal_value(v):
    return Decimal(v.numerator) / Decimal(v.denominator)


def check_small_margins():
    eta = Q(1, 10**20)
    slopes = [Q(1, 4), Q(1, 8), Q(1, 8) - eta]
    panel = tuple(pair_for_slope(v) for v in slopes)
    assert 2 * max(slopes) - sum(slopes) == eta
    assert independent_local_gain(panel, 2) > 0
    assert sum(map(float, slopes)) == 2 * max(map(float, slopes))
    with localcontext() as ctx:
        ctx.prec = 90
        delta = decimal_value(eta) / 6
        gain = Decimal(0)
        for i, (q, g) in enumerate(panel):
            a, b = map(decimal_value, adverse(q, g))
            old = decimal_value(H) * a
            new = old * ((-delta) if i == 0 else delta).exp()
            gain += b * (new / old).ln() + (1 - b) * ((1 - new) / (1 - old)).ln()
        assert gain >= decimal_value(eta)**2 / 12
        return float(gain)


def check_representability():
    u = Q(1, 2**53)
    q, g = 1 - 11 * u, 1 - 6 * u
    _, v = casewise(q, g)
    assert 2 * v == sum([v, v] + [Q(0)] * 18)
    real_cap = 1 - H * (1 - q)
    assert q < real_cap < q + u and Q(float(real_cap)) == q + u
    assert (1 - q - u) / (1 - q) == Q(10, 11)
    assert H**2 < Q(10, 11) < H    # one moved row, the second remains at q
    assert Q(math.nextafter(float(q), 1.)) == q + u
    with localcontext() as ctx:
        ctx.prec = 90
        b = decimal_value(1 - g)
        a = decimal_value(1 - q)
        gain = b * decimal_value(Q(10, 11)).ln()
        gain += (1 - b) * (decimal_value(q + u) / decimal_value(q)).ln()
        real_adverse = decimal_value(H) * a
        continuous_gap = 2 * (b * (real_adverse / a).ln()
                              + (1 - b) * ((1 - real_adverse) / (1 - a)).ln())
        assert 0 < gain <= continuous_gap
        return float(gain), float(continuous_gap)


if __name__ == "__main__":
    print("Three-row exact tangent polytope, casewise optimal:", check_local_geometry())
    for name, gap in check_direct_program().items():
        print(f"Direct adverse-probability optimization, {name}: {gap:.12g}")
    print("Two non-casewise exact KKT examples, direct solver errors:", check_non_casewise_kkt())
    print("Gain for a 1e-20 certificate violation:", check_small_margins())
    print("Binary64 alternative gain and continuous gap:", check_representability())
