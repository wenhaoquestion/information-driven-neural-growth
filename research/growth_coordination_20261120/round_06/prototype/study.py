"""Paired synthetic prequential study of a cost-capped one-step bank."""

import hashlib
from concurrent.futures import ProcessPoolExecutor
from itertools import islice
import json
import math
from pathlib import Path
import platform
import random
import statistics
import struct
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
SEEDS = tuple(range(90600, 90616))
CONDITIONS = ("selective", "diffuse", "no_new_signal")
FEATURES = 16
WARM_HOURS = 384
SCORED_HOURS = 3072
WARM_STRENGTH = 0.65
RESIDUAL_STRENGTH = 1.8
MODES = ("adaptive", "fixed", "full")
LOSS_ARMS = MODES + ("base",)
BUDGET = 4
BLOCK = 64
MARGIN = math.log(10)
ROOT = HERE.parents[3]


def design(seed):
    """Draw the hidden predictive columns independently of all observation draws."""
    order = list(range(FEATURES))
    random.Random(seed + 1_000_000).shuffle(order)
    return order[0], order[1]


def probability(logit):
    return 1 / (1 + math.exp(-logit))


def stream(seed, condition):
    if condition not in CONDITIONS:
        raise ValueError(f"Unknown scenario {condition!r}")
    anchor, signal = design(seed)
    rng = random.Random(seed)
    for t in range(WARM_HOURS + SCORED_HOURS):
        bits = tuple(rng.getrandbits(1) for _ in range(FEATURES))
        base_logit = 0.4 * (2 * rng.getrandbits(1) - 1)
        draw = rng.random()
        logit = base_logit + WARM_STRENGTH * (2 * bits[anchor] - 1)
        if t >= WARM_HOURS:
            if condition == "selective":
                logit += RESIDUAL_STRENGTH * (2 * bits[signal] - 1)
            elif condition == "diffuse":
                signed_sum = sum(2 * b - 1 for i, b in enumerate(bits) if i != anchor)
                logit += RESIDUAL_STRENGTH * signed_sum / math.sqrt(FEATURES - 1)
        yield probability(base_logit), bits, int(draw < probability(logit))


def paired(differences):
    mean = statistics.mean(differences)
    radius = 1.96 * statistics.stdev(differences) / math.sqrt(len(differences))
    return {
        "mean_nats": mean,
        "approximate_95_mean_interval": [mean - radius, mean + radius],
        "wins_ties_losses": [
            sum(x < -1e-8 for x in differences),
            sum(abs(x) <= 1e-8 for x in differences),
            sum(x > 1e-8 for x in differences),
        ],
    }


def run_seed(seed, condition):
    from cost_bank import CostBank, warm_root

    rows = stream(seed, condition)
    inputs = hashlib.sha256()

    def record_row(row):
        base, bits, y = row
        inputs.update(struct.pack(">d", base) + bytes(bits) + bytes([y]))
        return row

    warm = warm_root(FEATURES, (record_row(row) for row in islice(rows, WARM_HOURS)))
    # Check the fitted fixed subset against a direct warm-only integrated likelihood.
    scores = np.logaddexp.reduce(warm.nodes[0].searches, axis=2).sum(axis=1)
    ranking = sorted(range(FEATURES), key=lambda i: (-scores[i], i))
    arms = {mode: CostBank(warm, mode=mode, budget=BUDGET, block=BLOCK, margin=MARGIN)
            for mode in MODES}
    initial = {mode: arm.accounting() for mode, arm in arms.items()}
    assert set(initial["fixed"]["selected"]["0"]) == set(ranking[:BUDGET])
    assert set(initial["adaptive"]["selected"]["0"]) == set(ranking[:BUDGET-1])
    peak_bytes = {mode: cost["state_array_bytes"] for mode, cost in initial.items()}
    forecast_hash = {mode: hashlib.sha256() for mode in LOSS_ARMS}
    losses = dict.fromkeys(LOSS_ARMS, 0.0)
    events = []
    for visit, row in enumerate(rows, start=1):
        base, bits, y = record_row(row)
        issued = {mode: arm.forecast(base, bits) for mode, arm in arms.items()}
        forecast_hash["base"].update(struct.pack(">d", base))
        losses["base"] -= math.log(base) if y else math.log1p(-base)
        for mode, (p, ticket) in issued.items():
            assert 0 < p < 1
            forecast_hash[mode].update(struct.pack(">d", p))
            losses[mode] -= math.log(p) if y else math.log1p(-p)
            arms[mode].update(base, bits, y, ticket)
        if visit % BLOCK == 0:
            event = arms["adaptive"].last_promotion
            if event and event["step"] == visit:
                events.append(dict(event))
            for mode, arm in arms.items():
                peak_bytes[mode] = max(peak_bytes[mode], arm.accounting()["state_array_bytes"])
    assert visit == SCORED_HOURS
    final = {mode: arm.accounting() for mode, arm in arms.items()}
    assert len(events) == final["adaptive"]["promotions"]
    assert initial["fixed"]["selected"] == final["fixed"]["selected"]
    for mode, cost in final.items():
        k = FEATURES if mode == "full" else BUDGET
        assert cost["forecast_calls"] == cost["update_calls"] == SCORED_HOURS
        assert cost["incumbent_forecasts"] == cost["incumbent_updates"] == SCORED_HOURS
        assert cost["candidate_forecasts"] == cost["candidate_updates"] == k * SCORED_HOURS
        peak_bytes[mode] = max(peak_bytes[mode], cost["state_array_bytes"])
    anchor, signal = design(seed)
    return {
        "seed": seed, "condition": condition, "warm_feature": anchor, "potential_selective_feature": signal,
        "warm_ranking": ranking, "loss_nats": losses, "adaptive_promotions": events,
        "warm_accounting": warm.warm_accounting, "at_commission": initial, "after_scoring": final,
        "peak_retained_array_bytes": peak_bytes, "input_sha256": inputs.hexdigest(),
        "forecast_sha256": {mode: h.hexdigest() for mode, h in forecast_hash.items()},
    }


def summarize(rows):
    n = len(rows)
    totals = {m: statistics.mean(row["loss_nats"][m] for row in rows) for m in LOSS_ARMS}
    compare = {}
    for a, b in (("adaptive", "fixed"), ("adaptive", "full"), ("fixed", "full")):
        difference = paired([r["loss_nats"][a] - r["loss_nats"][b] for r in rows])
        difference["mean_nats_per_visit"] = difference["mean_nats"] / SCORED_HOURS
        difference["approximate_95_per_visit_interval"] = [
            value / SCORED_HOURS for value in difference["approximate_95_mean_interval"]]
        compare[f"{a}_minus_{b}"] = difference
    mean_cost = {}
    for mode in MODES:
        keys = [k for k, v in rows[0]["after_scoring"][mode].items() if type(v) in (int, float)]
        mean_cost[mode] = {k: statistics.mean(row["after_scoring"][mode][k] for row in rows) for k in keys}
    return {
        "seeds": n, "mean_cumulative_nats": totals,
        "mean_nats_per_visit": {m: value / SCORED_HOURS for m, value in totals.items()},
        "paired_cumulative_nats": compare, "mean_measured_cost": mean_cost,
        "approaches_full_at_0_001_nat_per_visit": compare["adaptive_minus_full"]["mean_nats_per_visit"] <= 0.001,
        "seeds_with_any_promotion": sum(bool(r["adaptive_promotions"]) for r in rows),
        "seeds_warm_fixed_contains_warm_feature": sum(r["warm_feature"] in r["warm_ranking"][:BUDGET] for r in rows),
        "seeds_warm_fixed_contains_potential_selective_feature": sum(
            r["potential_selective_feature"] in r["warm_ranking"][:BUDGET] for r in rows),
        "seeds_final_adaptive_contains_potential_selective_feature": sum(
            r["potential_selective_feature"] in r["after_scoring"]["adaptive"]["selected"]["0"] for r in rows),
    }


def replay_task(task):
    seed, condition = task
    first = run_seed(seed, condition)
    replay = run_seed(seed, condition)
    if first != replay:
        raise RuntimeError(f"Deterministic replay failed for {task}")
    return first


def frozen_hashes():
    lock_file = HERE / "freeze.json"
    expected = json.loads(lock_file.read_text())["sha256"]
    required = (HERE / "cost_bank.py", HERE / "study.py", HERE / "PROTOCOL.md", HERE / "API.md",
                HERE.parents[1] / "round_03/checks/fixed_bank.py")
    for path in required:
        assert str(path.relative_to(ROOT)) in expected, f"missing from freeze: {path.name}"
    for path, digest in expected.items():
        actual = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
        if actual != digest:
            raise RuntimeError(f"Frozen source changed: {path}")
    return expected, hashlib.sha256(lock_file.read_bytes()).hexdigest()


def main():
    sources, lock_digest = frozen_hashes()
    jobs = [(seed, condition) for condition in CONDITIONS for seed in SEEDS]
    workers = int(sys.argv[1]) if len(sys.argv) == 2 else 4
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(replay_task, jobs))
    assert (sources, lock_digest) == frozen_hashes()
    result = {
        "python": platform.python_version(), "numpy": np.__version__, "freeze_sha256": lock_digest,
        "source_sha256": sources, "seeds": list(SEEDS), "warm_visits": WARM_HOURS, "scored_visits": SCORED_HOURS,
        "paired_seed_conditions": len(rows), "complete_replays_per_seed_condition": 2,
        "features": FEATURES, "budget": BUDGET, "block": BLOCK, "margin": MARGIN,
        "conditions": {},
    }
    for condition in CONDITIONS:
        selected = [r for r in rows if r["condition"] == condition]
        result["conditions"][condition] = {"seeds": selected, "summary": summarize(selected)}
    payload = json.dumps(result, indent=2, allow_nan=False) + "\n"
    output = HERE / "results.json"
    if output.exists() and output.read_text() != payload:
        raise RuntimeError("Re-run differs from the stored study results")
    output.write_text(payload)
    print(f"{len(rows)} paired runs, each reconstructed twice. Frozen source hashes verified.")


if __name__ == "__main__":
    main()
