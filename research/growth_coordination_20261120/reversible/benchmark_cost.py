"""Time separate warm-started arms on the fixed synthetic cost replay.

Run from the project root with

    .venv/bin/python -B research/growth_coordination_20261120/reversible/benchmark_cost.py
"""
import copy
import gc
import hashlib
import itertools
import json
import math
import os
import platform
import random
import statistics
import sys
import time
from pathlib import Path

import numpy as np

from reversible import ReversibleGrowth
from branch import CalibratedGrowth


HERE = Path(__file__).resolve().parent
SEED = 53200
WARM = 256
SCORED = 2400
PULSE = 512
ARMS = ("hard", "frozen", "reversible")
CONDITIONS = ("lasting", "transient", "no_change")


def pregenerate():
    rng = random.Random(SEED)
    draws = [(rng.getrandbits(1), rng.random()) for _ in range(WARM + SCORED)]
    high = 1 / (1 + math.exp(-1))
    streams = {}
    for name in CONDITIONS:
        rows = []
        for i, (bit, uniform) in enumerate(draws):
            on = i >= WARM and (name == "lasting" or (name == "transient" and i < WARM + PULSE))
            truth = (high if bit else 1 - high) if on else .5
            rows.append(((bit,), int(uniform < truth)))
        streams[name] = rows
    return streams


def replay(model, rows):
    for bits, y in rows:
        _, visit = model.forecast(.5, bits)
        model.update(.5, bits, y, visit)


def initial_models(warm_rows):
    hard = CalibratedGrowth(1)
    reversible = ReversibleGrowth(1)
    replay(hard, warm_rows)
    replay(reversible, warm_rows)
    assert hard.events == reversible.hard.events
    frozen = copy.deepcopy(hard)
    frozen.cap = len(frozen.events) + 1
    return dict(hard=hard, frozen=frozen, reversible=reversible)


def tree(model):
    return model.hard if isinstance(model, ReversibleGrowth) else model


def numeric_state(model):
    router = tree(model)
    leaves = [node for node in router.nodes if not isinstance(node, tuple)]
    leaf_arrays = sum(node.weights.nbytes + node.searches.nbytes + node.branch_counts.nbytes
                      + node.null_grid.nbytes for node in leaves)
    gates = list(model.gates.values()) if isinstance(model, ReversibleGrowth) else []
    gate_arrays = sum(gate.weights.nbytes for gate in gates)
    # log_child_odds is one binary64 value per gate, often a boxed Python float.
    gate_odds_bytes = 8 * len(gates)
    return {
        "scored_mean_leaves_before_forecast": 1 + sum(
            max(0, WARM + SCORED - max(WARM, event["sample"])) for event in router.events) / SCORED,
        "final_leaves": len(leaves),
        "promotions_global_rows": [event["sample"] for event in router.events],
        "leaf_array_bytes": leaf_arrays,
        "candidate_index_array_bytes": router.arange.nbytes,
        "retained_parent_array_bytes": gate_arrays,
        "gate_log_odds_value_bytes": gate_odds_bytes,
        "counted_numeric_bytes": leaf_arrays + router.arange.nbytes + gate_arrays + gate_odds_bytes,
    }


def benchmark():
    streams = pregenerate()
    warm_rows = streams["lasting"][:WARM]
    assert all(rows[:WARM] == warm_rows for rows in streams.values())
    scored_rows = {name: rows[WARM:] for name, rows in streams.items()}
    prototypes = initial_models(warm_rows)
    times = {name: {arm: [] for arm in ARMS} for name in CONDITIONS}
    sizes = {}
    orders = list(itertools.permutations(ARMS))
    condition_orders = []
    for rep, arm_order in enumerate(orders):
        k = rep % len(CONDITIONS)
        condition_order = CONDITIONS[k:] + CONDITIONS[:k]
        condition_orders.append(condition_order)
        for name in condition_order:
            events = {}
            for arm in arm_order:
                model = copy.deepcopy(prototypes[arm])
                rows = scored_rows[name]
                gc.collect()
                cpu_start = time.process_time_ns()
                wall_start = time.perf_counter_ns()
                replay(model, rows)
                wall_ns = time.perf_counter_ns() - wall_start
                cpu_ns = time.process_time_ns() - cpu_start
                times[name][arm].append({"wall_ns": wall_ns, "process_cpu_ns": cpu_ns})
                state = numeric_state(model)
                saved = sizes.setdefault(name, {}).setdefault(arm, state)
                assert state == saved
                events[arm] = tree(model).events
            assert events["hard"] == events["reversible"]
            assert events["frozen"] == prototypes["frozen"].events

    metrics = {}
    for name, arms in times.items():
        metrics[name] = {}
        for arm, samples in arms.items():
            timing = {}
            for key in ("wall_ns", "process_cpu_ns"):
                us = [s[key] / (1000 * SCORED) for s in samples]
                timing[key.removesuffix("_ns") + "_us_per_visit"] = {
                    "median": statistics.median(us), "min": min(us), "max": max(us)}
            metrics[name][arm] = {"timing": timing, "retained_state": sizes[name][arm],
                                  "raw_runs_in_order": samples}

    modules = (sys.modules["branch"].__file__, sys.modules["reversible"].__file__, __file__)
    return {
        "seed": SEED, "warm_rows": WARM, "timed_rows_per_run": SCORED,
        "transient_signal_rows": PULSE, "repetitions": len(orders),
        "arm_order_by_repeat": orders, "condition_order_by_repeat": condition_orders,
        "method": (
            "Each timer surrounds only the complete per-row forecast and update loop for one arm. "
            "Rows and labels are pregenerated. Each arm gets a fresh deep copy of its warmed state "
            "and a garbage collection before the timer. Timing includes Python loop and native "
            "NumPy work. Stream generation, copying, state and event checks, and loss scoring are "
            "outside timing. Wall clock uses perf_counter_ns and process CPU uses process_time_ns. "
            "These six timings per cell measure this host and seed, not seed variation."),
        "state_accounting": (
            "Count NumPy data buffers for live leaves, the candidate index and retained parents, "
            "plus 8 payload bytes per gate log odds. This excludes array and object headers, gates' "
            "routing IDs, dictionaries, events, counters, allocator overhead and temporaries. "
            "Frozen copies retain their inactive search buffers. The base is constant."),
        "environment": {
            "platform": platform.platform(), "machine": platform.machine(),
            "python": platform.python_version(), "implementation": platform.python_implementation(),
            "numpy": np.__version__, "logical_cpus": os.cpu_count(), "cyclic_gc_enabled": gc.isenabled(),
            "thread_environment": {k: os.environ[k] for k in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS") if k in os.environ},
        },
        "sha256": {Path(p).name: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in modules},
        "conditions": metrics,
    }


if __name__ == "__main__":
    out = HERE / "cost_timing.json"
    result = benchmark()
    out.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(out)
