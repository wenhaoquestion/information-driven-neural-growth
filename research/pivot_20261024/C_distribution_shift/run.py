#!/usr/bin/env python3
"""Small, boundary-blind covariate-shift development experiment. See protocol.md."""
import os
for _key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
             "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_key] = "1"

import argparse
import csv
import fcntl
import hashlib
import io
import json
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PIVOT = HERE.parent
ROOT = PIVOT.parent.parent
NS = "pivot09_C_distribution_shift_20261024_v1"
PHASE, BATCH, REPLAY, MEMORY, DIM = 300, 16, 16, 256, 6
STEPS = PHASE * 3
METHODS = ["fixed8", "fixed16", "replace8", "grow8to16"]
STOP_PATHS = [PIVOT / "STOP.json", ROOT / "STOP.json",
              ROOT / "research/continuous_20261012/STOP.json"]


def rng(seed, channel):
    key = f"{NS}/{seed}/{channel}".encode()
    return np.random.default_rng(int.from_bytes(hashlib.sha256(key).digest()[:16], "big"))


def controls():
    for path in STOP_PATHS:
        if path.exists():
            raise RuntimeError(f"stop_file_present:{path}")
    state = json.loads((PIVOT / "THREADS.json").read_text())
    bad = {"stopped", "paused", "cancelled", "canceled", "stop", "pause"}
    if str(state.get("state", "")).lower() in bad:
        raise RuntimeError("coordinator_not_active")
    mine = [w for w in state.get("workers", []) if w.get("role") == "C_distribution_shift"]
    if mine and str(mine[0].get("state", "")).lower() in bad:
        raise RuntimeError("C_worker_not_active")
    return state


class Guard:
    def __init__(self, seconds):
        self.start = time.perf_counter()
        self.seconds = seconds

    def check(self):
        if time.perf_counter() - self.start >= self.seconds:
            raise RuntimeError("numerical_time_budget_reached")
        for path in STOP_PATHS:
            if path.exists():
                raise RuntimeError(f"stop_file_present:{path}")


def teacher(seed):
    r = rng(seed, "teacher")
    wa, wb = r.normal(size=(5, 4)), r.normal(size=(5, 4))
    wa /= np.linalg.norm(wa, axis=0)
    wb /= np.linalg.norm(wb, axis=0)
    ca, cb = r.normal(size=4), r.normal(size=4)
    ca /= np.linalg.norm(ca)
    cb /= np.linalg.norm(cb)

    def fn(x):
        gate = 1.0 / (1.0 + np.exp(-2.0 * x[:, 0]))
        fa = np.tanh(x[:, 1:] @ wa) @ ca
        fb = np.tanh(x[:, 1:] @ wb) @ cb
        return (1 - gate) * fa + gate * fb
    return fn


def data_for(seed, condition):
    """Future arrays exist only in harness; learner receives one batch + past replay."""
    fn = teacher(seed)
    r = rng(seed, "stream")
    x = r.normal(size=(STEPS * BATCH, DIM))
    regions = np.zeros(STEPS, dtype=np.int8)
    if condition == "ABA":
        regions[PHASE:2 * PHASE] = 1
    x[:, 0] = 0.5 * x[:, 0] + np.repeat(4 * regions - 2, BATCH)
    y = fn(x) + r.normal(scale=0.05, size=len(x))
    rr = rng(seed, "replay")
    reservoir = []
    replay_idx = np.full((STEPS, REPLAY), -1, dtype=np.int32)
    for t in range(STEPS):
        if reservoir:
            k = min(REPLAY, len(reservoir))
            replay_idx[t, :k] = rr.choice(reservoir, k, replace=False)
        for idx in range(t * BATCH, (t + 1) * BATCH):
            if len(reservoir) < MEMORY:
                reservoir.append(idx)
            else:
                j = int(rr.integers(0, idx + 1))
                if j < MEMORY:
                    reservoir[j] = idx
    ev = rng(seed, "eval")
    exa, exb = ev.normal(size=(1024, DIM)), ev.normal(size=(1024, DIM))
    exa[:, 0] = 0.5 * exa[:, 0] - 2
    exb[:, 0] = 0.5 * exb[:, 0] + 2
    # Replay is sampled strictly before insertion of the current batch.
    assert np.all((replay_idx < 0) | (replay_idx < np.arange(STEPS)[:, None] * BATCH))
    return {"x": x, "y": y, "replay_idx": replay_idx,
            "eval_a_x": exa, "eval_a_y": fn(exa),
            "eval_b_x": exb, "eval_b_y": fn(exb)}


class Detector:
    def __init__(self):
        self.fast = self.slow = None
        self.last = -10000

    def observe(self, x, step):
        mu = x.mean(axis=0)
        if self.fast is None:
            self.fast, self.slow = mu.copy(), mu.copy()
        else:
            self.fast += 0.1 * (mu - self.fast)
            self.slow += 0.01 * (mu - self.slow)
        score = float(np.linalg.norm(self.fast - self.slow))
        alarm = step >= 60 and step - self.last >= 150 and score > 1.0
        if alarm:
            self.last = step
        return alarm, score


class Net:
    def __init__(self, seed, method):
        r = rng(seed, "init")
        w, b = r.normal(scale=1 / np.sqrt(DIM), size=(8, DIM)), np.zeros(8)
        v = r.normal(scale=0.2 / np.sqrt(8), size=8)
        c = rng(seed, "candidates")
        self.cw = c.normal(scale=1 / np.sqrt(DIM), size=(64, DIM))
        self.cb = np.zeros(64)
        if method == "fixed16":
            w, b, v = np.vstack([w, self.cw[:8]]), np.r_[b, self.cb[:8]], np.r_[v, np.zeros(8)]
        self.w, self.b, self.v, self.o = w, b, v, np.zeros(1)
        self.m = [np.zeros_like(a) for a in (w, b, v, self.o)]
        self.q = [np.zeros_like(a) for a in (w, b, v, self.o)]
        self.age, self.t, self.cursor = np.zeros(len(v), dtype=int), 0, 0

    @property
    def width(self):
        return len(self.v)

    def predict(self, x):
        return np.tanh(x @ self.w.T + self.b) @ self.v + self.o[0]

    def gradients(self, x, y):
        h = np.tanh(x @ self.w.T + self.b)
        pred = h @ self.v + self.o[0]
        dy = (2.0 / len(y)) * (pred - y)
        dh = dy[:, None] * self.v * (1 - h * h)
        return [dh.T @ x, dh.sum(axis=0), h.T @ dy, np.array([dy.sum()])]

    def train(self, x, y):
        grads = self.gradients(x, y)
        self.age += 1
        self.t += 1
        ages = [self.age[:, None], self.age, self.age, self.t]
        for p, m, q, g, age in zip((self.w, self.b, self.v, self.o), self.m, self.q, grads, ages):
            m *= 0.9
            m += 0.1 * g
            q *= 0.999
            q += 0.001 * g * g
            p -= 0.01 * (m / (1 - 0.9 ** age)) / (np.sqrt(q / (1 - 0.999 ** age)) + 1e-8)

    def action(self, method, x):
        if method not in ("replace8", "grow8to16") or (method == "grow8to16" and self.width == 16):
            return None
        before = self.predict(x)
        k = min(4, 16 - self.width) if method == "grow8to16" else 4
        nw, nb = self.cw[self.cursor:self.cursor + k], self.cb[self.cursor:self.cursor + k]
        assert len(nw) == k
        self.cursor += k
        info = {"kind": "birth" if method == "grow8to16" else "replace", "n": k,
                "width_before": self.width, "candidate_end": self.cursor}
        if method == "grow8to16":
            self.w, self.b, self.v = np.vstack([self.w, nw]), np.r_[self.b, nb], np.r_[self.v, np.zeros(k)]
            self.age = np.r_[self.age, np.zeros(k, dtype=int)]
            for state in (self.m, self.q):
                state[0] = np.vstack([state[0], np.zeros_like(nw)])
                state[1] = np.r_[state[1], np.zeros(k)]
                state[2] = np.r_[state[2], np.zeros(k)]
        else:
            utility = np.mean(np.abs(np.tanh(x @ self.w.T + self.b)), axis=0) * np.abs(self.v)
            idx = np.argsort(utility, kind="stable")[:k]
            info.update(indices=idx.tolist(), utilities=utility[idx].tolist(), ages=self.age[idx].tolist())
            self.w[idx], self.b[idx], self.v[idx], self.age[idx] = nw, nb, 0, 0
            for state in (self.m, self.q):
                for j in range(3):
                    state[j][idx] = 0
        after = self.predict(x)
        info.update(width_after=self.width, prediction_jump_mse=float(np.mean((after - before) ** 2)))
        return info


def check_implementation():
    """Targeted checks for handwritten gradients, function preservation, state reset."""
    n = Net(0, "fixed8")
    rr = rng(0, "checks")
    x, y = rr.normal(size=(7, DIM)), rr.normal(size=7)
    grads = n.gradients(x, y)
    errors = []
    for p, g in zip((n.w, n.b, n.v, n.o), grads):
        ix = tuple(0 for _ in p.shape)
        old = p[ix]
        p[ix] = old + 1e-6
        plus = np.mean((n.predict(x) - y) ** 2)
        p[ix] = old - 1e-6
        minus = np.mean((n.predict(x) - y) ** 2)
        p[ix] = old
        errors.append(abs((plus - minus) / 2e-6 - g[ix]))
    assert max(errors) < 1e-7
    n.train(x, y)
    birth = n.action("grow8to16", x)
    assert birth["prediction_jump_mse"] < 1e-28
    assert np.all(n.age[-4:] == 0)
    replace = n.action("replace8", x)
    assert np.all(n.age[replace["indices"]] == 0)
    a, b = Net(0, "fixed8"), Net(0, "fixed16")
    assert np.max(np.abs(a.predict(x) - b.predict(x))) < 1e-14
    return {"gradient_max_absolute_error": max(errors), "zero_output_birth_jump": birth["prediction_jump_mse"],
            "initial_function_equal": True, "local_adam_reset_checked": True}


def run_method(seed, condition, method, data, guard, rows, evaluations, actions, state_sink):
    wall0, cpu0 = time.perf_counter(), time.process_time()
    net, detector = Net(seed, method), Detector()
    eval_seconds = controller_seconds = 0.0
    losses, widths, alarms = [], [], []
    replay_count = 0
    completed = False
    try:
        for t in range(STEPS):
            guard.check()
            step = t + 1
            x, y = data["x"][t * BATCH:(t + 1) * BATCH], data["y"][t * BATCH:(t + 1) * BATCH]
            loss = float(np.mean((net.predict(x) - y) ** 2))
            losses.append(loss)
            widths.append(net.width)
            tc = time.perf_counter()
            alarm, score = detector.observe(x, step)
            controller_seconds += time.perf_counter() - tc
            ids = data["replay_idx"][t]
            ids = ids[ids >= 0]
            replay_count += len(ids)
            tx, ty = np.vstack([x, data["x"][ids]]), np.r_[y, data["y"][ids]]
            net.train(tx, ty)
            if alarm:
                alarms.append(step)
                tc = time.perf_counter()
                pre_action_loss = float(np.mean((net.predict(x) - y) ** 2))
                action = net.action(method, tx)
                if action is not None:
                    action.update(seed=seed, condition=condition, method=method, step=step,
                                  current_batch_loss_change=float(np.mean((net.predict(x) - y) ** 2)) - pre_action_loss)
                    actions.append(action)
                controller_seconds += time.perf_counter() - tc
            rows.append({"seed": seed, "condition": condition, "method": method, "step": step,
                         "prequential_mse": loss, "width_used": widths[-1], "width_after": net.width,
                         "alarm": int(alarm), "detector_score": score, "replay_count": len(ids)})
            if step % 10 == 0:
                te = time.perf_counter()
                ea = float(np.mean((net.predict(data["eval_a_x"]) - data["eval_a_y"]) ** 2))
                eb = float(np.mean((net.predict(data["eval_b_x"]) - data["eval_b_y"]) ** 2))
                evaluations.append({"seed": seed, "condition": condition, "method": method,
                                    "step": step, "risk_a": ea, "risk_b": eb})
                eval_seconds += time.perf_counter() - te
            if not np.isfinite(loss):
                raise RuntimeError("nonfinite_loss")
        completed = True
    finally:
        elapsed, cpu = time.perf_counter() - wall0, time.process_time() - cpu0
        state_sink[f"seed{seed}_{condition}_{method}"] = {"w": net.w, "b": net.b, "v": net.v, "o": net.o,
                                                         "age": net.age, "steps": np.array(net.t)}
        if not completed:
            actions.append({"seed": seed, "condition": condition, "method": method,
                            "kind": "interrupted", "completed_updates": net.t,
                            "wall_seconds": elapsed, "cpu_seconds": cpu})
    evs = [e for e in evaluations if e["seed"] == seed and e["condition"] == condition and e["method"] == method]
    by_step = {e["step"]: e for e in evs}
    at_return = by_step[600]["risk_a"] <= 0.10
    hits = [e["step"] - 600 for e in evs if e["step"] > 600 and e["risk_a"] <= 0.10]
    delay = 0 if at_return else (min(hits) if hits else None)
    return {"seed": seed, "condition": condition, "method": method,
            "prequential_mse": float(np.mean(losses)),
            "phase_mse": [float(np.mean(losses[i * PHASE:(i + 1) * PHASE])) for i in range(3)],
            "risk_a_300": by_step[300]["risk_a"], "risk_a_600": by_step[600]["risk_a"],
            "forgetting_a": by_step[600]["risk_a"] - by_step[300]["risk_a"],
            "final_risk_a": by_step[900]["risk_a"], "final_risk_b": by_step[900]["risk_b"],
            "recovery_delay_batches": delay, "recovery_censored": delay is None,
            "already_below_threshold_before_return": at_return,
            "alarm_steps": alarms, "mean_width": float(np.mean(widths)), "final_width": net.width,
            "labels": STEPS * BATCH, "replay_examples": replay_count, "updates": STEPS,
            "parameter_updates": sum((DIM + 2) * w + 1 for w in widths),
            "learner_wall_seconds": elapsed - eval_seconds, "eval_wall_seconds": eval_seconds,
            "controller_action_wall_seconds": controller_seconds,
            "method_total_wall_seconds": elapsed, "method_total_cpu_seconds": cpu}


def write_csv(path, records):
    if records:
        with path.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(records[0]))
            w.writeheader()
            w.writerows(records)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", nargs="+", type=int, required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--max-seconds", type=float, default=30)
    args = parser.parse_args()
    out = HERE / args.run_id
    if out.exists():
        raise RuntimeError("refusing_to_overwrite_existing_run")
    out.mkdir()
    meta = {"namespace": NS, "seeds": args.seeds, "argv": sys.argv,
            "started_utc": datetime.now(timezone.utc).isoformat(), "status": "not_started",
            "python": sys.version, "numpy": np.__version__, "platform": platform.platform(),
            "thread_env": {k: os.environ[k] for k in os.environ if k.endswith("NUM_THREADS") or k == "VECLIB_MAXIMUM_THREADS"},
            "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "protocol_sha256": hashlib.sha256((HERE / "protocol.md").read_bytes()).hexdigest()}
    results, rows, evaluations, actions, datasets, states = [], [], [], [], {}, {}
    guard = None
    cpu_start = None
    try:
        meta["control_before"] = controls()
        used = sum(json.loads(p.read_text()).get("numerical_wall_seconds", 0) for p in HERE.glob("*/metadata.json"))
        meta["previous_numerical_seconds"] = used
        remaining = min(args.max_seconds, 300.0 - used)
        if remaining <= 0:
            raise RuntimeError("round_budget_exhausted")
        if sum(p.stat().st_size for p in HERE.rglob("*") if p.is_file()) > 100 * 1024 ** 2:
            raise RuntimeError("artifact_budget_insufficient")
        with (PIVOT / "TRAINING.lock").open("a+") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise RuntimeError("training_lock_busy_no_computation") from None
            guard, cpu_start = Guard(remaining), time.process_time()
            try:
                meta["implementation_checks"] = check_implementation()
                meta["method_order"] = []
                for seed in args.seeds:
                    for condition in ("ABA", "AAA"):
                        guard.check()
                        dt = time.perf_counter()
                        data = data_for(seed, condition)
                        data_seconds = time.perf_counter() - dt
                        datasets[f"seed{seed}_{condition}"] = data
                        order = rng(seed, f"order/{condition}").permutation(METHODS).tolist()
                        meta["method_order"].append({"seed": seed, "condition": condition, "order": order,
                                                     "shared_data_wall_seconds": data_seconds})
                        for method in order:
                            result = run_method(seed, condition, method, data, guard, rows, evaluations, actions, states)
                            result["shared_data_wall_seconds"] = data_seconds
                            result["standalone_total_wall_seconds"] = data_seconds + result["method_total_wall_seconds"]
                            result["standalone_learning_wall_seconds"] = data_seconds + result["learner_wall_seconds"]
                            results.append(result)
                        alarm_sets = {tuple(r["alarm_steps"]) for r in results if r["seed"] == seed and r["condition"] == condition}
                        assert len(alarm_sets) == 1
                meta["status"] = "complete"
            finally:
                meta["numerical_wall_seconds"] = time.perf_counter() - guard.start
                meta["numerical_cpu_seconds"] = time.process_time() - cpu_start
                fcntl.flock(lock, fcntl.LOCK_UN)
    except Exception as exc:
        meta["status"] = "incomplete"
        meta["failure"] = f"{type(exc).__name__}:{exc}"
    finally:
        save_start = time.perf_counter()
        (out / "results.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
        (out / "actions.json").write_text(json.dumps(actions, indent=2, allow_nan=False) + "\n")
        write_csv(out / "prequential.csv", rows)
        write_csv(out / "evaluation.csv", evaluations)
        for name, data in datasets.items():
            np.savez_compressed(out / f"data_{name}.npz", **data)
        for name, state in states.items():
            np.savez_compressed(out / f"state_{name}.npz", **state)
        meta["serialization_wall_seconds_after_lock"] = time.perf_counter() - save_start
        meta["finished_utc"] = datetime.now(timezone.utc).isoformat()
        meta["completed_methods"] = len(results)
        meta["recorded_prequential_rows"] = len(rows)
        (out / "metadata.json").write_text(json.dumps(meta, indent=2, allow_nan=False) + "\n")
        print(json.dumps({k: meta[k] for k in ("status", "completed_methods", "recorded_prequential_rows", "numerical_wall_seconds", "failure") if k in meta}))
    return 0 if meta["status"] == "complete" else 2


if __name__ == "__main__":
    raise SystemExit(main())
