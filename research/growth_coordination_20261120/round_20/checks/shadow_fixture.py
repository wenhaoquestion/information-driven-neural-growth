"""Verify full versus coarsened log evidence and calendar mask independently of counts."""
from collections import Counter, defaultdict
from datetime import date, timedelta
import hashlib
import json
from math import isclose, log
from pathlib import Path


STATES = ((0, 0), (1, 0), (0, 1), (1, 1))


def score_cases():
    incumbent = (.25, .35, .15, .25)
    nominee = (.25, .20, .30, .25)
    output = {}
    for observed in ((0, 1), (0,), (1,), ()):
        pieces = []
        for i, state in enumerate(STATES):
            feasible = [j for j, other in enumerate(STATES)
                        if all(state[k] == other[k] for k in observed)]
            den = sum(incumbent[j] for j in feasible)
            num = sum(nominee[j] for j in feasible)
            full = log(nominee[i] / incumbent[i])
            coarse = log(num / den)
            residual = log((nominee[i] / num) / (incumbent[i] / den))
            assert isclose(full, coarse + residual, rel_tol=1e-12, abs_tol=1e-12)
            pieces.append((coarse, residual, full))
        under_truth = {}
        for name, law in (("incumbent", incumbent), ("nominee", nominee)):
            avg = [sum(row[k] * law[i] for i, row in enumerate(pieces)) for k in range(3)]
            assert isclose(avg[0] + avg[1], avg[2], abs_tol=1e-12)
            if name == "nominee":
                assert avg[0] >= -1e-12 and avg[1] >= -1e-12
            else:
                assert avg[0] <= 1e-12 and avg[1] <= 1e-12
            under_truth[name] = dict(observed=avg[0], omitted=avg[1], full=avg[2])
        output[str(observed)] = under_truth
    return output


def calendar():
    months = defaultdict(Counter)
    day = date(2026, 1, 1)
    while day < date(2026, 9, 1):
        first = hashlib.sha256(f"R20-public-outage|{day.isoformat()}".encode()).digest()[0]
        keep = "both" if first < 64 else "north" if first < 160 else "south"
        months[day.strftime("%Y-%m")][keep] += 1
        day += timedelta(days=1)
    total = sum(months.values(), Counter())
    assert total == {"both": 49, "north": 93, "south": 101}
    return dict(months=months, total=total)


if __name__ == "__main__":
    result = dict(exact_expected_gains=score_cases(), public_days=calendar())
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
