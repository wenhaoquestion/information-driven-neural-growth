"""Audit released Seattle primary forecasts, pre-issued challenge gains, and later edits."""
import csv
from datetime import datetime
import gzip
import hashlib
import json
import math
from pathlib import Path

from repair_identity import attribute

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "evaluation"


def loss(y, p):
    return -math.log(p) if y == 1 else -math.log1p(-p)


def bits(stamp):
    d = datetime.fromisoformat(stamp)
    g = max(0, d.weekday() - 4)
    return [1 if b else -1 for b in [*(d.hour >= h for h in range(1, 24)),
                                      *(d.month >= m for m in range(2, 13)), *(g == k for k in range(3))]]


def shifted(q, z, term):
    if term is None:
        return q
    i, j, d = term
    odds = q / (1-q) * math.exp(d*z[i]*z[j])
    return odds/(1+odds)


def check(clock, issues, rows, dictionary):
    delay = 2 if clock == "delayed" else 1
    periods = [v for v in issues if v["kind"] == "issue"]
    review_gains, accepted = [], {}
    for v in issues:
        r = v["release"]["replaceable"]
        if not r or not r["review"]:
            continue
        review = r["review"]
        origin = review["block_id"]
        test = periods[origin-96]
        nominee = test["arms"]["replaceable"]["nominee_id"]
        assert nominee == review["nominee_id"] and test["block"] == origin
        valid = [a for a in rows[origin] if a["y"] != ""]
        gains = [loss(int(a["y"]), float(a["p_replaceable"])) -
                 loss(int(a["y"]), float(a["shadow_replaceable"])) for a in valid]
        gain = math.fsum(gains)
        assert abs(gain-review["gain"]) < 1e-9
        assert review["qualified"] == bool(valid and gain >= math.log(10))
        effective = origin + delay
        terminal = effective > periods[-1]["block"]
        assert bool(review["installed"]) == (review["qualified"] and not terminal)
        assert (v["kind"] == "terminal") == terminal
        if not terminal:
            assert v["block"] == effective
        if review["installed"]:
            assert v["arms"]["replaceable"]["incumbent_id"] == nominee
            accepted[effective] = (origin, gain)
        review_gains.append(dict(origin=origin, decision_block=effective, gain=gain,
                                 terminal=terminal, qualified=review["qualified"]))
    served = [v["arms"]["replaceable"]["incumbent_id"] for v in periods]
    permanent = [v["arms"]["permanent"]["incumbent_id"] for v in periods]
    entries = set(served+permanent)
    costs, original = [], []
    for v, rep, perm in zip(periods, served, permanent, strict=True):
        per_entry = {a: [] for a in entries}
        for row in rows[v["block"]]:
            z = bits(row["timestamp"])
            q = float(row["p_base"])
            ps = {a: shifted(q,z,dictionary[a]) for a in entries}
            assert abs(ps[rep] - float(row["p_replaceable"])) < 2e-15
            assert abs(ps[perm] - float(row["p_permanent"])) < 2e-15
            if row["y"] == "":
                continue
            y = int(row["y"])
            for a,p in ps.items():
                per_entry[a].append(loss(y,p))
            original.append(loss(y,float(row["p_replaceable"])) - loss(y,float(row["p_permanent"])))
        costs.append({a: math.fsum(vals) for a,vals in per_entry.items()})
    paired, events = attribute(costs, served, permanent)
    assert abs(paired - math.fsum(original)) < 1e-9
    for e in events:
        start = e["start"]
        block = periods[start]["block"]
        origin, gain = accepted[block]
        e.update(month=periods[start]["month"], validation_block=origin, validation_gain=gain)
    return dict(primary_nats=paired, valid=len(original), reviews=review_gains, later_changes=events)


def main():
    receipt = json.loads((SRC/"execution_receipt.json").read_text())
    for name in ("domain.json", "issues.jsonl.gz", "panels.csv.gz"):
        with (SRC/name).open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == receipt["sha256"][name]
    domain = json.loads((SRC/"domain.json").read_text())["entries"]
    by_clock = {"delayed": {}, "prompt": {}}
    with gzip.open(SRC/"panels.csv.gz","rt") as f:
        for row in csv.DictReader(f):
            if row["phase"] == "scored":
                by_clock[row["clock"]].setdefault(int(row["block"]), []).append(row)
    with gzip.open(SRC/"issues.jsonl.gz","rt") as f:
        issues = [json.loads(line) for line in f]
    results = {c: check(c, [v for v in issues if v["clock"]==c and v["phase"]!="warm"], rows, domain)
               for c,rows in by_clock.items()}
    (HERE/"repair_public.json").write_text(json.dumps(dict(clocks=results, source=receipt["sha256"]), indent=2)+"\n")
    for c, r in results.items():
        print(c, r["primary_nats"], [(e["month"],e["suffix"]) for e in r["later_changes"]])


if __name__ == "__main__":
    main()
