"""Finite and extremal risk checks on the three physically possible threshold cells."""

from decimal import Decimal, localcontext
from itertools import combinations_with_replacement, product
import json
import math

import numpy as np
from scipy.special import expit, logit

GRID = np.array([-1.5, -1, -0.5, -0.25, -0.125, 0, 0.125, 0.25, 0.5, 1, 1.5])
LOW, HIGH = expit(-1.5), expit(1.5)
CELL = np.repeat([0, 1, 1, 2], 4)
MID = CELL == 1
X = CELL > 0
Z = CELL == 2
N = np.tile([0, 1], 8).astype(bool)
H = np.tile([0, 0, 1, 1], 4).astype(bool)
R = np.where(MID, HIGH, LOW)


def loss(b, r, d):
    z = logit(b) + d
    return np.logaddexp(0, z) - r * z


def worst(s, t):
    a, b = math.expm1(s), -math.expm1(-t)
    if a and b:
        m = np.clip(1 / b - 1 / (2 * a) - LOW / 2, LOW, HIGH)
    else:
        m = HIGH if a else LOW
    e = (m + LOW) / 2
    value = (s * HIGH - t * LOW - math.log1p(a * m) - math.log1p(-b * e)) / 2
    return float(value), float(m), float(e)


def per_leaf(b, r, groups):
    matrix = loss(b[:, None], r[:, None], GRID)
    totals = np.stack(
        [matrix[groups == j].sum(axis=0) for j in range(int(groups.max()) + 1)]
    )
    # Ties use smaller absolute offset, then smaller signed offset.
    choices = [
        min(range(len(GRID)), key=lambda k: (row[k], abs(GRID[k]), GRID[k]))
        for row in totals
    ]
    return totals, np.asarray(choices)


def sharp_grid_certificate():
    # Two explicit, attainable probability tables suffice for upper bounds on every other triple.
    with localcontext() as ctx:
        ctx.prec = 60
        one = Decimal(1)
        a = one / (one + Decimal("1.5").exp())
        h = one - a
        m = one / (one - (-one).exp()) - one / (2 * (Decimal(".5").exp() - one)) - a / 2
        v = (a + 2 * h) / 3
        banks = [((a + p) / 2, p, (a + p) / 2) for p in (m, v)]
        grid = [Decimal(str(float(d))) for d in GRID]
        tables = [
            [
                [n * (d * r - (one + b * (d.exp() - one)).ln()) for d in grid]
                for n, r, b in zip((16, 32, 16), (a, h, a), bank)
            ]
            for bank in banks
        ]
        ranked = []
        for ids in product(range(len(grid)), repeat=3):
            roof = min(sum(cell[k] for cell, k in zip(tab, ids)) for tab in tables)
            ranked.append((roof, tuple(grid[k] for k in ids)))
        ranked.sort(reverse=True)
        assert ranked[0][1] == (Decimal(-1), Decimal(".5"), Decimal(-1))
        assert ranked[0][0] > Decimal("5.72383469") and ranked[1][0] < Decimal("5.611")
        return len(ranked), float(ranked[1][0])


def checks():
    grid = GRID[GRID >= 0]
    signed = [(worst(s, t)[0], s, t) for s, t in product(grid, repeat=2)]
    bound, s, t = max(signed)
    assert (s, t) == (0.5, 1) and abs(bound * 64 - 5.7238346903647) < 1e-12
    for _, s0, t0 in signed:
        w, m, e = worst(s0, t0)
        d = np.where(MID, s0, -t0)
        for rate in (LOW, HIGH, m):
            b = np.where(MID, rate, (rate + LOW) / 2)
            gain = (loss(b, R, 0) - loss(b, R, d)).mean()
            assert gain >= w - 3e-15
            if rate == m:
                assert abs(gain - w) < 5e-16
    catalogue = np.stack(
        [np.full(len(R), p) for p in (LOW, HIGH)]
        + [np.where(a, HIGH, LOW) for a in (X, ~X, Z, ~Z, N, ~N)]
    )
    count = 0
    for i, j, k in combinations_with_replacement(range(len(catalogue)), 3):
        b = (catalogue[i] + catalogue[j] + catalogue[k]) / 3
        gain = (loss(b, R, 0) - loss(b, R, np.where(MID, s, -t))).mean()
        assert gain >= bound - 2e-15
        count += 1
    smooth = (
        0.40 * catalogue[2]
        + 0.25 * catalogue[5]
        + 0.20 * np.where(H, catalogue[6], catalogue[7])
        + 0.15 * np.where(H, HIGH, LOW)
    )
    vals, opts = per_leaf(smooth, R, CELL)
    minimum = vals.min(axis=1)
    rs = {}
    for label, ls, grouped in (("X", (1, 2), X), ("Z", (0, 1), Z)):
        v, _ = per_leaf(smooth, R, grouped)
        gap = v.min(axis=1).sum() - minimum.sum()
        pool = (vals[list(ls)] - minimum[list(ls), None]).sum(axis=0).min()
        assert abs(pool - gap) < 3e-15
        rs[label] = 64 * gap / len(R)
    assert min(rs.values()) > 0
    all_zero = 0.99 * catalogue[2] + 0.01 * 0.5
    vals, opts = per_leaf(all_zero, R, CELL)
    _, zopts = per_leaf(all_zero, R, Z)
    assert (GRID[opts] == [0, 0, -1.5]).all()
    np.testing.assert_array_equal(opts[CELL], zopts[Z.astype(int)])
    # Varying the issued bank preserves the exact pair/component forecast equality.
    for k in range(len(catalogue)):
        np.testing.assert_array_equal(
            loss(catalogue[k], R, GRID[opts][CELL]),
            loss(catalogue[k], R, GRID[zopts][Z.astype(int)]),
        )
    unlucky = 64 * (loss(R, R, 0) - loss(R, R, np.where(MID, 0.5, -1.0))).mean()
    assert unlucky < -2.45
    all_triples, alternate_upper = sharp_grid_certificate()
    return dict(
        all_grid_triples=all_triples,
        competing_triple_two_witness_upper_64=alternate_upper,
        coincident_nuisance_fixed_panel_gain_64=unlucky,
        robust_offset=[-t, s, -t],
        worst_case_bank_middle_and_edge=worst(s, t)[1:],
        worst_case_nats_64=64 * bound,
        signed_grid_templates=len(signed),
        exact_boundary_extreme_checks=len(signed) * 3,
        explicit_mixtures_checked=count,
        taylor_lower_bound_64=64 * (0.5 * (HIGH - LOW) / 4 - 0.5**2 / 8),
        changing_bank_pooled_loss_over_band_per64=rs,
        near_pure_rising_stump_offsets=GRID[opts].tolist(),
        near_pure_both_boundaries_gain_over_Z=0,
        full_grid_nonzero_improvement_over_bare_64=float(
            64 * np.mean(loss(all_zero, R, 0) - loss(all_zero, R, GRID[opts][CELL]))
        ),
    )


if __name__ == "__main__":
    print(json.dumps(checks(), indent=2, allow_nan=False))
