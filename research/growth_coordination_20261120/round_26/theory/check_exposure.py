"""Verify the primary loss envelope and the covariance/curvature decomposition."""

from fractions import Fraction
from itertools import product
import json
import math
import numpy as np
from scipy.special import expit, logit

A = 1 / 21
D = 1.5


def budget(q, g):
    return np.clip(g, (1 - A) * q, q + A * (1 - q))


def raw_endpoints(q, g):
    return np.stack((np.log1p(-g) - np.log1p(-q), np.log(g) - np.log(q)), axis=-1)


def parts(raw, label_weight, u, ua):
    """Realized or known-law gains for a seed's disagreement rows; return unnormalized terms."""
    if len(u) == 0:
        return np.zeros(3)

    def curvature(c):
        ci = c[:, None]
        return ((np.log1p(ci * np.expm1(raw)) - ci * raw) * label_weight).sum()

    dl = u - ua
    score = (raw * label_weight).sum(axis=1)
    mean_term = dl.mean() * score.sum()
    cov_term = ((dl - dl.mean()) * (score - score.mean())).sum()
    return np.asarray((mean_term, cov_term, curvature(u) - curvature(ua)))


def concentration_check():
    tested = 0
    for key in product((0.0, 0.02, 0.15, 0.4, 0.97), repeat=4):
        top = np.sort(np.asarray(key))[::-1][:3]
        M = top[0]
        m = top.mean()
        if not M:
            continue
        eps = -math.log1p(-A)
        cap = lambda w: -np.log1p(-w * top).mean()
        lower = min(1.0, -math.expm1(-eps / (m / M)) / M)
        upper = min(1.0, A / m)
        hourly = min(1.0, A / M)
        assert lower <= upper + 5e-15 and cap(lower) <= eps + 1e-14
        assert upper == 1 or cap(upper) >= eps - 1e-14
        if hourly < 1 and np.any(top < M):
            assert cap(hourly) < eps - 1e-13
        elif hourly < 1:
            assert abs(cap(hourly) - eps) < 1e-14
        total = float(top.sum())
        num = int(np.floor(total / M))
        rem = max(0.0, total - num * M)
        probe = 0.37
        tight_low = -np.log1p(-probe * M) - 2 * np.log1p(-probe * (total - M) / 2)
        tight_high = -num * np.log1p(-probe * M) - np.log1p(-probe * rem)
        assert tight_low - 1e-14 <= 3 * cap(probe) <= tight_high + 1e-14
        tested += 1
    return tested


def run():
    q = np.array([0.5, 0.25, 0.25, 0.25])
    g = expit(logit(q) + [1.5, 0.125, 0.125, 0.125])
    un = q + A * (g - q)
    pc = budget(q, g)
    u = (pc - q) / (g - q)
    wu = (un - q) / (g - q)
    l = raw_endpoints(q, g)

    def gains(y):
        weights = np.column_stack((1 - y, y))
        vs = [(weights * raw_endpoints(q, f)).sum() for f in (g, un, pc)]
        terms = parts(l, weights, u, wu)
        assert abs(vs[2] - vs[1] - terms.sum()) < 2e-14
        # Identity of the Jensen term with KL for an interior convex weight, both endpoints.
        for f, wt in ((un, wu), (pc, u)):
            interior = (wt > 0) & (wt < 1)
            c = wt[interior, None]
            raw = l[interior]
            h = raw_endpoints(q[interior], f[interior])
            v = c * np.exp(raw - h)
            kl = c * np.log(c / v) + (1 - c) * np.log((1 - c) / (1 - v))
            np.testing.assert_allclose(kl, h - c * raw, rtol=0, atol=3e-14)
        return vs, terms

    example, t = gains(np.array([1, 0, 0, 0]))
    assert example[0] > 0 and example[1] > 0 and example[2] < 0
    for y in product((0, 1), repeat=4):
        gains(np.asarray(y))
    gains(np.array([0.57, 0.31, 0.22, 0.66]))
    lower = -math.log1p(A)
    upper = D - math.log1p(A * math.expm1(D))
    witness = A / ((1 - A) * math.expm1(D))
    q = np.unique(
        np.r_[np.geomspace(1e-12, 0.5, 220), np.linspace(0.5, 0.999, 170), witness]
    )
    min_v, max_v = 1.0, 0.0
    for d in (0.125, 0.25, 0.5, 1, 1.5):
        g = expit(logit(q) + d)
        lp = raw_endpoints(q + A * (g - q), budget(q, g))
        min_v = min(min_v, lp.min())
        max_v = max(max_v, lp.max())
        assert min_v >= lower - 5e-14 and max_v < upper + 3e-14
    assert abs(min_v - lower) < 1e-14 and abs(max_v - upper) < 1e-10
    base = expit(-D)
    shifted = expit(logit(base) + np.array([0.125, 0.25, 0.5, 1.0, D]))
    gain = np.log(budget(base, shifted) / (base + A * (shifted - base)))
    assert np.argmax(gain) == 1 and abs(gain.max() - 0.182979562044) < 1e-12
    qwide = 1 - base
    swide = (expit(logit(qwide) + D) - qwide) / (1 - qwide)
    uniform_cap = -np.log1p(-A * swide)
    ulp = 2**-53
    edge = 1 - 4 * ulp
    alternative = 1 - 2 * ulp
    assert edge + A * (alternative - edge) == edge and math.log(alternative) > math.log(
        edge
    )

    def emitted(q, g):
        qf, gf = map(Fraction, (q, g))
        af = Fraction(1, 21)
        uniform = float(qf + af * (gf - qf))
        cap = qf + af * (1 - qf)
        case = float(min(gf, cap))
        if Fraction(case) > cap:
            case = math.nextafter(case, q)
        return uniform, case

    qedge = 1 - 21 * ulp
    gedge = 1 - 19 * ulp
    uu, cc = emitted(qedge, gedge)
    assert uu == qedge and cc == 1 - 20 * ulp
    bad = math.log((1 - cc) / (1 - uu))
    assert bad < lower and abs(bad + math.log1p(0.05)) < 2e-16
    tiny = math.ulp(0.0)
    uu, cc = emitted(tiny, 4 * tiny)
    assert uu == tiny and cc == 4 * tiny and math.log(cc / uu) > upper
    return dict(
        emitted_adverse_precision_witness=bad,
        emitted_favorable_precision_witness=math.log(cc / uu),
        exact_common_tie_and_concentration_checks=concentration_check(),
        controlled_primary_supremum=gain.max(),
        controlled_uniform_excess_supremum=uniform_cap,
        four_row_bank_gains_raw_uniform_case=example,
        primary_mean_exposure_covariance_curvature=t.tolist(),
        primary_lower=lower,
        primary_supremum_unrestricted=math.log(1 / A),
        primary_supremum_native=upper,
        observed_native_extrema=[min_v, max_v],
        native_uniform_excess_supremum=-math.log1p(-A * (1 - math.exp(-D))),
    )


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
