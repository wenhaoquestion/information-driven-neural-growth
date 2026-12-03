"""Price the feasible and unconstrained oracle mixture on each original controlled issue."""

from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.special import rel_entr


ROOT = Path(__file__).resolve().parents[1] / "prototype" / "results"
ARMS = ("protected_small", "protected", "protected_large", "no_reinvest")
PHASES = {
    "full": slice(None),
    "stable": slice(0, 32),
    "changed": slice(32, None),
    "early": slice(32, 48),
    "late": slice(48, None),
}


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def best_share(truth, r, p):
    """Maximum of conditional expected gain, choosing zero when all states agree."""
    delta = p - r

    def score(share):
        m = r + share[..., None] * delta
        return np.sum(delta * (truth - m) / (m * (1 - m)), axis=-1)

    lo = np.zeros(truth.shape[:-1])
    hi = np.ones_like(lo)
    at_lo = score(lo) <= 0
    at_hi = (~at_lo) & (score(hi) >= 0)
    for _ in range(46):
        mid = (lo + hi) / 2
        increasing = score(mid) > 0
        lo = np.where(increasing, mid, lo)
        hi = np.where(increasing, hi, mid)
    return np.where(at_lo, 0.0, np.where(at_hi, 1.0, (lo + hi) / 2))


def risk(theta, forecast):
    return (rel_entr(theta, forecast) + rel_entr(1 - theta, 1 - forecast)).sum(axis=-1)


def fixture():
    r = np.array([[0.2, 0.4], [0.5, 0.5], [0.6, 0.7]])
    p = np.array([[0.9, 0.3], [0.5, 0.5], [0.1, 0.4]])
    for prior in (0.0, 0.25, 1.0):
        truth = r + prior * (p - r)
        np.testing.assert_allclose(best_share(truth, r, p), [prior, 0.0, prior], rtol=0, atol=3e-14)


def main():
    fixture()
    manifest = json.loads((ROOT / "controlled.json").read_text())
    receipt = json.loads((ROOT / "runtime.json").read_text())
    assert receipt["controlled_sha256"] == digest(ROOT / "controlled.json")
    methods = manifest["policies"]
    wrappers = manifest["wrapper_policies"]
    rows = defaultdict(list)
    for law in manifest["laws"]:
        archive = manifest["conditions"][law]["archive"]
        assert digest(ROOT / archive) == manifest["ledgers"][archive]
        with np.load(ROOT / archive) as saved:
            for seed in manifest["seeds"]:
                prefix = f"seed_{seed}_"
                probs = saved[prefix + "probabilities"][:, :, 24:]
                true = saved[prefix + "true_probabilities"][None, 24:]
                r = probs[:, methods.index("reference")]
                p = probs[:, methods.index("proposal")]
                theta = np.broadcast_to(true, r.shape)
                share = best_share(theta, r, p)
                oracle = r + share[..., None] * (p - r)
                ideal = risk(theta, oracle)
                base = risk(theta, r)
                proposal = risk(theta, p)
                np.testing.assert_array_less(ideal, np.minimum(base, proposal) + 2e-12)
                raw_exposures = saved[prefix + "exposures"][:, :, 24:]
                for arm in ARMS:
                    exposure = raw_exposures[:, wrappers.index(arm)]
                    emitted = probs[:, methods.index(arm)]
                    feasible = r + np.minimum(share, exposure)[..., None] * (p - r)
                    actual = risk(theta, emitted)
                    feasible_risk = risk(theta, feasible)
                    within = actual - feasible_risk
                    budget = feasible_risk - ideal
                    assert np.min(within) > -2e-12 and np.min(budget) > -2e-12
                    np.testing.assert_allclose(
                        within + budget, actual - ideal, atol=1e-14, rtol=0.0
                    )
                    material = np.max(np.abs(p - r), axis=-1) > 1e-10
                    for ci, clock in enumerate(manifest["delays"]):
                        for phase, sl in PHASES.items():
                            terms = (
                                base - actual,
                                base - proposal,
                                base - ideal,
                                budget,
                                within,
                                material & (share + 1e-10 < exposure),
                                material & (share > exposure + 1e-10),
                                material,
                            )
                            rows[law, clock, arm, phase].append([a[ci, sl].sum() for a in terms])
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        (
            "law",
            "delay",
            "policy",
            "phase",
            "mean_protected_gain",
            "mean_proposal_gain",
            "mean_oracle_gain",
            "mean_loss_to_cap",
            "mean_loss_within_cap",
            "mean_material_issues_above_optimum",
            "mean_material_issues_below_optimum",
            "mean_material_issues",
            "se_protected_gain",
            "se_loss_to_cap",
            "se_loss_within_cap",
        )
    )
    for key, data in rows.items():
        assert len(data) == 24
        mean = np.mean(data, axis=0)
        se = np.std(data, axis=0, ddof=1) / np.sqrt(len(data))
        writer.writerow((*key, *(f"{v:.8f}" for v in (*mean, *se[[0, 3, 4]]))))


if __name__ == "__main__":
    main()
