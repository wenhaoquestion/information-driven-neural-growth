"""Project calendar triples onto all two-factor logit corrections using only support counts."""
import csv
import gzip
import hashlib
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "evaluation/source/direction_reasons.csv.gz"
TRIPLES = [(cut, target_day) for cut in range(1, 24) for target_day in range(3)]
DAYS = ("weekday", "Saturday", "Sunday")


def month_counts():
    result = defaultdict(lambda: np.zeros((24, 3, 2), dtype=int))
    with gzip.open(SOURCE, "rt") as stream:
        for row in csv.DictReader(stream):
            stamp = datetime.fromisoformat(row["timestamp"])
            assert stamp.year == 2025
            month = result[stamp.strftime("%Y-%m")]
            if row["reason"] == "accepted":
                day = max(0, stamp.weekday() - 4)
                direction = ("north", "south").index(row["direction"])
                month[stamp.hour, day, direction] += 1
    for counts in result.values():
        assert np.array_equal(counts[:, :, 0], counts[:, :, 1])
    return result


def project(counts):
    weights = counts[:, :, 0]
    hour, day = np.nonzero(weights)
    freq = weights[hour, day]
    design = np.column_stack([np.eye(24)[hour], np.eye(3)[day]])
    target = np.column_stack([np.where(hour >= cut, 1, -1) * np.where(day == target_day, 1, -1)
                              for cut, target_day in TRIPLES])
    root_w = np.sqrt(freq)[:, None]
    coefficients, _, rank, _ = np.linalg.lstsq(root_w * design, root_w * target, rcond=None)
    residual = target - design @ coefficients
    fraction = np.average(residual ** 2, weights=freq, axis=0)
    assert np.max(np.abs(design.T @ (freq[:, None] * residual))) < 1e-7
    # Each observed hour × day has both directions. Direction-even fits are saturated.
    full_rank = 2 * len(freq)
    pair_rank = len(freq) + int(rank)
    augmented = np.column_stack([design, target])
    assert np.linalg.matrix_rank(augmented) == len(freq)
    return {"direction_rows": int(counts.sum()), "cells": full_rank,
            "two_way_dimension": pair_rank, "additional_dimensions": full_rank - pair_rank,
            "fractions": {f"hour>={cut} x {DAYS[target_day]} x direction": float(f)
                          for (cut, target_day), f in zip(TRIPLES, fraction, strict=True)}}


def main():
    balanced = project(np.ones((24, 3, 2), dtype=int))
    predicted = [4 * cut * (24-cut) / 24**2 * 8/9 for cut, _ in TRIPLES]
    assert np.allclose(list(balanced["fractions"].values()), predicted, rtol=0, atol=1e-12)
    counts = month_counts()
    groups = {k: project(v) for k, v in sorted(counts.items())}
    pooled = project(sum(counts.values()))
    with SOURCE.open("rb") as source:
        source_hash = hashlib.file_digest(source, "sha256").hexdigest()
    result = {"source_sha256": source_hash, "complete_equal_weight": balanced,
              "months": groups, "pooled_by_valid_rows": pooled}
    (HERE / "lower_order_span.json").write_text(json.dumps(result, indent=2) + "\n")
    for k, group in {"balanced": balanced, **groups, "pooled": pooled}.items():
        fractions = group["fractions"]
        print(k, group["two_way_dimension"], group["additional_dimensions"],
              min(fractions.values()), max(fractions.values()),
              [name for name, value in fractions.items() if value < 1e-12])


if __name__ == "__main__":
    main()
