"""Replay the four public streams with the frozen dimension-normalized control."""

import csv
from datetime import datetime
import gzip
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
PREVIOUS = ROUND.parent / "round_07/evaluation"
sys.dont_write_bytecode = True
sys.path.insert(0, str(PREVIOUS))
from run import history, route_index
sys.path.insert(0, str(ROUND / "prototype"))
from pair_head import commission, sigmoid
import numpy as np


MAIN_WIDTH = 46
FULL_WIDTH = 1036
FIXED = ("main", "original_full", "normalized_full")
ROSTERS = (MAIN_WIDTH, FULL_WIDTH, FULL_WIDTH)
STEPS = (.2, .2, .2 * math.sqrt(MAIN_WIDTH / FULL_WIDTH))
SPARSE = {"grow": "growing", "fixed4": "fixed4"}
ARMS = (*FIXED, *SPARSE)
CUTS = {"i94": (17491, 23084), "beijing": (2033, 39724),
        "jc": (17540, 17516), "air": (3257, 4414)}
PROTOCOL_SHA = "48dace8625cb879e011b7b61c1b737f90792d61683674ac6af759bdd854f1c9d"


class FixedHead:
    def __init__(self, routes, width, rate):
        self.width = width
        self.rate = rate
        self.weights = {r: np.zeros(width) for r in routes}
        self.accumulator = dict.fromkeys(routes, 1.)

    def forecast(self, route, base_logit, design):
        w = self.weights[route]
        eta = base_logit + w[0] + float(w[1:MAIN_WIDTH] @ design[1:MAIN_WIDTH])
        if self.width > MAIN_WIDTH:
            eta += float(np.add.accumulate(w[MAIN_WIDTH:] * design[MAIN_WIDTH:])[-1])
        return eta, sigmoid(eta)

    def update(self, route, design, p, y):
        residual = y - p
        self.accumulator[route] += residual * residual
        step = self.rate * residual / math.sqrt(self.accumulator[route])
        self.weights[route] += step * design[:self.width]


def summarize(logits, probabilities, labels):
    margin = (2 * labels - 1) * logits
    return {
        "loss_nats": math.fsum(np.logaddexp(0., -margin)),
        "confident_correct": int(np.count_nonzero(margin >= math.log(99.))),
        "confident_wrong": int(np.count_nonzero(margin <= -math.log(99.))),
        "rounded_zero": int(np.count_nonzero(probabilities == 0.)),
        "rounded_one": int(np.count_nonzero(probabilities == 1.)),
        "max_abs_logit": float(np.max(np.abs(logits))),
        "eta_p_ordered_be_f64_sha256": hashlib.sha256(
            np.column_stack((logits, probabilities)).astype(">f8").tobytes()
        ).hexdigest(),
    }


def stream(name):
    warm, deployment, tree, _, _ = history(name)
    n, count = CUTS[name]
    assert (len(warm), len(deployment)) == (n, count)
    routes = [i for i, node in enumerate(tree.nodes) if not isinstance(node, tuple)]
    routed_warm = [(route_index(tree, bits), base, bits, y) for base, bits, y in warm]
    payload = hashlib.sha256()
    sparse = {arm: commission(45, routes, routed_warm, mode=mode) for arm, mode in SPARSE.items()}
    references = [commission(45, routes, routed_warm, mode=mode) for mode in ("linear", "full")]
    max_errors = np.zeros((len(references), 2))
    models = [FixedHead(routes, width, rate) for width, rate in zip(ROSTERS, STEPS, strict=True)]
    left, right = np.triu_indices(45, 1)
    design = np.empty(FULL_WIDTH, dtype=np.int8)
    design[0] = 1

    def set_design(bits):
        design[1:MAIN_WIDTH] = 2 * np.asarray(bits, dtype=np.int8) - 1
        design[MAIN_WIDTH:] = design[1 + left] * design[1 + right]

    def record_inputs(route, b, bits, label):
        payload.update(struct.pack(">Id", route, b))
        payload.update(bytes(bits))
        payload.update(bytes([label]))

    for route, base, bits, y in routed_warm:
        record_inputs(route, base, bits, y)
        offset = math.log(base) - math.log1p(-base)
        set_design(bits)
        for model in models:
            _, p = model.forecast(route, offset, design)
            model.update(route, design, p, y)

    logits = np.empty((len(ARMS), count))
    probabilities = np.empty_like(logits)
    labels = np.empty(count, dtype=int)
    with gzip.open(PREVIOUS / "ledgers" / f"{name}.csv.gz", "rt") as previous:
        for i, (case, recorded) in enumerate(zip(deployment, csv.DictReader(previous), strict=True)):
            stamp, base, bits, y, route, local = case
            assert (stamp, base, y, route, local) == (
                datetime.fromisoformat(recorded["timestamp"]), float(recorded["p_ftrl"]),
                int(recorded["y"]), int(recorded["route"]), int(recorded["local_visit"]))
            record_inputs(route, base, bits, y)
            offset = math.log(base) - math.log1p(-base)
            set_design(bits)
            for a, model in enumerate(models):
                eta, p = model.forecast(route, offset, design)
                logits[a, i], probabilities[a, i] = eta, p
                model.update(route, design, p, y)
            for a, arm in enumerate(SPARSE, start=len(FIXED)):
                p, ticket = sparse[arm].forecast(route, base, bits)
                logits[a, i], probabilities[a, i] = ticket.eta, p
                sparse[arm].update(route, base, bits, y, ticket)
            for a, reference in enumerate(references):
                p, ticket = reference.forecast(route, base, bits)
                max_errors[a] = np.maximum(max_errors[a], (
                    abs(ticket.eta - logits[a, i]), abs(p - probabilities[a, i])))
                reference.update(route, base, bits, y, ticket)
            labels[i] = y
    stats = {arm: summarize(logits[k], probabilities[k], labels) for k, arm in enumerate(ARMS)}
    delta = {arm: stats["normalized_full"]["loss_nats"] - stats[arm]["loss_nats"]
             for arm in ARMS if arm != "normalized_full"}
    previous_main = json.loads((PREVIOUS.parent / "checks/all_bits_real.json").read_text())
    main_error = stats["main"]["loss_nats"] - previous_main["streams"][name]["total_nats"]
    assert abs(main_error) < 1e-8 and np.max(max_errors) < 1e-9, (name, main_error, max_errors)
    validation = {arm: dict(max_abs_eta_error=err[0], max_abs_p_error=err[1])
                  for arm, err in zip(FIXED[:2], max_errors, strict=True)}
    validation["main_minus_r7_total_nats"] = main_error
    return dict(warm=n, scored=count, routes=len(routes), arms=stats, validation=validation,
                normalized_full_minus_nats=delta, input_sha256=payload.hexdigest())


def main():
    assert hashlib.sha256((HERE / "scale_protocol.md").read_bytes()).hexdigest() == PROTOCOL_SHA
    results = {"protocol_sha256": PROTOCOL_SHA, "rates": dict(zip(FIXED, STEPS, strict=True)),
               "input_hash_layout": "route uint32 big-endian, base float64 big-endian, 45 bit bytes, label byte; warm then deployment",
               "streams": {}}
    for name in CUTS:
        results["streams"][name] = stream(name)
        print(name, results["streams"][name]["normalized_full_minus_nats"], flush=True)
    (HERE / "scale_results.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
