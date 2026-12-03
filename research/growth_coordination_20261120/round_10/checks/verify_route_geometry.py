"""Check every stored ranking directly on all feasible cells, using forecast features."""

from collections import defaultdict
from datetime import datetime, timedelta
import itertools
import json
from pathlib import Path
import random
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
COORD = HERE.parents[1]
sys.path.insert(0, str(COORD.parent / "continuation_20261120/application"))
from features import feature_bits, LAG_THRESHOLDS


def grid_points(router):
    leaves = defaultdict(list)
    for month, weekday in itertools.product(range(1, 13), (0, 5, 6)):
        day = datetime(2024, month, 1)
        day += timedelta(days=(weekday - day.weekday()) % 7)
        for hour, lag in itertools.product(range(24), (None, 0, *LAG_THRESHOLDS)):
            bits = feature_bits(day.replace(hour=hour), weekday == 0, lag)
            route = 0
            while route in router:
                feature, left = router[route]
                route = left + bits[feature]
            leaves[route].append([2 * int(bit) - 1 for bit in bits])
    return leaves


def validate():
    source = json.loads((COORD / "round_09/evaluation/new_source/results.json").read_bytes())["streams"]["seattle"]
    stored = json.loads((HERE / "route_geometry.json").read_bytes())
    case_map = {(r["route"], tuple(r["target"])): r for r in stored["cases"]}
    router = {int(r): v for r, v in source["shared_work"]["router_splits"].items()}
    checked = 0
    for route, grid in grid_points(router).items():
        # Integer-valued doubles allow BLAS matrix multiplication. Each dot
        # product below is bounded by 7,776 × 4 × 24² × (2 × 46 × 4) < 2^53.
        z = np.array(grid, dtype=np.float64)
        pairs = source["allowed_pairs"][str(route)]
        left, right = np.transpose(pairs)
        rng = random.Random(910271 + route)
        s = np.array([[1 if rng.getrandbits(1) else -1 for _ in range(4)]
                      for _ in range(z.shape[1])], dtype=np.float64)
        gram = s @ s.T
        proj = z @ gram
        exact_features = z[:, left] * z[:, right]
        sketch_features = z[:, left] * proj[:, right] + z[:, right] * proj[:, left] - 2 * gram[left, right]
        centers = np.zeros_like(z)
        for lo, hi in ((0, 23), (23, 34), (34, 37), (37, 45)):
            levels = np.unique(z[:, lo:hi], axis=0)
            centers[:, lo:hi] = len(levels) * z[:, lo:hi] - levels.sum(axis=0)
        target_values = centers[:, left] * centers[:, right]
        cross = target_values.T @ target_values
        energy = np.diag(cross)
        for arm, features in (("exact", exact_features), ("sketch", sketch_features)):
            all_scores = np.abs(target_values.T @ features)
            for idx, (pair, scores) in enumerate(zip(pairs, all_scores, strict=True)):
                chosen = int(scores.argmax())
                highest = scores[chosen]
                numerator = int(cross[idx, chosen]) ** 2
                denominator = int(energy[idx]) * int(energy[chosen])
                reported = case_map[route, tuple(pair)][arm]
                assert reported == dict(choice=pairs[chosen], tied=int((scores == highest).sum()),
                    target_among_ties=bool(scores[idx] == highest), same_pair=chosen == idx,
                    proportional=numerator == denominator, zero_signal=numerator == 0,
                    retained_fraction=numerator / denominator)
                checked += 1
    assert checked == 2 * len(case_map)
    print(f"Matched all {checked} rankings, ties, choices and information fractions.")


if __name__ == "__main__":
    validate()
