"""Rebuild the full registered stump dictionary on a short synthetic meter fixture."""

from collections import deque
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit, logsumexp

from channels import FIBERS, GRID

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
from meter_head import MeterTreeHead


def expert_offsets(features):
    rows = [np.zeros(len(features))]
    rows.extend(np.full(len(features), b) for b in GRID if b != 0)
    for col in features.T:
        rows.extend(np.where(col, hi, lo) for lo in GRID for hi in GRID if hi != lo)
    return np.array(rows)


def expert_tables(features):
    offsets = expert_offsets(features)
    n, h = offsets.shape
    p = np.full((n, h, 4), 0.25)
    p[:, :, 1] = 0.5 * expit(offsets)
    p[:, :, 2] = 0.5 - p[:, :, 1]
    return p


def tokens(y):
    observed = y >= 0
    o = np.full(len(y), 8)
    both = observed.all(axis=1)
    o[both] = y[both, 0] + 2 * y[both, 1]
    north, south = observed[:, 0] & ~both, observed[:, 1] & ~both
    o[north] = 4 + y[north, 0]
    o[south] = 6 + y[south, 1]
    return o


def check():
    n, width = 64, 12
    rng = np.random.default_rng(201733)
    inputs = rng.integers(0, 2, (n, width), dtype=np.int8)
    inputs[:, 0] = np.repeat([0, 1], 32)
    p = expert_tables(inputs)
    experts = len(p)
    assert experts == 1331
    q = np.full((n, 4), 0.25)
    truth = p[11 + list((lo, hi) for lo in GRID for hi in GRID if lo != hi).index((-1.0, 1.0))]
    prior = np.full(experts, 0.5 / (experts - 1))
    prior[0] = 0.5
    visible = np.full((n, 2), -1, dtype=np.int8)
    # Twenty north readings and twelve south readings per feature group, including zeros.
    for side in [0, 1]:
        start = 32 * side
        visible[start : start + 20, 0] = 0
        visible[start : start + 7 + 6 * side, 0] = 1
        visible[start + 20 : start + 32, 1] = 0
        visible[start + 20 : start + 28 - 4 * side, 1] = 1
    both = rng.integers(0, 2, (n, 2), dtype=np.int8)
    absent = np.full((n, 2), -1, dtype=np.int8)
    blocks = [both] + [visible] * 4 + [absent] * 4
    observed = tokens(visible)
    full_checks = []
    for mode in ("bank_cc", "bank_oo"):
        head = MeterTreeHead(width, mode, 1, 1)
        history = deque(maxlen=4)
        for t in range(len(blocks) + 1):
            if t:
                y = blocks[t - 1]
                head.release(t - 1, y)
                o = tokens(y)
                indices = np.arange(n)
                if mode == "bank_cc":
                    indices = indices[o < 4]
                masses = np.einsum("ehs,sh->eh", p[:, indices, :], FIBERS[:, o[indices]])
                history.append(np.log(masses).sum(axis=1))
            emitted = head.issue(t, q, inputs)
            if t == 0:
                continue
            logw = np.log(prior) + np.sum(history, axis=0)
            w = np.exp(logw - logsumexp(logw))
            wp = np.einsum("e,ehs->hs", w, p)
            np.testing.assert_allclose(w, emitted.bank_weights, rtol=4e-12, atol=2e-14)
            np.testing.assert_allclose(wp, emitted.probabilities, rtol=3e-14, atol=4e-15)
            if t == 1:
                full_checks.append(w)
            if t in (5, 9):
                risk = -np.sum(truth * np.log(wp), axis=1).mean()
                per_group = [float(wp[inputs[:, 0] == s, 1].mean() / 0.5) for s in [0, 1]]
                print(
                    mode,
                    t,
                    "base weight, mean north shares by group, latent nats/64",
                    w[0],
                    per_group,
                    64 * risk,
                )
                if t == 9 or mode == "bank_cc":
                    np.testing.assert_allclose(w, prior, atol=5e-15)
                else:
                    assert per_group[0] < 0.4 and per_group[1] > 0.6
        head.release(len(blocks), absent, terminal=True)
    np.testing.assert_allclose(full_checks[0], full_checks[1], atol=1e-15)
    # Marginalization and forecast mixing commute on every row; this single reading is a ratio test.
    np.testing.assert_allclose(
        np.einsum("e,eh->h", prior, (p @ FIBERS)[:, np.arange(n), observed]),
        (np.einsum("e,ehs->hs", prior, p) @ FIBERS)[np.arange(n), observed],
    )
    print(
        "Both native banks matched all 1,331 weights and 64 four-state rows on every fixture issue."
    )


if __name__ == "__main__":
    check()
