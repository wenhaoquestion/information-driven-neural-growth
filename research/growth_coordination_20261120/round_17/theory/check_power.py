"""Expected information and two-boundary first passage for a frozen ABC correction."""

from itertools import product
from math import ceil, floor, log

import numpy as np
from scipy.signal import fftconvolve


BARRIER = log(10)


def row_law(truth, nominee):
    e, h, u, w = np.array(list(product((-1.0, 1.0), repeat=4))).T
    x = 0.4 * e + 0.65 * h + u
    p = 1 / (1 + np.exp(-x - truth * w))
    normalizer = np.logaddexp(0.0, x) - np.logaddexp(0.0, x + nominee * w)
    gains = np.r_[normalizer + nominee * w, normalizer]
    masses = np.r_[p, 1 - p] / 16
    assert abs(masses.sum() - 1) < 1e-14
    return gains, masses


def panel_lattice(scores, masses, grid, n):
    integer = np.rint(grid * scores).astype(int)
    error = np.max(abs(integer / grid - scores)) + 1e-14
    positive = {i: masses[integer == i].sum() for i in np.unique(integer)}
    low, high = min(positive), max(positive)
    dist = np.ones(1)
    for _ in range(n):
        following = np.zeros(len(dist) + high - low)
        for value, prob in positive.items():
            start = value - low
            following[start : start + len(dist)] += prob * dist
        dist = following
    assert abs(dist.sum() - 1) < 2e-13
    return low * n, dist, error * n


def absorbed(panel_low, panel, grid, margin, horizon):
    """Process cumulative rounded gains, shifted by k*margin at release k."""
    survivor = np.ones(1)
    origin = 0
    upper = lower = 0.0
    tails = [np.r_[0.0, np.cumsum(panel)], np.r_[np.cumsum(panel[::-1])[::-1], 0.0]]
    releases = 0.0
    for k in range(1, horizon + 1):
        releases += survivor.sum()
        hi = ceil(grid * (BARRIER - k * margin))
        lo = floor(grid * (-BARRIER - k * margin))
        prior = origin + np.arange(len(survivor))
        upper += survivor @ tails[1][np.clip(hi - prior - panel_low, 0, len(panel))]
        lower += survivor @ tails[0][np.clip(lo - prior - panel_low + 1, 0, len(panel))]
        # Only panel increments capable of ending strictly between barriers
        # contribute to future evidence. Exterior masses were already absorbed.
        left = max(0, lo + 1 - prior[-1] - panel_low)
        right = min(len(panel), hi - prior[0] - panel_low)
        if left >= right:
            survivor = np.zeros(hi - lo - 1)
        else:
            conv_low = origin + panel_low + left
            conv = fftconvolve(survivor, panel[left:right])
            keep = np.arange(lo + 1, hi) - conv_low
            mask = (keep >= 0) & (keep < len(conv))
            survivor = np.zeros(hi - lo - 1)
            survivor[mask] = np.maximum(0.0, conv[keep[mask]])
        origin = lo + 1
        assert abs(upper + lower + survivor.sum() - 1) < 2e-10
    return np.array([upper, lower, survivor.sum(), releases])


def bounds(truth, nominee, n, horizon, grid):
    gains, masses = row_law(truth, nominee)
    offset, panel, e = panel_lattice(gains, masses, grid, n)
    low = absorbed(offset, panel, grid, -e, horizon)
    high = absorbed(offset, panel, grid, e, horizon)
    # Upper crossing increases and lower crossing decreases with increments.
    # The two shifted processes need not bound the unshifted stopping time.
    return n * (masses @ gains), low, high, absorbed(offset, panel, grid, 0.0, horizon)


def finite_test():
    # Brute-force 3 releases with one random outcome per release. The test
    # includes a large positive and negative gain and a true undecided path.
    x = np.array((-1.70, 0.89, 1.352))
    mass = np.array((0.45, 0.20, 0.35))
    ref = np.zeros(3)
    for path in product(range(len(x)), repeat=3):
        cumulative = 0.0
        for i in path:
            cumulative += x[i]
            if abs(cumulative) >= BARRIER:
                ref[int(cumulative < 0)] += np.prod(mass[list(path)])
                break
        else:
            ref[2] += np.prod(mass[list(path)])
    low, panel, delta = panel_lattice(x, mass, 256, 1)
    a = absorbed(low, panel, 256, -delta, 3)
    b = absorbed(low, panel, 256, delta, 3)
    assert a[0] - 1e-12 <= ref[0] <= b[0] + 1e-12
    assert b[1] - 1e-12 <= ref[1] <= a[1] + 1e-12
    np.testing.assert_allclose(absorbed(low, panel, 256, 0.0, 3)[:3], ref, rtol=0.0, atol=1e-12)


if __name__ == "__main__":
    finite_test()
    print(
        "truth nominee H  E gain/64   upper bracket   lower bracket    timeout and releases (rounded lattice)"
    )
    for truth, nominee in (
        (0.0, -0.25),
        (-0.25, -0.125),
        (-0.25, -0.25),
        (-0.25, -0.5),
        (-0.625, -0.5),
        (-0.625, -0.625),
        (-1.0, -1.0),
    ):
        for horizon in (1, 8):
            mean, lo, hi, point = bounds(truth, nominee, 64, horizon, 8192)
            assert lo[0] <= hi[0] + 1e-10 and hi[1] <= lo[1] + 1e-10
            print(
                f"{truth:6.3f} {nominee:6.3f} {horizon} {mean:+.6f} "
                f"{lo[0]:.6f} {hi[0]:.6f} {hi[1]:.6f} {lo[1]:.6f} "
                f"{point[2]:.6f} {point[3]:.5f}"
            )
