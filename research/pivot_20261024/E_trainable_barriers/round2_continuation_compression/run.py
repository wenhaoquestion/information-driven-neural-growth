#!/usr/bin/env python3
"""Frozen P09 E2 development protocol; one process, no tuning after results."""
from __future__ import annotations

import os
for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
            "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[key] = "1"
import csv
import fcntl
import hashlib
import json
from pathlib import Path
import platform
import resource
import signal
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
PIVOT = HERE.parents[1]
PROJECT = PIVOT.parents[1]
OUT = HERE / "output"
NS = "P09_E2_CONTINUATION_COMPRESSION_V1"
SEEDS = [2609245101, 2609245102, 2609245103, 2609245104]
ARMS = [("frozen_ls", 0.0), ("rho005", .05), ("rho020", .20), ("unbounded", None)]
START = time.perf_counter()
CPU_START = time.process_time()
COST = {"ls_calls": 0, "ls_seconds": 0., "candidate_attempts": 0,
        "parent_steps": 0, "observation_calls": 0, "observation_seconds": 0.,
        "gradient_seconds": 0., "candidate_seconds": 0.}
STATUS = {"task_id": "P09-E2-CONTINUATION-COMPRESSION", "state": "created",
          "command": ".venv/bin/python research/pivot_20261024/E_trainable_barriers/round2_continuation_compression/run.py",
          "seeds": SEEDS, "arms": ARMS, "seed_results": [], "failures": []}


class ControlStop(RuntimeError):
    pass


def control():
    for p in (PIVOT/"STOP.json", PROJECT/"STOP.json", PROJECT/"research/continuous_20261012/STOP.json"):
        if p.exists():
            raise ControlStop(f"New STOP exists: {p}")
    current = json.loads((PIVOT/"THREADS.json").read_text())
    worker = next(w for w in current["workers"] if w["role"] == "E_trainable_barriers")
    for state in (current["state"], worker["state"]):
        if any(s in state.lower() for s in ("paus", "stop", "cancel")):
            raise ControlStop(f"Control is {state}")
    if current.get("resume") != "RESUME09":
        raise ControlStop("Unexpected resume context")
    return {"round": current["round"], "state": current["state"], "worker": worker["state"]}


def save_json(path, obj):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False)+"\n")
    tmp.replace(path)


def write_csv(path, rows):
    if not rows:
        return
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)


def timeout(sig, frame):
    raise TimeoutError("Frozen first-batch numerical deadline: 29 seconds")


def rng(seed, component):
    value = int.from_bytes(hashlib.sha256(f"{NS}/{seed}/{component}".encode()).digest()[:16], "little")
    return np.random.default_rng(value)


def generate(seed):
    r = rng(seed, "teacher")
    teacher_w = r.normal(scale=.5, size=(4, 6))
    teacher_b = r.normal(scale=.2, size=6)
    teacher_a = r.choice([-1., 1.], size=6)/np.sqrt(6)
    data = dict(teacher_w=teacher_w, teacher_b=teacher_b, teacher_a=teacher_a)
    for name, count in (("parent_train", 512), ("anchor", 512), ("eval", 2048)):
        x = rng(seed, name).normal(size=(count, 4))
        data[name+"_x"] = np.column_stack((x, np.ones(count)))
        data[name+"_y"] = np.tanh(x@teacher_w+teacher_b)@teacher_a
    center, scale = float(data["parent_train_y"].mean()), float(data["parent_train_y"].std())
    if scale <= 1e-10:
        raise FloatingPointError("Degenerate teacher scale")
    for name in ("parent_train", "anchor", "eval"):
        data[name+"_y"] = (data[name+"_y"]-center)/scale
    data.update(teacher_center=np.array(center), teacher_scale=np.array(scale))
    return data


def parent(seed, data, seed_dir):
    r = rng(seed, "parent_init")
    W = np.zeros((5, 8)); W[:4] = r.normal(scale=.5, size=(4, 8))
    a = r.normal(scale=1/np.sqrt(8), size=8); bias = np.zeros(1)
    init = [W.copy(), a.copy(), bias.copy()]
    pars = [W, a, bias]
    moments = [np.zeros_like(p) for p in pars]
    squares = [np.zeros_like(p) for p in pars]
    X, y = data["parent_train_x"], data["parent_train_y"]
    history = []
    completed_steps = 0
    # Preserve initialization and current optimizer even if control/timeout interrupts training.
    np.savez_compressed(seed_dir/"parent_initial.npz", W=W, a=a, bias=bias)
    try:
        for step in range(1, 1001):
            H = np.tanh(X@W); err = H@a+bias[0]-y; g = 2*err/len(y)
            grads = [X.T@((g[:, None]*a)*(1-H*H)), H.T@g, np.array([g.sum()])]
            for p, grad, mom, sq in zip(pars, grads, moments, squares):
                mom *= .9; mom += .1*grad; sq *= .999; sq += .001*grad*grad
                p -= .01*(mom/(1-.9**step))/(np.sqrt(sq/(1-.999**step))+1e-8)
            COST["parent_steps"] += 1; completed_steps = step
            if step % 100 == 0:
                control()
                history.append(dict(step=step, mse_before_step=float(np.mean(err*err))))
        if not all(np.isfinite(p).all() for p in pars):
            raise FloatingPointError("Nonfinite parent")
    finally:
        archive = {}
        for name, values in (("initial", init), ("parent", pars), ("adam_m", moments), ("adam_v", squares)):
            for suffix, value in zip(("W", "a", "bias"), values): archive[name+"_"+suffix] = value
        np.savez_compressed(seed_dir/"parent_state.npz", completed_steps=np.array(completed_steps), **archive)
        write_csv(seed_dir/"parent_training.csv", history)
    return W, a, float(bias[0]), archive, history


def refit(H, target, beta0, fixed_a, parent_out_norm):
    start = time.perf_counter()
    Z = np.column_stack((H, np.ones(len(H))))
    delta, _, rank, singular = np.linalg.lstsq(Z, target-Z@beta0, rcond=1e-10)
    beta = beta0+delta
    residual = Z@beta-target
    rms = np.sqrt(np.mean(H*H, axis=0))
    cond = float(singular[0]/singular[-1]) if singular[-1] > 0 else None
    outnorm = float(np.sqrt(beta@beta+fixed_a*fixed_a))
    reason = None
    if not (np.isfinite(beta).all() and np.isfinite(residual).all()): reason = "nonfinite_ls"
    elif float(rms.min()) <= 1e-8: reason = "near_zero_activation"
    elif rank != Z.shape[1] or cond is None or cond > 1e8: reason = "design_degeneracy"
    elif outnorm > 100*max(parent_out_norm, 1e-6): reason = "coefficient_amplification"
    diag = dict(rank=int(rank), design_smin=float(singular[-1]), design_smax=float(singular[0]),
                design_condition=cond, output_norm=outnorm,
                ls_orthogonality=float(np.linalg.norm(Z.T@residual)/max(1., np.linalg.norm(Z)*np.linalg.norm(residual))),
                activation_rms_min=float(rms.min()))
    COST["ls_calls"] += 1; COST["ls_seconds"] += time.perf_counter()-start
    return beta, residual, diag, reason


def normalized(H):
    norms = np.linalg.norm(H, axis=0)
    if not np.isfinite(H).all() or float(norms.min()) <= np.sqrt(len(H))*1e-8:
        raise FloatingPointError("Near-zero/nonfinite activation; no denominator clipping")
    return H/norms


def select_unit(W, a, bias, data):
    X = data["anchor_x"]; H = np.tanh(X@W); f0 = H@a+bias
    scores = []
    pnorm = float(np.sqrt(a@a+bias*bias))
    for j in range(8):
        keep = np.array([i for i in range(8) if i != j])
        beta0 = np.r_[a[keep], bias]
        beta, residual, diag, reason = refit(H[:, keep], f0, beta0, 0., pnorm)
        scores.append(dict(unit=j, anchor_mse=float(np.mean(residual*residual)),
                           guard_reason=reason, **diag))
    chosen = int(np.argmax([row["anchor_mse"] for row in scores]))
    return chosen, scores


def hidden_gradient(X, H, residual, coeff, variance):
    return X.T@((2*residual/(len(X)*variance))[:, None]*coeff*(1-H*H))


def invariant_checks():
    # Fixed tiny actual-tanh fixture; never accesses any development data/evaluation.
    X = np.column_stack((np.array([[-1., .2], [-.5, -.8], [.3, .9], [.8, -.1], [1.2, .7], [-.2, 1.1]]), np.ones(6)))
    W = np.array([[.4, -.6, .7], [.8, .3, -.5], [.1, -.2, .2]])
    a = np.array([.7, -.4, .6]); bias = .2; j = 1; keep = np.array([0, 2])
    H0 = np.tanh(X@W); f0 = H0@a+bias; fixed = .6*a[j]
    beta0 = np.r_[a[keep], bias]; target = f0-fixed*H0[:, j]
    beta, resid, diag, reason = refit(H0[:, keep], target, beta0, fixed, 2.)
    assert reason is None
    grad = hidden_gradient(X, H0[:, keep], resid, beta[:-1], 1.)
    errs = []
    for i, k in ((0, 0), (1, 1), (2, 0)):
        objectives = []
        for sign in (-1., 1.):
            cand = W[:, keep].copy(); cand[i, k] += sign*1e-6
            _, rr, _, _ = refit(np.tanh(X@cand), target, beta0, fixed, 2.)
            objectives.append(float(np.mean(rr*rr)))
        errs.append(abs((objectives[1]-objectives[0])/2e-6-grad[i, k]))
    assert max(errs) < 1e-7
    a0 = a.copy(); assert np.array_equal(a0, a)
    Wfinal = W[:, keep]; afinal = a[keep]
    a_drop = a.copy(); a_drop[j] = 0
    deletion_error = float(np.max(np.abs(np.tanh(X@W)@a_drop+bias-(np.tanh(X@Wfinal)@afinal+bias))))
    assert deletion_error < 1e-12
    return {"variable_projection_gradient_max_abs_error": max(errs), "deletion_max_abs_error": deletion_error,
            "tiny_fixture_rank": diag["rank"], "evaluation_access": "none"}


def run_arm(seed, name, rho, parent_W, parent_a, parent_bias, chosen, data, seed_dir):
    start = time.perf_counter()
    X, XE = data["anchor_x"], data["eval_x"]
    f0, f0e = data["anchor_f0"], data["eval_f0"]
    va, ve = float(f0.var()), float(f0e.var())
    keep = np.array([i for i in range(8) if i != chosen])
    H0 = np.tanh(X@parent_W)
    U0 = normalized(H0[:, keep])
    fixed_hidden = H0[:, chosen]
    beta0 = np.r_[parent_a[keep], parent_bias]
    parent_outnorm = float(np.sqrt(parent_a@parent_a+parent_bias**2))
    W = parent_W.copy(); a = parent_a.copy(); bias = parent_bias
    H = H0[:, keep].copy(); beta = beta0.copy(); diag = None
    Uprev = U0.copy(); length = np.zeros(7)
    path, attempts, states_W, states_a, states_bias, gradients = [], [], [], [], [], []
    gram_raw, gram_normalized, unit_chords, unit_lengths = [], [], [], []
    valid = True; failure = None; accepted_count = 0
    arm_dir = seed_dir/name; arm_dir.mkdir()

    def observe(stage, slot, t, event, accepted):
        nonlocal Uprev, length
        q = time.perf_counter()
        current_H = np.tanh(X@W)
        U = normalized(current_H[:, keep])
        chords = np.linalg.norm(U-U0, axis=0)
        length = length+np.linalg.norm(U-Uprev, axis=0)
        Uprev = U.copy()
        pred = current_H@a+bias
        prede = np.tanh(XE@W)@a+bias
        raw_eigs = np.linalg.eigvalsh(current_H[:, keep].T@current_H[:, keep]/len(X))
        unit_eigs = np.linalg.eigvalsh(U.T@U)
        actual_outnorm = float(np.sqrt(a@a+bias*bias))
        row = dict(seed=seed, arm=name, stage=stage, slot=slot, t=t, event=event,
                   accepted=accepted, resident_width=7 if event == "deleted" else 8,
                   anchor_distortion=float(np.mean((pred-f0)**2)/va),
                   eval_distortion=float(np.mean((prede-f0e)**2)/ve),
                   task_anchor_mse=float(np.mean((pred-data["anchor_y"])**2)),
                   task_eval_mse=float(np.mean((prede-data["eval_y"])**2)),
                   max_chord=float(chords.max()), total_discrete_chord_length=float(length.sum()),
                   gram_raw_min=float(raw_eigs[0]), gram_raw_max=float(raw_eigs[-1]),
                   gram_normalized_min=float(unit_eigs[0]), gram_normalized_max=float(unit_eigs[-1]),
                   gram_normalized_condition=float(unit_eigs[-1]/unit_eigs[0]) if unit_eigs[0] > 0 else None,
                   output_norm=actual_outnorm, output_amplification=actual_outnorm/max(parent_outnorm, 1e-6),
                   fixed_removed_a=float(a[chosen]), expected_removed_a=float((1-t)*parent_a[chosen]),
                   design_rank=None if diag is None else diag["rank"],
                   design_condition=None if diag is None else diag["design_condition"],
                   design_smin=None if diag is None else diag["design_smin"],
                   design_smax=None if diag is None else diag["design_smax"],
                   ls_orthogonality=None if diag is None else diag["ls_orthogonality"])
        assert np.array_equal(W[:, chosen], parent_W[:, chosen])
        assert a[chosen] == (1-t)*parent_a[chosen]
        if rho is not None: assert row["max_chord"] <= rho+1e-10
        path.append(row); states_W.append(W.copy()); states_a.append(a.copy()); states_bias.append(bias)
        gram_raw.append(raw_eigs); gram_normalized.append(unit_eigs)
        unit_chords.append(chords); unit_lengths.append(length.copy())
        COST["observation_calls"] += 1; COST["observation_seconds"] += time.perf_counter()-q

    try:
        observe(0, 0, 0., "parent", False)
        assert path[-1]["eval_distortion"] == 0 and path[-1]["anchor_distortion"] == 0
        for stage in range(1, 11):
            control(); t = stage/10
            a[chosen] = (1-t)*parent_a[chosen]
            target = f0-a[chosen]*fixed_hidden
            beta, resid, diag, reason = refit(H, target, beta0, a[chosen], parent_outnorm)
            if reason is not None: raise FloatingPointError(f"stage_{stage}_boundary:{reason}")
            a[keep] = beta[:-1]; bias = float(beta[-1])
            observe(stage, 0, t, "stage_boundary", False)
            for slot in range(1, 31):
                accepted = False
                if name != "frozen_ls":
                    q = time.perf_counter()
                    grad = hidden_gradient(X, H, resid, beta[:-1], va)
                    raw_gradnorm = float(np.linalg.norm(grad))
                    grad = grad/max(1., raw_gradnorm)
                    COST["gradient_seconds"] += time.perf_counter()-q
                    gradients.append(grad.copy())
                    old_obj = float(np.mean(resid*resid)/va)
                    for trial in range(8):
                        q = time.perf_counter(); step_size = .05/(2**trial)
                        candidate = W[:, keep]-step_size*grad
                        Hnew = np.tanh(X@candidate)
                        reason = None; new_obj = None; cdiag = None; radius = None
                        if not np.isfinite(candidate).all(): reason = "nonfinite_parameter"
                        else:
                            try:
                                Unew = normalized(Hnew)
                                radius = float(np.max(np.linalg.norm(Unew-U0, axis=0)))
                            except FloatingPointError:
                                reason = "near_zero_or_nonfinite_activation"
                        if reason is None and rho is not None and radius > rho+1e-10:
                            reason = "radius"
                        if reason is None:
                            cbeta, cresid, cdiag, reason = refit(Hnew, target, beta0, a[chosen], parent_outnorm)
                            new_obj = float(np.mean(cresid*cresid)/va)
                            if reason is None and new_obj > old_obj+1e-12:
                                reason = "objective_increase"
                        accepted = reason is None
                        elapsed = time.perf_counter()-q
                        COST["candidate_seconds"] += elapsed; COST["candidate_attempts"] += 1
                        attempts.append(dict(seed=seed, arm=name, stage=stage, slot=slot, trial=trial,
                            step_size=step_size, raw_gradient_norm=raw_gradnorm,
                            clipped_gradient_norm=float(np.linalg.norm(grad)), candidate_radius=radius,
                            old_anchor_objective=old_obj, candidate_anchor_objective=new_obj,
                            accepted=accepted, reason="accepted" if accepted else reason,
                            design_condition=None if cdiag is None else cdiag["design_condition"],
                            output_norm=None if cdiag is None else cdiag["output_norm"], seconds=elapsed))
                        if accepted:
                            W[:, keep] = candidate; H = Hnew; beta = cbeta; resid = cresid; diag = cdiag
                            a[keep] = beta[:-1]; bias = float(beta[-1]); accepted_count += 1
                            break
                else:
                    gradients.append(np.zeros((5, 7)))
                observe(stage, slot, t, "update_slot", accepted)
        # Actual deletion only now; verify the physically narrower model's predictions.
        narrow_W, narrow_a = W[:, keep].copy(), a[keep].copy()
        assert a[chosen] == 0
        narrow_error = float(np.max(np.abs(np.tanh(XE@narrow_W)@narrow_a+bias-(np.tanh(XE@W)@a+bias))))
        assert narrow_error < 1e-11
        observe(10, 31, 1., "deleted", False)
    except BaseException as exc:
        valid = False; failure = repr(exc)
        if isinstance(exc, (TimeoutError, KeyboardInterrupt, ControlStop)):
            raise
    finally:
        # Save actual parameters for every observation and all rejected candidate records.
        q = time.perf_counter()
        write_csv(arm_dir/"path.csv", path); write_csv(arm_dir/"attempts.csv", attempts)
        np.savez_compressed(arm_dir/"parameters.npz", W=np.asarray(states_W), a=np.asarray(states_a),
            bias=np.asarray(states_bias), clipped_slot_gradients=np.asarray(gradients),
            gram_raw_eigenvalues=np.asarray(gram_raw), gram_normalized_eigenvalues=np.asarray(gram_normalized),
            per_unit_chord=np.asarray(unit_chords), per_unit_cumulative_chord=np.asarray(unit_lengths),
            survivor_indices=keep, removed_index=np.array(chosen), parent_W=parent_W,
            parent_a=parent_a, parent_bias=np.array(parent_bias),
            final_narrow_W=W[:, keep], final_narrow_a=a[keep], final_bias=np.array(bias))
        storage_seconds = time.perf_counter()-q
    baseline_scaling_error = None
    if valid and name == "frozen_ls":
        baseline_scaling_error = max(abs(row[key]-row["t"]**2*path[-1][key])
            for row in path for key in ("anchor_distortion", "eval_distortion"))
        assert baseline_scaling_error < 1e-10
    if valid: assert len(path) == 312
    summary = dict(seed=seed, arm=name, rho=rho, valid=valid, failure=failure,
        observations=len(path), accepted_updates=accepted_count, candidate_attempts=len(attempts),
        rejected_attempts=sum(not r["accepted"] for r in attempts),
        radius_rejections=sum(r["reason"] == "radius" for r in attempts),
        objective_rejections=sum(r["reason"] == "objective_increase" for r in attempts),
        numeric_guard_rejections=sum(r["reason"] not in ("accepted", "radius", "objective_increase") for r in attempts),
        max_eval_distortion=max(row["eval_distortion"] for row in path),
        final_eval_distortion=path[-1]["eval_distortion"],
        max_anchor_distortion=max(row["anchor_distortion"] for row in path),
        final_anchor_distortion=path[-1]["anchor_distortion"],
        final_task_eval_mse=path[-1]["task_eval_mse"], max_radius=max(row["max_chord"] for row in path),
        cumulative_discrete_chord_length=path[-1]["total_discrete_chord_length"],
        maximum_output_amplification=max(row["output_amplification"] for row in path),
        max_design_condition=max(row["design_condition"] or 0 for row in path),
        minimum_gram_eigenvalue=min(row["gram_normalized_min"] for row in path),
        max_ls_orthogonality=max(row["ls_orthogonality"] or 0 for row in path),
        peak_resident_width=8, final_width=7 if valid else 8,
        frozen_t_squared_error=baseline_scaling_error,
        wall_seconds_including_storage=time.perf_counter()-start, storage_seconds=storage_seconds)
    save_json(arm_dir/"summary.json", summary)
    return summary


def saved_check(seed_dir, data):
    # Read saved data; no model fitting. Bounded checks of original/terminal states.
    errs = []
    for name, rho in ARMS:
        summary = json.loads((seed_dir/name/"summary.json").read_text())
        if not summary["valid"]: continue
        with np.load(seed_dir/name/"parameters.npz") as z:
            f0 = np.tanh(data["eval_x"]@z["W"][0])@z["a"][0]+z["bias"][0]
            assert np.array_equal(f0, data["eval_f0"])
            final = np.tanh(data["eval_x"]@z["final_narrow_W"])@z["final_narrow_a"]+z["final_bias"]
            error = abs(float(np.mean((final-data["eval_f0"])**2)/data["eval_f0"].var())-summary["final_eval_distortion"])
            assert error < 1e-11; errs.append(error)
            assert z["W"].shape[0] == 312
            if rho is not None: assert float(z["per_unit_chord"].max()) <= rho+1e-10
            j = int(z["removed_index"])
            assert np.array_equal(z["W"][:, :, j], np.broadcast_to(z["parent_W"][:, j], (312, 5)))
    return {"max_recomputed_final_distortion_error": max(errs, default=None)}


def aggregate():
    rows = [arm for seed in STATUS["seed_results"] for arm in seed["arms"]]
    write_csv(OUT/"arm_summary.csv", rows)
    paired = []
    for seed in STATUS["seed_results"]:
        by = {r["arm"]: r for r in seed["arms"]}
        b, main = by["frozen_ls"], by["rho020"]
        paired.append(dict(seed=seed["seed"], chosen_unit=seed["chosen_unit"],
            frozen_max=b["max_eval_distortion"], main_max=main["max_eval_distortion"],
            frozen_final=b["final_eval_distortion"], main_final=main["final_eval_distortion"],
            improves=main["max_eval_distortion"] < b["max_eval_distortion"],
            fractional_max_reduction=1-main["max_eval_distortion"]/b["max_eval_distortion"] if b["max_eval_distortion"] else None))
    write_csv(OUT/"paired.csv", paired)
    means = {}
    for name, _ in ARMS:
        group = [r for r in rows if r["arm"] == name]
        means[name] = {key: float(np.mean([r[key] for r in group])) for key in
                      ("max_eval_distortion", "final_eval_distortion", "max_anchor_distortion",
                       "final_anchor_distortion", "wall_seconds_including_storage")}
    baseline, main = means["frozen_ls"], means["rho020"]
    all_valid = len(rows) == 16 and all(r["valid"] for r in rows)
    trivial = all(row["frozen_max"] <= .001 for row in paired)
    mean_gate = baseline["max_eval_distortion"] > 0 and main["max_eval_distortion"] <= .8*baseline["max_eval_distortion"]
    wins = sum(row["improves"] for row in paired)
    endpoint_gate = main["final_eval_distortion"] <= baseline["final_eval_distortion"]
    retain = all_valid and not trivial and mean_gate and wins >= 3 and endpoint_gate
    return dict(means=means, all_16_arms_valid=all_valid, frozen_all_four_below_001=trivial,
                mean_max_at_least_20_percent_reduction=mean_gate, strict_improvement_count=wins,
                mean_endpoint_no_worse=endpoint_gate, retain_further_research_reason=retain,
                primary_mean_fractional_reduction=1-main["max_eval_distortion"]/baseline["max_eval_distortion"] if baseline["max_eval_distortion"] else None,
                decision="retain_for_coordinator_decision_stop_this_batch" if retain else "close_current_finite_step_mechanism",
                interpretation="Four development seeds; discrete finite-sample path, no continuous/population guarantee.")


def main():
    STATUS["control_at_start"] = control()
    OUT.mkdir(exist_ok=False)
    STATUS.update(source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  protocol_sha256=hashlib.sha256((HERE/"protocol.md").read_bytes()).hexdigest(),
                  environment=dict(python=sys.version, executable=sys.executable, platform=platform.platform(),
                    thread_limits={key: os.environ[key] for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")}))
    save_json(OUT/"results.json", STATUS)
    lock = (PIVOT/"TRAINING.lock").open("a+b")
    try: fcntl.flock(lock.fileno(), fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:
        STATUS["state"] = "lock_busy_no_numeric_work"; save_json(OUT/"results.json", STATUS)
        print("LOCK_BUSY", flush=True); return 75
    numeric_start = time.perf_counter(); signal.signal(signal.SIGALRM, timeout)
    signal.setitimer(signal.ITIMER_REAL, 29)
    global np
    try:
        import numpy as np
        STATUS["environment"]["numpy"] = np.__version__
        STATUS["state"] = "running"
        q = time.perf_counter(); STATUS["implementation_checks"] = invariant_checks()
        STATUS["implementation_check_seconds"] = time.perf_counter()-q
        for seed in SEEDS:
            control(); seed_dir = OUT/str(seed); seed_dir.mkdir()
            result = dict(seed=seed, arms=[])
            STATUS["seed_results"].append(result)
            q = time.perf_counter(); data = generate(seed); result["data_seconds"] = time.perf_counter()-q
            np.savez_compressed(seed_dir/"data_raw.npz", **data)
            q = time.perf_counter()
            try: W, a, bias, archive, history = parent(seed, data, seed_dir)
            finally: result["parent_training_seconds"] = time.perf_counter()-q
            for name in ("anchor", "eval"):
                data[name+"_f0"] = np.tanh(data[name+"_x"]@W)@a+bias
                if float(data[name+"_f0"].var()) <= 1e-10: raise FloatingPointError("Degenerate parent prediction variance")
            q = time.perf_counter(); chosen, scores = select_unit(W, a, bias, data)
            result.update(selection_seconds=time.perf_counter()-q, chosen_unit=chosen,
                parent_eval_task_mse=float(np.mean((data["eval_f0"]-data["eval_y"])**2)),
                parent_anchor_variance=float(data["anchor_f0"].var()), parent_eval_variance=float(data["eval_f0"].var()))
            np.savez_compressed(seed_dir/"data_parent.npz", **data, **archive)
            write_csv(seed_dir/"parent_training.csv", history); save_json(seed_dir/"selection.json", scores)
            for name, rho in ARMS:
                control()
                result["arms"].append(run_arm(seed, name, rho, W, a, bias, chosen, data, seed_dir))
                save_json(seed_dir/"result.json", result)
            q = time.perf_counter(); result["saved_parameter_check"] = saved_check(seed_dir, data)
            result["saved_parameter_check_seconds"] = time.perf_counter()-q
            save_json(seed_dir/"result.json", result); save_json(OUT/"results.json", STATUS)
            print(json.dumps({"seed": seed, "chosen": chosen,
                "arm_max_distortions": {r["arm"]: r["max_eval_distortion"] for r in result["arms"]}}, ensure_ascii=False), flush=True)
        q = time.perf_counter(); STATUS["decision"] = aggregate(); STATUS["aggregation_seconds"] = time.perf_counter()-q
        STATUS["state"] = "completed"
    except BaseException as exc:
        STATUS["state"] = "failed_or_interrupted"
        STATUS["failures"].append(dict(exception=repr(exc), traceback=traceback.format_exc()))
        raise
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        STATUS["numeric_seconds"] = time.perf_counter()-numeric_start
        fcntl.flock(lock.fileno(), fcntl.LOCK_UN); lock.close()
        STATUS["cost_counters"] = COST
        STATUS["process_wall_before_final_json"] = time.perf_counter()-START
        STATUS["process_cpu_before_final_json"] = time.process_time()-CPU_START
        STATUS["peak_rss_native"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        STATUS["peak_rss_unit"] = "bytes" if sys.platform == "darwin" else "KiB"
        STATUS["output_bytes_before_final_json"] = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
        save_json(OUT/"results.json", STATUS)
        print(json.dumps({k: STATUS.get(k) for k in ("state", "numeric_seconds", "process_wall_before_final_json", "output_bytes_before_final_json")}), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
