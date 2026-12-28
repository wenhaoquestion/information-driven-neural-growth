"""Self-check receipts, recompute prices and inspect selection after scoring.

With no arguments uses only committed files and the standard library.
With a replay directory also checks the panel and diagnoses the drift law.
"""
import csv
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
from statistics import mean, stdev
import sys

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"
N = 48


def verify(ok, what):
    if not ok:
        raise ValueError(what)


def check(directory, hashes):
    for name, expected in hashes.items():
        verify(sha256((directory / name).read_bytes()).hexdigest() == expected, name)


def load(name):
    return json.loads((EVIDENCE / name).read_text())


def charge(reads, edits, fits):
    return (reads / 256 * 0.025 + edits * 0.04 + fits * 0.0001) / 96


def near(a, b):
    verify(isclose(a, b, rel_tol=1e-12, abs_tol=1e-12), (a, b))


def rows(file):
    with (EVIDENCE / file).open() as f:
        return list(csv.DictReader(f))


def audit():
    receipt, lock, seal = (load(f"{name}.json") for name in ("receipt", "lock", "seal"))
    check(EVIDENCE, receipt["files"] | {"lock.json": seal["files"]["lock.json"],
                                        "tuning.csv": lock["tuning"]})
    check(ROOT, seal["source"])
    verify(seal["source"] == lock["source"], "lock source")
    ledger, trials, report = rows("paired.csv"), rows("tuning.csv"), load("summary.json")
    verify(len(ledger) == 6 * 11 * N and len(report) == 6, "coverage")
    for method in seal["methods"]:
        candidates = [r for r in trials if r["method"] == method]
        counts = [sum(int(c[field]) for c in candidates) for field in ("reads", "edits", "fits")]
        verify(counts == lock["costs"][method], method)
        for c in candidates:
            work = (int(c[k]) for k in ("reads", "edits", "fits"))
            near(float(c["mse"]) + charge(*work) / 8, float(c["score"]))
        best = min(candidates, key=lambda c: float(c["score"]))
        cfg = [float(best[k]) for k in ("a", "blend", "shrink")]
        if method in ("mirror", "indexed"):
            cfg = lock["config"]["wire"]
        verify(cfg == lock["config"][method], method)
    for law, summary in report.items():
        values = {}
        for method in seal["methods"]:
            sample = [r for r in ledger if (r["method"], r["law"]) == (method, law)]
            verify([int(r["seed"]) for r in sample] == list(range(1000, 1048)), (law, method))
            paid = []
            for r in sample:
                amount = charge(*(int(r[k]) for k in ("reads", "edits", "fits")))
                before = float(r["mse"]) + amount
                near(before, float(r["before_tuning"]))
                paid.append(before + charge(*lock["costs"][method]) / N)
                near(paid[-1], float(r["score"]))
            values[method] = paid
            ref = summary["results"][method]
            near(mean(paid), ref["score"])
            diff = [p - w for p, w in zip(paid, values["wire"])]
            band = 3 * stdev(diff) / N ** 0.5
            near(mean(diff), ref["paid"]["mean"])
            near(mean(diff) - band, ref["paid"]["lower"])
            near(mean(diff) + band, ref["paid"]["upper"])
            verify(sum(d > 1e-12 for d in diff) == ref["paid"]["wins"], "wins")
            if law == "drift":
                print(f"{method:8} {mean(paid):.6f}   {mean(diff):+.6f} ± {band:.6f}")
    print("Verified 3,168 scores, tuning and source receipts.")


def explain(directory):
    """Exploratory. No extra trials. The teacher is used only after scoring."""
    import numpy as np
    from experiment import CONF, signal
    from neuron import H, METHODS, WIDTH

    check(directory, load("seal.json")["files"])
    lock = load("lock.json")
    choice = np.load(directory / "drift_choices.npy")
    wire, axis = (choice[METHODS.index(name)] for name in ("wire", "axis"))
    verify(lock["config"]["axis"] == lock["config"]["wire"] == [0.33, 0, 0.8], "matched fit")
    mu = np.stack([signal("drift", seed)[4:] for seed in CONF])
    reward = (mu @ H.T / 8) ** 2
    oracle = reward.max(2)
    best_axis = reward[:, :, :3].max(2)
    selected = lambda ids: np.take_along_axis(reward, ids[..., None], axis=2)[..., 0]
    # Integrate fresh calibration and service noise for each past-only choice.
    gap = 0.96 * (selected(axis) - selected(wire))
    benefit = 0.96 * (oracle - best_axis)
    regret = 0.96 * (oracle - selected(wire))
    axis_regret = 0.96 * (best_axis - selected(axis))
    np.testing.assert_allclose(gap, regret - benefit - axis_regret, atol=1e-14)
    for title, values in [("oracle opportunity", benefit), ("wire gap to menu", regret),
                          ("axis gap to three", axis_regret), ("wire minus axis", gap)]:
        print(f"{title:22} {values.mean():+.7f} ± {3 * values.mean(1).std(ddof=1)/N**0.5:.7f}")
    for width in range(1, 4):
        mask = WIDTH[wire] == width
        print("wire fan-in, tasks, contribution", width, mask.sum(), (gap * mask).mean())
    counts = np.load(directory / "drift_resources.npy")
    wire_work = counts[0].sum(0)
    mirror_work = counts[METHODS.index("mirror")].sum(0)
    for scope in ("deployment", "including tuning"):
        crossing = 0.025 * (mirror_work[0] - wire_work[0]) / (256 * wire_work[1])
        print(f"mirror edit break-even {scope} {crossing:.7f}")
        wire_work += lock["costs"]["wire"]
        mirror_work += lock["costs"]["mirror"]
    # Reprice the already-issued axis predictions as if every address change
    # physically removed one wire and installed another. No refit or retuning.
    changes = lambda ids: 2 * (ids[:, 1:] != ids[:, :-1]).sum(axis=1)
    flips = changes(axis)
    # Recover the unrecorded tuning flip counts by replaying the same choices.
    from experiment import DEV, inputs
    from neuron import grid, issue
    data = inputs("drift", DEV)
    dev_flips = sum(int(changes(issue("axis", cfg, data)[0]).sum()) for cfg in grid("axis"))
    drift = [r for r in rows("paired.csv") if r["law"] == "drift"]
    scores = lambda name: np.array([float(r["score"]) for r in drift if r["method"] == name])
    delta = scores("axis") + 0.04 * (flips + dev_flips / N) / 96 - scores("wire")
    print("physical axis mean test flips and total tuning flips", flips.mean(), dev_flips)
    print(f"physical axis minus wire J {delta.mean():+.7f} ± {3 * delta.std(ddof=1)/N**0.5:.7f}")


if __name__ == "__main__":
    audit()
    if len(sys.argv) == 2:
        explain(Path(sys.argv[1]))
