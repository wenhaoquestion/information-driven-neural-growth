"""Finite selection-channel checks. Uses prescribed laws and no deployment or seed."""

import argparse
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction as F
from math import comb, exp, fsum, isclose, log
from pathlib import Path
import sys

GRID = (-1.5, -1.0, -0.5, -0.25, -0.125, 0.0, 0.125, 0.25, 0.5, 1.0, 1.5)
STATES = ((0, 0), (1, 0), (0, 1), (1, 1))
HIDDEN = (F(1, 8), F(1, 8), F(7, 8), F(7, 8))
OBSERVED = (F(1, 8), F(7, 8), F(1, 8), F(7, 8))


def model(b):
    s = 1 / (1 + exp(-b))
    return (0.25, 0.5 * s, 0.5 * (1 - s), 0.25)


def north(p):
    return p[0] + p[2], p[1] + p[3]


def channel(p, reveal):
    """Four complete masses followed by N=0, N=1 singleton masses."""
    visible = tuple(w * r for w, r in zip(p, reveal, strict=True))
    withheld = tuple(w - v for w, v in zip(p, visible, strict=True))
    return (*visible, *north(withheld))


def naive(p):
    return (*p, *north(p))


def gain(weights, proposal, incumbent):
    return fsum(w * log(a / b) for w, a, b in zip(weights, proposal, incumbent, strict=True))


def reversals():
    a = tuple(map(F, (".3", ".3", ".2", ".2")))
    b = tuple(map(F, (".15", ".15", ".35", ".35")))
    other_kernel = (F(1, 4), F(1, 4), F(1, 2), F(1, 2))
    observed = tuple(F(n, 80) for n in (3, 3, 14, 14, 23, 23))
    p, q = model(0.5), model(-0.5)
    for name, truth, kernel, target in (("A", a, HIDDEN, 0.05), ("B", b, other_kernel, -0.10)):
        assert channel(truth, kernel) == observed
        assert tuple(w / r for w, r in zip(observed[:4], kernel, strict=True)) == truth
        assert isclose(gain(truth, p, q), target)
        assert isclose(gain(observed, naive(p), naive(q)), -11 / 160)
        print(
            name,
            "full, ignored-kernel, correct-channel gains",
            gain(truth, p, q),
            gain(observed, naive(p), naive(q)),
            gain(observed, channel(p, kernel), channel(q, kernel)),
        )
    # A third, ignorable mechanism leads to the same observed law.
    common_rate = F(17, 40)
    mar = tuple(v / common_rate for v in observed[:4])
    assert channel(mar, (common_rate,) * 4) == observed
    print("same record, constant reveal chance:", mar, "full gain", gain(mar, p, q))
    # Full-rank C makes unknown positive south-specific reveal rates recoverable.
    truth = tuple(map(F, (".4", ".1", ".1", ".4")))
    c00, c10, c01, c11, m0, m1 = channel(truth, HIDDEN)
    n0, n1 = c00 + c01 + m0, c10 + c11 + m1
    det = c00 * c11 - c01 * c10
    x0, x1 = (n0 * c11 - n1 * c01) / det, (c00 * n1 - c10 * n0) / det
    assert (1 / x0, 1 / x1) == (F(1, 8), F(7, 8))
    print("full-rank example: determinant and recovered reveal probabilities", det, 1 / x0, 1 / x1)


def objective():
    p, q = model(0), model(-1)
    observed = channel(p, HIDDEN)
    winner = max(GRID, key=lambda b: gain(observed, naive(model(b)), naive(p)))
    assert winner == -1
    print(
        "hidden-south: true root vs grid winner",
        winner,
        "full, naive, corrected, naive factor mean",
        gain(p, q, p),
        gain(observed, naive(q), naive(p)),
        gain(observed, channel(q, HIDDEN), observed),
        fsum(w * a / b for w, a, b in zip(observed, naive(q), naive(p), strict=True)),
    )
    mar = channel(p, OBSERVED)
    alternative = model(1)
    raw = gain(mar, naive(alternative), naive(p))
    correct = gain(mar, channel(alternative, OBSERVED), mar)
    assert isclose(raw, correct) and raw < 0
    print(
        "observed-north: +1 vs true zero, complete-only, naive observed, corrected, full",
        gain(mar[:4], alternative, p),
        raw,
        correct,
        gain(p, alternative, p),
    )


def first_look(n=64):
    """Exact integer multinomial mass. Independently bound roundoff in cutoff decisions."""
    # Categories: complete N-only, complete S-only, lone N=0, lone N=1, complete concordance.
    # log ratios use real grid offsets, evaluated to 60 digits before converting to float.
    with localcontext() as ctx:
        ctx.prec = 60
        one = Decimal(1)
        q = (one / 4, one / (2 * (1 + one.exp())), one * one.exp() / (2 * (1 + one.exp())), one / 4)
        p = (one / 4,) * 4
        k = tuple(Decimal(x.numerator) / x.denominator for x in HIDDEN)

        def logs(a, b):
            return tuple((a[i] / b[i]).ln() for i in (1, 2, 4, 5))

        raw = logs(naive(q), naive(p))
        weighted = logs(channel(q, k), channel(p, k))
        cutoff = Decimal(10).ln()
        # Each product and summation below uses at most 64 terms in total, magnitudes <1.
        # A 1e-12 guard dominates the binary64 conversion and four-term arithmetic error.
        assert max(map(abs, (*raw, *weighted))) < 1
        r, w, t = tuple(map(float, raw)), tuple(map(float, weighted)), float(cutoff)
    masses = [0, 0, 0]
    total = 0
    gap = float("inf")
    # Integer weights 1,7,8,8,8 over 32 for the five possible gain pairs.
    for i in range(n + 1):
        for j in range(n - i + 1):
            rem = n - i - j
            base = comb(n, i) * comb(n - i, j) * 7**j * 8**rem
            r0, w0 = i * r[0] + j * r[1], i * w[0] + j * w[1]
            for h in range(rem + 1):
                m = rem - h
                coef = base * comb(rem, h)
                ra, wa = r0 + h * r[2], w0 + h * w[2]
                for z in range(m + 1):
                    prob = coef * comb(m, z)
                    rv, wv = ra + z * r[3], wa + z * w[3]
                    gap = min(gap, abs(rv - t), abs(wv - t), abs(wv + t))
                    total += prob
                    if rv >= t:
                        masses[0] += prob
                        if wv <= -t:
                            masses[2] += prob
                    if wv >= t:
                        masses[1] += prob
    assert gap > 1e-12 and total == 32**n
    print(
        "64-row null upper crossing naive / corrected / naive upper and corrected lower:",
        *(float(F(x, total)) for x in masses),
        "minimum distance to classified cutoff",
        gap,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--native",
        action="store_true",
        help="verify the native stateless loss and coefficient grid",
    )
    args = parser.parse_args()
    reversals()
    objective()
    first_look()
    if args.native:
        import numpy as np

        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
        from meter_head import _grid, _losses, OFFSETS

        labels = np.repeat(np.array((*STATES, (0, -1), (1, -1))), [1, 1, 7, 7, 8, 8], axis=0)
        base, other = (np.tile(model(b), (len(labels), 1)) for b in (0, -1))
        _, _, losses = _grid(base, labels)
        assert OFFSETS[np.argmin(losses.sum(axis=0))] == -1.0
        actual = (
            _losses(base, labels, Counter())["observed_loss"]
            - _losses(other, labels, Counter())["observed_loss"]
        ) / len(labels)
        assert isclose(actual, gain(channel(model(0), HIDDEN), naive(model(-1)), naive(model(0))))
        print("native grid winner -1, native hidden-south gain per hour", actual)
