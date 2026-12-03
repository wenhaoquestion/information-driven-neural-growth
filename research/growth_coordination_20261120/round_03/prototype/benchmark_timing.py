"""Measure isolated forecast and update times on two locked deployment streams.

Run after study.py and audit.py using the project Python environment. The four
policies replay identical precomputed (base forecast, candidate bits, label)
rows for each condition. Every timed run starts from the same commissioned state.
"""

import copy
import gc
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import random
import statistics
import struct
import time

import numpy as np

from study import GAIN, MODES, ONSET, SCORED, loss, make_policy, tags, warm_state
from branch import Leaf


HERE = Path(__file__).resolve().parent
WARM, SEED = 2048, 73200
ARMS = ("frozen", *MODES)
CONDITIONS = ("sustained", "null")


def generate(condition, warm_ftrl):
    ftrl = copy.deepcopy(warm_ftrl)
    generator = random.Random(SEED)
    rows = []
    for n in range(1, SCORED + 1):
        x, z = generator.getrandbits(1), generator.getrandbits(1)
        u = generator.random()
        t, bit = tags(x, z), x ^ z
        q = ftrl.forecast(t)
        truth = q
        if condition == "sustained" and n >= ONSET:
            truth = q * GAIN[bit] / ((1 - q) + q * GAIN[bit])
        y = int(u < truth)
        rows.append((q, (bit,), y))
        ftrl.update(t, q, y)
    return rows


def replay(model, rows):
    for q, bits, y in rows:
        _, visit = model.forecast(q, bits)
        model.update(q, bits, y, visit)


def initial_models(warm_tree):
    frozen = copy.deepcopy(warm_tree)
    frozen.cap = 1 + len(warm_tree.events)
    return {"frozen": frozen, **{m: make_policy(warm_tree, m) for m in MODES}}


def end_state(model, mode):
    tree = model if mode == "frozen" else model.local.hard
    leaves = [node for node in tree.nodes if isinstance(node, Leaf)]
    fields = ("weights", "searches", "branch_counts", "null_grid")
    buffers = {k: sum(getattr(node, k).nbytes for node in leaves) for k in fields}
    gates = () if mode == "frozen" else model.local.gates.values()
    parents = sum(g.weights.nbytes for g in gates)
    odds = 0 if mode == "frozen" else 16 + len(gates) * 8
    events = [e for e in tree.events if e["sample"] > WARM]
    assert len(events) <= 1  # Both child contexts have a constant sole candidate.
    gated_visits = SCORED - (events[0]["sample"] - WARM) if events else 0
    return {
        "scored_rows": tree.seen - WARM,
        "promotion_visits": [e["sample"] - WARM for e in events],
        "scored_candidate_side_updates": getattr(tree, "candidate_side_updates", 0),
        "cut_resets": getattr(tree, "cut_resets", 0),
        "epoch_resets": getattr(tree, "epoch_resets", 0),
        "calibrator_forecast_update_pairs": SCORED + gated_visits,
        "local_gate_and_shared_prior_forecast_updates": gated_visits,
        "leaf_search_banks": len(leaves),
        "leaf_buffer_bytes_by_field": buffers,
        "candidate_index_buffer_bytes": tree.arange.nbytes,
        "retained_parent_buffer_bytes": parents,
        "gate_and_shared_prior_float64_odds_payload_bytes": odds,
        "counted_numeric_bytes": sum(buffers.values()) + tree.arange.nbytes + parents + odds,
        "epoch_index_entries_excluded_from_payload": len(getattr(tree, "epoch_index", {})),
    }


def validate(model, mode, rows, expected):
    """Untimed warm pass independently checks probabilities via their scored total."""
    total = 0.
    for q, bits, y in rows:
        p, visit = model.forecast(q, bits)
        total += loss(p, y)
        model.update(q, bits, y, visit)
    key = "frozen" if mode == "frozen" else mode + "_shared"
    error = abs(total - expected["loss"]["all"][key])
    assert error < 1e-8
    state = end_state(model, mode)
    assert state["scored_rows"] == SCORED
    if mode == "frozen":
        assert not state["promotion_visits"] and state["leaf_search_banks"] == expected["warm_width"]
    else:
        ref = expected["modes"][mode]
        assert state["promotion_visits"] == [e["deployment_visit"] for e in ref["events"]]
        assert state["scored_candidate_side_updates"] == ref["candidate_side_updates"]
        assert [state[k] for k in ("cut_resets", "epoch_resets")] == [
            ref[k] for k in ("cut_resets", "epoch_resets")]
        assert state["calibrator_forecast_update_pairs"] == ref["shared_calibrator_visit_pairs"]
        assert state["local_gate_and_shared_prior_forecast_updates"] == ref["local_gate_and_policy_mixture_visits"]
        assert state["counted_numeric_bytes"] == ref["state"]["shared_prior_numeric_bytes_excluding_counters"]
    return state, error


def run():
    source = HERE / "results.json"
    results = json.loads(source.read_text())["warm_ages"][str(WARM)]["conditions"]
    ftrl, hard = warm_state(WARM)
    models = initial_models(hard)
    streams = {condition: generate(condition, ftrl) for condition in CONDITIONS}
    records = {}
    for condition, rows in streams.items():
        expected = next(r for r in results[condition]["seeds"] if r["seed"] == SEED)
        records[condition] = {}
        for arm in ARMS:
            state, error = validate(copy.deepcopy(models[arm]), arm, rows, expected)
            records[condition][arm] = {"state_and_work": state, "loss_parity_error_nats": error,
                                       "timings_ns": []}

    # Balanced four-order design. Each arm takes every position once and
    # every ordered pair occurs once in consecutive positions.
    orders = [[ARMS[(k + i) % 4] for i in (0, 1, 3, 2)] for k in range(4)]
    for k, order in enumerate(orders):
        condition_order = CONDITIONS if k % 2 == 0 else tuple(reversed(CONDITIONS))
        for condition in condition_order:
            rows = streams[condition]
            for arm in order:
                model = copy.deepcopy(models[arm])
                gc.collect()
                cpu_start = time.process_time_ns()
                wall_start = time.perf_counter_ns()
                replay(model, rows)
                wall = time.perf_counter_ns() - wall_start
                cpu = time.process_time_ns() - cpu_start
                cell = records[condition][arm]
                assert cell["state_and_work"] == end_state(model, arm)
                cell["timings_ns"].append({"wall": wall, "process_cpu": cpu})
    for condition in CONDITIONS:
        for cell in records[condition].values():
            cell["us_per_scored_visit"] = {}
            for key in ("wall", "process_cpu"):
                values = [sample[key] / (SCORED * 1000) for sample in cell["timings_ns"]]
                cell["us_per_scored_visit"][key] = {
                    "median": statistics.median(values), "min": min(values), "max": max(values)}
    return {
        "warm": WARM, "seed": SEED, "scored_visits_per_replay": SCORED,
        "repeats": len(orders), "arm_orders": orders,
        "condition_order_by_repeat": [CONDITIONS if k % 2 == 0 else tuple(reversed(CONDITIONS))
                                      for k in range(len(orders))],
        "method": ("Wall and process CPU clocks surround the complete forecast/update loop, including "
                   "allocation and the Python row loop on pregenerated inputs. Stream and FTRL work, "
                   "commissioning, cloning, garbage collection before each run, and the preliminary "
                   "loss-parity replay occur outside timing. All modes include their ordinary model "
                   "diagnostic counters. Each cell describes four timings of one seed on this host."),
        "memory_accounting": ("The frozen clone retains its leaf search buffers. Count array nbytes and "
                              "the payload of shared-prior and gate float64 odds. Exclude Python integers "
                              "and object overhead, epoch mappings, event records, FTRL state, allocator "
                              "and transient arrays. Measurement is at the end of the scored deployment."),
        "environment": {"platform": platform.platform(), "machine": platform.machine(),
                        "implementation": platform.python_implementation(), "python": platform.python_version(),
                        "numpy": np.__version__, "logical_cpus": os.cpu_count(),
                        "cyclic_gc_enabled": gc.isenabled(),
                        "thread_configuration": {k: os.environ[k] for k in ("OMP_NUM_THREADS",
                            "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")
                                                 if k in os.environ}},
        "source_sha256": {f.name: sha256(f.read_bytes()).hexdigest() for f in
                          (source, Path(__file__), HERE / "study.py", HERE / "epoch.py")},
        "pregenerated_rows_sha256_big_endian_float64_bit_label": {
            c: sha256(b"".join(struct.pack(">dBB", q, b[0], y) for q, b, y in rows)).hexdigest()
            for c, rows in streams.items()},
        "conditions": records,
    }


if __name__ == "__main__":
    result = run()
    target = HERE / "timing.json"
    target.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    for condition, cells in result["conditions"].items():
        medians = [round(cells[a]["us_per_scored_visit"]["wall"]["median"], 3) for a in ARMS]
        print(condition, dict(zip(ARMS, medians)))
