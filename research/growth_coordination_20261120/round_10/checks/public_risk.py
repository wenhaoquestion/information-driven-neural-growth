"""Simultaneous uncertainty bounds for Seattle's cumulative conditional loss contrasts."""

import csv
import gzip
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "evaluation"


def radius(squared_width, error):
    # Gaussian mixture of Hoeffding processes with λ ~ N(0,1).
    scale = 1 + squared_width / 4
    return math.sqrt(scale * (2 * math.log(1 / error) + math.log(scale)))


def main():
    registered = json.loads((STUDY / "results.json").read_bytes())
    ledger = STUDY / "ledgers/seattle.csv.gz"
    with ledger.open("rb") as raw:
        assert hashlib.file_digest(raw, "sha256").hexdigest() == registered["ledger_sha256"]
    arms = list(registered["loss_nats"])
    logits = []
    targets = []
    with gzip.open(ledger, "rt", newline="") as f:
        for row in csv.DictReader(f):
            values = []
            for arm in arms:
                if "eta_" + arm in row:
                    value = float(row["eta_" + arm])
                else:
                    p = float(row["p_" + arm])
                    value = math.log(p) - math.log1p(-p)
                assert math.isfinite(value)
                values.append(value)
            logits.append(values)
            targets.append(int(row["y"]))
    logits = np.asarray(logits)
    labels = np.array(targets)
    loss = np.logaddexp(0, (1 - 2 * labels[:, None]) * logits)
    pairs = list(combinations(range(len(arms)), 2))
    experiments = []
    for i, j in pairs:
        delta = math.fsum(loss[:, i] - loss[:, j])
        assert abs(delta - registered["paired_nats"][arms[i]][arms[j]]) < 1e-8
        variation = math.fsum((logits[:, i] - logits[:, j]) ** 2)
        widths = {"individual95": radius(variation, 0.05),
                  "all_pairs95": radius(variation, 0.05 / len(pairs))}
        experiments.append(dict(first=arms[i], second=arms[j], delta=delta, squared_width=variation,
            **{key: [delta - half, delta + half] for key, half in widths.items()}))
    out = dict(hours=len(labels), pairs=len(pairs), alpha=0.05, normal_prior_precision=1,
               ledger_sha256=registered["ledger_sha256"], contrasts=experiments)
    (HERE / "public_risk.json").write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
    for row in experiments:
        if "compressed" in (row["first"], row["second"]):
            print(row["first"], row["second"], *(round(x, 3) for x in row["all_pairs95"]))


if __name__ == "__main__":
    main()
