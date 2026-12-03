"""Evaluate the rolling fine-grid bank on a fully observed 216-panel path."""

from math import log
from pathlib import Path
import sys

import numpy as np


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
from amplitude_head import AmplitudeHead, FINE


def log_loss(prob, positive):
    return -positive * np.log(prob) - (64 - positive) * np.log1p(-prob)


def main():
    # All triple products are -1 and all pair products +1.
    q = 1 / (1 + np.exp(0.25))
    p = 1 / (1 + np.exp(0.25 + np.r_[0.0, FINE]))
    prior = np.r_[0.5, np.full(8, 1 / 16)]
    prob = np.full(64, q)
    features = -np.ones((64, 12), dtype=np.int8)
    archive = [np.asarray(np.arange(64) < (28 if t < 24 else 32), dtype=float) for t in range(216)]
    warm = log_loss(p, 28)
    scored = log_loss(p, 32)
    assert abs(scored.min() - 64 * log(2)) < 1e-13 and p[np.argmin(scored)] == 0.5

    def weights(loss):
        v = prior * np.exp(-loss + np.min(loss))
        return v / v.sum()

    steady = float(weights(4 * scored) @ p)
    gap = float(log_loss(steady, 32) - 64 * log(2))
    print(f"steady success probability {steady:.12f}; excess per 64 rows {gap:.12f}")
    print(f"one individual signed expert complexity log(3520) {log(3520):.12f}")
    assert gap > 0.0996
    # At one issue positive correlation (success,success) and negative
    # correlation (success,failure) put joint and row-marginal scores on opposite sides.
    prior_mean = prior @ p
    assert prior @ (p * p) > prior_mean**2
    assert prior @ (p * (1 - p)) < prior_mean * (1 - prior_mean)
    for delay in (1, 2):
        head = AmplitudeHead(12, "bank", delay, 24)
        excess = 0.0
        for t in range(216):
            if t >= delay:
                head.release(t - delay, archive[t - delay])
            out = head.issue(t, prob, features)
            if t < 24:
                np.testing.assert_array_equal(out.probabilities, prob)
                continue
            assert out.anchor_id == 0
            ids = list(range(t - delay - 3, t - delay + 1))
            assert tuple(ids) == head.accounting()["bank_history_ids"]
            n_warm = sum(i < 24 for i in ids)
            w = weights(n_warm * warm + (4 - n_warm) * scored)
            group_mass = np.r_[out.bank_weights[0], out.bank_weights[1:].reshape(-1, 8).sum(axis=0)]
            np.testing.assert_allclose(w, group_mass, atol=1e-13, rtol=0.0)
            mix = float(w @ p)
            np.testing.assert_allclose(out.probabilities, mix, atol=1e-13, rtol=0.0)
            loss = float(log_loss(mix, 32))
            # Sharp local bound and Gibbs form for these original outcomes.
            bound = -64 * log(float(w @ np.exp(-scored / 64)))
            assert loss <= bound + 1e-12
            excess += loss - 64 * log(2)
        for t in range(216 - delay, 216):
            head.release(t, archive[t], terminal=True)
        assert excess > log(3520)
        print(f"delay {delay}: 192 scored blocks; total excess {excess:.12f}")


if __name__ == "__main__":
    main()
