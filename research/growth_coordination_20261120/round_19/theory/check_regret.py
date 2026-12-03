"""Check expected exclusive-hit regret against joint KL on the original controlled panels."""

from collections import defaultdict
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.special import rel_entr


RESULTS = Path(__file__).resolve().parents[1] / "prototype" / "results"
K = 6


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def total_top(scores):
    return np.partition(scores, -K, axis=-1)[..., -K:].sum(axis=-1)


def fixture():
    # One slot, one hour. Tiny incorrect orientation reverses the decision.
    for epsilon in (0.01, 0.001, 0.0001):
        d = 1 - epsilon**2
        true = np.array([(1 - d) / 2, d * (0.5 + epsilon), d * (0.5 - epsilon), (1 - d) / 2])
        forecast = np.array(
            [(1 - d) / 2, d * (0.5 - epsilon**2), d * (0.5 + epsilon**2), (1 - d) / 2]
        )
        gap = true[1] - true[2]
        cap = np.sqrt(2 * rel_entr(true, forecast).sum())
        assert 0 < gap < cap and gap / cap > 1 - 3 * epsilon


def run():
    fixture()
    manifest = json.loads((RESULTS / "controlled.json").read_text())
    assert json.loads((RESULTS / "runtime.json").read_text())["controlled_sha256"] == digest(
        RESULTS / "controlled.json"
    )
    arms = manifest["policies"]
    table = defaultdict(list)
    max_violation = 0.0
    with np.load(RESULTS / "issued_schedules.npz") as schedule:
        for law in manifest["laws"]:
            archive = manifest["conditions"][law]["archive"]
            assert digest(RESULTS / archive) == manifest["ledgers"][archive]
            with np.load(RESULTS / archive) as data:
                for seed in manifest["seeds"]:
                    prefix = f"seed_{seed}_"
                    prob = data[prefix + "probabilities"][:, :, 24:]
                    truth = data[prefix + "true_probabilities"][24:]
                    theta = truth[None, None]
                    ids = schedule[f"{law}_{seed}_assignments"][:, :, 0]
                    # Every registered assignment is feasible and achieves the top K
                    # value on its own forecast. Any valid common tie order works.
                    assert ids.shape == prob.shape[:3] + (K,)
                    assert np.all((ids >= 0) & (ids < 128)) and np.all(
                        np.diff(np.sort(ids // 2, axis=-1), axis=-1) > 0
                    )

                    def selected(s):
                        return np.take_along_axis(s.reshape(*s.shape[:-2], 128), ids, axis=-1)

                    exclusive = prob[..., 1:3]
                    np.testing.assert_allclose(
                        selected(exclusive).sum(axis=-1),
                        total_top(exclusive.max(axis=-1)),
                        atol=3e-14,
                        rtol=0.0,
                    )
                    got = selected(np.broadcast_to(theta[..., 1:3], exclusive.shape))
                    np.testing.assert_allclose(
                        got, schedule[f"{law}_{seed}_expected_hits"][:, :, 0], atol=2e-15, rtol=0.0
                    )
                    optimal = total_top(truth[..., 1:3].max(axis=-1))
                    regret = optimal - got.sum(axis=-1)
                    kl = rel_entr(theta, prob).sum(axis=(-1, -2))
                    assert kl.min() > -2e-12 and regret.min() > -1e-12
                    bound = np.minimum(K, np.sqrt(2 * K * np.maximum(0.0, kl)))
                    max_violation = max(max_violation, float((regret - bound).max()))
                    assert max_violation < 1e-10
                    for ci, delay in enumerate(manifest["delays"]):
                        for mi, arm in enumerate(arms):
                            for phase, sl in (
                                ("stable", slice(0, 32)),
                                ("changed", slice(32, None)),
                                ("full", slice(None)),
                            ):
                                table[law, delay, arm, phase].append(
                                    [
                                        optimal[sl].sum(),
                                        got[ci, mi, sl].sum(),
                                        regret[ci, mi, sl].sum(),
                                        bound[ci, mi, sl].sum(),
                                        kl[ci, mi, sl].sum(),
                                    ]
                                )
    print(
        "law delay policy phase | oracle expected hits / issued expected hits / regret / sum of bounds / joint KL"
    )
    for key, rows in table.items():
        assert len(rows) == 24
        print(*key, *[f"{v:.6f}" for v in np.mean(rows, axis=0)])
    print("Maximum positive numerical violation", max_violation)


if __name__ == "__main__":
    run()
