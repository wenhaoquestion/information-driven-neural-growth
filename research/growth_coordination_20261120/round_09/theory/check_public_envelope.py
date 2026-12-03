"""Compute label-free stopping certificates from sealed public-replay logits."""

import csv
from collections import Counter
import gzip
import hashlib
import json
import math
from pathlib import Path


EVAL = Path(__file__).resolve().parents[1] / "evaluation"
ARMS = ("raw_early", "filtered_early")
COEFFICIENTS = [2 * (math.cosh(m) - 1) for m in (1, 2)]
CUTOFF = -math.log(16)
TOL = 1e-12


def measure(directory, name, receipt):
    ledger = directory / "ledgers" / f"{name}.csv.gz"
    assert hashlib.sha256(ledger.read_bytes()).hexdigest() == receipt["ledger_sha256"]
    counts = {arm: Counter() for arm in ARMS}
    states = {arm: {} for arm in ARMS}
    visits = Counter()
    with gzip.open(ledger, "rt", newline="") as stream:
        for row in csv.DictReader(stream):
            route = row["route"]
            visits[route] += 1
            assert int(row["local_visit"]) == visits[route]
            for arm in ARMS:
                candidate = row[arm + "_candidate"]
                pending = states[arm]
                if not candidate or candidate == "-1":
                    assert route not in pending
                    continue
                age = int(row[arm + "_age"])
                tally = counts[arm]
                if age == 1:
                    assert route not in pending
                    pending[route] = (candidate, 0, 0., 0.)
                    tally["starts"] += 1
                prev, last, log_g1, log_g2 = pending[route]
                assert candidate == prev and age == last + 1
                t = math.exp(-abs(float(row["eta_" + arm])))
                variance = t / (1+t)**2
                log_g1 -= .5 * math.log1p(COEFFICIENTS[0] * variance)
                log_g2 -= .5 * math.log1p(COEFFICIENTS[1] * variance)
                pending[route] = (candidate, age, log_g1, log_g2)
                log_floor = math.log((math.exp(log_g1) + math.exp(log_g2)) / 2)
                certified = log_floor > CUTOFF + TOL
                tally["rows"] += 1
                if 8 <= age <= 63:
                    tally["checks"] += 1
                    tally["certified"] += int(certified)
                    tally["additional"] += int(certified and age > 17)
                    tally["near_tie"] += int(abs(log_floor - CUTOFF) <= TOL)
                    if age == 63:
                        tally["age63"] += 1
                        tally["cert63"] += int(certified)
                exit_kind = row[arm + "_exit"]
                if exit_kind:
                    del pending[route]
                    tally[exit_kind] += 1
                    reported = float(row[arm + "_exit_log_evidence"])
                    if exit_kind == "early":
                        assert 8 <= age <= 63 and not certified
                        assert log_floor <= reported + TOL and reported <= CUTOFF + TOL
                    else:
                        assert exit_kind in ("admit", "reject") and age == 64
                        # Terminal event records log E5, including the null atom.
                        assert math.log((1+4*math.exp(log_floor))/5) <= reported + TOL
    assert sum(visits.values()) == receipt["n"]
    for arm, c in counts.items():
        work = receipt["policies"][arm]["work"]
        for key, reference in (("checks", "stop_checks"), ("rows", "probe_visits"),
                               ("starts", "started_tests"), ("early", "early"),
                               ("reject", "reject"), ("admit", "admit")):
            assert c[key] == work.get(reference, 0), (name, arm, key, c[key], work)
        # A 63rd check is followed by a full review, ends in a 63rd-label
        # early exit, or remains partial at the data cutoff.
        assert c["age63"] >= c["reject"] + c["admit"]
        assert c["near_tie"] == 0
    return counts


if __name__ == "__main__":
    print("archive arm checks certified percent extra>17 age63 certified63 percent63 drops")
    for directory in (EVAL, EVAL/"new_source"):
        receipts = json.loads((directory/"results.json").read_text())["streams"]
        for name, receipt in receipts.items():
            for arm, c in measure(directory, name, receipt).items():
                print(name, arm, c["checks"], c["certified"], f'{100*c["certified"]/c["checks"]:.2f}',
                      c["additional"], c["age63"], c["cert63"], f'{100*c["cert63"]/c["age63"]:.2f}',
                      c["early"])
