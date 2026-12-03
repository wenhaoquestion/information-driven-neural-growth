"""Exhaustive one-review probabilities on rational forecasts and fixed-grid counterexamples."""

from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations
from math import ceil, comb, exp, log
import argparse


def panel_paths(high):
    """Three IID cases. Frozen logit corrections are −ln 2 and +ln 2."""
    s, t = (F(1, 2), F(4, 5)) if high else (F(1, 5), F(1, 2))
    for k in range(4):
        ms = comb(3, k) * s**k * (1 - s) ** (3 - k)
        mt = comb(3, k) * t**k * (1 - t) ** (3 - k)
        yield k, ms, mt, mt / ms


TRANSITIONS = {h: tuple(panel_paths(h)) for h in (False, True)}


def enumerate_review(horizon, delay):
    stats = [defaultdict(F), defaultdict(F)]

    def step(history, likelihood, parent_mass, nominee_mass):
        j = len(history)
        high = j >= delay and history[j - delay] >= 2
        for k, ms, mt, relative in TRANSITIONS[high]:
            ratio = likelihood * relative
            a, b = parent_mass * ms, nominee_mass * mt
            n = j + 1
            decision = "upper" if ratio >= 10 else "lower" if ratio <= F(1, 10) else None
            if decision is None and n < horizon:
                step(history + (k,), ratio, a, b)
                continue
            assert b == a * ratio
            retired = min(delay - 1, horizon - n)
            for out, mass, evidence in ((stats[0], a, ratio), (stats[1], b, 1 / ratio)):
                out[decision or "timeout"] += mass
                out["examined"] += n * mass
                out["retired"] += retired * mass
                out["stopped_e"] += evidence * mass

    step((), F(1), F(1), F(1))
    for out in stats:
        assert sum(out[k] for k in ("upper", "lower", "timeout")) == out["stopped_e"] == 1
    assert stats[0]["upper"] <= F(1, 10) and stats[1]["lower"] <= F(1, 10)
    if horizon == 1:
        assert stats[0]["upper"] == F(1, 125) and stats[1]["upper"] == F(1, 8)
    return stats


def finite_gate_checks():
    # Two low-base panels are already sealed under delay two.
    low = TRANSITIONS[False]
    assert low[3][3] >= 10 and F(1, 10) < low[3][3] * low[0][3] < 10
    assert low[0][3] ** 2 < F(1, 10) and low[0][3] ** 2 * low[3][3] ** 3 > 10
    for horizon in (1, 8):
        for delay in (1, 2):
            rows = enumerate_review(horizon, delay)
            for truth, out in zip(("S", "T"), rows):
                print(
                    f"H={horizon} delay={delay} true={truth}",
                    " ".join(
                        f"{k}={float(out[k]):.7f}"
                        for k in ("upper", "lower", "timeout", "examined", "retired")
                    ),
                )


def fitted_selection():
    # Each physical coordinate is a 7-bit sign vector; bit one means positive.
    bits = (127, 127, *range(10))
    triples = [bits[i] ^ bits[j] ^ bits[k] for i, j, k in combinations(range(12), 3)]
    signed = set(triples) | {127 ^ a for a in triples}
    assert len(triples) == 220 and len(signed) == 32
    gains = {}
    for matches in range(4, 8):
        beta = 1.0 if matches == 7 else min(1.0, log(matches / (7 - matches)))
        p = 1 / (1 + exp(-beta))
        gains[matches] = matches * log(2 * p) + (7 - matches) * log(2 * (1 - p))
    passes = 0
    for labels in range(128):
        matches = max(7 - (labels ^ a).bit_count() for a in signed)
        assert matches >= 6  # The fitted winner is clipped to one in absolute value.
        passes += gains[matches] >= log(10)
    assert passes == 32 and gains[6] < log(10) < gains[7]
    print(
        "Fair seven-row fitted flat: reused labels pass with probability 1/4, independent labels 1/128."
    )


def dependence_and_mask():
    sig = lambda v: 1 / (1 + exp(-v))
    s, t = sig(-1.75), sig(0.25)
    success, failure = t / s, (1 - t) / (1 - s)
    assert success < 10 <= success**2 and F(1, 10) < failure**2 < 1
    assert s > 0.1
    print(
        f"Duplicated pair, at issue calibrated margins: P(upper) {s:.9f}, single positive LR {success:.7f}."
    )
    # Directly verified valid-case cutoff when Y=1 alone is recorded.
    one_lr = 2 * sig(1)
    assert one_lr**6 < 10 < one_lr**7
    selective = F(sum(comb(12, k) for k in range(7, 13)), 2**12)
    assert selective > F(1, 10)
    print(
        f"Only successes valid in a fair 12-row panel: P(upper) {selective} = {float(selective):.9f}."
    )

    theta = -log(5 / 8) / log(4)
    cutoff = ceil((log(10) - 64 * log(5 / 8)) / log(4))
    null_pass = sum(comb(64, j) * theta**j * (1 - theta) ** (64 - j) for j in range(cutoff, 65))
    assert cutoff == 24 and null_pass > 0.31
    print(
        f"Equal expected loss, independent labels: theta={theta:.9f}, cutoff={cutoff}/64, P(upper)={null_pass:.9f}."
    )


def native_spot_checks():
    import sys
    from pathlib import Path
    import numpy as np

    root = Path(__file__).resolve().parents[1]
    sys.path[:0] = [str(root / "prototype"), str(root.parent / "round_16" / "prototype")]
    from amplitude_head import AmplitudeHead

    masks = (127, 127, *range(10))
    grid = np.array([[1 if m & (1 << j) else -1 for m in masks] for j in range(7)])
    scenarios = (
        (1, [0], "upper", False),
        (8, [0], "upper", False),
        (8, [-1, 1], "lower", False),
        (8, [-1] * 8, "horizon", False),
        (8, [0], "upper", True),
        (8, [-1], "terminal_censored", True),
    )
    for delay in (1, 2):
        for h, outcomes, reason, terminal in scenarios:
            cut = 4 + delay
            head = AmplitudeHead(12, f"fitted_h{h}", delay, cut)
            end = cut + (1 if terminal else len(outcomes) + delay)
            panels, retired, closures = {}, [], []

            def release(j, tail):
                if j == 0:
                    labels = np.tile([0, 1], 128)
                else:
                    value = (
                        0 if j == 4 else outcomes[j - cut] if 0 <= j - cut < len(outcomes) else -1
                    )
                    labels = np.full(7, value)
                rec = head.release(j, labels, terminal=tail)
                progress = rec["progress"]
                if progress is None or progress["origin"] != cut:
                    return
                if progress["discarded"]:
                    assert not progress["used"] and progress["gain"] is None
                    retired.append(j)
                else:
                    live, shadow = panels[j].probabilities, panels[j].shadow_probabilities
                    good = labels >= 0
                    row = np.where(
                        labels[good],
                        np.log(shadow[good] / live[good]),
                        np.log((1 - shadow[good]) / (1 - live[good])),
                    )
                    assert abs(progress["gain"] - row.sum()) < 1e-12
                if rec["review"]:
                    closures.append(rec["review"])

            for t in range(end):
                if t >= delay:
                    release(t - delay, False)
                x = np.ones((256, 12), dtype=int) if t == 0 else grid
                q = 0.6 if t > cut and (t - cut) % 2 else 0.5
                panels[t] = head.issue(t, np.full(len(x), q), x)
            for t in range(end - delay, end):
                release(t, True)
            assert panels[cut].anchor_id == 0 and np.allclose(
                panels[cut].shadow_probabilities, 1 / (1 + exp(1))
            )
            assert len(closures) == 1
            event = closures[0]
            assert event["reason"] == reason and event["terminal"] == terminal
            assert event["panels_used"] == len(outcomes) and event["discarded_issue_ids"] == retired
            assert len(retired) == (0 if terminal else min(delay - 1, h - len(outcomes)))
            assert event["installed"] == (reason == "upper" and not terminal)
            if event["installed"]:
                effective = cut + len(outcomes) - 1 + delay
                assert event["effective_issue_id"] == effective
                assert panels[effective].incumbent_id == panels[cut].nominee_id
            else:
                assert event["effective_issue_id"] is None
        print(f"Native lag {delay}: six changing-base issue/release scenarios verified.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--native", action="store_true", help="also run the installed NumPy prototype"
    )
    args = parser.parse_args()
    finite_gate_checks()
    fitted_selection()
    dependence_and_mask()
    if args.native:
        native_spot_checks()
