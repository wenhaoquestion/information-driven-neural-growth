"""Price the lower limit of north-meter loss under the frozen aggregate model."""

from collections import defaultdict
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path


EVAL = Path(__file__).resolve().parents[1] / "evaluation"


def check():
    receipt = json.loads((EVAL / "execution_receipt.json").read_text())
    assert receipt["status"] == "passed"
    panels = EVAL / "panels.csv.gz"
    with panels.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == receipt["sha256"][panels.name]
    source = EVAL / "source"
    recorded = json.loads((source / "coverage.json").read_text())["artifacts"]["assessment.csv.gz"]
    with (source / "assessment.csv.gz").open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == recorded["sha256"]
    assessment = {}
    with gzip.open(source / "assessment.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            if r["timestamp"].startswith("2026-"):
                assessment[r["timestamp"]] = r["north"] == "0"
                assert r["north"] != "1" and r["south"] not in ("0", "1")
    assert len(assessment) == 5831 and sum(assessment.values()) == 5590
    totals = defaultdict(lambda: [0] * 6)
    with gzip.open(panels, "rt") as f:
        reader = csv.reader(f)
        names = next(reader)
        headers = ["scenario", "clock", "timestamp"]
        headers.extend(
            "p_" + arm + "_" + state
            for arm in ("base", "obs", "complete")
            for state in ("10", "01", "11")
        )
        ids = [names.index(col) for col in headers]
        for row in reader:
            timestamp = row[ids[2]]
            if not assessment.get(timestamp, False):
                continue
            scenario, clock, stamp, *values = (row[i] for i in ids)
            n, s, c, on, os, oc, cn, cs, cc = map(float, values)
            assert c == oc == cc and abs(n + s - on - os) < 5e-16 and abs(n + s - cn - cs) < 5e-16
            prior_odds = n / s
            lowest_odds = prior_odds * math.exp(-1.5)
            minimum = c + (n + s) * lowest_odds / (1 + lowest_odds)
            a, b = on + oc, cn + cc
            assert min(a, b) >= minimum - 5e-16
            vals = [
                1,
                -math.log1p(-c),
                -math.log1p(-minimum),
                -math.log1p(-a),
                -math.log1p(-b),
                abs(minimum - a) < 1e-15,
            ]
            for group in ("full", stamp[:7]):
                t = totals[scenario, clock, group]
                for j, v in enumerate(vals):
                    t[j] += v
    for scenario in ("masked", "natural"):
        for clock in ("delayed", "prompt"):
            n, floor, grid, obs, cc, at = totals[scenario, clock, "full"]
            assert n == 5590 and floor < grid <= min(cc, obs)
            months = []
            for (sc, cl, m), v in sorted(totals.items()):
                if (sc, cl) == (scenario, clock) and m != "full" and v[0] == v[5]:
                    months.append(m)
            print(
                scenario,
                clock,
                "known north rows, arbitrary-direction floor, grid floor, issued observed, complete, rows at grid floor, months entirely at grid floor",
            )
            print(n, *[f"{v:.6f}" for v in (floor, grid, obs, cc)], at, months)
    print(
        "The common root at -1.5 attains the rowwise grid floor on all 5,590 assessed north readings."
    )


if __name__ == "__main__":
    check()
