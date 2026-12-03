"""Run a small nomination fixture. --registered audits published forecasts without fitting models."""

import argparse
from collections import Counter
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path
import random
import sys

import numpy as np


DEFAULT = Path(__file__).resolve().parents[1] / "prototype/results"
RHO = -math.expm1(-math.log(2)/256)
KEEP = 1-RHO
OFFSETS = np.arange(-2., 3.)
THRESHOLD = math.log(10.)


def signs_from_masks(masks, width):
    return 2*((masks[:, None] >> np.arange(width)) & 1).astype(np.int8)-1


def sketch(width):
    rng = random.Random(910271)  # single route zero in the registered experiment
    return np.array([[2*rng.getrandbits(1)-1 for _ in range(4)] for _ in range(width)], dtype=float)


def update_matrix(matrix, z, residual):
    weights = RHO * KEEP**np.arange(len(z)-1, -1, -1) * residual
    matrix *= KEEP**len(z)
    matrix += z.T @ (weights[:, None] * z)
    np.fill_diagonal(matrix, 0.)


def cold_log_e5(parent_logits, labels, signs, pair):
    """Log of the equal-weight five-component likelihood ratio for one fresh block."""
    i, j = pair
    signed = (2*labels.astype(float)-1)[:, None]
    parent = parent_logits[:, None]
    alternative = parent + (signs[:, i]*signs[:, j])[:, None]*OFFSETS
    log_ratios = np.logaddexp(0., -signed*parent) - np.logaddexp(0., -signed*alternative)
    return float(np.logaddexp.reduce(log_ratios.sum(axis=0)) - math.log(len(OFFSETS)))


def algebra_check():
    """Verify the independent block calculation with direct per-row sketch recursion."""
    width, n = 7, 128
    rng = random.Random(532)
    z = np.array([[rng.choice((-1, 1)) for _ in range(width)] for _ in range(n)])
    residual = np.array([rng.uniform(-1, 1) for _ in range(n)])
    s = sketch(width)
    h = np.zeros_like(s)
    matrix = np.zeros((width, width))
    for start in (0, 64):
        end = start+64
        update_matrix(matrix, z[start:end], residual[start:end])
        for x, r in zip(z[start:end], residual[start:end]):
            h = KEEP*h + RHO*r*(np.outer(x, x@s)-s)
        assert np.max(np.abs(h-matrix@s)) < 1e-13


def audit_seed(row, archive, meta, decisions=None):
    width, warm, total = meta["width"], meta["warm"], meta["visits"]
    prefix = f"seed_{row['seed']}_"
    policy = meta["policies"].index("compressed")
    search = meta["search_policies"].index("compressed")
    p = archive[prefix+"probabilities"][policy]
    z = signs_from_masks(archive[prefix+"feature_masks"][warm:], width)
    labels = archive[prefix+"labels"][warm:]
    residual = labels-p
    parent_logits = archive[prefix+"parent_logits"][search]
    ids = archive[prefix+"probe_ids"][search]
    log_e5 = archive[prefix+"log_e5"][search]
    assert len(p) == len(z) == len(ids) == len(parent_logits) == total
    assert hashlib.sha256(p.astype(">f8").tobytes()).hexdigest() == row["policies"]["compressed"]["forecast_sha256"]

    path = row["search"]["compressed"]
    tests = path["tests"]
    nominees = {int(e["step"]): e for e in path["nominations"]}
    assert len(nominees) == len(path["nominations"])
    assert path["opening"]["step"] == 0 and tuple(path["opening"]["pair"]) == (0, 1)
    pairs = list(combinations(range(width), 2))
    i, j = np.array(pairs).T
    resident = set()
    current = 0
    matrix = np.zeros((width, width))
    s = sketch(width)
    gram = s@s.T
    counts = Counter()
    max_log_error = 0.
    tested_nomination = {}  # nomination step -> next closed probe
    for t in tests:
        assert t["age"] == 64
        tested_nomination[t["start"]-1] = t
    assert len(tested_nomination) == len(tests) and tests[0]["start"] == 1
    last = 0
    for test in tests:
        end = test["end"]
        assert test["start"] == last+1 and end == last+64 and pairs[current] == tuple(test["pair"])
        assert (ids[last:end] == current).all()
        value = log_e5[end-1]
        assert math.isclose(float(value), test["log_e5"], abs_tol=1e-10)
        assert (value >= THRESHOLD) == (test["outcome"] == "admitted")
        update_matrix(matrix, z[last:end], residual[last:end])
        last = end
        if test["outcome"] == "admitted":
            resident.add(current)
        if len(resident) == 4:
            assert end not in nominees and np.all(ids[end:] == -1)
            continue

        event = nominees[end]
        candidates = [k for k in range(len(pairs)) if k not in resident]
        if len(candidates) > 1 and current in candidates:
            candidates.remove(current)
        assert event["route"] == 0 and event["eligible_count"] == len(candidates)
        left = matrix@gram
        decoded = np.round(np.abs(((left+left.T)/8)[i, j]), 12)
        exact = np.round(np.abs(matrix[i, j]), 12)
        current = candidates[int(np.argmax(decoded[candidates]))]
        best = candidates[int(np.argmax(exact[candidates]))]
        assert pairs[current] == tuple(event["pair"]), (row["law"],row["seed"],end,pairs[current],event)
        max_log_error = max(max_log_error, abs(decoded[current]-event["score"]))
        assert max_log_error <= 1.01e-12
        same = current == best
        group = "agree" if same else "differ"
        counts[group] += 1
        compressed_e5 = exact_e5 = None
        if end not in tested_nomination:
            assert end == total
            counts[group+"_pending"] += 1
        else:
            next_test = tested_nomination[end]
            assert tuple(next_test["pair"]) == pairs[current]
            next_block = slice(end, next_test["end"])
            assert next_test["end"] == end+64
            inputs = parent_logits[next_block], labels[next_block], z[next_block]
            compressed_e5 = cold_log_e5(*inputs, pairs[current])
            assert math.isclose(compressed_e5, next_test["log_e5"], rel_tol=0., abs_tol=1e-10)
            exact_e5 = compressed_e5 if same else cold_log_e5(*inputs, pairs[best])
            deployed_pass = next_test["outcome"] == "admitted"
            exact_pass = exact_e5 >= THRESHOLD
            assert deployed_pass == (compressed_e5 >= THRESHOLD)
            counts[group+"_closed"] += 1
            counts[group+"_passed"] += int(deployed_pass)
            counts[group+"_full_matrix_passed"] += int(exact_pass)
            if not same:
                joint = {(True, True): "both", (False, False): "neither",
                         (True, False): "compressed_only", (False, True): "full_matrix_only"}
                counts["differ_"+joint[deployed_pass, exact_pass]] += 1
        if decisions is not None:
            reviewed = tested_nomination.get(end, {})
            decisions.append({"after_label": end, "compressed": pairs[current], "same_history_exact": pairs[best],
                              "future_test": reviewed.get("outcome", "pending"),
                              "future_log_e5": compressed_e5, "same_history_full_matrix_log_e5": exact_e5})
    assert counts["agree"]+counts["differ"] == len(nominees)
    return counts, float(max_log_error)


def audit(root):
    with (root/"controlled.json").open() as handle:
        meta = json.load(handle)
    totals = Counter()
    report = {}
    largest = 0.
    for law in meta["laws"]:
        file = root/f"{law}.npz"
        with file.open("rb") as handle:
            assert hashlib.file_digest(handle, "sha256").hexdigest() == meta["ledgers"][file.name]
        counts = Counter()
        with np.load(file, allow_pickle=False) as archive:
            rows = meta["conditions"][law]["seeds"]
            assert [row["seed"] for row in rows] == list(range(91000, 91024))
            for row in rows:
                seed_counts, difference = audit_seed(row, archive, meta)
                counts.update(seed_counts)
                largest = max(largest, difference)
        report[law] = dict(counts)
        totals.update(counts)
    return {"by_law": report, "all": dict(totals), "largest_rounded_score_gap": largest}


def technical_fixture():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"prototype"))
    from nomination_head import commission

    # Technical inputs only: cycle the balanced six-bit cube in freshly shuffled
    # order in each block. Labels depend on prespecified pair or triple products.
    width, total, seed = 6, 640, 650143
    rng = random.Random(seed)
    model = commission(width, [0], [], "compressed")
    opening = model.last_nomination.copy()
    pairs = list(combinations(range(width), 2))
    p, eta, masks, y, tested, log_e5 = [], [], [], [], [], []
    tests, noms = [], []
    for block in range(total//64):
        order = list(range(64))
        rng.shuffle(order)
        for mask in order:
            bits = [(mask >> j) & 1 for j in range(width)]
            z = [2*x-1 for x in bits]
            truth = (z[2]*z[4] if block < 4 else
                     z[1]*z[5] if block < 8 else z[0]*z[3]*z[5])
            label = int(truth > 0)
            pred, ticket = model.forecast(0, .5, bits)
            p.append(pred)
            eta.append(ticket.eta)
            y.append(label)
            masks.append(mask)
            tested.append(pairs.index(ticket.candidate_pair) if ticket.candidate_pair is not None else -1)
            model.update(0, .5, bits, label, ticket)
            t = len(p)
            event = model.last_test
            log_e5.append(np.nan)
            if event is not None and event["step"] == t:
                log_e5[-1] = event["log_e5"]
                tests.append({"age": event["age"], "start": event["start_route_visit"], "end": t,
                              "pair": event["pair"], "outcome": event["status"], "log_e5": event["log_e5"]})
            nomination = model.last_nomination
            if nomination is not None and nomination["step"] == t:
                noms.append(nomination.copy())
    archive = {f"seed_{seed}_"+k: np.array(v) for k, v in (
        ("probabilities", [p]), ("feature_masks", masks), ("labels", y),
        ("probe_ids", [tested]), ("log_e5", [log_e5]), ("parent_logits", [eta]))}
    path = {"opening": opening, "tests": tests, "nominations": noms}
    digest = hashlib.sha256(np.array(p, dtype=">f8").tobytes()).hexdigest()
    record = {"seed": seed, "law": "technical", "search": {"compressed": path},
              "policies": {"compressed": {"forecast_sha256": digest}}}
    meta = {"width": width, "warm": 0, "visits": total, "policies": ["compressed"],
            "search_policies": ["compressed"]}
    decisions = []
    counts, error = audit_seed(record, archive, meta, decisions)
    assert counts["agree"] == counts["agree_closed"] == 3 and counts["agree_passed"] == 2
    assert counts["differ"] == 7 and counts["differ_closed"] == 6 and counts["differ_pending"] == 1
    assert counts["differ_passed"] == counts["differ_full_matrix_passed"] == 0
    assert counts["agree_full_matrix_passed"] == 2 and counts["differ_neither"] == 6
    return {"seed": seed, "sha256": digest, "counts": dict(counts),
            "largest_rounded_score_gap": error, "decisions": decisions}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=DEFAULT)
    parser.add_argument("--registered", action="store_true", help="read the five released study ledgers")
    parser.add_argument("--algebra-only", action="store_true")
    args = parser.parse_args()
    algebra_check()
    if args.algebra_only:
        print("The block matrix projection matched direct per-row updates.")
    elif args.registered:
        print(json.dumps(audit(args.results), indent=2))
    else:
        print(json.dumps(technical_fixture(), indent=2))
