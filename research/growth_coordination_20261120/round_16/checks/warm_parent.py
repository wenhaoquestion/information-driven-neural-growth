"""Identify the 2025 parent from the original 2017–24 archive, before reading any targets."""
import csv
import gzip
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "round_15/evaluation/panels.csv.gz"
EDITION = "c8b002489229975e6e012f9b4fee23a33206b2d10e8e2e047dec58a73717e6f0"
AXES = [0] * 23 + [1] * 3 + [2]
NAMES = [f"hour>={cut}" for cut in range(1, 24)] + ["weekday", "Saturday", "Sunday", "north"]
PAIRS = [(i, j) for i, j in itertools.combinations(range(27), 2) if AXES[i] != AXES[j]]
OFFSETS = [-1., -.5, .5, 1.]


def signed_shifts():
    cells = []
    for hour, day, direction in itertools.product(range(24), range(3), range(2)):
        bits = [hour >= h for h in range(1, 24)] + [day == d for d in range(3)] + [direction == 0]
        signs = 2 * np.array(bits) - 1
        cells.append([signs[i] * signs[j] * b for i, j in PAIRS for b in OFFSETS])
    return np.array(cells)


def run():
    with SOURCE.open("rb") as source:
        assert hashlib.file_digest(source, "sha256").hexdigest() == EDITION
    shifts = signed_shifts()
    assert shifts.shape == (144, 380)
    scores = {clock: np.zeros(380) for clock in ("prompt", "delayed")}
    result = {}
    with gzip.open(SOURCE, "rt") as stream:
        groups = itertools.groupby(csv.DictReader(stream), key=lambda row: (row["clock"], int(row["block"])))
        for (clock, block), rows in groups:
            q = np.full(144, np.nan)
            count = np.zeros(144, dtype=int)
            positives = np.zeros(144, dtype=int)
            for row in rows:
                cell, probability = int(row["cell"]), float(row["p_base"])
                if np.isfinite(q[cell]):
                    assert q[cell] == probability
                q[cell] = probability
                if row["y"] != "":
                    count[cell] += 1
                    positives[cell] += int(row["y"])
            assert np.isfinite(q).all()
            eta = np.log(q) - np.log1p(-q)
            cost = np.logaddexp(0, eta[:, None] + shifts) - np.logaddexp(0, eta)[:, None]
            scores[clock] *= 2 ** (-.25)
            scores[clock] += (positives[:, None] * shifts - count[:, None] * cost).sum(axis=0)
            issue = block + (2 if clock == "delayed" else 1)
            if issue in (72, 96):
                rounded = scores[clock].round(12)
                order = np.argsort(-rounded, kind="stable")
                top, second = map(int, order[:2])
                pair = PAIRS[top // 4]
                rec = {"last_released": row["month"], "settled_in_last_block": int(count.sum()),
                       "anchor_id": top + 1 if rounded[top] > 0 else 0,
                       "best_nonempty_id": top + 1, "predictors": [NAMES[i] for i in pair],
                       "coefficient": OFFSETS[top % 4], "gain_against_empty": scores[clock][top],
                       "margin_over_second_nonempty": scores[clock][top] - scores[clock][second]}
                result[f"{2023 if issue == 72 else 2025}-{clock}"] = rec
    assert all(result["2023-" + clock]["anchor_id"] == 0 for clock in scores)
    return {"warm_forecast_panel_sha256": EDITION, "commissions": result}


if __name__ == "__main__":
    payload = json.dumps(run(), indent=2) + "\n"
    (HERE / "warm_parent.json").write_text(payload)
    print(payload)
