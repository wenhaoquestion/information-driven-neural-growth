#!/usr/bin/env python3
"""B2: conditional replacement increment under the same full Adam reset."""
import time
MODULE_START = time.perf_counter()
import os
import sys
sys.dont_write_bytecode = True
THREAD_KEYS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
               "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")
for key in THREAD_KEYS:
    os.environ[key] = "1"
import csv
import fcntl
import hashlib
import importlib.util
import json
import platform
import traceback
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
DEPENDENCY = HERE.parent / "run.py"
EXPECTED_DEPENDENCY = "fc835b2ca4440c8035d3a0b997da605401cdec2519db147509df042dca5044e7"
assert hashlib.sha256(DEPENDENCY.read_bytes()).hexdigest() == EXPECTED_DEPENDENCY
spec = importlib.util.spec_from_file_location("b_round1_fixed", DEPENDENCY)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
NAMESPACE = "PIVOT09_B2_RESET_CONDITIONAL_V1"
ARMS = ["continue", "full_reset", "replacement_full_reset"]
CFG = dict(base.CFG, namespace=NAMESPACE, seeds=[f"r2dev{i:02d}" for i in range(6)])
CFG.pop("residual_step")
CFG.update(task_id="P09-B2-RESET-CONDITIONAL", arms=ARMS,
           gate_mean_reduction=.05, gate_min_strict_wins=4)


def rng(seed, component):
    token = hashlib.sha256(f"{NAMESPACE}/{seed}/{component}".encode()).digest()
    return np.random.default_rng(int.from_bytes(token[:16], "little"))


def guard(start):
    base.check_control()
    if time.perf_counter()-start >= 28:
        raise TimeoutError("28 second first-batch numerical budget reached")


def apply_action(checkpoint, arm, j, candidate):
    s = base.clone(checkpoint)
    if arm != "continue":
        for group in ("m", "v", "age"):
            for array in s[group].values():
                array[...] = 0
    if arm == "replacement_full_reset":
        s["p"]["w"][:, j] = candidate
        s["p"]["b"][j] = 0
        s["p"]["a"][j] = 0
    return s


def check_action(checkpoint, s, arm, j, x):
    for group in ("m", "v", "age"):
        for key in checkpoint["p"]:
            expected = checkpoint[group][key] if arm == "continue" else np.zeros_like(s[group][key])
            assert np.array_equal(expected, s[group][key])
    if arm == "replacement_full_reset":
        keep = np.arange(CFG["width"]) != j
        assert np.array_equal(checkpoint["p"]["w"][:, keep], s["p"]["w"][:, keep])
        for key in ("b", "a"):
            assert np.array_equal(checkpoint["p"][key][keep], s["p"][key][keep])
        assert np.array_equal(checkpoint["p"]["c"], s["p"]["c"])
        pred, h = base.forward(checkpoint["p"], x)
        expected = pred - h[:, j]*checkpoint["p"]["a"][j]
        assert np.max(np.abs(base.forward(s["p"], x)[0]-expected)) < 1e-12
    else:
        for key in checkpoint["p"]:
            assert np.array_equal(checkpoint["p"][key], s["p"][key])


def summarize(rows):
    lookup = {(r["seed"], r["arm"], r["step"]):r["eval_loss"] for r in rows}
    result = {}
    for step in CFG["eval_steps"]:
        values = {arm:[lookup[(seed, arm, step)] for seed in CFG["seeds"]] for arm in ARMS}
        delta = np.array(values["replacement_full_reset"])-np.array(values["full_reset"])
        result[str(step)] = {arm:dict(mean=float(np.mean(v)), values=v) for arm,v in values.items()}
        result[str(step)]["conditional_difference"] = dict(values=delta.tolist(),
            mean=float(delta.mean()), median=float(np.median(delta)),
            minimum=float(delta.min()), maximum=float(delta.max()),
            strict_wins=int(np.sum(delta < 0)))
    return result


def gate(summary, seeds):
    complete = len(seeds) == 6 and all(s["status"] == "completed" for s in seeds)
    baseline = summary["100"]["full_reset"]["mean"]
    treatment = summary["100"]["replacement_full_reset"]["mean"]
    b400 = summary["400"]["full_reset"]["mean"]
    t400 = summary["400"]["replacement_full_reset"]["mean"]
    finite = all(np.isfinite(summary[str(step)][arm]["values"]).all()
                 for step in (100, 400) for arm in ARMS)
    eligible = complete and finite and baseline > 0
    enough_reduction = bool(eligible and treatment <= .95*baseline)
    enough_wins = bool(eligible and summary["100"]["conditional_difference"]["strict_wins"] >= 4)
    no_reversal = bool(eligible and t400 <= b400)
    passed = enough_reduction and enough_wins and no_reversal
    return dict(complete_six_pairs=complete, finite=bool(finite), positive_baseline=baseline>0,
        mean_reduction_at_100=float(1-treatment/baseline) if eligible else None,
        at_least_five_percent=enough_reduction,
        strict_wins_at_100=summary["100"]["conditional_difference"]["strict_wins"],
        at_least_four_wins=enough_wins, no_mean_reversal_at_400=no_reversal,
        passed=passed, decision="gate_passed_refer_to_coordinator" if passed else "close_current_stationary_replacement_extension",
        note="Exploratory resource gate; not a statistical test or complete factorial interaction.")


def run_seed(seed, start):
    arrays, rows = {}, []
    meta = dict(seed=seed, status="running", arms={})
    try:
        tick = time.perf_counter()
        gen = rng(seed, "teacher")
        teacher = dict(w=gen.normal(size=(8, 6))/np.sqrt(8), b=gen.normal(size=6)*.2,
                       a=gen.choice([-1., 1.], size=6)/np.sqrt(6), c=np.array(0.))
        x = rng(seed, "train_data").normal(size=(512, 8))
        xe = rng(seed, "eval_data").normal(size=(2048, 8))
        y, ye = base.forward(teacher, x)[0], base.forward(teacher, xe)[0]
        gen = rng(seed, "student_init")
        p = dict(w=gen.normal(size=(8, 12))/np.sqrt(8), b=np.zeros(12),
                 a=gen.normal(size=12)*.1/np.sqrt(12), c=np.array(0.))
        checkpoint = base.state(p)
        pre_ix = rng(seed, "pre_batches").integers(512, size=(600, 64))
        post_ix = rng(seed, "post_batches").integers(512, size=(400, 64))
        arrays.update(x_train=x, y_train=y, x_eval=xe, y_eval=ye,
                      pre_batch_indices=pre_ix, post_batch_indices=post_ix)
        arrays.update({f"teacher__{k}":v for k,v in teacher.items()})
        base.stash(arrays, "initial", checkpoint)
        meta["setup_seconds"] = time.perf_counter()-tick
        tick = time.perf_counter()
        for i, ix in enumerate(pre_ix):
            if i%25 == 0:
                guard(start)
            base.adam(checkpoint, x[ix], y[ix])
        meta["warmup_seconds"] = time.perf_counter()-tick
        base.stash(arrays, "checkpoint", checkpoint)
        tick = time.perf_counter()
        checkpoint_loss = base.loss(p, xe, ye)
        meta["checkpoint_eval_seconds"] = time.perf_counter()-tick
        meta["checkpoint_eval_loss"] = checkpoint_loss
        tick = time.perf_counter()
        _, h = base.forward(p, x)
        utility = np.abs(p["a"])*np.mean(np.abs(h), axis=0)
        j = int(utility.argmin())
        candidate = rng(seed, "replacement").normal(size=8)/np.sqrt(8)
        meta["selection_candidate_seconds"] = time.perf_counter()-tick
        meta["selected_unit"] = j
        arrays.update(utility=utility, random_candidate=candidate)
        order = rng(seed, "arm_order").permutation(ARMS).tolist()
        meta["execution_order"] = order
        for arm in order:
            guard(start)
            tick = time.perf_counter()
            s = apply_action(checkpoint, arm, j, candidate)
            meta["arms"][arm] = costs = dict(action_including_clone_seconds=time.perf_counter()-tick)
            costs["charged_selection_candidate_seconds"] = meta["selection_candidate_seconds"] if arm == "replacement_full_reset" else 0.
            costs["training_sample_visits"] = 400*64
            costs["selection_sample_visits"] = 512 if arm == "replacement_full_reset" else 0
            tick = time.perf_counter()
            check_action(checkpoint, s, arm, j, x)
            costs["action_check_seconds"] = time.perf_counter()-tick
            base.stash(arrays, f"{arm}__action", s)
            fit_seconds, eval_seconds = 0., 0.
            for step in range(401):
                if step%25 == 0:
                    guard(start)
                if step in CFG["eval_steps"]:
                    tick = time.perf_counter()
                    eval_loss = base.loss(s["p"], xe, ye)
                    train_loss = base.loss(s["p"], x, y)
                    eval_seconds += time.perf_counter()-tick
                    rows.append(dict(seed=seed, arm=arm, step=step, eval_loss=eval_loss,
                                     train_loss=train_loss, delta_from_checkpoint=eval_loss-checkpoint_loss,
                                     fit_seconds_to_step=fit_seconds))
                if step == 400:
                    break
                ix = post_ix[step]
                tick = time.perf_counter()
                base.adam(s, x[ix], y[ix])
                fit_seconds += time.perf_counter()-tick
            costs.update(fit_seconds=fit_seconds, eval_seconds=eval_seconds,
                         eval_sample_visits=6*2048, diagnostic_train_sample_visits=6*512)
            assert all(np.isfinite(v).all() for v in s["p"].values())
            base.stash(arrays, f"{arm}__final", s)
        meta["status"] = "completed"
    except BaseException as exc:
        meta.update(status="failed_or_stopped", error=repr(exc), traceback=traceback.format_exc())
    finally:
        tick = time.perf_counter()
        np.savez(HERE/f"{seed}_raw.npz", **arrays)
        meta["save_seconds"] = time.perf_counter()-tick
    return meta, rows


def verify_saved(report):
    checks = []
    for seed in report["seeds"]:
        base.check_control()
        z = np.load(HERE/f"{seed['seed']}_raw.npz")
        checkpoint = {g:{k:z[f"checkpoint__{g}__{k}"] for k in ("w", "b", "a", "c")}
                      for g in ("p", "m", "v", "age")}
        for arm in ARMS:
            action = {g:{k:z[f"{arm}__action__{g}__{k}"] for k in checkpoint[g]}
                      for g in checkpoint}
            check_action(checkpoint, action, arm, seed["selected_unit"], z["x_train"])
            for step, tag in ((0,"action"), (400,"final")):
                p = {k:z[f"{arm}__{tag}__p__{k}"] for k in checkpoint["p"]}
                expected = next(row["eval_loss"] for row in report["rows"]
                    if row["seed"] == seed["seed"] and row["arm"] == arm and row["step"] == step)
                assert abs(base.loss(p,z["x_eval"],z["y_eval"])-expected) < 1e-14
        checks.append(dict(seed=seed["seed"], reset_scope="pass", parameter_scope="pass",
                           immediate_function="pass", saved_endpoint_risks="pass"))
    return checks


def main():
    main_start = time.perf_counter()
    threads = base.check_control()
    assert not (HERE/"results.json").exists(), "Refuse to overwrite results"
    assert not list(HERE.glob("*_raw.npz")), "Refuse to overwrite raw arrays"
    attempt = dict(start_utc=base.stamp(), command=[sys.executable]+sys.argv,
                   task_id=CFG["task_id"], source_sha256=base.digest(Path(__file__)),
                   protocol_sha256=base.digest(HERE/"protocol.md"), dependency_sha256=base.digest(DEPENDENCY))
    lock = open(base.PIVOT/"TRAINING.lock", "a+")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        attempt.update(status="lock_busy", actual_numeric_seconds=0.)
        with open(HERE/"attempts.jsonl", "a") as f:
            f.write(json.dumps(attempt)+"\n")
        print(json.dumps(attempt))
        return 75
    acquired = time.perf_counter()
    report = dict(config=CFG, attempt=attempt, threads_at_start=threads, seeds=[], rows=[],
                  environment=dict(python=sys.version, numpy=np.__version__, platform=platform.platform(),
                  numpy_build_config=np.__config__.CONFIG,
                  thread_environment={k:os.environ[k] for k in THREAD_KEYS}),
                  historical_measured_windows=dict(round1_numeric=1.0966689579945523,
                     round1_saved_state_analysis=.05957308299548458, round1_plot=.39745212499110494))
    try:
        for seed in CFG["seeds"]:
            guard(acquired)
            meta, rows = run_seed(seed, acquired)
            report["seeds"].append(meta)
            report["rows"].extend(rows)
            (HERE/"results.json").write_text(json.dumps(report, indent=2))
            print(json.dumps(dict(seed=seed,status=meta["status"],elapsed=time.perf_counter()-acquired)),flush=True)
            if meta["status"] != "completed":
                raise RuntimeError(meta["error"])
        guard(acquired)
        tick = time.perf_counter()
        report["saved_state_checks"] = verify_saved(report)
        report["summary"] = summarize(report["rows"])
        report["gate"] = gate(report["summary"], report["seeds"])
        report["analysis_seconds"] = time.perf_counter()-tick
        report["status"] = "completed"
    except BaseException as exc:
        report.update(status="failed_or_stopped", error=repr(exc), traceback=traceback.format_exc())
    finally:
        report["actual_lock_held_seconds"] = time.perf_counter()-acquired
        fcntl.flock(lock, fcntl.LOCK_UN)
        lock.close()
    with open(HERE/"curves.csv", "w") as f:
        if report["rows"]:
            writer = csv.DictWriter(f, fieldnames=report["rows"][0].keys())
            writer.writeheader()
            writer.writerows(report["rows"])
    report["main_elapsed_seconds"] = time.perf_counter()-main_start
    report["module_elapsed_seconds"] = time.perf_counter()-MODULE_START
    report["artifact_bytes_before_final_write"] = sum(p.stat().st_size for p in HERE.rglob("*") if p.is_file())
    assert report["artifact_bytes_before_final_write"] < 128*1024**2
    (HERE/"results.json").write_text(json.dumps(report,indent=2))
    attempt.update(status=report["status"],finish_utc=base.stamp(),
                   actual_numeric_seconds=report["actual_lock_held_seconds"])
    with open(HERE/"attempts.jsonl", "a") as f:
        f.write(json.dumps(attempt)+"\n")
    print(json.dumps(dict(status=report["status"],lock_seconds=report["actual_lock_held_seconds"],
                         gate=report.get("gate")),indent=2))
    return 0 if report["status"] == "completed" else 1


if __name__ == "__main__":
    sys.exit(main())
