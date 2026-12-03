"""Verify the fixed-scale prior by integer arithmetic. Writes JSON to stdout."""

import json
from fractions import Fraction
from math import lcm, prod


def main():
    s = 256
    p = Fraction(1, 2**40)
    d = Fraction(1, 2**90)
    offsets = [-d, Fraction(0), d]
    offsets.extend(Fraction(j * j, 4 * s * s) for j in range(1, s + 1))
    grid = [offset / d for offset in offsets]
    assert all(z.denominator == 1 for z in grid)
    x = [int(z) for z in grid]

    # Scaling all nodes affinely leaves the normalized two priors unchanged.
    divisors = [prod(u - v for v in x if v != u) for u in x]
    common = lcm(*map(abs, divisors))
    orientation = -1 if divisors[1] > 0 else 1  # the central point belongs to YES
    weights = [orientation * (common // divisor) for divisor in divisors]
    assert weights[0] > 0 and weights[1] < 0 and weights[2] > 0
    norm = sum(w for w in weights if w > 0)
    assert norm == -sum(w for w in weights if w < 0)

    signed_powers = weights.copy()
    for _ in range(s + 2):
        assert sum(signed_powers) == 0
        signed_powers = [value * u for value, u in zip(signed_powers, x)]
    assert sum(signed_powers) == orientation * common

    def mass(indices, sign):
        return Fraction(sum(max(0, sign * weights[i]) for i in indices), norm)

    far = range(3, len(x))
    yes_far = mass(far, -1)
    no_far = mass(far, 1)
    # log(1/p) < 28 and kl(p+b || p) <= (p+b) log(1/p).
    yes_kl_cap = sum(
        (p + offsets[i]) * 28 * Fraction(max(0, -weights[i]), norm)
        for i in far
    )
    no_left = mass([0], 1)
    no_right = mass([2], 1)
    bad_yes_cap = 16 * yes_kl_cap / Fraction(1, 2**147)
    assert yes_kl_cap < 512 * s * s * d * d
    assert max(yes_far, no_far) < 64 * s**4 * d * d
    assert min(no_left, no_right) > Fraction(1, 3)
    assert bad_yes_cap < Fraction(1, 16)

    result = {
        "far_nodes": s,
        "distinct_rational_nodes": len(x),
        "zero_signed_moments_exact_inclusive": [0, s + 1],
        "first_nonzero_signed_moment_exact": s + 2,
        "coordinates_used": "(posterior - p) / d; invertible affine change",
        "exact_checks_passed": True,
        "yes_far_mass_approx": float(yes_far),
        "no_far_mass_approx": float(no_far),
        "no_descent_probability_approx": float(no_left * no_right),
        "yes_mean_kl_rational_upper_bound_approx": float(yes_kl_cap),
        "yes_markov_failure_rational_upper_bound_approx": float(bad_yes_cap),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
