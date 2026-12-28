"""Check the sparse valuation bound on the eight frozen constructed panels."""
import hashlib
import itertools
import json
from math import fsum, log, log1p
from pathlib import Path

TOL = 1e-12
INPUT_SHA256 = "5e350cfe81fe246ad3a1546e120909f6e6dd9a68c1b9db7be6ef1b6ef26c1034"


def minimum(panel, s, delta):
    """Return minimum expected gain and attaining rates for rows (g, menu, allocator)."""
    if type(s) is not int or not 0 <= s <= len(panel) or not 0 <= delta <= 1:
        raise ValueError("invalid support or rate budget")
    baseline, moves = [], []
    witness = [g for g, _, _ in panel]
    for i, (g, m, a) in enumerate(panel):
        if not (0 <= g <= 1 and 0 < m < 1 and 0 < a < 1):
            raise ValueError("expected rates in [0, 1] and interior forecasts")
        quiet = log1p(-a) - log1p(-m)
        busy = log(a) - log(m)
        baseline.append((1 - g) * quiet + g * busy)
        slope = busy - quiet
        endpoint = max(0, g - delta) if slope > 0 else min(1, g + delta)
        moves.append((slope * (g - endpoint), i, endpoint))
    reductions = []
    for reduction, i, endpoint in sorted(moves, key=lambda t: (-t[0], t[1]))[:s]:
        if reduction > 0:
            witness[i] = endpoint
            reductions.append(reduction)
    return fsum(baseline) - fsum(reductions), witness


def gain(row, r):
    """Direct subtraction of cross entropies, independent of the slope formula."""
    _, m, a = row
    return (-r * log(m) - (1 - r) * log(1 - m)
            + r * log(a) + (1 - r) * log(1 - a))


def exhaustive(panel, s, delta):
    choices = [(g, max(0, g - delta), min(1, g + delta)) for g, _, _ in panel]
    return min(
        fsum(gain(row, r) for row, r in zip(panel, rates, strict=True))
        for rates in itertools.product(*choices)
        if sum(g != r for (g, _, _), r in zip(panel, rates, strict=True)) <= s
    )


def check():
    raw = Path(__file__).with_name("panels.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != INPUT_SHA256:
        raise ValueError("panel digest differs from frozen input")
    panels = json.loads(raw)
    errors = []
    for name, panel in panels.items():
        for j in range(17):
            delta = j / 16
            for s in range(len(panel) + 1):
                bound, rates = minimum(panel, s, delta)
                paired = list(zip(panel, rates, strict=True))
                assert all(0 <= r <= 1 and abs(g - r) <= delta for (g, _, _), r in paired)
                assert sum(g != r for (g, _, _), r in paired) <= s
                actual = fsum(gain(row, r) for row, r in paired)
                exact = exhaustive(panel, s, delta)
                error = max(abs(bound - exact), abs(actual - exact))
                if s == len(panel):
                    unrestricted = fsum(min(gain(row, max(0, row[0] - delta)),
                                            gain(row, min(1, row[0] + delta)))
                                        for row in panel)
                    error = max(error, abs(bound - unrestricted))
                assert error <= TOL, (name, s, delta, error)
                errors.append(error)

    # One movable rate. The two-row tie must choose original index zero.
    value, rates = minimum(panels["two"], 1, 0.5)
    assert abs(value) <= TOL and rates == [0.25, 0.75]
    assert minimum(panels["two"], 1, 1)[0] < -TOL
    assert abs(minimum(panels["three"], 1, 1)[0]) <= TOL
    assert minimum(panels["four"], 1, 1)[0] > TOL
    end = log(4) / (4 * log(7))
    assert minimum(panels["plateau"], 1, 0.1)[0] > TOL
    for delta in (0.125, (0.125 + end) / 2, end):
        assert abs(minimum(panels["plateau"], 1, delta)[0]) <= TOL
    assert minimum(panels["plateau"], 1, 0.2)[0] < -TOL
    print(f"{len(panels)} panels, {len(errors)} comparisons, max error {max(errors):.3g} nats")
    print(f"With s=1 the plateau begins at 0.125 and strict reversal requires delta > {end:.12f}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("checks require Python assertions")
    check()
