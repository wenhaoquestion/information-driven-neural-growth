"""Recompute the registered primary differences from issue probabilities in the locked ledgers."""
import csv
import gzip
import hashlib
import json
from math import fsum, log, log1p
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
SIM = ROUND / "prototype/results"
PUBLIC = ROUND / "evaluation/panels.csv.gz"


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def simulated(law):
    path = SIM / (law + ".npz")
    deltas = []
    with np.load(path) as states:
        for seed in range(91600, 91624):
            prefix = f"seed_{seed}_"
            y = states[prefix + "labels"][24:]
            assert states[prefix + "valid"][24:].all()
            p = states[prefix + "probabilities"][:, 6:8, 24:]
            ll = np.where(y, np.log(p), np.log1p(-p))
            deltas.append((ll[:, 1] - ll[:, 0]).sum(axis=(1, 2)))
    delta = np.array(deltas)
    return {"sha256": digest(path), "clock_order": ["delayed", "prompt"],
            "parent_minus_flat": delta.mean(axis=0).tolist(),
            "wins": (delta < -1e-10).sum(axis=0).tolist(),
            "per_seed": delta.tolist()}


def public():
    totals = {}
    with gzip.open(PUBLIC, "rt") as source:
        for row in csv.DictReader(source):
            if row["phase"] != "scored":
                continue
            found = totals.setdefault(row["clock"], {"n": 0, "missing": 0, "different": 0, "loss": [],
                                                     "different_from_seasonal": 0})
            a, b = float(row["p_parent"]), float(row["p_flat"])
            found["n"] += 1
            found["different"] += a != b
            found["different_from_seasonal"] += a != float(row["p_base"])
            if row["y"]:
                found["loss"].append(log(b)-log(a) if int(row["y"]) else log1p(-b)-log1p(-a))
            else:
                found["missing"] += 1
                # Equality makes both possible missing-label differences exactly zero.
                assert a == b
    for found in totals.values():
        assert found["n"] == 17516 and found["missing"] == 2936
        found["observed_parent_minus_flat"] = fsum(found.pop("loss"))
    return {"sha256": digest(PUBLIC), "clocks": totals}


if __name__ == "__main__":
    result = {"simulation": {law: simulated(law) for law in ("shared", "one_overlap", "disjoint")},
              "public": public()}
    (HERE / "primary_issues.json").write_text(json.dumps(result, indent=2) + "\n")
    print({law: v["parent_minus_flat"] for law, v in result["simulation"].items()}, result["public"])
