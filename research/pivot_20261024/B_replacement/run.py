#!/usr/bin/env python3
"""PIVOT09 B: isolated, single-process paired stationary replacement pilot."""
import os

for _key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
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
import traceback
from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PIVOT = HERE.parent
ROOT = PIVOT.parent.parent
NAMESPACE = "PIVOT09_B_REPLACEMENT_V1"
ARMS = ["continue", "optimizer_local_reset", "random_replacement",
        "residual_replacement", "optimizer_all_reset"]
CFG = dict(namespace=NAMESPACE, seeds=[f"dev{i:02d}" for i in range(6)],
           dimension=8, teacher_width=6, width=12, train_n=512, eval_n=2048,
           pre_steps=600, post_steps=400, batch=64, lr=0.003,
           beta1=0.9, beta2=0.999, eps=1e-8, residual_step=0.5,
           eval_steps=[0, 25, 50, 100, 200, 400], primary_step=100,
           numeric_budget_seconds=28, max_artifact_bytes=128*1024**2)


def stamp():
    return datetime.now(timezone.utc).isoformat()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rng(seed, component):
    identity = f"{NAMESPACE}/{seed}/{component}"
    number = int.from_bytes(hashlib.sha256(identity.encode()).digest()[:16], "little")
    return np.random.default_rng(number)


def check_control():
    for stop in (PIVOT / "STOP.json", ROOT / "research/continuous_20261012/STOP.json",
                 ROOT / "STOP.json", ROOT / "research/STOP.json"):
        if stop.exists():
            raise RuntimeError(f"Stop file present: {stop}")
    threads = json.loads((PIVOT / "THREADS.json").read_text())
    assert threads["round"] == "PIVOT09" and threads["resume"] == "RESUME09"
    worker = next(x for x in threads["workers"] if x["role"] == "B_replacement")
    for state in (threads.get("state", ""), worker.get("state", "")):
        if any(word in state.lower() for word in ("stop", "pause", "cancel", "hold")):
            raise RuntimeError(f"Control state does not permit computation: {state}")
    return threads


def check_budget(start):
    check_control()
    if time.perf_counter() - start >= CFG["numeric_budget_seconds"]:
        raise TimeoutError("28 second numerical budget reached")


def clone(s):
    return {group: {k: v.copy() for k, v in arrays.items()} for group, arrays in s.items()}


def state(p):
    return {"p": p, "m": {k: np.zeros_like(v) for k, v in p.items()},
            "v": {k: np.zeros_like(v) for k, v in p.items()},
            "age": {k: np.zeros_like(v, dtype=np.int64) for k, v in p.items()}}


def forward(p, x):
    h = np.tanh(x @ p["w"] + p["b"])
    return h @ p["a"] + p["c"], h


def loss(p, x, y):
    error = forward(p, x)[0] - y
    return float(0.5 * np.mean(error**2))


def gradient(p, x, y):
    pred, h = forward(p, x)
    error = (pred - y) / len(y)
    hidden = error[:, None] * p["a"][None, :] * (1 - h**2)
    return dict(w=x.T @ hidden, b=hidden.sum(axis=0), a=h.T @ error,
                c=np.array(error.sum()))


def adam(s, x, y):
    grads = gradient(s["p"], x, y)
    for key, g in grads.items():
        s["m"][key] *= CFG["beta1"]
        s["m"][key] += (1-CFG["beta1"]) * g
        s["v"][key] *= CFG["beta2"]
        s["v"][key] += (1-CFG["beta2"]) * g*g
        s["age"][key] += 1
        mhat = s["m"][key] / (1-CFG["beta1"]**s["age"][key])
        vhat = s["v"][key] / (1-CFG["beta2"]**s["age"][key])
        s["p"][key] -= CFG["lr"] * mhat / (np.sqrt(vhat)+CFG["eps"])


def reset_local(s, j):
    for key in ("m", "v", "age"):
        s[key]["w"][:, j] = 0
        s[key]["b"][j] = 0
        s[key]["a"][j] = 0


def residual_score_and_gradient(z, x, residual):
    phi = np.tanh(x @ z[:-1] + z[-1])
    correlation = np.mean(residual * phi)
    energy = np.mean(phi*phi) + 1e-8
    coeff = ((2*correlation/energy)*residual
             - (2*correlation**2/energy**2)*phi) * (1-phi*phi) / len(x)
    grad = np.concatenate((x.T @ coeff, np.array([coeff.sum()])))
    return float(correlation**2/energy), grad


def numerical_checks():
    # Independent finite differences verify model and residual direction derivatives.
    gen = rng("check", "finite_difference")
    x, y = gen.normal(size=(17, 8)), gen.normal(size=17)
    p = dict(w=gen.normal(size=(8, 12))*.2, b=gen.normal(size=12)*.1,
             a=gen.normal(size=12)*.2, c=np.array(.07))
    analytic = gradient(p, x, y)
    errors = []
    epsilon = 1e-6
    for key in p:
        for ix in np.ndindex(p[key].shape):
            value = p[key][ix].copy()
            p[key][ix] = value+epsilon
            plus = loss(p, x, y)
            p[key][ix] = value-epsilon
            minus = loss(p, x, y)
            p[key][ix] = value
            errors.append(abs((plus-minus)/(2*epsilon)-analytic[key][ix]))
    z = gen.normal(size=9)*.2
    _, grad = residual_score_and_gradient(z, x, y)
    residual_errors = []
    for i in range(9):
        delta = np.zeros_like(z)
        delta[i] = epsilon
        plus = residual_score_and_gradient(z+delta, x, y)[0]
        minus = residual_score_and_gradient(z-delta, x, y)[0]
        residual_errors.append(abs((plus-minus)/(2*epsilon)-grad[i]))
    assert max(errors) < 1e-7 and max(residual_errors) < 1e-7
    return dict(model_gradient_max_abs_error=max(errors),
                residual_gradient_max_abs_error=max(residual_errors),
                checked_parameters=len(errors), checked_residual_coordinates=9)


def stash(arrays, name, s):
    for group, values in s.items():
        for key, value in values.items():
            arrays[f"{name}__{group}__{key}"] = value.copy()


def run_seed(seed, start, out):
    arrays, rows = {}, []
    metadata = dict(seed=seed, status="running")
    try:
        tick = time.perf_counter()
        gen = rng(seed, "teacher")
        teacher = dict(w=gen.normal(size=(8, 6))/np.sqrt(8),
                       b=gen.normal(size=6)*.2,
                       a=gen.choice([-1., 1.], size=6)/np.sqrt(6), c=np.array(0.))
        x = rng(seed, "train_data").normal(size=(512, 8))
        xe = rng(seed, "eval_data").normal(size=(2048, 8))
        y, ye = forward(teacher, x)[0], forward(teacher, xe)[0]
        gen = rng(seed, "student_init")
        p = dict(w=gen.normal(size=(8, 12))/np.sqrt(8), b=np.zeros(12),
                 a=gen.normal(size=12)*.1/np.sqrt(12), c=np.array(0.))
        assert sum(v.size for v in p.values()) == 121
        base = state(p)
        pre_ix = rng(seed, "pre_batches").integers(512, size=(600, 64))
        post_ix = rng(seed, "post_batches").integers(512, size=(400, 64))
        arrays.update(x_train=x, y_train=y, x_eval=xe, y_eval=ye,
                      pre_batch_indices=pre_ix, post_batch_indices=post_ix)
        arrays.update({f"teacher__{k}": v for k, v in teacher.items()})
        stash(arrays, "initial", base)
        metadata["setup_seconds"] = time.perf_counter()-tick
        tick = time.perf_counter()
        for i, ix in enumerate(pre_ix):
            if i % 25 == 0:
                check_budget(start)
            adam(base, x[ix], y[ix])
        metadata["warmup_seconds"] = time.perf_counter()-tick
        stash(arrays, "checkpoint", base)
        tick = time.perf_counter()
        pre_eval, pre_train = loss(base["p"], xe, ye), loss(base["p"], x, y)
        metadata["checkpoint_eval_seconds"] = time.perf_counter()-tick
        metadata.update(checkpoint_eval_loss=pre_eval, checkpoint_train_loss=pre_train)
        tick = time.perf_counter()
        train_pred, h = forward(base["p"], x)
        utility = np.abs(base["p"]["a"]) * np.abs(h).mean(axis=0)
        j = int(utility.argmin())
        metadata["selection_seconds"] = time.perf_counter()-tick
        metadata["selected_unit"] = j
        arrays["utility"] = utility
        gen = rng(seed, "replacement")
        z0 = np.concatenate((gen.normal(size=8)/np.sqrt(8), [0.]))
        arrays["random_candidate"] = z0
        order = rng(seed, "arm_order").permutation(ARMS).tolist()
        metadata["execution_order"] = order
        metadata["arms"] = {}
        for arm in order:
            check_budget(start)
            tick = time.perf_counter()
            s = clone(base)
            metadata["arms"][arm] = costs = {"clone_seconds": time.perf_counter()-tick}
            tick = time.perf_counter()
            if arm == "optimizer_all_reset":
                for group in ("m", "v", "age"):
                    for value in s[group].values():
                        value[...] = 0
            elif arm != "continue":
                reset_local(s, j)
            if arm in ("random_replacement", "residual_replacement"):
                z = z0.copy()
                if arm == "residual_replacement":
                    rminus = y-train_pred + h[:, j]*base["p"]["a"][j]
                    q0, g = residual_score_and_gradient(z, x, rminus)
                    norm = float(np.linalg.norm(g))
                    if norm > 1e-12:
                        z += CFG["residual_step"]*g/norm
                    costs.update(residual_q_before=q0, residual_grad_norm=norm,
                                 direction_fallback=norm <= 1e-12)
                s["p"]["w"][:, j] = z[:-1]
                s["p"]["b"][j] = z[-1]
                s["p"]["a"][j] = 0
            costs["action_seconds"] = time.perf_counter()-tick
            costs["charged_selection_seconds"] = (metadata["selection_seconds"]
                if arm not in ("continue", "optimizer_all_reset") else 0.)
            costs["training_sample_visits"] = 400*64
            costs["action_selection_sample_visits"] = (
                0 if arm in ("continue", "optimizer_all_reset") else 512)
            costs["residual_feature_sample_visits"] = 512 if arm == "residual_replacement" else 0
            tick = time.perf_counter()
            # Action invariants on training inputs; validation time separate from learner cost.
            action_pred = forward(s["p"], x)[0]
            target_pred = train_pred.copy()
            if arm in ("random_replacement", "residual_replacement"):
                target_pred -= h[:, j]*base["p"]["a"][j]
                assert np.all(s["age"]["w"][:, j] == 0)
            else:
                assert all(np.array_equal(s["p"][key], base["p"][key]) for key in p)
            assert np.max(np.abs(action_pred-target_pred)) < 1e-12
            costs["invariant_seconds"] = time.perf_counter()-tick
            stash(arrays, f"{arm}__action", s)
            fit_seconds, eval_seconds = 0., 0.
            for step in range(401):
                if step % 25 == 0:
                    check_budget(start)
                if step in CFG["eval_steps"]:
                    tick = time.perf_counter()
                    eval_loss, train_loss = loss(s["p"], xe, ye), loss(s["p"], x, y)
                    eval_seconds += time.perf_counter()-tick
                    rows.append(dict(seed=seed, arm=arm, step=step,
                        eval_loss=eval_loss, train_loss=train_loss,
                        delta_from_checkpoint=eval_loss-pre_eval,
                        fit_seconds_to_step=fit_seconds,
                        action_seconds=costs["action_seconds"],
                        charged_selection_seconds=costs["charged_selection_seconds"]))
                if step == 400:
                    break
                tick = time.perf_counter()
                ix = post_ix[step]
                adam(s, x[ix], y[ix])
                fit_seconds += time.perf_counter()-tick
            costs.update(fit_seconds=fit_seconds, eval_seconds=eval_seconds,
                         eval_sample_visits=6*2048, diagnostic_train_sample_visits=6*512)
            assert all(np.isfinite(v).all() for v in s["p"].values())
            stash(arrays, f"{arm}__final", s)
        metadata["status"] = "completed"
    except BaseException as error:
        metadata.update(status="failed_or_stopped", error=repr(error), traceback=traceback.format_exc())
    finally:
        tick = time.perf_counter()
        np.savez(out / f"{seed}_raw.npz", **arrays)
        metadata["serialization_seconds"] = time.perf_counter()-tick
    return metadata, rows


def summarize(rows):
    lookup = {(r["seed"], r["arm"], r["step"]): r for r in rows}
    result = {}
    for step in CFG["eval_steps"]:
        result[str(step)] = {}
        for arm in ARMS:
            values = [r["eval_loss"] for r in rows if r["step"] == step and r["arm"] == arm]
            if values:
                result[str(step)][arm] = dict(mean=float(np.mean(values)),
                    minimum=min(values), maximum=max(values), n=len(values))
        for control in [a for a in ARMS if a != "residual_replacement"]:
            differences = [(lookup[(seed, "residual_replacement", step)]["eval_loss"]
                            - lookup[(seed, control, step)]["eval_loss"])
                           for seed in CFG["seeds"]
                           if (seed, "residual_replacement", step) in lookup
                           and (seed, control, step) in lookup]
            if differences:
                result[str(step)][f"residual_minus_{control}"] = dict(
                    values=differences, mean=float(np.mean(differences)),
                    median=float(np.median(differences)), wins=sum(d<0 for d in differences),
                    minimum=min(differences), maximum=max(differences), n=len(differences))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="pilot_v1")
    args = parser.parse_args()
    assert Path(args.output).name == args.output, "output must be a direct child directory"
    process_start = time.perf_counter()
    threads = check_control()
    attempt = dict(started_utc=stamp(), command=[sys.executable]+sys.argv,
                   source_sha256=digest(Path(__file__)), protocol_sha256=digest(HERE/"protocol.md"))
    lock = open(PIVOT/"TRAINING.lock", "a+")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        attempt.update(status="lock_busy", actual_numeric_seconds=0.,
                       process_seconds=time.perf_counter()-process_start)
        with open(HERE/"attempts.jsonl", "a") as f:
            f.write(json.dumps(attempt)+"\n")
        print(json.dumps(attempt))
        return 75
    out = HERE/args.output
    if out.exists():
        lock.close()
        raise FileExistsError(f"Refusing to overwrite {out}")
    out.mkdir()
    report = dict(config=CFG, attempt=attempt, threads_at_start=threads,
                  seeds=[], rows=[], environment=dict(python=sys.version,
                  numpy=np.__version__, platform=platform.platform(),
                  thread_environment={k: os.environ[k] for k in
                    ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                     "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")}))
    capture = io.StringIO()
    with redirect_stdout(capture):
        np.show_config()
    report["environment"]["numpy_config"] = capture.getvalue()
    start = time.perf_counter()
    try:
        report["checks"] = numerical_checks()
        report["checks_seconds"] = time.perf_counter()-start
        for seed in CFG["seeds"]:
            check_budget(start)
            meta, rows = run_seed(seed, start, out)
            report["seeds"].append(meta)
            report["rows"].extend(rows)
            print(json.dumps({"seed":seed, "status":meta["status"],
                              "elapsed":time.perf_counter()-start}), flush=True)
            (out/"results.json").write_text(json.dumps(report, indent=2))
            if meta["status"] != "completed":
                raise RuntimeError(meta["error"])
        report["summary"] = summarize(report["rows"])
        report["status"] = "completed"
    except BaseException as error:
        report.update(status="failed_or_stopped", error=repr(error), traceback=traceback.format_exc())
    finally:
        report["lock_held_seconds"] = time.perf_counter()-start
        fcntl.flock(lock, fcntl.LOCK_UN)
        lock.close()
    # Saving final text reports occurs after release; raw arrays are preserved seed by seed.
    with open(out/"curves.csv", "w") as f:
        if report["rows"]:
            writer = csv.DictWriter(f, fieldnames=list(report["rows"][0]))
            writer.writeheader()
            writer.writerows(report["rows"])
    attempt.update(status=report["status"], finished_utc=stamp(),
                   actual_numeric_seconds=report["lock_held_seconds"],
                   process_seconds=time.perf_counter()-process_start)
    report["actual_process_seconds"] = time.perf_counter()-process_start
    (out/"results.json").write_text(json.dumps(report, indent=2))
    report["artifact_bytes_at_finish"] = sum(p.stat().st_size for p in HERE.rglob("*") if p.is_file())
    (out/"results.json").write_text(json.dumps(report, indent=2))
    with open(HERE/"attempts.jsonl", "a") as f:
        f.write(json.dumps(attempt)+"\n")
    assert report["artifact_bytes_at_finish"] < CFG["max_artifact_bytes"]
    print(json.dumps({"status":report["status"], "lock_held_seconds":report["lock_held_seconds"],
                      "artifact_bytes":report["artifact_bytes_at_finish"], "output":str(out)}))
    return 0 if report["status"] == "completed" else 1


if __name__ == "__main__":
    sys.exit(main())
