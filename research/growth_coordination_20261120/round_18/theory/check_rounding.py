"""Independently price emitted binary64 probabilities with high-precision decimal ratios."""

import argparse
from decimal import Decimal, localcontext
from fractions import Fraction
from math import log, nextafter
from pathlib import Path
import sys

import numpy as np


ONE = Decimal(1)
ZERO = Decimal(0)


def loss(r, m):
    """Only the adverse outcome contributes to the tight row reservation."""
    if m == r:
        return ZERO
    return ((ONE - r) / (ONE - m)).ln() if m > r else (r / m).ln()


def price(r, p, share):
    return loss(r, r + share * (p - r))


def within_log_cap(ratio, cap):
    """Decide ratio <= exp(cap) with outward rational Taylor bounds (cap >= 0)."""
    if ratio <= 1 or cap == 0:
        return ratio <= 1
    term = partial = Fraction(1)
    for n in range(1, 10000):
        term *= cap / n
        partial += term
        if partial >= ratio:
            return True
        if cap < n + 2:
            remaining_upper = term * cap / (n + 1) / (1 - cap / (n + 2))
            if partial + remaining_upper < ratio:
                return False
    raise ArithmeticError("precision insufficient for this comparison")


def exact_emitted_odds(r, m):
    odds = Fraction(1)
    for x, z in zip(r, m, strict=True):
        reference, mixed = Fraction.from_float(float(x)), Fraction.from_float(float(z))
        odds *= max(reference / mixed, (1 - reference) / (1 - mixed))
    return odds


def direct_checks():
    r = Decimal.from_float(1 - 2.0**-52)
    p = Decimal.from_float(1 - 2.0**-53)
    a = Decimal.from_float(0.6)
    m = r + a * (p - r)
    quote, emitted = price(r, p, a), loss(r, Decimal.from_float(float(m)))
    assert float(m) == float(p) and emitted - quote > Decimal(".33")
    assert loss(r, Decimal.from_float(nextafter(float(m), float(r)))) <= quote
    assert not within_log_cap(exact_emitted_odds([r], [float(m)]), Fraction.from_float(0.36))
    print(
        "one-ulp example: exact interpolation reservation, ordinary emitted charge, underquote",
        float(quote),
        float(emitted),
        float(emitted - quote),
    )
    r, p = 0.5, 1e-300
    assert (r - p) / r == 1.0
    true_charge = loss(Decimal.from_float(r), Decimal.from_float(p))
    print("full switch, d rounds to one; finite adverse log loss", float(true_charge))
    # Near zero exposure the amount charged for the abstract continuous
    # interpolation may be nonzero while the issued probability equals reference.
    r, p, a = map(Decimal.from_float, (0.5, 0.75, 2.0**-56))
    assert price(r, p, a) > 0 and float(r + a * (p - r)) == float(r)
    print("sub-ulp exposure; abstract charge and exact emitted charge", float(price(r, p, a)), 0.0)


def native_checks():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
    from protection_head import WrapperHead

    # Group regular and extreme rows, both orientations, endpoints of the
    # allowed coefficient path, deep tails and a zero-exposure budget.
    cases = (
        ([0.2, 0.25, 0.68, 0.91], [0.7, 0.1, 0.68, 0.82], 0.2),
        ([0.2, 0.25, 0.68, 0.91], [0.7, 0.1, 0.68, 0.82], 12.0),
        ([1 - 2.0**-52], [1 - 2.0**-53], -2 * log(0.7)),
        ([0.5, 0.5], [1e-300, 0.98], 3000.0),
        ([0.5], [0.75], 2.0**-55),
        ([0.42], [0.42], 0.0),
        ([0.25], [0.62], 0.0),
    )
    max_under = max_quote_error = 0.0
    for r_values, p_values, budget in cases:
        r, p = np.array(r_values), np.array(p_values)
        head = WrapperHead("protected", 1, 0, len(r), budget=budget)
        panel = head.issue(0, r, p)
        a = Decimal.from_float(panel.exposure)
        row_max = []
        quotes = []
        for rv, pv, mv, wv in zip(r, p, panel.probabilities, panel.row_reserves, strict=True):
            rd, pd, md, quoted = map(
                Decimal.from_float, (float(rv), float(pv), float(mv), float(wv))
            )
            expected = price(rd, pd, a)
            actual = loss(rd, md)
            row_max.append(actual)
            quotes.append(expected)
            max_quote_error = max(max_quote_error, float(abs(quoted - expected)))
            max_under = max(max_under, float(actual - quoted))
            assert min(rd, pd) <= md <= max(rd, pd)
            assert abs(expected - quoted) <= Decimal("3e-13") * (ONE + expected)
            assert actual - quoted <= Decimal("3e-13") * (ONE + actual)
        cap = Decimal.from_float(budget) / 2
        assert sum(row_max) <= cap + Decimal("2e-13") * (ONE + cap)
        assert sum(quotes) <= cap + Decimal("2e-13") * (ONE + cap)
        assert within_log_cap(exact_emitted_odds(r, panel.probabilities), Fraction(cap))
        # Use the adverse label of the actual issued probability; equality
        # rows have zero loss either way. Independently price the resulting net.
        rec = head.release(0, (panel.probabilities < r).astype(int), terminal=True)
        np.testing.assert_allclose(
            -rec["realized_gain"], float(sum(row_max)), atol=2e-13, rtol=3e-15
        )
    print(
        "native cases",
        len(cases),
        "maximum absolute analytic quote error",
        max_quote_error,
        "maximum emitted underquote",
        max_under,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", action="store_true")
    args = parser.parse_args()
    with localcontext() as ctx:
        ctx.prec = 420
        direct_checks()
        if args.native:
            native_checks()
