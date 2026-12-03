"""Periodic, noisy panels on the registered delayed repair and permanent heads."""

import math
from pathlib import Path
import random
import sys

import numpy as np


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
from panel_head import PanelHead


WIDTH, SIZE, WARM, SCORED, DELAY = 12, 64, 24, 192, 2
GAMMA = 2**(-1/4)
OFFSETS = (0., -1., -.5, .5, 1.)
HALF, FULL = 3, 4  # first lexicographic pair, offsets +0.5 and +1


def rank_intervals():
    g = GAMMA
    denominator = 1+g+g*g
    means = [(g+g*g)/denominator, (1+g*g)/denominator, (1+g)/denominator]
    error = g**23/(1-g**23)*(max(means)-min(means))
    ranges = [((m-error)*63/64, (m+error)+(1-m-error)/64) for m in means]
    lower_boundary = .5+2*math.log(math.cosh(.25))
    upper_boundary = .5+2*(math.log(math.cosh(.5))-math.log(math.cosh(.25)))
    for lo, hi in ranges[:2]:
        assert lo > lower_boundary and hi < upper_boundary
    assert ranges[2][0] > upper_boundary
    margin = min(ranges[0][0]-lower_boundary, upper_boundary-ranges[1][1],
                 ranges[2][0]-upper_boundary)
    assert SIZE*.5*margin > .034
    return ranges


def log_loss(probabilities, labels):
    return float(-np.where(labels, np.log(probabilities), np.log1p(-probabilities)).sum())


def replay(coins):
    heads = {mode: PanelHead(WIDTH, mode, DELAY, WARM) for mode in ("permanent", "replaceable")}
    base = np.full(SIZE, .5)
    signs = np.ones((SIZE, WIDTH), dtype=np.int8)
    labels = []
    for t, coin in enumerate(coins):
        y = np.full(SIZE, int(t % 3 != 1), dtype=np.int8)
        y[-1] = coin
        labels.append(y)
    assert len(labels) == WARM+SCORED
    exposure = successes = 0.
    panels = {}
    contrasts = []
    closed = {mode: [] for mode in heads}

    def release(t, terminal=False):
        nonlocal exposure, successes
        exposure = GAMMA*exposure+SIZE
        successes = GAMMA*successes+int(labels[t].sum())
        for mode, head in heads.items():
            record = head.release(t, labels[t], terminal=terminal)["review"]
            if record is None:
                continue
            panel = panels[mode,t]
            gain = log_loss(panel.probabilities, labels[t])-log_loss(panel.shadow_probabilities, labels[t])
            assert math.isclose(gain, record["gain"], abs_tol=5e-13)
            assert record["qualified"] and gain >= math.log(10.)
            assert record["valid_count"] == SIZE and record["nominee_id"] == panel.nominee_id
            assert record["installed"] == (not terminal)
            assert record["effective_issue_id"] == (None if terminal else t+DELAY)
            closed[mode].append((t-WARM+1, record["action"], record["terminal"]))

    for t, y in enumerate(labels):
        if t >= DELAY:
            release(t-DELAY)
        for mode, head in heads.items():
            panels[mode,t] = head.issue(t, base, signs)
        if t < WARM:
            continue
        b = t-WARM+1
        independent_scores = [d*(successes-.5*exposure)-exposure*math.log(math.cosh(d/2)) for d in OFFSETS]
        first = int(np.argmax(np.round(independent_scores, 12)))
        assert first == (FULL if b%3 == 0 else HALF)
        expected = np.array([independent_scores[0]]+independent_scores[1:]*66)
        np.testing.assert_allclose(heads["replaceable"].scores, expected, atol=2e-12, rtol=0.)
        per, rep = (panels[m,t] for m in ("permanent", "replaceable"))
        assert per.incumbent_id == (0 if b <= 2 else HALF)
        assert rep.incumbent_id == (0 if b <= 2 else FULL if b%6 in (5,0) else HALF)
        nominee = HALF if b == 1 or b%6 == 5 else FULL if b%6 == 3 else None
        assert rep.nominee_id == nominee and per.nominee_id == (HALF if b == 1 else None)
        contrasts.append(log_loss(rep.probabilities, y)-log_loss(per.probabilities, y))
    for t in range(len(labels)-DELAY, len(labels)):
        release(t, terminal=True)
    assert closed["permanent"] == [(1, "fill", False)]
    served = [item for item in closed["replaceable"] if not item[2]]
    assert served[0] == (1, "fill", False)
    assert len(served) == 64 and all(item[1] == "swap" for item in served[1:])
    assert closed["replaceable"][-1] == (191, None, True)
    center = 128*(math.log(math.cosh(.5))-math.log(math.cosh(.25)))
    for start in range(0, SCORED, 6):
        plus = int(labels[WARM+start+5].sum())
        minus = int(labels[WARM+start+4].sum())
        actual = math.fsum(contrasts[start:start+6])
        expected_gap = center+.5*(64-plus-minus)
        assert math.isclose(actual, expected_gap, abs_tol=1e-13)
        assert center-.5-1e-13 <= actual <= center+.5+1e-13
    return math.fsum(contrasts)


if __name__ == "__main__":
    print("Fraction intervals at the three issue phases:", rank_intervals())
    n = WARM+SCORED
    rng = random.Random(1203)
    independent = replay([rng.getrandbits(1) for _ in range(n)])
    low, high = replay([1]*n), replay([0]*n)
    center = 32*128*(math.log(math.cosh(.5))-math.log(math.cosh(.25)))
    assert math.isclose(low, center-16, abs_tol=1e-10) and math.isclose(high, center+16, abs_tol=1e-10)
    assert low < independent < high
    print(f"192 scored blocks, expected excess {center:.9f}, range [{low:.9f}, {high:.9f}] nats.")
    print(f"Seed 1203 native excess {independent:.9f}; 63 served swaps and one terminal qualification.")
