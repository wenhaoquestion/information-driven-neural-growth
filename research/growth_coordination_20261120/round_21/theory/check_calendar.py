"""Direct calendar responsiveness and served west residuals, without model execution."""

import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from math import exp, isclose, log, log1p
from pathlib import Path


DIR = Path(__file__).resolve().parents[1] / "evaluation"
ARMS = ("base", "a_support", "root", "bank")
GRID = (-1.5, -1, -0.5, -0.25, -0.125, 0.0, 0.125, 0.25, 0.5, 1.0, 1.5)


def m(n, x, k, s):
    return (s + 32 * (x + 1) / (n + 2)) / (k + 32)


def moved(n, x, k, s, r, y, same):
    pooled = (x + 1) / (n + 2)
    old = m(n, x, k, s)
    delta_p = (y - r * pooled) / (n + 2 + r)
    return (int(same) * (y - r * old) + 32 * delta_p) / (k + 32 + int(same) * r)


def shifted(p, b):
    return p * exp(b) / (1 - p + p * exp(b))


def ce(y, p):
    return -y * log(p) - (1 - y) * log1p(-p)


def fixture():
    for n, x, k, s in ((0, 0, 0, 0), (1000, 100, 200, 20), (100, 92, 10, 8)):
        for r, y in ((0, 0), (1, 0), (1, 1), (16, 4)):
            for same in (True, False):
                direct = m(n + r, x + y, k + r * same, s + y * same) - m(n, x, k, s)
                assert isclose(moved(n, x, k, s, r, y, same), direct, abs_tol=2e-16)
    initial = m(1000, 100, 200, 20)
    old = (initial, initial)
    after = (m(1016, 102, 216, 22), m(1016, 104, 216, 24))
    true = (initial, shifted(initial, 1))

    def loss(p, t):
        return 32 * sum(ce(y, q) for y, q in zip(t, p))

    b = min(GRID, key=lambda b: loss([shifted(v, b) for v in after], true))
    tree = (after[0], shifted(after[1], 1))
    print("fixture initial", old, "updated", after, "truth", true, "best root", b)
    print(
        "fixture losses direct/root/tree, persistent drift",
        *(f"{loss(p, true):.8f}" for p in (after, [shifted(v, b) for v in after], tree)),
    )
    print(
        "fixture losses direct/tree, calibrated calendar",
        *(f"{loss(p, after):.8f}" for p in (after, tree)),
    )
    assert loss(tree, true) < loss([shifted(v, b) for v in after], true) < loss(after, true)
    assert loss(after, after) < loss(tree, after)


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


@dataclass
class Epoch:
    n: int = 0
    busy: int = 0
    sums: list = field(default_factory=lambda: [0.0] * len(ARMS))
    losses: list = field(default_factory=lambda: [0.0] * len(ARMS))

    def add(self, y, p):
        self.n += 1
        self.busy += y
        for j, v in enumerate(p):
            self.sums[j] += v
            self.losses[j] += ce(y, v)

    def residual(self, i):
        return self.busy - self.sums[i]


def sign(value):
    return 1 if value > 1e-10 else -1 if value < -1e-10 else 0


def load():
    rec = json.loads((DIR / "execution_receipt.json").read_text())
    lock = json.loads((DIR / "implementation_lock.json").read_text())
    assert rec["status"] == "passed" and rec["implementation_lock_sha256"] == sha(
        DIR / "implementation_lock.json"
    )
    for name in ("calendar_counts.jsonl.gz", "panels.csv.gz"):
        assert sha(DIR / name) == rec["sha256"][name]
    west = {}
    for scenario in ("permanent", "natural"):
        fn = DIR / "source" / f"feedback_{scenario}.csv.gz"
        assert sha(fn) == next(
            v for k, v in lock["sha256"].items() if k.endswith("source/" + fn.name)
        )
        with gzip.open(fn, "rt") as f:
            tape = {r["timestamp"]: r["west"] for r in csv.DictReader(f)}
        if west:
            assert west == tape
        west = tape
    releases = defaultdict(Counter)
    for stamp, value in west.items():
        if value != "":
            d = datetime.fromisoformat(stamp)
            b = 12 * (d.year - 2014) + d.month - 1
            releases[b][3 * d.hour + max(0, d.weekday() - 4), int(value)] += 1
    allcounts = {}
    for clock, delay in (("delayed", 2), ("prompt", 1)):
        pooled = Counter()
        quarter = [Counter() for _ in range(4)]
        for b in range(96):
            due = b - delay
            if due >= 0:
                added = releases[due]
                pooled.update(added)
                quarter[due % 12 // 3].update(added)
            compact = lambda counter: [[counter[c, k] for k in (0, 1)] for c in range(72)]
            allcounts[clock, b] = compact(pooled), [compact(v) for v in quarter]
    counts = {}
    with gzip.open(DIR / "calendar_counts.jsonl.gz", "rt") as f:
        for line in f:
            r = json.loads(line)
            key = r["clock"], r["block"]
            assert (r["direct_pooled"], r["direct_quarter"]) == allcounts[key]
            q = (int(r["month"].split("-")[1]) - 1) // 3
            preds = [
                m(sum(p), p[1], sum(s), s[1])
                for p, s in zip(r["direct_pooled"], r["direct_quarter"][q])
            ]
            if key in counts:
                assert counts[key] == preds
            counts[key] = preds
    records = defaultdict(Epoch)
    original = {}
    with gzip.open(DIR / "panels.csv.gz", "rt") as f:
        for row in csv.DictReader(f):
            if row["phase"] != "scored":
                continue
            ts = row["timestamp"]
            t = datetime.fromisoformat(ts)
            c = int(row["cell"])
            assert c == 3 * t.hour + max(0, t.weekday() - 4)
            p = tuple(float(row["m_" + a]) for a in ARMS)
            clock = row["clock"]
            assert isclose(p[0], counts[clock, int(row["block"])][c], rel_tol=0.0, abs_tol=2e-15)
            key = clock, ts
            if key in original:
                assert original[key] == p
                del original[key]
                continue
            original[key] = p
            if west[ts] != "":
                epoch = 4 * (t.year - 2018) + (t.month - 1) // 3
                assert 0 <= epoch < 16
                records[clock, epoch, c].add(int(west[ts]), p)
    assert not original
    return records


def visits(records, clock):
    eps = {(t, c): e for (k, t, c), e in records.items() if k == clock}
    n = sum(e.n for e in eps.values())
    busy = sum(e.busy for e in eps.values())
    print(
        "coverage",
        clock,
        "observed",
        n,
        "busy",
        busy,
        "epoch-cells",
        len(eps),
        "with busy",
        sum(e.busy > 0 for e in eps.values()),
    )
    for j, a in enumerate(ARMS):
        by = [e.residual(j) for e in eps.values()]
        loss = sum(e.losses[j] for e in eps.values())
        print(
            "arm",
            clock,
            a,
            "predicted",
            f"{busy - sum(by):.5f}",
            "absolute within epoch-cell error",
            f"{sum(map(abs, by)):.5f}",
            "visible loss",
            f"{loss:.5f}",
        )
    for label, pop in (
        ("busy", [e for e in eps.values() if e.busy]),
        ("quiet", [e for e in eps.values() if not e.busy]),
    ):
        counts = Counter(sign(e.losses[0] - e.losses[1]) for e in pop)
        print(
            "epoch-cell loss",
            clock,
            label,
            "tree better/tie/worse",
            counts[1],
            counts[0],
            counts[-1],
            "base minus tree",
            f"{sum(e.losses[0] - e.losses[1] for e in pop):.5f}",
        )
    for gap in (1, 4):
        pairs = [(eps[k - gap, c], ep) for (k, c), ep in eps.items() if (k - gap, c) in eps]
        for j, a in enumerate(ARMS[:2]):
            for label, pop in (
                ("all", pairs),
                ("busy_both", [(u, v) for u, v in pairs if u.busy and v.busy]),
            ):
                counts = Counter((sign(u.residual(j)), sign(v.residual(j))) for u, v in pop)
                print(
                    "persistence",
                    clock,
                    gap,
                    a,
                    label,
                    len(pop),
                    counts[1, 1],
                    counts[-1, -1],
                    counts[1, -1] + counts[-1, 1],
                    sum(v for (a, b), v in counts.items() if 0 in (a, b)),
                )
        for label, pop in (
            ("all", pairs),
            ("busy_both", [(u, v) for u, v in pairs if u.busy and v.busy]),
        ):
            bins = defaultdict(lambda: [0, 0, 0, 0.0])
            for u, v in pop:
                prev = sign(u.residual(0))
                motion = sign(v.sums[1] - v.sums[0])
                moves = (
                    "unchanged"
                    if not motion
                    else ("with_prior" if prev * motion == 1 else "against_prior")
                )
                arr = bins[moves]
                arr[0] += 1
                arr[1] += int(abs(v.residual(1)) + 1e-10 < abs(v.residual(0)))
                arr[2] += int(abs(v.residual(1)) > abs(v.residual(0)) + 1e-10)
                arr[3] += v.losses[0] - v.losses[1]
            for moves, (n, closer, worse, gain) in sorted(bins.items()):
                print("next", clock, gap, label, moves, n, closer, worse, f"{gain:.5f}")
    for year in range(4):
        pop = [v for (t, _), v in eps.items() if t // 4 == year]
        print(
            "year",
            clock,
            2018 + year,
            sum(v.n for v in pop),
            sum(v.busy for v in pop),
            *(f"{sum(v.residual(j) for v in pop):.4f}" for j in (0, 1)),
            f"{sum(v.losses[0] - v.losses[1] for v in pop):.4f}",
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", action="store_true")
    options = parser.parse_args()
    fixture()
    if not options.fixture:
        epochs = load()
        for clock in ("delayed", "prompt"):
            visits(epochs, clock)
