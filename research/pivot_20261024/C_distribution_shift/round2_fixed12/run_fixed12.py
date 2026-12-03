#!/usr/bin/env python3
"""C2: eight fixed12 fits, reusing C1 saved streams and unchanged training loop."""
import os
for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
          "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[k] = "1"
import sys
sys.dont_write_bytecode = True
import argparse
import csv
import fcntl
import hashlib
import importlib.util
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent
spec = importlib.util.spec_from_file_location("c1_frozen", OLD / "run.py")
c1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c1)
np = c1.np
OriginalNet = c1.Net


class Fixed12(OriginalNet):
    def __init__(self, seed, method):
        assert method == "fixed12", "C2 must not run old arms"
        super().__init__(seed, "fixed16")
        self.w, self.b, self.v = self.w[:12].copy(), self.b[:12].copy(), self.v[:12].copy()
        self.age = self.age[:12].copy()
        for state in (self.m, self.q):
            for j in range(3):
                state[j] = state[j][:12].copy()
        assert self.width == 12 and np.all(self.v[8:] == 0)


# Only the imported module's in-memory constructor is adapted; no C1 files change.
c1.Net = Fixed12


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def array_sha(arr):
    return hashlib.sha256(arr.tobytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-seconds", type=float, default=30)
    args = parser.parse_args()
    for name in ("metadata.json", "results.json", "summary.json"):
        if (HERE / name).exists():
            raise RuntimeError("refusing_to_overwrite_existing_C2_outputs")
    meta = {"task_id": "P09-C2-FIXED12-CLOSURE", "status": "not_started", "argv": sys.argv,
            "started_utc": datetime.now(timezone.utc).isoformat(), "development_posthoc": True,
            "python": sys.version, "numpy": np.__version__, "platform": platform.platform(),
            "source_sha256": sha(Path(__file__)), "base_source_sha256": sha(OLD / "run.py"),
            "protocol_sha256": sha(HERE / "protocol.md"),
            "thread_env": {k: os.environ[k] for k in os.environ if k.endswith("NUM_THREADS") or k == "VECLIB_MAXIMUM_THREADS"},
            "new_training_methods": ["fixed12"], "old_arms_retrained": False}
    results, rows, evals, actions, states, initials, manifests, pairs, paired_rows = [], [], [], [], {}, {}, [], [], []
    summary = None
    try:
        meta["control_before"] = c1.controls()
        if args.max_seconds > 30 or args.max_seconds <= 0:
            raise RuntimeError("first_C2_compute_must_be_at_most_30_seconds")
        with (OLD.parent / "TRAINING.lock").open("a+") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise RuntimeError("training_lock_busy_no_computation") from None
            guard, cpu0 = c1.Guard(args.max_seconds), time.process_time()
            try:
                old_results, old_rows = {}, {}
                meta["old_result_files"] = []
                for d in (OLD / "pilot_seed0", OLD / "pilot_seed123"):
                    old_meta = json.loads((d / "metadata.json").read_text())
                    assert old_meta["source_sha256"] == meta["base_source_sha256"]
                    meta["old_result_files"].append({"path": str(d / "results.json"), "sha256": sha(d / "results.json")})
                    for r in json.loads((d / "results.json").read_text()):
                        old_results[(r["seed"], r["condition"], r["method"])] = r
                    with (d / "prequential.csv").open() as f:
                        for r in csv.DictReader(f):
                            if r["method"] == "grow8to16":
                                old_rows[(int(r["seed"]), r["condition"], int(r["step"]))] = r
                meta["initialization_checks"] = []
                for seed in range(4):
                    guard.check()
                    # Initial-state reconstruction only. None of these fixtures train.
                    n, n8, n16 = Fixed12(seed, "fixed12"), OriginalNet(seed, "fixed8"), OriginalNet(seed, "fixed16")
                    for name in ("w", "b", "v", "age"):
                        assert np.array_equal(getattr(n, name)[:8], getattr(n8, name))
                        assert np.array_equal(getattr(n, name), getattr(n16, name)[:12])
                    assert np.array_equal(n.w[8:], n.cw[:4])
                    assert all(np.count_nonzero(a) == 0 for a in n.m + n.q)
                    initials[f"seed{seed}"] = {"w": n.w, "b": n.b, "v": n.v, "o": n.o, "age": n.age,
                                               "candidate_w": n.cw, "candidate_b": n.cb}
                    for condition in ("ABA", "AAA"):
                        guard.check()
                        source = OLD / ("pilot_seed0" if seed == 0 else "pilot_seed123") / f"data_seed{seed}_{condition}.npz"
                        read_start = time.perf_counter()
                        with np.load(source) as saved:
                            data = {k: saved[k].copy() for k in saved.files}
                        load_seconds = time.perf_counter() - read_start
                        before_hashes = {k: array_sha(a) for k, a in data.items()}
                        for arr in data.values():
                            arr.flags.writeable = False
                        assert np.all((data["replay_idx"] < 0) | (data["replay_idx"] < 16 * np.arange(900)[:, None]))
                        difference = float(np.max(np.abs(n.predict(data["x"][:16]) - n8.predict(data["x"][:16]))))
                        assert difference < 1e-14
                        manifest = {"seed": seed, "condition": condition, "source": str(source), "file_sha256": sha(source),
                                    "array_sha256": before_hashes, "array_shapes": {k: list(a.shape) for k, a in data.items()},
                                    "read_wall_seconds": load_seconds, "arrays_read_only": True}
                        manifests.append(manifest)
                        meta["initialization_checks"].append({"seed": seed, "condition": condition,
                                                              "same_first8_and_candidate4": True, "initial_prediction_max_difference": difference})
                        result = c1.run_method(seed, condition, "fixed12", data, guard, rows, evals, actions, states)
                        grow = old_results[(seed, condition, "grow8to16")]
                        assert result["alarm_steps"] == grow["alarm_steps"]
                        assert (result["labels"], result["replay_examples"], result["updates"], result["parameter_updates"]) == (14400, 14384, 900, 87300)
                        assert before_hashes == {k: array_sha(a) for k, a in data.items()}
                        result.update(data_read_wall_seconds=load_seconds,
                                      actual_load_plus_learner_wall_seconds=load_seconds + result["learner_wall_seconds"],
                                      actual_load_plus_total_wall_seconds=load_seconds + result["method_total_wall_seconds"],
                                      historical_common_generation_wall_seconds=grow["shared_data_wall_seconds"],
                                      accounting_common_generation_plus_learner_wall_seconds=grow["shared_data_wall_seconds"] + result["learner_wall_seconds"])
                        results.append(result)
                        pair = {"seed": seed, "condition": condition, "fixed12_is_new": True, "grow_is_historical": True,
                                "fixed12_prequential_mse": result["prequential_mse"], "grow_prequential_mse": grow["prequential_mse"],
                                "grow_minus_fixed12_mse": grow["prequential_mse"] - result["prequential_mse"],
                                "grow_relative_reduction": 1 - grow["prequential_mse"] / result["prequential_mse"],
                                "fixed12_forgetting_a": result["forgetting_a"], "grow_forgetting_a": grow["forgetting_a"],
                                "fixed12_final_risk_a": result["final_risk_a"], "grow_final_risk_a": grow["final_risk_a"],
                                "fixed12_final_risk_b": result["final_risk_b"], "grow_final_risk_b": grow["final_risk_b"],
                                "fixed12_parameter_updates": result["parameter_updates"], "grow_parameter_updates": grow["parameter_updates"],
                                "fixed12_learner_wall_seconds_new": result["learner_wall_seconds"],
                                "grow_learner_wall_seconds_historical": grow["learner_wall_seconds"]}
                        for j in range(3):
                            pair[f"fixed12_phase{j+1}_mse"] = result["phase_mse"][j]
                            pair[f"grow_phase{j+1}_mse"] = grow["phase_mse"][j]
                        pairs.append(pair)
                assert not actions and len(results) == 8
                for r in rows:
                    old = old_rows[(r["seed"], r["condition"], r["step"])]
                    assert r["replay_count"] == int(old["replay_count"])
                    assert r["alarm"] == int(old["alarm"])
                    paired_rows.append({"seed": r["seed"], "condition": r["condition"], "step": r["step"],
                                        "fixed12_prequential_mse": r["prequential_mse"], "grow_prequential_mse_historical": float(old["prequential_mse"]),
                                        "fixed12_width": r["width_used"], "grow_width_historical": int(old["width_used"]),
                                        "shared_alarm": r["alarm"], "shared_replay_count": r["replay_count"]})
                aggregate = {}
                for condition in ("ABA", "AAA"):
                    ps = [p for p in pairs if p["condition"] == condition]
                    aggregate[condition] = {k: float(np.mean([p[k] for p in ps])) for k in ps[0]
                                            if k not in ("seed", "condition", "fixed12_is_new", "grow_is_historical")}
                a = aggregate["ABA"]
                wins = sum(p["grow_minus_fixed12_mse"] < 0 for p in pairs if p["condition"] == "ABA")
                checks = {"mean_prequential_reduction_at_least_5pct": a["grow_prequential_mse"] <= 0.95 * a["fixed12_prequential_mse"],
                          "at_least_3_of_4_seed_improvements": wins >= 3,
                          "mean_forgetting_not_worse": a["grow_forgetting_a"] <= a["fixed12_forgetting_a"]}
                summary = {"task_id": meta["task_id"], "status": "complete", "development_posthoc": True,
                           "aggregate": aggregate, "continuation_gate": checks, "all_gates_pass": all(checks.values()),
                           "ABA_grow_wins": wins, "ABA_relative_reduction_of_means": 1 - a["grow_prequential_mse"] / a["fixed12_prequential_mse"],
                           "parameter_update_excess_relative_to_grow": a["fixed12_parameter_updates"] / a["grow_parameter_updates"] - 1,
                           "decision": "eligible_for_separately_designed_mechanism_validation" if all(checks.values()) else "close_current_input_mean_alarm_growth_advantage_expansion",
                           "old_arms_retrained": False, "new_fits": 8,
                           "historical_C1_numerical_wall_seconds": json.loads((OLD / "summary.json").read_text())["all_numerical_wall_seconds"],
                           "new_method_wall_sum": sum(r["method_total_wall_seconds"] for r in results),
                           "new_method_cpu_sum": sum(r["method_total_cpu_seconds"] for r in results),
                           "new_data_read_wall_sum": sum(r["data_read_wall_seconds"] for r in results)}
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
        (HERE / "results.json").write_text(json.dumps(results, indent=2) + "\n")
        (HERE / "source_data_manifest.json").write_text(json.dumps(manifests, indent=2) + "\n")
        (HERE / "actions.json").write_text(json.dumps(actions, indent=2) + "\n")
        c1.write_csv(HERE / "prequential.csv", rows)
        c1.write_csv(HERE / "evaluation.csv", evals)
        c1.write_csv(HERE / "paired_results.csv", pairs)
        c1.write_csv(HERE / "paired_prequential.csv", paired_rows)
        for name, state in states.items():
            np.savez_compressed(HERE / f"state_{name}.npz", **state)
        for name, state in initials.items():
            np.savez_compressed(HERE / f"initial_{name}.npz", **state)
        if summary is not None:
            summary.update(new_numerical_wall_seconds=meta["numerical_wall_seconds"], new_numerical_cpu_seconds=meta["numerical_cpu_seconds"])
            (HERE / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        meta.update(serialization_wall_seconds=time.perf_counter() - save_start,
                    finished_utc=datetime.now(timezone.utc).isoformat(), completed_new_fits=len(results), raw_rows=len(rows))
        (HERE / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
        print(json.dumps({k: meta[k] for k in ("status", "completed_new_fits", "numerical_wall_seconds", "failure") if k in meta}))
        if summary:
            print(json.dumps(summary, indent=2))
    return 0 if meta["status"] == "complete" else 2


if __name__ == "__main__":
    raise SystemExit(main())
