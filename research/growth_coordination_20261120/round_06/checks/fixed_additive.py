"""A fixed four-bit online logistic correction, with supervised warm selection."""
from array import array
from collections import defaultdict
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
from time import perf_counter_ns

import numpy as np


HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
sys.path.insert(0, str(ROUND / "evaluation"))
from data_adapter import SOURCES, OnlineLogistic, iter_stream
sys.path[:0] = [str(ROUND / "prototype"), str(ROUND.parents[1] / "continuation_20261120/application/shared_offset")]
from cost_bank import CostBank
from branch import CalibratedGrowth
from grow_bank import GrowBank


def sigmoid(x):
    e = math.exp(-abs(x))
    return 1 / (1 + e) if x >= 0 else e / (1 + e)


def partial_scores(x, z, logits, y):
    """Ridge-adjusted forward score for each remaining signed covariate."""
    beta = np.zeros(x.shape[1])
    eye = np.eye(x.shape[1])
    for _ in range(40):
        eta = logits + x @ beta
        p = np.exp(-np.logaddexp(0, -eta))
        w = p * (1 - p)
        h = (x.T * w) @ x + eye
        grad = x.T @ (y - p) - beta
        if np.max(np.abs(grad)) < 1e-7:
            break
        step = np.linalg.solve(h, grad)
        old = np.sum(np.logaddexp(0, eta) - y * eta) + beta @ beta / 2
        scale = 1.0
        while scale > 1e-9:
            trial = beta + scale * step
            te = logits + x @ trial
            if np.sum(np.logaddexp(0, te) - y * te) + trial @ trial / 2 <= old + 1e-12:
                break
            scale *= 0.5
        beta += scale * step
    eta = logits + x @ beta
    p = np.exp(-np.logaddexp(0, -eta))
    w = p * (1 - p)
    weighted = x.T * w
    cross = weighted @ z
    h = weighted @ x + eye
    info = 1 + np.sum(w) - np.sum(cross * np.linalg.solve(h, cross), axis=0)
    return np.square(z.T @ (y - p)) / info


def select(bits, bases, y):
    z = 2.0 * bits - 1.0
    logits = np.log(bases) - np.log1p(-bases)
    x = np.ones((len(y), 1))
    ids = []
    for _ in range(4):
        scores = np.round(partial_scores(x, z, logits, y), 12)
        scores[ids] = -np.inf
        j = int(np.argmax(scores))
        ids.append(j)
        x = np.column_stack((x, z[:, j]))
    return array("i", ids)


@dataclass
class Leaf:
    indices: array
    # bias, four slopes, common accumulated squared gradient
    state: array


@dataclass(frozen=True, slots=True)
class Ticket:
    owner: object
    version: int
    base: float
    route: int
    signs: tuple
    probability: float


class FixedFour:
    def __init__(self, warm, rows):
        self.j = warm.j
        self.version = 0
        self.owner = object()
        self.routers = {i: node for i, node in enumerate(warm.nodes) if isinstance(node, tuple)}
        buckets = defaultdict(list)
        for b, bits, y in rows:
            buckets[self.route(bits)].append((b, bits, y))
        self.heads = {}
        for route, group in buckets.items():
            b, bits, y = zip(*group)
            indices = select(np.asarray(bits), np.asarray(b), np.asarray(y))
            self.heads[route] = Leaf(indices, array("d", [0.0] * 5 + [1.0]))
        for b, bits, y in rows:
            _, ticket = self.forecast(b, bits)
            self.update(b, bits, y, ticket)

    def route(self, bits):
        i = 0
        while i in self.routers:
            split, left = self.routers[i]
            i = left + self.bit(bits, split)
        return i

    @staticmethod
    def bit(bits, j):
        value = bits[j]
        if value not in (0, 1):
            raise ValueError("expected a binary feature")
        return int(value)

    def inputs(self, bits):
        if len(bits) != self.j:
            raise ValueError("unexpected dictionary length")
        route = self.route(bits)
        leaf = self.heads[route]
        signs = tuple(2 * self.bit(bits, j) - 1 for j in leaf.indices)
        return route, leaf, signs

    def forecast(self, base, bits):
        if not 0 < base < 1:
            raise ValueError("expected an interior base probability")
        route, leaf, z = self.inputs(bits)
        w = leaf.state
        eta = math.log(base) - math.log1p(-base) + w[0] + sum(w[k] * v for k, v in enumerate(z, 1))
        p = sigmoid(eta)
        return p, Ticket(self.owner, self.version, base, route, z, p)

    def update(self, base, bits, y, ticket):
        if (not isinstance(ticket, Ticket) or ticket.owner is not self.owner
                or ticket.version != self.version or base != ticket.base or y not in (0, 1)):
            raise ValueError("expected a binary label and a current ticket for this forecast")
        route, leaf, z = self.inputs(bits)
        if route != ticket.route or z != ticket.signs:
            raise ValueError("routing or selected features changed since forecast")
        w = leaf.state
        residual = y - ticket.probability
        w[5] += residual * residual
        delta = 0.2 * residual / math.sqrt(w[5])
        w[0] += delta
        for k, v in enumerate(z, 1):
            w[k] += delta * v
        self.version += 1


def stream(name):
    if name == "air":
        import fresh_source
        rows, source = fresh_source.load_stream()
        return rows, source["archive_sha256"]
    rows = ((r.timestamp, r.bits, r.tags, r.y, r.deployed) for r in iter_stream(name))
    return rows, SOURCES[name].sha256


def score(name):
    rows, source_hash = stream(name)
    base = OnlineLogistic()
    warm = CalibratedGrowth(45)
    warm_rows = []
    cases = []
    for _, bits, tags, y, deployed in rows:
        b = base.forecast(tags)
        if deployed:
            cases.append((b, bits, y))
        else:
            _, i = warm.forecast(b, bits)
            warm.update(b, bits, y, i)
            warm_rows.append((b, bits, y))
        base.update(tags, b, y)

    start = perf_counter_ns()
    extra = FixedFour(warm, warm_rows)
    elapsed = (perf_counter_ns() - start) * 1e-9
    models = {"additive": extra, **{m: CostBank(warm, mode=m, budget=4)
                                    for m in ("adaptive", "fixed", "full")},
              "grow": GrowBank(warm, budget=4)}
    totals, times, hashes, contrasts = {}, {}, {}, {}
    for name_, model in models.items():
        losses = []
        ns = [0, 0]
        fingerprint = hashlib.sha256()
        for b, bits, y in cases:
            a = perf_counter_ns()
            p, ticket = model.forecast(b, bits)
            c = perf_counter_ns()
            model.update(b, bits, y, ticket)
            e = perf_counter_ns()
            ns[0] += c - a
            ns[1] += e - c
            losses.append(-math.log(p) if y else -math.log1p(-p))
            fingerprint.update(struct.pack(">d", p))
        totals[name_] = math.fsum(losses)
        if name_ == "additive":
            additive_losses = losses
        else:
            contrasts[name_] = math.fsum(x - y for x, y in zip(losses, additive_losses, strict=True))
        times[name_] = [v * 1e-3 / len(cases) for v in ns]
        hashes[name_] = fingerprint.hexdigest()
    ftrl_losses = [-math.log(b) if y else -math.log1p(-b) for b, _, y in cases]
    totals["ftrl"] = math.fsum(ftrl_losses)
    contrasts["ftrl"] = math.fsum(x - y for x, y in zip(ftrl_losses, additive_losses, strict=True))
    return {"source_sha256": source_hash, "warm_hours": len(warm_rows), "scored_hours": len(cases),
            "features_by_route": {i: list(h.indices) for i, h in extra.heads.items()},
            "head_numeric_bytes": sum(h.indices.itemsize*len(h.indices) + h.state.itemsize*len(h.state) for h in extra.heads.values()),
            "forecast_selected_bit_reads": 4 * len(cases), "update_selected_bit_reads": 4 * len(cases),
            "slope_updates": 4 * len(cases), "bias_updates": len(cases),
            "common_gradient_accumulator_updates": len(cases), "warm_rows_replayed": len(warm_rows),
            "dense_warm_bit_table_float64_bytes_if_all_routes_combined": 8 * 45 * len(warm_rows),
            "additive_commission_seconds": elapsed, "mean_us_forecast_update_one_pass": times,
            "total_loss_nats": totals, "paired_policy_minus_additive_nats": contrasts,
            "forecast_sha256": hashes}


if __name__ == "__main__":
    import argparse
    import fcntl
    parser = argparse.ArgumentParser()
    parser.add_argument("streams", nargs="*", default=["i94", "beijing", "jc", "air"])
    selected = parser.parse_args().streams
    out = HERE / "fixed_results.json"
    with (ROUND.parents[1] / "pivot_20261024/TRAINING.lock").open("rb") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        results = json.loads(out.read_text())["streams"] if out.exists() and len(selected) < 4 else {}
        for name in selected:
            results[name] = score(name)
            out.write_text(json.dumps({"model_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                                       "protocol_sha256": hashlib.sha256((HERE/"fixed_protocol.md").read_bytes()).hexdigest(),
                                       "streams":results}, indent=2) + "\n")
            print(name, results[name]["total_loss_nats"], flush=True)
