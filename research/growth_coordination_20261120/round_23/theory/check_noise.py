"""Finite conditional noise check, sharing a single binary A outcome across all hybrid visits."""

from itertools import product
from math import fsum, isclose, log, prod

from check_orders import ALL, HALF, T, TAPES, choices, endpoint_ratios, horizon, literal_switches


def logit(p):
    return log(p / (1 - p))


def coefficients(case):
    worlds = [choices(case, k) for k in range(ALL + 1)]
    c = []
    for s in range(T):
        k = max(0, s - 2)
        prefix = (1 << k) - 1
        u, g, h, j = [logit(worlds[key][s]) for key in (0, ALL, prefix, ALL ^ prefix)]
        c.append((2 * h - u - g, g + u - 2 * j))
    return worlds, c


def main():
    rates = (0.55, 0.66, 0.77, 0.49, 0.63, 0.71, 0.74)
    for kind in TAPES:
        worlds, c = coefficients(kind)
        observed = []
        for y in product((0, 1), repeat=T):
            mat = literal_switches(endpoint_ratios(worlds, y))
            q = tuple(later - near for near, later in map(horizon, mat))
            w = prod(r if a else 1 - r for a, r in zip(y, rates))
            observed.append((y, q, w))
        means = [fsum(w * q[j] for _, q, w in observed) for j in (0, 1)]
        covariance = []
        for i, j in [(0, 0), (1, 1), (0, 1)]:
            direct = fsum(w * (q[i] - means[i]) * (q[j] - means[j]) for _, q, w in observed)
            reduced = fsum(r * (1 - r) * a[i] * a[j] for r, a in zip(rates, c))
            assert isclose(direct, reduced, abs_tol=1e-13)
            covariance.append(reduced)
        for y, q, w in observed:
            assert all(
                abs(q[j] - means[j] - fsum((a - r) * wgt[j] for a, r, wgt in zip(y, rates, c)))
                < 1e-13
                for j in (0, 1)
            )
        print(
            kind,
            "G and U means / variances / covariance",
            *(f"{v:.7f}" for v in (*means, *covariance)),
        )
    assert logit(HALF) == 0
    print(
        "All 128 fresh label sequences per machine match the four-function residual and covariance."
    )


if __name__ == "__main__":
    main()
