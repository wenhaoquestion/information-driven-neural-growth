"""Exhaustive two-term versus one-term geometry on Spokane's intended issue hours."""
from collections import Counter
import hashlib
import json
from math import sqrt
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"evaluation"))
from calendar_base import calendar_panel, month_index

AXIS = [0]*23 + [1]*11 + [2]*3
PAIRS = [(i,j) for i in range(37) for j in range(i+1,37) if AXIS[i] != AXIS[j]]
I, J = np.array(PAIRS).T
COEFFICIENTS = (-2, -1, 1, 2)  # Twice the signed logit offset.
SEAL = "d1599ecdbdf012a5cc1df5eb2472d1dc996fa0703f89bb0baa2b202b724a9589"


def signed_directions(bits):
    sign = 2*bits-1
    pairs = sign[:,I]*sign[:,J]
    # Opposite orientations have the same four available signed forecasts.
    return pairs * pairs[0]


def weighted_median(hist):
    n = sum(hist.values())
    middle = ((n-1)//2, n//2)
    values = []
    count = 0
    for v, freq in sorted(hist.items()):
        values.extend(v for rank in middle if count <= rank < count+freq)
        count += freq
    return values


def month_geometry(bits):
    cells, weights = np.unique(bits, return_counts=True, axis=0)
    n = int(weights.sum())
    columns, size = np.unique(signed_directions(cells), axis=1, return_counts=True)
    columns = columns.astype(np.int64)
    gram = (columns.T * weights) @ columns
    rank = len(size)
    # Every original pair can be the anchor, then any different original pair can be the residual.
    multiplicity = size[:,None] * size[None,:] - np.diag(size)
    two_directions = ~np.eye(rank, dtype=bool)
    histogram = Counter()
    types = Counter()
    minimum = None
    for u in COEFFICIENTS:
        for v in COEFFICIENTS:
            norm = (u*u + v*v)*n + 2*u*v*gram
            most_aligned = np.abs(u*gram[:,None,:] + v*gram[None,:,:]).max(axis=2)
            distance = norm + np.minimum(0, np.minimum(n - 2*most_aligned, 4*n - 4*most_aligned))
            assert np.all(distance >= 0)
            assert np.all(distance[two_directions] > 0)
            same = ~two_directions
            types["cancel"] += int(multiplicity[same & (norm == 0)].sum())
            types["one_nonempty"] += int(multiplicity[same & (norm > 0) & (distance == 0)].sum())
            types["same_direction_outside_amplitudes"] += int(multiplicity[same & (distance > 0)].sum())
            types["two_directions"] += int(multiplicity[two_directions].sum())
            sums = np.bincount(distance[two_directions], weights=multiplicity[two_directions])
            histogram.update({int(i): int(sums[i]) for i in np.flatnonzero(sums)})
            x,y = np.unravel_index(np.argmin(np.where(two_directions, distance, np.iinfo(np.int64).max)),
                                   distance.shape)
            if minimum is None or distance[x,y] < minimum:
                minimum = int(distance[x,y])
                target = u*columns[:,x] + v*columns[:,y]
                # Check the nearest possible entry by directly enumerating all one-term forecasts.
                direct = min(int(weights @ (target*target)),
                             *(int(((target[:,None]-w*columns)**2).T[k] @ weights)
                               for w in COEFFICIENTS for k in range(rank)))
                assert direct == minimum
    assert sum(types.values()) == len(PAIRS)*(len(PAIRS)-1)*16
    assert sum(histogram.values()) == types["two_directions"]
    medians = weighted_median(histogram)
    return dict(hours=n, cells=len(cells), directions=rank, configurations=dict(types),
                two_direction_min_rms=sqrt(minimum/(4*n)),
                two_direction_median_rms=sum(sqrt(v/(4*n)) for v in medians)/2)


def main():
    assert hashlib.sha256((HERE/"calendar_capacity_protocol.md").read_bytes()).hexdigest() == SEAL
    months, years = {}, {}
    for year in (2023, 2024):
        all_cells = []
        for m in range(1, 13):
            raw = calendar_panel(month_index(year,m)).bits
            months[f"{year}-{m:02}"] = month_geometry(raw)
            all_cells.append(np.unique(raw,axis=0))
        directions = np.unique(signed_directions(np.vstack(all_cells)),axis=1).shape[1]
        assert directions == len(PAIRS)
        years[year] = dict(directions=directions, two_direction_configurations=16*directions*(directions-1))
    assert all(m["directions"] == 95 for m in months.values())
    result = dict(protocol_sha256=SEAL, all_ordered_two_term_choices=16*len(PAIRS)*(len(PAIRS)-1),
                  years=years, months=months)
    (HERE/"calendar_capacity.json").write_text(json.dumps(result, indent=2)+"\n")
    print(next(iter(months.values())))
    print({k:(min(r[k] for r in months.values()),max(r[k] for r in months.values()))
           for k in ("two_direction_min_rms", "two_direction_median_rms")})


if __name__ == "__main__":
    main()
