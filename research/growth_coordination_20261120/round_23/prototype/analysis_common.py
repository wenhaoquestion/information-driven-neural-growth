"""Registration constants and paired estimates for the Round 23 controlled readout."""
import csv
import gzip
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "results"
ORIGINAL = HERE.parents[1] / "round_22/prototype"
SEEDS = tuple(range(92200, 92224))
CONDITIONS = (("common_subgroup", 2), ("common_subgroup", 1), ("persistent", 2), ("stationary", 2))
WINDOWS = {
    "full": (24, 216),
    "stable": (24, 56),
    "changed": (56, 216),
    "phase_one": (56, 120),
    "phase_two": (120, 216),
    "early_phase_one": (56, 72),
    "early_phase_two": (120, 136),
    "transient_after": (72, 216),
}
LABELS = {"common_subgroup": "Common shift then subgroup", "persistent": "Persistent subgroup",
          "stationary": "Stationary"}


def rows(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", newline="") as stream:
        yield from csv.DictReader(stream)


def write(path, values):
    values = iter(values)
    first = next(values)
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(first))
        writer.writeheader()
        writer.writerow(first)
        writer.writerows(values)


def estimate(values):
    data = np.asarray(values, dtype=float)
    assert data.shape == (len(SEEDS),) and np.all(np.isfinite(data))
    avg = float(data.mean())
    radius = 1.96 * float(data.std(ddof=1)) / np.sqrt(len(data))
    return dict(n=len(data), mean=avg, lo=float(avg-radius), hi=float(avg+radius),
                positive=int((data > 1e-8).sum()), tied=int((np.abs(data) <= 1e-8).sum()),
                negative=int((data < -1e-8).sum()))
