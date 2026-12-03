"""Read original weak-stream probability and event ledgers to relate single reviews to service."""

from collections import Counter, defaultdict
import csv
import gzip
import hashlib
from itertools import groupby
import json
from pathlib import Path

import numpy as np


RESULTS = Path(__file__).resolve().parents[1] / "prototype" / "results"
ARMS = ("coarse_h1", "fitted_h1", "coarse_h8", "fitted_h8", "fine_h8", "named_h1", "named_h8")


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def ranks_and_work(record, clock, policy, counts):
    path = record["clocks"][str(clock)]["policies"][policy]
    target = record["named_tuple_id"]
    is_correct_anchor = path["commission"]["anchor_id"] == record["U"]
    reviews = {review["origin"]: review for review in path["reviews"]}
    for rank in path["rankings"]:
        # All four literal realized history blocks come from the persistent phase.
        if not (
            is_correct_anchor
            and rank["incumbent_id"] == 0
            and len(rank["history_block_ids"]) == 4
            and min(rank["history_block_ids"]) >= 56
        ):
            continue
        counts["available"] += 1
        review = reviews.get(rank["block_id"])
        if review is None:
            assert not rank["strict"]
            continue
        correct = review["nominee_id"] == target
        counts["opened"] += 1
        counts["target"] += correct
        counts["upper_target"] += correct and review["qualified"]
        counts["installed_target"] += correct and review["installed"]
        counts["upper_other"] += not correct and review["qualified"]
    work = path["work"]["scored"]
    for key in (
        "shadow_panels",
        "used_shadow_panels",
        "discarded_shadow_panels",
        "fit_derivative_evaluations",
        "ranked_representations",
        "history_searches",
    ):
        counts[key] += work[key]
    assert work["shadow_panels"] == work["used_shadow_panels"] + work["discarded_shadow_panels"]


def main():
    manifest = json.loads((RESULTS / "controlled.json").read_text())
    for field, source in (("ledgers", "weak.npz"), ("event_ledgers", "weak.jsonl.gz")):
        assert manifest[field][source] == sha(RESULTS / source)
    seeds = manifest["seeds"]
    assert seeds == list(range(91700, 91724))
    methods = manifest["policies"]
    clocks = manifest["delays"]
    totals = np.empty((len(seeds), len(clocks), len(methods)))
    states = defaultdict(Counter)
    reference = {}
    with (RESULTS / "seed_scores.csv").open() as handle:
        for row in csv.DictReader(handle):
            if row["law"] == "weak" and row["window"] == "full" and row["policy"] in methods:
                reference[int(row["seed"]), int(row["delay"]), row["policy"]] = float(
                    row["observed_nats"]
                )
    with (
        np.load(RESULTS / "weak.npz") as panels,
        gzip.open(RESULTS / "weak.jsonl.gz", "rt") as events,
    ):
        for si, (seed, line) in enumerate(zip(seeds, events, strict=True)):
            record = json.loads(line)
            assert record["seed"] == seed
            prefix = f"seed_{seed}_"
            y = panels[prefix + "labels"][24:]
            assert np.all(panels[prefix + "valid"][24:]) and y.shape == (192, 64)
            p = panels[prefix + "probabilities"][:, :, 24:]
            actual = -np.where(y, np.log(p), np.log1p(-p)).sum(axis=(-1, -2))
            totals[si] = actual
            ids = panels[prefix + "residual_tuple_ids"]
            target = record["named_tuple_id"]
            for ci, clock in enumerate(clocks):
                for mi, policy in enumerate(methods):
                    np.testing.assert_allclose(
                        actual[ci, mi], reference[seed, clock, policy], rtol=0.0, atol=2e-10
                    )
                    if policy not in ARMS:
                        continue
                    counts = states[clock, policy]
                    ranks_and_work(record, clock, policy, counts)
                    kind = np.where(
                        ids[ci, mi, 56:] == 0,
                        "empty",
                        np.where(ids[ci, mi, 56:] == target, "target", "other"),
                    )
                    for name, spell in groupby(kind):
                        counts[name + "_runs"] += 1
                        counts[name + "_issues"] += sum(1 for _ in spell)
    for ci, clock in enumerate(clocks):
        print(
            "Weak mean observed nats, fit8 minus comparator, paired normal 95% interval, seeds below/tied/above",
            clock,
        )
        for mi, policy in enumerate(methods):
            delta = totals[:, ci, methods.index("fitted_h8")] - totals[:, ci, mi]
            mean, half = np.mean(delta), 1.96 * np.std(delta, ddof=1) / np.sqrt(len(seeds))
            print(
                policy,
                f"{mean:.3f} [{mean - half:.3f},{mean + half:.3f}]",
                (delta < -1e-8).sum(),
                (abs(delta) <= 1e-8).sum(),
                (delta > 1e-8).sum(),
            )
        print("Pure-change empty-incumbent opportunities and full weak-path accounting", clock)
        for policy in ARMS:
            c = states[clock, policy]
            print(policy, dict(sorted(c.items())))
            assert (
                sum(c[name + "_issues"] for name in ("empty", "other", "target"))
                == len(seeds) * 160
            )


if __name__ == "__main__":
    main()
