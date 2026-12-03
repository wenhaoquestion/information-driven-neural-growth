"""Sum the registered comparisons directly from archived original issues and selected shifts."""
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
PUBLIC = HERE.parent / "evaluation"
WEAK = HERE.parent / "prototype/results/weak.npz"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def study():
    rows = []
    with np.load(WEAK) as states:
        for seed in range(91700, 91724):
            tag = f"seed_{seed}_"
            p = states[tag + "probabilities"][:, [1, 4, 6, 7, 8], 24:]
            y = states[tag + "labels"][24:]
            assert states[tag + "valid"][24:].all()
            # Axes: seed, clock; fitted H8 versus anchor, bank, coarse H8, fitted H1.
            losses = -np.where(y, np.log(p), np.log1p(-p)).sum(axis=(2, 3))
            rows.append(losses[:, [-1]] - losses[:, :-1])
    a = np.array(rows)
    return {"comparators": ["warm_anchor", "bank", "coarse8", "fit1"], "clocks": ["delayed", "prompt"],
            "mean_differences": a.mean(axis=0).tolist(), "lower_loss_seeds": (a < -1e-10).sum(axis=0).tolist(),
            "paired_95_halfwidth": (1.96 * a.std(axis=0, ddof=1) / math.sqrt(len(a))).tolist(),
            "per_seed": a.tolist()}


def holdout():
    samples = defaultdict(list)
    shifts, hits, counts = Counter(), Counter(), Counter()
    with gzip.open(PUBLIC / "panels.csv.gz", "rt") as stream:
        for r in csv.DictReader(stream):
            if r["phase"] != "scored":
                continue
            clock = r["clock"]
            counts[clock] += 1
            y = int(r["y"])
            a = float(r["p_fit8"])
            for arm in ("coarse8", "fit1", "fixed_fit", "bank", "base"):
                b = float(r["p_" + arm])
                samples[clock, arm].append(math.log(b)-math.log(a) if y else math.log1p(-b)-math.log1p(-a))
    with gzip.open(PUBLIC / "schedule.csv.gz", "rt") as stream:
        for r in csv.DictReader(stream):
            key = r["clock"], r["arm"]
            shifts[key] += 1
            hits[key] += int(r["y"])
    assert set(counts.values()) == {35080} and set(shifts.values()) == {1746}
    return {clock: {"settled": counts[clock], "fit8_minus": {arm: math.fsum(v) for (c, arm), v in samples.items() if c == clock},
                    "shift_hits": {arm: n for (c, arm), n in hits.items() if c == clock}} for clock in counts}


if __name__ == "__main__":
    inputs = (WEAK, PUBLIC / "panels.csv.gz", PUBLIC / "schedule.csv.gz")
    result = {"input_sha256": {p.name: sha(p) for p in inputs}, "weak": study(), "public": holdout()}
    (HERE / "primary_issues.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result["weak"]["mean_differences"], result["public"])
