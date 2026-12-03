"""Read only issued forecasts, realized outcomes and signed functions for the two primaries."""
import csv
import gzip
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
PUBLIC = ROUND / "evaluation/panels.csv.gz"
SIMULATED = ROUND / "prototype/results/add_retire_old.npz"


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def simulated():
    samples = defaultdict(list)
    with np.load(SIMULATED) as ledger:
        for seed in range(91500, 91524):
            prefix = f"seed_{seed}_"
            y = ledger[prefix + "labels"][24:]
            valid = ledger[prefix + "valid"][24:].astype(bool)
            probabilities = ledger[prefix + "probabilities"]
            ids = ledger[prefix + "active_ids"]
            truth = np.sort(ledger[prefix + "true_entry_ids"][120:], axis=-1)
            for clock, delay in enumerate((2, 1)):
                losses = {}
                for policy, index in (("joint", 7), ("separate", 10)):
                    p = probabilities[clock, index, 24:]
                    losses[policy] = -np.where(y, np.log(p), np.log1p(-p))[valid].sum()
                    served = np.sort(ids[clock, index, 120:], axis=-1)
                    exact = (served == truth).all(axis=-1)
                    samples[delay, policy].append(float(exact.mean()))
                samples[delay, "difference"].append(float(losses["separate"] - losses["joint"]))
    return {delay: {
        "mean_loss_difference": np.mean(samples[delay, "difference"]),
        "fewer_nats_seeds": sum(x < 0 for x in samples[delay, "difference"]),
        "final_exact_fraction": {m: np.mean(samples[delay, m]) for m in ("joint", "separate")}
    } for delay in (2, 1)}


def public():
    records = defaultdict(list)
    with gzip.open(PUBLIC, "rt") as source:
        for row in csv.DictReader(source):
            if row["phase"] != "scored":
                continue
            a, b = float(row["p_separate"]), float(row["p_joint"])
            gains = (math.log1p(-b) - math.log1p(-a), math.log(b) - math.log(a))
            label = row["y"]
            delta = gains[int(label)] if label else 0.
            records[row["clock"]].append((delta, delta if label else min(gains),
                                          delta if label else max(gains), not bool(label)))
    return {k: dict(zip(("observed", "lower", "upper", "missing"),
                        map(math.fsum, zip(*v)), strict=True)) for k, v in records.items()}


if __name__ == "__main__":
    result = {"inputs_sha256": {f.name: digest(f) for f in (PUBLIC, SIMULATED)},
              "simulated": simulated(), "public": public()}
    (HERE / "primary_from_issues.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
