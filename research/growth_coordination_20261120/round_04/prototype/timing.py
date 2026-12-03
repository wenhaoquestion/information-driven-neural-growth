"""Time the deployed predictor implementations on the locked study's first seed.

Run after study.py and audit.py. The three bank-growth forecasts use the single
joint code path exposed to evaluation. Times for that path include all three.
"""
import copy
import gc
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import platform
import statistics
import struct
import time

import numpy as np

from study import features, stream, success_probability, warm_state
from bank_growth import BankGrowth
from fixed_bank import FixedBank
from branch import Leaf


HERE = Path(__file__).resolve().parent
SEED = 84600
CONDITIONS = ("nested", "one_step", "null")
ARMS = ("ftrl", "frozen", "fixed", "growth_joint_output", "joint")


def generate(condition, ftrl):
    baseline = copy.deepcopy(ftrl)
    rows = []
    for raw, uniform in stream(SEED):
        bits, tags = features(raw)
        q = baseline.forecast(tags)
        y = int(uniform < success_probability(q, bits, condition))
        rows.append((q, bits, tags, y))
        baseline.update(tags, q, y)
    return rows


def prototypes():
    ftrl, tree, joint = warm_state()
    fixed_router = copy.deepcopy(tree)
    fixed_router.cap = len(fixed_router.events) + 1
    return {"ftrl": ftrl, "frozen": fixed_router, "fixed": FixedBank(tree),
            "growth_joint_output": BankGrowth(tree), "joint": joint}


def run_ftrl(model, rows):
    for _, _, tags, y in rows:
        p = model.forecast(tags)
        model.update(tags, p, y)


def run_frozen_or_growing(model, rows):
    for q, bits, _, y in rows:
        _, visit = model.forecast(q, bits)
        model.update(q, bits, y, visit)


def run_fixed_or_joint(model, rows):
    for q, bits, _, y in rows:
        _, visit = model.forecast(q, bits)
        model.update(q, y, visit)


RUNNERS = {"ftrl": run_ftrl, "frozen": run_frozen_or_growing, "fixed": run_fixed_or_joint,
           "growth_joint_output": run_frozen_or_growing, "joint": run_fixed_or_joint}


def bank_size(banks):
    return sum(v.nbytes for bank in banks.values() for v in (bank.incumbent, bank.sides, bank.log_odds))


def tree_size(tree):
    leaves = [node for node in tree.nodes if isinstance(node, Leaf)]
    return {"leaf_posteriors_bytes": sum(node.weights.nbytes for node in leaves),
            "leaf_search_bytes": sum(node.searches.nbytes + node.null_grid.nbytes + node.branch_counts.nbytes
                                     for node in leaves), "proposal_candidate_index_bytes": tree.arange.nbytes,
            "final_leaves": len(leaves)}


def summarize_state(model, arm):
    if arm == "growth_joint_output":
        return {**tree_size(model.tree), "predictive_banks": len(model.banks),
                "predictive_bank_bytes": bank_size(model.banks),
                "shared_predictor_offset_grid_bytes": model.offsets.nbytes,
                "local_and_global_odds_payload_bytes": 8 * (1 + len(model.gate_odds)),
                "proposal_candidate_side_updates": model.candidate_side_updates}
    if arm == "fixed":
        return {"predictive_banks": len(model.banks), "predictive_bank_bytes": bank_size(model.banks),
                "fixed_bank_offset_grid_and_index_bytes": model.features.nbytes + model.offsets.nbytes,
                "proposal_candidate_side_updates": 0}
    if arm == "frozen":
        return {**tree_size(model), "proposal_candidate_side_updates": 0}
    if arm == "joint":
        return {"fixed_cells": len(model.weights), "joint_cell_weights_bytes": model.weights.nbytes,
                "proposal_candidate_side_updates": 0}
    return {"ftrl_coordinates": len(model.state), "ftrl_triples_numeric_payload_bytes": 24 * len(model.state)}


def logloss(p, y):
    return -math.log(p) if y else -math.log1p(-p)


def calibrate(model, arm, rows, recorded):
    sums = {}
    bank_visits = gated_visits = nested_visits = 0
    for q, bits, tags, y in rows:
        if arm == "ftrl":
            p = model.forecast(tags)
            assert p == q
            scores = {"ftrl": p}
            model.update(tags, p, y)
        elif arm == "growth_joint_output":
            local, visit = model.forecast(q, bits)
            scores = {"hard": visit.hard_probability, "fixed": visit.fixed_probability,
                      "global": visit.global_probability, "local": local}
            assert len(visit.bank_ids) == 1 + len(visit.steps)
            bank_visits += len(visit.bank_ids)
            gated_visits += len(visit.steps)
            nested_visits += int(len(visit.steps) > 1)
            model.update(q, bits, y, visit)
        else:
            p, visit = model.forecast(q, bits)
            scores = {arm: p}
            if arm == "frozen":
                model.update(q, bits, y, visit)
            else:
                model.update(q, y, visit)
        for name, prob in scores.items():
            sums[name] = sums.get(name, 0.) + logloss(prob, y)
    discrep = {name: abs(value - recorded["loss"][name]) for name, value in sums.items()}
    assert max(discrep.values()) < 1e-8, (arm, discrep)
    work = {"max_abs_primary_score_error_nats": max(discrep.values())}
    if arm in ("growth_joint_output", "fixed"):
        n = bank_visits if arm == "growth_joint_output" else len(rows)
        cost = recorded["cost"]
        source_arm = "local" if arm == "growth_joint_output" else "fixed"
        assert n == cost[source_arm + "_bank_visits"]
        component_work = n * (cost["feature_count"] + 1)
        work.update(predictive_bank_forecast_updates=n, predictive_offset_component_evaluations=component_work,
                    local_gate_forecast_updates=gated_visits, nested_rows=nested_visits)
        if arm == "growth_joint_output":
            assert component_work == cost["local_bank_component_visits"]
            assert gated_visits == cost["local_gate_visits"]
            assert model.candidate_side_updates == cost["candidate_side_updates"]
            assert bank_size(model.banks) == cost["prediction_banks_numeric_bytes"]
    return {**summarize_state(model, arm), **work}


def main():
    source = HERE / "results.json"
    study = json.loads(source.read_text())
    models = prototypes()
    streams = {c: generate(c, models["ftrl"]) for c in CONDITIONS}
    cells = {}
    for cond, rows in streams.items():
        row = next(r for r in study["conditions"][cond]["seeds"] if r["seed"] == SEED)
        cells[cond] = {arm: {"validated": calibrate(copy.deepcopy(models[arm]), arm, rows, row),
                             "samples_ns": []} for arm in ARMS}
    orders = [ARMS[i:] + ARMS[:i] for i in range(len(ARMS))]
    for i, order in enumerate(orders):
        for cond in CONDITIONS[i % 3:] + CONDITIONS[:i % 3]:
            for arm in order:
                model = copy.deepcopy(models[arm])
                gc.collect()
                cpu_start = time.process_time_ns()
                wall_start = time.perf_counter_ns()
                RUNNERS[arm](model, streams[cond])
                wall = time.perf_counter_ns() - wall_start
                cpu = time.process_time_ns() - cpu_start
                cell = cells[cond][arm]
                assert all(cell["validated"][k] == v for k, v in summarize_state(model, arm).items())
                cell["samples_ns"].append({"wall": wall, "process_cpu": cpu})
    for cond, arms in cells.items():
        for cell in arms.values():
            cell["us_per_scored_visit"] = {}
            for key in ("wall", "process_cpu"):
                times = [s[key] / (len(streams[cond]) * 1000) for s in cell["samples_ns"]]
                cell["us_per_scored_visit"][key] = {"median": statistics.median(times),
                                                    "min": min(times), "max": max(times)}
    import fixed_bank, branch
    files = (Path(__file__), HERE / "bank_growth.py", HERE / "study.py", source,
             Path(fixed_bank.__file__), Path(branch.__file__))
    doc = {"seed": SEED, "rows_per_replay": len(streams[CONDITIONS[0]]), "repeats": len(orders),
           "arm_orders": orders, "conditions": cells,
           "method": "One complete forecast/update loop per arm. The growth_joint_output arm includes the "
                     "shared local, global, hard and fixed forecasts and the original proposal search. "
                     "FTRL-alone timing uses cached tags. Other timings exclude the common FTRL update. "
                     "Generate inputs, verify totals, clone state and collect garbage outside the timers. "
                     "Each arm appears in each ordinal position. Condition order rotates once per repeat.",
           "memory_accounting": "Count per-bank NumPy buffers, leaf search and served arrays, tree index, "
                               "numeric gate odds and predictor instance offset grids/indices. Joint-cell "
                               "and tree formulas reference module constants. Python objects, maps, counters, "
                               "events and temporaries are excluded. FTRL is reported separately.",
           "environment": {"platform": platform.platform(), "machine": platform.machine(),
                           "python": platform.python_version(), "numpy": np.__version__,
                           "logical_cpus": os.cpu_count()},
           "source_sha256": {f.name: sha256(f.read_bytes()).hexdigest() for f in files},
           "input_sha256_big_endian_q_C_A_B_y": {
               cond: sha256(b"".join(struct.pack(">dBBBB", q, *bits, y) for q, bits, _, y in rows)).hexdigest()
               for cond, rows in streams.items()}}
    (HERE / "timing.json").write_text(json.dumps(doc, indent=2, allow_nan=False) + "\n")
    for cond, arms in cells.items():
        print(cond, {a: round(v["us_per_scored_visit"]["wall"]["median"], 3) for a, v in arms.items()})


if __name__ == "__main__":
    main()
