#!/usr/bin/env python3
"""L1 fixed-budget plasticity precondition; no structural interventions."""
import os
for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[key] = "1"
import sys
sys.dont_write_bytecode = True
import argparse
import csv
import fcntl
import hashlib
import json
import math
import platform
import time
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
PIVOT = HERE.parent
ROOT = PIVOT.parent.parent
STOP_PATHS = [PIVOT / "STOP.json", ROOT / "research/continuous_20261012/STOP.json", ROOT / "STOP.json"]
NS = "P09-L1-PLASTICITY-PRECONDITION-v1-20261025"
KEYS = ("W", "b", "v", "c")
LR, B1, B2, EPS = .003, .9, .999, 1e-8
AGES = (0, 1, 64)
AGED_ARMS = ("aged-state", "aged-reset", "aged-zerohead")


def rng(block, channel):
    return np.random.default_rng(int.from_bytes(hashlib.sha256(f"{NS}/{block}/{channel}".encode()).digest()[:16], "big"))


def sha_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def controls():
    for p in STOP_PATHS:
        if p.exists():
            raise RuntimeError(f"stop_file_present:{p}")
    threads = json.loads((PIVOT / "THREADS.json").read_text())
    mine = next(w for w in threads["workers"] if w["role"] == "C_distribution_shift")
    bad = ("paused", "stopped", "cancelled", "canceled", "stop", "pause")
    if threads.get("state", "").lower() in bad or mine.get("state", "").lower() in bad:
        raise RuntimeError("coordinator_or_worker_paused")
    if mine.get("task_id") != "P09-L1-PLASTICITY-PRECONDITION":
        raise RuntimeError("L1_no_longer_current_task")
    return threads


class Guard:
    def __init__(self, seconds):
        self.start = time.perf_counter()
        self.seconds = seconds

    def check(self):
        if time.perf_counter() - self.start >= self.seconds:
            raise RuntimeError("numerical_budget_reached")
        for p in STOP_PATHS:
            if p.exists():
                raise RuntimeError(f"stop_file_present:{p}")


class Net:
    def __init__(self, block, channel="learner-init"):
        r = rng(block, channel)
        self.p = {"W": r.normal(scale=.5, size=(8, 4)), "b": r.normal(scale=.1, size=8),
                  "v": r.normal(scale=1 / math.sqrt(8), size=8), "c": np.zeros(1)}
        self.m = {k: np.zeros_like(v) for k, v in self.p.items()}
        self.s = {k: np.zeros_like(v) for k, v in self.p.items()}
        self.t = 0

    def clone(self, reset=False, zerohead=False):
        other = object.__new__(Net)
        other.p = {k: v.copy() for k, v in self.p.items()}
        other.m = {k: np.zeros_like(v) if reset else v.copy() for k, v in self.m.items()}
        other.s = {k: np.zeros_like(v) if reset else v.copy() for k, v in self.s.items()}
        other.t = 0 if reset else self.t
        if zerohead:
            assert reset
            other.p["v"].fill(0)
            other.p["c"].fill(0)
        for group in ("p", "m", "s"):
            assert all(not np.shares_memory(getattr(self, group)[k], getattr(other, group)[k]) for k in KEYS)
        return other

    def predict(self, x):
        return np.tanh(x @ self.p["W"].T + self.p["b"]) @ self.p["v"] + self.p["c"][0]

    def gradients(self, x, y):
        h = np.tanh(x @ self.p["W"].T + self.p["b"])
        prediction = h @ self.p["v"] + self.p["c"][0]
        dy = 2 / len(y) * (prediction - y)
        dh = dy[:, None] * self.p["v"] * (1 - h * h)
        return {"W": dh.T @ x, "b": dh.sum(axis=0), "v": h.T @ dy, "c": np.array([dy.sum()])}, float(np.mean((prediction - y) ** 2))

    def apply_gradients(self, gradients):
        self.t += 1
        for k in KEYS:
            self.m[k] *= B1
            self.m[k] += (1 - B1) * gradients[k]
            self.s[k] *= B2
            self.s[k] += (1 - B2) * gradients[k] ** 2
            self.p[k] -= LR * (self.m[k] / (1 - B1 ** self.t)) / (np.sqrt(self.s[k] / (1 - B2 ** self.t)) + EPS)

    def step(self, x, y):
        g, loss = self.gradients(x, y)
        self.apply_gradients(g)
        return loss

    def digest(self):
        h = hashlib.sha256(str(self.t).encode())
        for group in (self.p, self.m, self.s):
            for k in KEYS:
                h.update(group[k].tobytes())
        return h.hexdigest()

    def export(self):
        return {**{f"{group}_{k}": getattr(self, group)[k].copy() for group in ("p", "m", "s") for k in KEYS},
                "adam_step": np.array(self.t)}


def implementation_checks():
    n = Net("smoke-00", "check-net")
    r = rng("smoke-00", "check-data")
    x, y = r.normal(size=(7, 4)), r.normal(size=7)
    gradients, _ = n.gradients(x, y)
    errors = []
    for k in KEYS:
        indices = list(np.ndindex(n.p[k].shape))
        for ix in (indices[0], indices[-1]):
            old = n.p[k][ix]
            n.p[k][ix] = old + 1e-6
            plus = np.mean((n.predict(x) - y) ** 2)
            n.p[k][ix] = old - 1e-6
            minus = np.mean((n.predict(x) - y) ** 2)
            n.p[k][ix] = old
            errors.append(abs((plus - minus) / 2e-6 - gradients[k][ix]))
    assert max(errors) < 1e-7
    a = n.clone()
    for k in KEYS:
        a.p[k].fill(.7)
        a.m[k].fill(.12)
        a.s[k].fill(.34)
    a.t = 7
    expected_p, expected_m, expected_s, expected_t = .7, .12, .34, 7
    for grad in (.31, -.17):
        expected_t += 1
        expected_m = .9 * expected_m + .1 * grad
        expected_s = .999 * expected_s + .001 * grad * grad
        expected_p -= .003 * (expected_m / (1 - .9 ** expected_t)) / (math.sqrt(expected_s / (1 - .999 ** expected_t)) + 1e-8)
        a.apply_gradients({k: np.full_like(a.p[k], grad) for k in KEYS})
        assert a.t == expected_t
        for k in KEYS:
            assert np.max(np.abs(a.p[k] - expected_p)) < 1e-15
            assert np.max(np.abs(a.m[k] - expected_m)) < 1e-15
            assert np.max(np.abs(a.s[k] - expected_s)) < 1e-15
    reset = a.clone(reset=True)
    assert reset.t == 0 and all(np.count_nonzero(arr) == 0 for arr in list(reset.m.values()) + list(reset.s.values()))
    assert all(np.array_equal(reset.p[k], a.p[k]) for k in KEYS)
    a_hash = a.digest()
    reset.step(x, y)
    assert a.digest() == a_hash
    zero = n.clone(reset=True, zerohead=True)
    zg, _ = zero.gradients(x, y)
    assert np.all(zero.predict(x) == 0)
    assert np.count_nonzero(zg["W"]) == np.count_nonzero(zg["b"]) == 0
    assert np.linalg.norm(zg["v"]) > 0
    zero.step(x, y)
    assert np.linalg.norm(zero.gradients(x, y)[0]["W"]) > 0
    return {"gradient_max_absolute_error": max(errors), "adam_two_nonzero_state_steps_verified": True,
            "reset_and_clone_isolation_verified": True, "zerohead_hidden_gradient_then_learning_verified": True}


def generate_block(block):
    data = {}
    for task in range(1, 65):
        tag = f"history-{task:02d}"
        teacher = Net(block, f"teacher/{tag}")
        x = rng(block, f"train/{tag}").normal(size=(512, 4))
        data[f"{tag}_x"], data[f"{tag}_y"] = x, teacher.predict(x)
        data[f"{tag}_batch"] = rng(block, f"batch/{tag}").integers(0, 512, size=(200, 32), dtype=np.int32)
        for k in KEYS:
            data[f"{tag}_teacher_{k}"] = teacher.p[k]
    for probe in range(2):
        tag = f"probe-{probe}"
        teacher = Net(block, f"teacher/{tag}")
        tx = rng(block, f"train/{tag}").normal(size=(512, 4))
        ex = rng(block, f"eval/{tag}").normal(size=(2048, 4))
        data[f"{tag}_x"], data[f"{tag}_y"] = tx, teacher.predict(tx)
        data[f"{tag}_eval_x"], data[f"{tag}_eval_y"] = ex, teacher.predict(ex)
        data[f"{tag}_batch"] = rng(block, f"batch/{tag}").integers(0, 512, size=(400, 32), dtype=np.int32)
        for k in KEYS:
            data[f"{tag}_teacher_{k}"] = teacher.p[k]
    for arr in data.values():
        arr.flags.writeable = False
    return data


def probe_fit(block, probe, arm, age, model, data, guard, raw, curves, fit_records, final_states):
    fit_id = f"{block}_p{probe}_{arm}_age{age}"
    tag = f"probe-{probe}"
    x, y, ex, ey, batches = (data[f"{tag}_{key}"] for key in ("x", "y", "eval_x", "eval_y", "batch"))
    variance = float(np.var(y, ddof=0))
    if variance <= 1e-12:
        raise RuntimeError("probe_training_variance_too_small")
    wall0, cpu0 = time.perf_counter(), time.process_time()
    diag_wall = 0.0
    start_hash, batch_hash = model.digest(), hashlib.sha256(batches.tobytes()).hexdigest()
    trace, fit_curve = [], []

    def diagnose(step):
        nonlocal diag_wall
        start = time.perf_counter()
        train_mse = float(np.mean((model.predict(x) - y) ** 2))
        eval_mse = float(np.mean((model.predict(ex) - ey) ** 2))
        row = {"block": block, "probe": probe, "arm": arm, "age": age, "fit_id": fit_id, "step": step,
               "train_mse": train_mse, "eval_mse": eval_mse, "train_label_variance": variance,
               "normalized_train_mse": train_mse / variance, "normalized_eval_mse": eval_mse / variance}
        assert all(np.isfinite(row[k]) for k in ("train_mse", "eval_mse"))
        curves.append(row)
        fit_curve.append(row)
        diag_wall += time.perf_counter() - start
    diagnose(0)
    completed = False
    try:
        for step, ids in enumerate(batches, start=1):
            guard.check()
            loss = model.step(x[ids], y[ids])
            state_hash = model.digest()
            trace.append((loss, state_hash))
            raw.append({"block": block, "fit_id": fit_id, "step": step, "batch_preupdate_mse": loss, "postupdate_state_sha256": state_hash})
            if step in (50, 200, 400):
                diagnose(step)
        completed = True
    finally:
        final_states[fit_id] = model.export()
        fit_records.append({"block": block, "probe": probe, "arm": arm, "age": age, "fit_id": fit_id,
                            "status": "complete" if completed else "interrupted", "updates": len(trace),
                            "wall_seconds": time.perf_counter() - wall0, "cpu_seconds": time.process_time() - cpu0,
                            "diagnostic_wall_seconds": diag_wall, "initial_state_sha256": start_hash,
                            "final_state_sha256": model.digest(), "batch_sha256": batch_hash,
                            "train_label_variance": variance})
    return {"fit_id": fit_id, "trace": trace, "curves": fit_curve, "final_hash": model.digest()}


def execute_block(block, guard, output):
    start, cpu0 = time.perf_counter(), time.process_time()
    data_start = time.perf_counter()
    data = generate_block(block)
    output["data"][block] = data
    data_wall = time.perf_counter() - data_start
    model = Net(block)
    snapshots = {0: model.clone()}
    output["snapshots"][f"{block}_age0"] = snapshots[0].export()
    history_start = time.perf_counter()
    try:
        for task in range(1, 65):
            guard.check()
            tag = f"history-{task:02d}"
            x, y = data[f"{tag}_x"], data[f"{tag}_y"]
            before = float(np.mean((model.predict(x) - y) ** 2))
            task_start = time.perf_counter()
            for ids in data[f"{tag}_batch"]:
                guard.check()
                model.step(x[ids], y[ids])
            after = float(np.mean((model.predict(x) - y) ** 2))
            output["history"].append({"block": block, "task": task, "updates": 200, "adam_step": model.t,
                                      "train_mse_before": before, "train_mse_after": after,
                                      "wall_seconds": time.perf_counter() - task_start})
            if task in (1, 64):
                snapshots[task] = model.clone()
                output["snapshots"][f"{block}_age{task}"] = snapshots[task].export()
    finally:
        output["snapshots"][f"{block}_last_history"] = model.export()
    history_wall = time.perf_counter() - history_start
    frozen_hashes = {age: net.digest() for age, net in snapshots.items()}
    history_hash = model.digest()
    cache, cache_reuses = {}, 0
    zerohead_prediction_checks, age0_checks = 0, 0
    for probe in range(2):
        tag = f"probe-{probe}"
        # These two fits are physically performed once per probe and cached across ages.
        for arm in ("fresh", "fresh-zerohead"):
            fresh_model = snapshots[0].clone(reset=True, zerohead=arm.endswith("zerohead"))
            if arm == "fresh-zerohead":
                assert np.all(fresh_model.predict(data[f"{tag}_x"]) == 0)
                assert np.all(fresh_model.predict(data[f"{tag}_eval_x"]) == 0)
            fit = probe_fit(block, probe, arm, -1, fresh_model, data, guard,
                            output["raw"], output["curves"], output["fits"], output["final_states"])
            cache[arm] = fit
        for age in AGES:
            for arm in ("fresh", "fresh-zerohead"):
                output["references"].append({"block": block, "probe": probe, "age": age, "arm": arm,
                                             "fit_id": cache[arm]["fit_id"], "cached_reuse": age != 0})
                cache_reuses += int(age != 0)
            for arm in AGED_ARMS:
                reset, zerohead = arm != "aged-state", arm == "aged-zerohead"
                clone = snapshots[age].clone(reset=reset, zerohead=zerohead)
                if zerohead:
                    assert np.all(clone.predict(data[f"{tag}_x"]) == 0)
                    assert np.all(clone.predict(data[f"{tag}_eval_x"]) == 0)
                    zerohead_prediction_checks += 1
                expected_step = 200 * age if arm == "aged-state" else 0
                assert clone.t == expected_step
                fit = probe_fit(block, probe, arm, age, clone, data, guard, output["raw"], output["curves"], output["fits"], output["final_states"])
                output["references"].append({"block": block, "probe": probe, "age": age, "arm": arm,
                                             "fit_id": fit["fit_id"], "cached_reuse": False})
                if age == 0:
                    baseline = cache["fresh-zerohead" if zerohead else "fresh"]
                    assert fit["trace"] == baseline["trace"]
                    assert fit["final_hash"] == baseline["final_hash"]
                    for actual, expected in zip(fit["curves"], baseline["curves"]):
                        assert actual["train_mse"] == expected["train_mse"]
                        assert actual["eval_mse"] == expected["eval_mse"]
                    age0_checks += 1
                assert model.digest() == history_hash
                assert all(net.digest() == frozen_hashes[a] for a, net in snapshots.items())
    assert cache_reuses == 8 and age0_checks == 6 and zerohead_prediction_checks == 6
    output["blocks"].append({"block": block, "data_generation_wall_seconds": data_wall,
                              "history_wall_seconds": history_wall, "history_updates": model.t,
                              "total_wall_seconds": time.perf_counter() - start, "total_cpu_seconds": time.process_time() - cpu0,
                              "physical_probe_fits": 22, "probe_updates": 8800, "cached_age_references_reused": cache_reuses,
                              "age0_exact_400_step_checks": age0_checks, "zerohead_initial_prediction_checks": zerohead_prediction_checks,
                              "history_and_snapshot_isolation": True, "history_final_sha256": history_hash})


def aggregate(output):
    curves = {(r["fit_id"], r["step"]): r for r in output["curves"]}
    block_ids = [b["block"] for b in output["blocks"]]
    rows = []
    for block in block_ids:
        for age in AGES:
            for arm in ("aged-state", "aged-reset", "fresh", "aged-zerohead", "fresh-zerohead"):
                refs = [r for r in output["references"] if r["block"] == block and r["age"] == age and r["arm"] == arm]
                assert len(refs) == 2
                for step in (0, 50, 200, 400):
                    matched = [curves[(r["fit_id"], step)] for r in refs]
                    rows.append({"block": block, "age": age, "arm": arm, "step": step,
                                 **{metric: float(np.mean([r[metric] for r in matched])) for metric in ("normalized_train_mse", "normalized_eval_mse", "train_mse", "eval_mse")}})
    lookup = {(r["block"], r["age"], r["arm"], r["step"]): r for r in rows}
    block_metrics = []
    for block in block_ids:
        def value(age, arm, step=400, metric="normalized_eval_mse"):
            return lookup[(block, age, arm, step)][metric]
        f, f0 = value(0, "fresh"), value(0, "fresh", 0)
        z, z0 = value(0, "fresh-zerohead"), value(0, "fresh-zerohead", 0)
        a64, a1 = value(64, "aged-reset"), value(1, "aged-reset")
        az = value(64, "aged-zerohead")
        block_metrics.append({"block": block, "fresh": f, "fresh_start": f0, "fresh_fractional_improvement": 1 - f / f0,
                              "aged_reset_1": a1, "aged_reset_64": a64, "aged_state_64": value(64, "aged-state"),
                              "fresh_zerohead": z, "fresh_zerohead_start": z0, "aged_zerohead_64": az,
                              "late_reset_minus_fresh": a64 - f, "late_minus_early_reset": a64 - a1,
                              "late_zerohead_minus_fresh_zerohead": az - z,
                              "fresh_train": value(0, "fresh", metric="normalized_train_mse"),
                              "aged_reset_1_train": value(1, "aged-reset", metric="normalized_train_mse"),
                              "aged_reset_64_train": value(64, "aged-reset", metric="normalized_train_mse"),
                              "aged_state_64_train": value(64, "aged-state", metric="normalized_train_mse"),
                              "fresh_zerohead_train": value(0, "fresh-zerohead", metric="normalized_train_mse"),
                              "aged_zerohead_64_train": value(64, "aged-zerohead", metric="normalized_train_mse")})
    means = {k: float(np.mean([b[k] for b in block_metrics])) for k in block_metrics[0] if k != "block"}
    counts = {k: sum(b[k] > 0 for b in block_metrics) for k in ("late_reset_minus_fresh", "late_minus_early_reset", "late_zerohead_minus_fresh_zerohead")}
    counts["fresh_improves_at_least_20pct"] = sum(b["fresh"] <= .8 * b["fresh_start"] for b in block_metrics)
    gates = {
        "late_reset_absolute": means["late_reset_minus_fresh"] >= .01,
        "late_reset_relative": means["aged_reset_64"] >= 1.1 * means["fresh"],
        "late_reset_blocks": counts["late_reset_minus_fresh"] >= 3,
        "history_progression_absolute": means["late_minus_early_reset"] >= .005,
        "history_progression_blocks": counts["late_minus_early_reset"] >= 3,
        "zerohead_absolute": means["late_zerohead_minus_fresh_zerohead"] >= .01,
        "zerohead_relative": means["aged_zerohead_64"] >= 1.1 * means["fresh_zerohead"],
        "zerohead_blocks": counts["late_zerohead_minus_fresh_zerohead"] >= 3,
        "fresh_learning_mean": means["fresh"] <= .8 * means["fresh_start"],
        "fresh_learning_blocks": counts["fresh_improves_at_least_20pct"] >= 3,
    }
    return {"block_metrics": block_metrics, "block_curve_rows": rows, "means": means, "direction_counts": counts,
            "gate_components": gates, "all_gates_pass": all(gates.values()),
            "decision": "precondition_observed_for_separate_mechanism_comparison" if all(gates.values()) else "close_this_L1_setting_no_rescue_runs",
            "statistical_unit": "four seed blocks, each averaging two paired probes; smoke excluded"}


def write_csv(path, records):
    if records:
        with path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("smoke", "evaluation"), required=True)
    parser.add_argument("--run-id")
    args = parser.parse_args()
    out = HERE / (args.run_id or args.mode)
    if out.exists():
        raise RuntimeError("refusing_to_overwrite_run")
    out.mkdir()
    meta = {"task_id": "P09-L1-PLASTICITY-PRECONDITION", "mode": args.mode, "status": "not_started", "argv": sys.argv,
            "started_utc": datetime.now(timezone.utc).isoformat(), "namespace": NS,
            "source_sha256": sha_file(Path(__file__)), "protocol_sha256": sha_file(HERE / "protocol.md"),
            "python": sys.version, "numpy": np.__version__, "platform": platform.platform(),
            "thread_env": {k: os.environ[k] for k in os.environ if k.endswith("NUM_THREADS") or k == "VECLIB_MAXIMUM_THREADS"}}
    output = {k: [] for k in ("raw", "curves", "fits", "references", "history", "blocks")}
    output.update({k: {} for k in ("data", "snapshots", "final_states")})
    summary = None
    try:
        meta["control_before"] = controls()
        previous = [json.loads(p.read_text()) for p in HERE.glob("*/metadata.json")]
        used = sum(m.get("numerical_wall_seconds", 0) for m in previous)
        meta["previous_numerical_wall_seconds"] = used
        if args.mode == "evaluation":
            assert any(m["mode"] == "smoke" and m["status"] == "complete" and m["source_sha256"] == meta["source_sha256"]
                       and m["protocol_sha256"] == meta["protocol_sha256"] for m in previous), "need_complete_identical_source_smoke"
        seconds = min(30 if args.mode == "smoke" else 300, 300 - used)
        if seconds <= 0:
            raise RuntimeError("total_budget_exhausted")
        if sum(p.stat().st_size for p in HERE.rglob("*") if p.is_file()) > 100 * 1024 ** 2:
            raise RuntimeError("artifact_budget_insufficient")
        with (PIVOT / "TRAINING.lock").open("a+") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise RuntimeError("training_lock_busy_no_computation") from None
            guard, cpu0 = Guard(seconds), time.process_time()
            try:
                if args.mode == "smoke":
                    meta["implementation_checks"] = implementation_checks()
                blocks = ["smoke-00"] if args.mode == "smoke" else [f"eval-{i:02d}" for i in range(4)]
                for block in blocks:
                    guard.check()
                    execute_block(block, guard, output)
                if args.mode == "evaluation":
                    summary = aggregate(output)
                    assert len(summary["block_metrics"]) == 4
                guard.check()
                meta["status"] = "complete"
            finally:
                meta["numerical_wall_seconds"] = time.perf_counter() - guard.start
                meta["numerical_cpu_seconds"] = time.process_time() - cpu0
                fcntl.flock(lock, fcntl.LOCK_UN)
    except Exception as exc:
        meta["status"] = "incomplete"
        meta["failure"] = f"{type(exc).__name__}:{exc}"
    finally:
        save_start = time.perf_counter()
        for key, filename in (("raw", "probe_step_trace.csv"), ("curves", "probe_risk_curves.csv"),
                              ("history", "history_tasks.csv"), ("references", "cache_references.csv")):
            write_csv(out / filename, output[key])
        for key in ("fits", "blocks"):
            (out / f"{key}.json").write_text(json.dumps(output[key], indent=2) + "\n")
        for category in ("data", "snapshots", "final_states"):
            for name, arrays in output[category].items():
                np.savez_compressed(out / f"{category}_{name}.npz", **arrays)
        if summary:
            write_csv(out / "block_metrics.csv", summary["block_metrics"])
            write_csv(out / "block_risk_curves.csv", summary.pop("block_curve_rows"))
            (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        meta.update(serialization_wall_seconds=time.perf_counter() - save_start, finished_utc=datetime.now(timezone.utc).isoformat(),
                    completed_blocks=len(output["blocks"]), physical_probe_fits=len(output["fits"]),
                    historical_tasks_completed=len(output["history"]), raw_probe_updates=len(output["raw"]))
        (out / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
        # Smoke output deliberately reports implementation/budget only; no effect selection.
        print(json.dumps({k: meta[k] for k in ("status", "mode", "completed_blocks", "physical_probe_fits", "historical_tasks_completed", "numerical_wall_seconds", "failure") if k in meta}))
        if summary:
            print(json.dumps({k: summary[k] for k in ("means", "direction_counts", "gate_components", "all_gates_pass", "decision")}, indent=2))
    return 0 if meta["status"] == "complete" else 2


if __name__ == "__main__":
    raise SystemExit(main())
