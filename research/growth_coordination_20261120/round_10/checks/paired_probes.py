"""Compare two next confirmation windows on the same recorded serving trajectory."""

from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
EVALUATION = HERE.parent / "evaluation"
sys.path.insert(0, str(EVALUATION))
from source.continuation import iter_stream

PAIRS = list(itertools.combinations(range(45), 2))
DECAY_RATE = -math.expm1(-math.log(2) / 256)
OFFSETS = np.arange(-2, 3)
THRESHOLD = math.log(10)


def evidence(rows, pair_id):
    """Use only labels in this prospective local window, with its five cold offsets."""
    i, j = PAIRS[pair_id]
    components = np.zeros(5)
    for z, _, eta, y, *_ in rows:
        direction = 1 - 2 * y
        components += (np.logaddexp(0, direction * eta)
                       - np.logaddexp(0, direction * (eta + OFFSETS * z[i] * z[j])))
    return float(np.logaddexp.reduce(components) - math.log(5))


def compare_route(route, cases, domain, nominations):
    matrix = np.zeros((45, 45))
    rng = random.Random(910271 + route)
    signs = np.array([[2 * rng.getrandbits(1) - 1 for _ in range(4)] for _ in range(45)])
    gram = signs @ signs.T
    residents = set()
    events = []
    previous = None
    start = 0
    while len(residents) < min(4, len(domain)):
        eligible = sorted(set(domain) - residents)
        if len(eligible) > 1 and previous in eligible:
            eligible.remove(previous)
        control = nominations[start]
        assert len(eligible) == control["eligible"]
        if start == 0:
            exact = compressed = eligible[0]
        else:
            i, j = zip(*(PAIRS[k] for k in eligible))
            assert len(eligible)
            encoded = matrix @ gram
            exact = eligible[int(np.argmax(np.round(np.abs(matrix[i, j]), 12)))]
            decoded = np.abs((encoded + encoded.T)[i, j]) / 8
            compressed = eligible[int(np.argmax(np.round(decoded, 12)))]
        assert compressed == control["pair_id"], (route, start, compressed, control)
        window = cases[start:start + 64]
        for age, (z, p, _, y, candidate, recorded_age, status, _) in enumerate(window, start=1):
            assert candidate == compressed and age == recorded_age
            assert age == 64 or not status
            matrix *= 1 - DECAY_RATE
            matrix += DECAY_RATE * (y - p) * np.outer(z, z)
            np.fill_diagonal(matrix, 0)
        assert control["first_confirming_local_visit"] == (start + 1 if window else None)
        scores = [evidence(window, k) for k in (compressed, exact)]
        completed = len(window) == 64
        passes = [s >= THRESHOLD for s in scores] if completed else [None, None]
        events.append(dict(route=route, after_visit=start, charged=len(window), compressed=compressed,
                           alternative=exact, compressed_log_e5=scores[0], alternative_log_e5=scores[1],
                           compressed_pass=passes[0], alternative_pass=passes[1]))
        if not completed:
            break
        assert (window[-1][6] == "admit") == passes[0] and window[-1][6] in ("reject", "admit")
        assert abs(window[-1][7] - scores[0]) < 1e-8
        if passes[0]:
            residents.add(compressed)
        previous = compressed
        start += 64
    assert len(events) == len(nominations)
    return events


def summary(events):
    done = [e for e in events if e["charged"] == 64]
    return dict(nominations=len(events), observed=sum(e["charged"] > 0 for e in events),
                completed=len(done), incomplete=len(events)-len(done),
                completed_pass_table={f"{a:d}{b:d}": sum((e["compressed_pass"], e["alternative_pass"]) == (a, b)
                    for e in done) for a, b in itertools.product((False, True), repeat=2)},
                compressed_minus_alternative_log_evidence=math.fsum(
                    e["compressed_log_e5"] - e["alternative_log_e5"] for e in done))


def main():
    study = json.loads((EVALUATION / "results.json").read_bytes())
    ledger = EVALUATION / "ledgers/seattle.csv.gz"
    with ledger.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    assert digest == study["ledger_sha256"]
    cases = defaultdict(list)
    losses = defaultdict(list)
    with gzip.open(ledger, "rt", newline="") as f:
        issued = csv.DictReader(f)
        for row, (stamp, x, _, y, _) in zip(issued, (h for h in iter_stream() if h[-1]), strict=True):
            assert row["timestamp"] == stamp.isoformat() and int(row["y"]) == y
            for arm in study["loss_nats"]:
                if "eta_" + arm in row:
                    losses[arm].append(float(np.logaddexp(0, (1 - 2*y) * float(row["eta_" + arm]))))
                else:
                    p = float(row["p_" + arm])
                    losses[arm].append(-math.log(p) if y else -math.log1p(-p))
            route = int(row["route"])
            assert int(row["local_visit"]) == len(cases[route]) + 1
            cases[route].append((2 * np.array(x, dtype=float) - 1,
                                 float(row["p_compressed"]), float(row["eta_compressed"]), y,
                                 int(row["compressed_candidate"] or -1), int(row["compressed_age"]),
                                 row["compressed_exit"], float(row["compressed_exit_log_evidence"] or 0)))
    totals = {arm: math.fsum(values) for arm, values in losses.items()}
    assert max(abs(s - study["loss_nats"][arm]) for arm, s in totals.items()) < 1e-8
    recs = defaultdict(dict)
    for n in study["policies"]["compressed"]["nominations"]:
        recs[n["route"]][n["after_local_visit"]] = n
    ids = {pair: index for index, pair in enumerate(PAIRS)}
    events = []
    for r, domain in study["allowed_pairs"].items():
        events.extend(compare_route(int(r), cases[int(r)], [ids[tuple(p)] for p in domain], recs[int(r)]))
    unequal = [e for e in events if e["compressed"] != e["alternative"]]
    result = dict(ledger_sha256=digest, loss_nats=totals, all=summary(events),
                  different_nominees=summary(unequal), events=events)
    (HERE / "paired_probes.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(result["all"], result["different_nominees"])
    print("Compressed minus lex64:", totals["compressed"] - totals["lex64"])


if __name__ == "__main__":
    main()
