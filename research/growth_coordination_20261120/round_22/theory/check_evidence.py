"""Exact finite examples for the Round 22 original ticket. No deployment or data inputs."""

from collections import defaultdict
from math import comb, exp, fsum, isclose, log1p
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
from gate_head import WHOLE, OFFSETS, _close, split_dispositions


def success(eta):
    return 1 / (1 + exp(-eta))


def ll(eta, n, k):
    return k * eta - n * log1p(exp(eta))


def binomial(n, k, p):
    return comb(n, k) * p**k * (1 - p) ** (n - k)


def fits(base, counts, expected):
    def fit(n, k):
        return max(OFFSETS, key=lambda b: ll(base + b, n, k))

    totals = tuple(map(sum, zip(*counts)))
    parent = fit(*totals)
    children = tuple(fit(n, k) for n, k in counts)
    assert (parent, children) == expected
    assert min(n for n, _ in counts) >= 8
    assert fsum(ll(base + b, n, k) for b, (n, k) in zip(children, counts)) > ll(
        base + parent, *totals
    )
    return parent, children


def gains(scores):
    i, p, t = scores
    ti, tp, pi = t - i, t - p, p - i
    assert isclose(ti, tp + pi, abs_tol=2e-13)
    return ti, tp, pi


def single_panel(i, p, t, true_rate=0.5):
    passed = defaultdict(float)
    for low in range(33):
        for high in range(33):
            scores = tuple(ll(a, 32, low) + ll(b, 32, high) for a, b in ((i, i), (p, p), t))
            ti, tp, pi = gains(scores)
            if _close(ti, WHOLE, 1, 64, False, 1) == "upper":
                prob = binomial(32, low, true_rate) * binomial(32, high, true_rate)
                for mode, choice in split_dispositions(ti, tp, pi).items():
                    if choice == "T":
                        passed[mode] += prob
    return passed["guarded"], passed["unguarded"]


def four_looks():
    # On the two valid high-child rows each release the effective I/P/T logits are as below.
    logits = (-0.5, 0.0, 2.5)
    masses = {key: defaultdict(float) for key in ("I", "P", "T")}
    pos = defaultdict(float)

    def walk(n, total, multiplicity):
        for k in range(3):
            used, wins, mult = n + 1, total + k, multiplicity * comb(2, k)
            scores = tuple(ll(b, 2 * used, wins) for b in logits)
            ti, tp, pi = gains(scores)
            close = _close(ti, WHOLE, used, 2 * used, False, used)
            if close is None:
                walk(used, wins, mult)
                continue
            choice = split_dispositions(ti, tp, pi)["guarded"]
            probs = tuple(mult * exp(score) for score in scores)
            assert isclose(probs[2] / probs[0], exp(ti), rel_tol=1e-13)
            assert isclose(probs[2] / probs[1], exp(tp), rel_tol=1e-13)
            for key, prob in zip(masses, probs):
                masses[key][choice] += prob
            if choice == "T":
                pos[used] += probs[1]

    walk(0, 0, 1)
    assert all(isclose(fsum(d.values()), 1.0) for d in masses.values())
    assert {k: round(256 * v) for k, v in pos.items()} == {2: 16, 4: 4}
    assert isclose(masses["P"]["T"], 20 / 256)
    assert masses["P"]["T"] <= 0.1 * masses["T"]["T"]
    assert masses["I"]["T"] <= 0.05 * masses["T"]["T"]
    return dict(sorted(pos.items())), {k: dict(v) for k, v in masses.items()}


def main():
    fits(1.0, ((248, 124), (8, 8)), (-1.0, (-1.0, 1.5)))
    pos, masses = four_looks()
    print("Guarded T under I,P,T respectively:", [masses[k]["T"] for k in masses])
    print("Guarded T under true P by release:", pos)
    fits(0.0, ((8, 4), (248, 224)), (1.5, (0.0, 1.5)))
    between = single_panel(-1.5, 1.5, (0.0, 1.5))
    correct_parent = single_panel(-1.5, 1.5, (0.0, 1.5), success(1.5))
    assert abs(correct_parent[0] - 0.00263966255) < 1e-10 and correct_parent[1] > 0.99999999
    fits(0.0, ((248, 25), (8, 7)), (-1.5, (-1.5, 1.5)))
    equal = single_panel(-1.5, -1.5, (-1.5, 1.5))
    fits(0.0, ((128, 48), (128, 80)), (0.0, (-0.5, 0.5)))
    same = single_panel(0.0, 0.0, (-0.5, 0.5))
    bound = lambda k: ll(0.5, 64, k) - ll(0.0, 64, k)
    assert bound(41) < WHOLE < bound(42)
    assert bound(0) < -WHOLE < WHOLE < bound(64)
    tail = fsum(binomial(64, k, 0.5) for k in range(42, 65))
    assert abs(same[0] - tail) < 1e-13 and same[0] > 0.05 * 0.1
    assert abs(between[0] - 0.61000528635) < 1e-10 and abs(between[1] - 0.70929118459) < 1e-10
    assert abs(equal[0] - 0.43002503295) < 1e-10 and abs(equal[0] - equal[1]) < 1e-13
    print("One-look guard/unguarded, truth between I,P:", between)
    print("One-look guard/unguarded, correctly specified distinct P:", correct_parent)
    print("One-look guard/unguarded, rowwise equal expected log loss:", equal)
    print("One-look coincident nulls, independent rows:", same, "common orientation bit:", 0.5)
    print(
        "Fresh-label choice from 12 stumps:",
        1 - (1 - tail) ** 12,
        "100 independent tickets:",
        1 - (1 - tail) ** 100,
    )
    # The disposition identity applies at closure, independently of ranking tie rules.
    assert split_dispositions(WHOLE + 1, 0.0, WHOLE + 1)["guarded"] == "P"
    assert split_dispositions(WHOLE + 1, 0.0, WHOLE + 1)["unguarded"] == "T"
    assert _close(1, WHOLE, 3, 4, True, 3) == "terminal_censored"
    assert _close(0, WHOLE, 4, 0, True, 4) == "horizon"
    # The single-atom algebra, including directional super-null and opposite direction.
    for r in (0.1, 0.5, 0.8):
        for u in (0.2, 0.6):
            for v in (0.3, 0.7):
                factor = r * u / v + (1 - r) * (1 - u) / (1 - v)
                assert isclose(factor, 1 + (r - v) * (u - v) / (v * (1 - v)))
                assert (factor <= 1) == ((r - v) * (u - v) <= 0)


if __name__ == "__main__":
    main()
