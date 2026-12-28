"""Check the minimum common reversal using released Broadway summaries only."""
import csv
import gzip
import hashlib
import io
import json
from datetime import datetime
from decimal import Decimal, localcontext
from itertools import accumulate
from pathlib import Path

EVALUATION = Path(__file__).resolve().parents[2] / "evaluation"
CLOCKS = ("delayed", "prompt")
TOL = Decimal("1e-10")
DIGESTS = {
    "bounds_witness.csv.gz": "074995de98373b4a9f999ac5ef4785bd0f3929b22b951835d331669fcd0545a8",
    "primary_by_period.csv": "c75f94541cbb29aa3986de52d8d1d4a6105fcd362f102929dfdecaa6abe0073c",
    "missing_cardinality.csv.gz": "228c78f28a2447cb9b34895ca069e5b9b8bac44c41a7617f61e6e6e70731c4de",
    "verification.json": "7d4842469b5423bec3c0493d16d2e3e72cd04850970ae934b05d60bfd1e8d356",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(name):
    folder = "source" if name == "verification.json" else "broadway_2019"
    raw = (EVALUATION / folder / name).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == DIGESTS[name], f"Hash mismatch for {name}")
    if name.endswith(".json"):
        return json.loads(raw)
    data = gzip.decompress(raw) if name.endswith(".gz") else raw
    return csv.DictReader(io.StringIO(data.decode("utf-8")))


def endpoints(row):
    # The first bit is A. Equal gains may have the same extremizing state twice.
    lo, hi = Decimal(row["min_gain"]), Decimal(row["max_gain"])
    if lo == hi:
        require(lo == 0, "Nonzero neutral contribution")
        return lo, hi
    bits = row["min_state"][0], row["max_state"][0]
    require(lo < hi and set(bits) == {"0", "1"}, "Missing a label endpoint")
    return (lo, hi) if bits[0] == "0" else (hi, lo)


def check_alignment(delayed, prompt):
    # Aware datetimes compare by physical instant even across UTC offsets.
    require(delayed.keys() == prompt.keys(), "Different missing hours across clocks")


def paired_hours():
    clocks = {c: {} for c in CLOCKS}
    for row in read("bounds_witness.csv.gz"):
        if row["quantity"] != "withheld_a_loss":
            continue
        hours = clocks[row["clock"]]
        stamp = datetime.fromisoformat(row["timestamp"])
        require(stamp.tzinfo is not None and stamp not in hours, "Invalid or duplicate timestamp")
        hours[stamp] = endpoints(row)
    check_alignment(clocks["delayed"], clocks["prompt"])
    source = read("verification.json")["cohorts"]["broadway_2019"]
    for clock, hours in clocks.items():
        active = [t for t in sorted(hours) if hours[t][0] != hours[t][1]]
        require((len(hours), len(active)) == (1199, 455), "Unexpected missing support")
        payload = "".join(t.isoformat() + "\n" for t in active).encode()
        require(hashlib.sha256(payload).hexdigest() == source["missing_reached_stamps_sha256"][clock],
                f"Changed support for {clock}")
    return clocks


def certify():
    clocks = paired_hours()
    measured = {}
    for row in read("primary_by_period.csv"):
        if row["period"] == "all":
            require((row["candidate"], row["comparator"], row["sample"]) ==
                    ("allocator", "menu", "withheld"), "Wrong contrast")
            require((row["intended"], row["valid"], row["missing"]) ==
                    ("4175", "2976", "1199"), "Wrong denominator")
            measured[row["clock"]] = Decimal(row["observed_nats"])

    curves, order = {}, {}
    for clock, hours in clocks.items():
        baseline = measured[clock] + sum(quiet for quiet, busy in hours.values())
        delta = {t: busy - quiet for t, (quiet, busy) in hours.items()}
        order[clock] = sorted(hours, key=lambda t: (delta[t], t))
        curves[clock] = list(accumulate(map(delta.get, order[clock]), initial=baseline))

    errors = {}
    for row in read("missing_cardinality.csv.gz"):
        if row["subset"] == "all_missing_audit":
            clock, count = row["clock"], int(row["exactly_busy"])
            errors[clock, count] = abs(curves[clock][count] - Decimal(row["full_audit_gain_lower_nats"]))
    require(len(errors) == 2400 and max(errors.values()) <= TOL, "Cardinality curve mismatch")
    print("Largest lower endpoint discrepancy (nats)", max(errors.values()))
    for clock, curve in curves.items():
        first = next(j for j, gain in enumerate(curve) if gain < -TOL)
        require(min(curve[:first]) > TOL, f"Unresolved smaller count for {clock}")
        print(clock, "first loss", first, "lower gains for 0 through 4 busy", *curve[:5])
    require(all(max(curves[c][j] for c in CLOCKS) > TOL for j in range(4)),
            "Lower bound of four is inconclusive")

    for seed in ("prompt", "delayed"):
        selected = order[seed][:4]
        # Recompute from individual endpoints, independently of the sorted curves.
        gains = {c: measured[c] + sum(pair[t in selected] for t, pair in hours.items())
                 for c, hours in clocks.items()}
        if max(gains.values()) < -TOL:
            print("Minimum common busy count", len(selected))
            print(*(t.isoformat() for t in selected), sep="\n")
            for c in CLOCKS:
                print(c, "full-audit gain (nats)", gains[c])
            return
    raise ValueError("Inconclusive search for a four-hour witness")


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 50
        certify()
