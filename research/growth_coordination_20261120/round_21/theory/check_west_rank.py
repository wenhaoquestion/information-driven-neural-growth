"""West-only schedules: geometry, counterexample, and read-only original allocation audit."""

import argparse
import csv
import gzip
import hashlib
import json
from collections import defaultdict
from itertools import groupby, product
from pathlib import Path

import numpy as np
from scipy.special import expit, logit, rel_entr

from check_learning import M, H, V, X


ROUND = Path(__file__).resolve().parents[1]


def file_digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def bernoulli_kl(truth, forecast):
    return rel_entr(truth, forecast) + rel_entr(1 - truth, 1 - forecast)


def slots(p, k):
    return np.argsort(-p, kind="stable")[:k]


def finite():
    t = expit(logit(M) + X)
    for b in (-1.5, -1.0, -0.125, 0.0, 0.5, 1.5):
        p = expit(logit(M) + b)
        np.testing.assert_array_equal(np.argsort(M, kind="stable"), np.argsort(p, kind="stable"))
    for lo, hi in product((-1.0, 0.0, 1.5), repeat=2):
        p = expit(logit(M) + np.where(X < 0, lo, hi))
        for k in range(len(p) + 1):
            regret = sum(t[slots(t, k)]) - sum(t[slots(p, k)])
            bound = min(k, len(p) - k, np.sqrt(k * bernoulli_kl(t, p).sum()))
            assert -1e-15 <= regret <= bound + 2e-15
    # A panel consisting of six high-m X-positive and 58 lower-m X-negative hours.
    strata = np.array([M[(V == 1) & (H == 1)][0], M[(V == 1) & (H == -1)][0]])
    truth = expit(logit(strata) + np.array([1.0, -1.0]))
    moved = expit(logit(strata) + np.array([-1.5, -1.0]))
    save = (bernoulli_kl(truth, strata) - bernoulli_kl(truth, moved)) @ np.array([6, 58])
    h = 6 * (truth[1] - truth[0])
    assert strata[0] > strata[1] and moved[0] < moved[1] and save > 3.86 and h < -2.84
    print("Legal heterogeneous panel, A nats saved, expected west-hit gain", save, h)
    eps = 0.001
    t = np.array([0.5 + eps, 0.5 - eps])
    q = np.array([0.5 - eps**2, 0.5 + eps**2])
    ratio = np.ptp(t) / np.sqrt(bernoulli_kl(t, q).sum())
    assert 0.998 < ratio <= 1
    print("Two-hour sharp-bound ratio", ratio)


def public():
    folder = ROUND / "evaluation"
    receipt = json.loads((folder / "execution_receipt.json").read_text())
    panels = folder / "panels.csv.gz"
    assert receipt["status"] == "passed" and file_digest(panels) == receipt["sha256"][panels.name]
    arms = ("base", "root", "warm_root", "a_support", "legacy", "bank", "rolling")
    selections = {}
    stats = defaultdict(lambda: np.zeros(5))
    with gzip.open(folder / "source" / "assessment.csv.gz", "rt") as f:
        ys = {
            r["timestamp"]: int(r["west"]) if r["west"] in ("0", "1") else -1
            for r in csv.DictReader(f)
        }
    with gzip.open(panels, "rt") as f:
        records = (r for r in csv.DictReader(f) if r["phase"] == "scored")
        for (sc, cl, mo), group in groupby(
            records, key=lambda r: (r["scenario"], r["clock"], r["month"])
        ):
            rows = list(group)
            stamps = [r["timestamp"] for r in rows]
            hashed = [
                hashlib.sha256(f"BGT-R15-allocation-v1|{s}|west".encode()).digest() for s in stamps
            ]
            y = np.array([ys[s] for s in stamps])
            p = {name: np.array([float(r["m_" + name]) for r in rows]) for name in arms}
            k = len(rows) // 10

            def rank(a):
                return sorted(range(len(a)), key=lambda i: (-a[i], hashed[i], stamps[i]))[:k]

            base = rank(p["base"])
            for arm in arms:
                ids = rank(p[arm])
                selected = [stamps[i] for i in ids]
                selections[sc, cl, mo, arm] = selected
                if arm in ("root", "warm_root"):
                    assert ids == base
                before = set(base)
                after = set(ids)
                known = y >= 0
                base_loss = np.where(
                    y[known] == 1, -np.log(p["base"][known]), -np.log1p(-p["base"][known])
                )
                arm_loss = np.where(
                    y[known] == 1, -np.log(p[arm][known]), -np.log1p(-p[arm][known])
                )
                stats[sc, cl, arm] += np.array(
                    [
                        int(before != after),
                        len(after - before),
                        sum(y[i] == 1 for i in ids),
                        sum(y[i] < 0 for i in ids),
                        (base_loss - arm_loss).sum(),
                    ]
                )
    archived = defaultdict(list)
    with gzip.open(folder / "schedule.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            if r["design"] == "west" and r["arm"] in arms:
                archived[r["scenario"], r["clock"], r["month"], r["arm"]].append(
                    (int(r["rank"]), r["timestamp"])
                )
    assert len(archived) == len(selections) == 4 * 48 * len(arms)
    for key, current in selections.items():
        assert current == [s for _, s in sorted(archived[key])]
    for key in sorted(stats):
        print(
            "public",
            *key,
            "months changing the hour set vs base, hours replaced, known hits, unknown A, all-known A gain vs base",
            *stats[key],
        )


def controlled():
    folder = ROUND / "prototype" / "results"
    manifest = json.loads((folder / "controlled.json").read_text())
    axes = manifest["policies"]
    bank = axes.index("bank")
    grow, legacy, base, root, fixed = (
        axes.index(n) for n in ("a_support", "legacy", "base", "root", "warm_root")
    )
    ranks = np.zeros((192, 64), dtype=int)
    for h in range(192):
        order = sorted(
            range(64),
            key=lambda i: (hashlib.sha256(f"R19-synthetic|{24 + h}|{i}|N".encode()).digest(), i),
        )
        ranks[h, order] = np.arange(64)
    count = 0
    with np.load(folder / "issued_schedules.npz") as issued:
        for stem, item in manifest["conditions"].items():
            path = folder / item["archive"]
            # The compressed file and the manifest's original per-condition digest agree.
            assert manifest["ledgers"][path.name] == file_digest(path)
            total = np.zeros((2, 5))
            with np.load(path) as arr:
                for seed in manifest["seeds"]:
                    pre = f"seed_{seed}_"
                    probs = arr[pre + "a_probabilities"][:, :, 24:]
                    truth = arr[pre + "true_a"][24:]
                    picks = np.lexsort((np.broadcast_to(ranks, probs.shape), -probs), axis=-1)[
                        ..., :6
                    ]
                    stored = issued[f"{stem}_{seed}_assignments"]
                    np.testing.assert_array_equal(2 * picks, stored[:, :, 0])
                    for arm in (root, fixed):
                        np.testing.assert_array_equal(picks[:, arm], picks[:, base])
                    latent = np.broadcast_to(truth, probs.shape)
                    expected = np.take_along_axis(latent, picks, axis=-1).sum(axis=-1)
                    best = np.sort(truth, axis=-1)[:, -6:].sum(axis=-1)
                    gap = best - expected
                    bound = np.minimum(
                        6, np.sqrt(6 * np.maximum(0, bernoulli_kl(latent, probs).sum(axis=-1)))
                    )
                    assert gap.min() > -1e-13 and (gap - bound).max() < 1e-12
                    changes = (
                        np.sort(picks[:, grow], axis=-1) != np.sort(picks[:, legacy], axis=-1)
                    ).any(axis=-1)
                    loss = bernoulli_kl(latent, probs)
                    total += np.stack(
                        [
                            changes.sum(axis=-1),
                            *(gap[:, a].sum(axis=-1) for a in (base, legacy, grow, bank)),
                        ],
                        axis=1,
                    )
                    count += np.prod(gap.shape)
            print(
                "controlled",
                stem,
                "delay 2/1, issue sets changed vs legacy, true busy hits left to oracle per seed: base/legacy/grow/bank",
                total / len(manifest["seeds"]),
            )
    print(
        "Busy regret inequality and archived west-only assignments verified on",
        count,
        "synthetic arm-issues.",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--controlled", action="store_true")
    parser.add_argument("--public", action="store_true")
    options = parser.parse_args()
    finite()
    if options.public:
        public()
    if options.controlled:
        controlled()
