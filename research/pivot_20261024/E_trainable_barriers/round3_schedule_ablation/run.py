#!/usr/bin/env python3
"""E3: four new immediate-delete arms, immutable E2 reference data/code."""
import os
for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[key] = "1"
import sys
sys.dont_write_bytecode = True
import csv
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import resource
import signal
import time
import traceback

HERE = Path(__file__).resolve().parent
E2 = HERE.parent/"round2_continuation_compression"
PIVOT = HERE.parents[1]
OUT = HERE/"output"
os.environ["MPLCONFIGDIR"] = str(HERE/"mpl_cache")
SEEDS = [2609245101, 2609245102, 2609245103, 2609245104]
E2_SHA = "c119a2bf8a6705e00a359d058946e2b31dd8c392294fe2a3a1007b82c05820eb"
P2_SHA = "d5ee64b64e4f5ddb2fba32a783ce3251242ea3ea9617bb7c0ded283e16ee581a"
START = time.perf_counter(); CPU_START = time.process_time()
STATUS = dict(task_id="P09-E3-SCHEDULE-ABLATION", state="created", seeds=SEEDS,
    new_runs=0, seed_results=[], failures=[], source_inputs={},
    command=".venv/bin/python research/pivot_20261024/E_trainable_barriers/round3_schedule_ablation/run.py")
COST = dict(observations=0, observation_seconds=0., candidate_attempts=0,
            candidate_seconds=0., gradient_seconds=0.)


def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def save_json(path, value):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)+"\n")
    temp.replace(path)


def csv_out(path, rows):
    if not rows: return
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def read_csv(path):
    with path.open(newline="") as f: return list(csv.DictReader(f))


def timeout(sig, frame): raise TimeoutError("E3 28-second compute interruption trigger")


def track(path):
    STATUS["source_inputs"][str(path.relative_to(E2))] = digest(path)


def load_e2():
    assert digest(E2/"run.py") == E2_SHA
    assert digest(E2/"protocol.md") == P2_SHA
    spec = importlib.util.spec_from_file_location("immutable_e2", E2/"run.py")
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    module.np = np
    return module


def seed_run(seed):
    start = time.perf_counter(); directory = OUT/str(seed); directory.mkdir()
    source = E2/"output"/str(seed)
    files = [source/"data_parent.npz", source/"result.json", source/"frozen_ls/summary.json",
             source/"rho020/summary.json", source/"rho020/path.csv", source/"rho020/parameters.npz",
             source/"rho020/attempts.csv"]
    for p in files: track(p)
    with np.load(source/"data_parent.npz") as z: data = {key: z[key].copy() for key in z.files}
    old_result = json.loads((source/"result.json").read_text())
    old_main = json.loads((source/"rho020/summary.json").read_text())
    old_frozen = json.loads((source/"frozen_ls/summary.json").read_text())
    old_rows = read_csv(source/"rho020/path.csv")
    j = old_result["chosen_unit"]
    keep = np.array([i for i in range(8) if i != j])
    X, XE = data["anchor_x"], data["eval_x"]
    f0, f0e = data["anchor_f0"], data["eval_f0"]
    va, ve = float(f0.var()), float(f0e.var())
    pW, pa = data["parent_W"], data["parent_a"]
    pb = float(data["parent_bias"][0])
    assert va > 1e-10 and ve > 1e-10
    assert np.max(np.abs(np.tanh(XE@pW)@pa+pb-f0e)) < 1e-12
    # Physically narrow before any LS or hidden update. Parent reference remains immutable.
    W, a, bias = pW[:, keep].copy(), pa[keep].copy(), pb
    assert W.shape == (5, 7) and len(a) == 7
    U0 = e2.normalized(np.tanh(X@pW)[:, keep])
    beta0 = np.r_[pa[keep], pb]
    full_parent_norm = float(np.sqrt(pa@pa+pb*pb))
    pre = np.tanh(X@W)@a+bias; pree = np.tanh(XE@W)@a+bias
    injury = dict(seed=seed, removed_unit=j, width_before=8, width_after=7,
        anchor_distortion=float(np.mean((pre-f0)**2)/va),
        eval_distortion=float(np.mean((pree-f0e)**2)/ve),
        task_eval_mse=float(np.mean((pree-data["eval_y"])**2)),
        deletion_identity_max_error=float(np.max(np.abs(pree-(f0e-np.tanh(XE@pW)[:, j]*pa[j])))))
    assert injury["deletion_identity_max_error"] < 1e-11
    save_json(directory/"pre_ls_injury.json", injury)
    np.savez_compressed(directory/"initial_narrow.npz", W=W, a=a, bias=np.array(bias),
                        survivor_indices=keep, parent_reference=U0)
    path, attempts, Ws, aa, bb, grads, grams, raw_grams, chords_all, lengths_all = ([] for _ in range(10))
    Uprev = U0.copy(); lengths = np.zeros(7)
    H = np.tanh(X@W)
    ls_start = e2.COST["ls_calls"]
    beta = None; diag = None

    def observe(slot, accepted):
        nonlocal Uprev, lengths
        q = time.perf_counter()
        U = e2.normalized(H); chords = np.linalg.norm(U-U0, axis=0)
        lengths += np.linalg.norm(U-Uprev, axis=0); Uprev = U.copy()
        pred, prede = H@a+bias, np.tanh(XE@W)@a+bias
        ev = np.linalg.eigvalsh(U.T@U); raw_ev = np.linalg.eigvalsh(H.T@H/len(H))
        row = dict(seed=seed, arm="immediate_rho020", global_slot=slot,
            reduction_fraction=1., resident_width=7, accepted=accepted,
            anchor_distortion=float(np.mean((pred-f0)**2)/va),
            eval_distortion=float(np.mean((prede-f0e)**2)/ve),
            task_eval_mse=float(np.mean((prede-data["eval_y"])**2)),
            max_chord=float(chords.max()), cumulative_chord_length=float(lengths.sum()),
            output_norm=diag["output_norm"], output_amplification=diag["output_norm"]/max(full_parent_norm, 1e-6),
            design_rank=diag["rank"], design_condition=diag["design_condition"],
            design_smin=diag["design_smin"], design_smax=diag["design_smax"],
            ls_orthogonality=diag["ls_orthogonality"], activation_rms_min=diag["activation_rms_min"],
            gram_normalized_min=float(ev[0]), gram_normalized_max=float(ev[-1]),
            gram_raw_min=float(raw_ev[0]), gram_raw_max=float(raw_ev[-1]))
        assert row["max_chord"] <= .20+1e-10 and W.shape[1] == 7
        path.append(row); Ws.append(W.copy()); aa.append(a.copy()); bb.append(bias)
        grams.append(ev); raw_grams.append(raw_ev); chords_all.append(chords); lengths_all.append(lengths.copy())
        COST["observations"] += 1; COST["observation_seconds"] += time.perf_counter()-q

    try:
        beta, resid, diag, reason = e2.refit(H, f0, beta0, 0., full_parent_norm)
        if reason: raise FloatingPointError("Initial LS: "+reason)
        a, bias = beta[:-1].copy(), float(beta[-1]); observe(0, False)
        slot0_error = max(abs(path[0][key]-old_frozen["final_"+key]) for key in ("anchor_distortion", "eval_distortion"))
        assert slot0_error < 1e-10
        for slot in range(1, 301):
            if (slot-1) % 30 == 0: e2.control()
            q = time.perf_counter()
            grad = e2.hidden_gradient(X, H, resid, beta[:-1], va)
            norm = float(np.linalg.norm(grad)); grad /= max(1., norm); grads.append(grad.copy())
            COST["gradient_seconds"] += time.perf_counter()-q
            current_obj = float(np.mean(resid*resid)/va)
            accepted = False
            for trial in range(8):
                q = time.perf_counter(); rate = .05/(2**trial)
                candidate = W-rate*grad; Hnew = np.tanh(X@candidate)
                reason = None; radius = None; new_obj = None; candidate_diag = None
                if not np.isfinite(candidate).all(): reason = "nonfinite_parameter"
                else:
                    try: radius = float(np.max(np.linalg.norm(e2.normalized(Hnew)-U0, axis=0)))
                    except FloatingPointError: reason = "near_zero_or_nonfinite_activation"
                if reason is None and radius > .20+1e-10: reason = "radius"
                if reason is None:
                    new_beta, new_resid, candidate_diag, reason = e2.refit(Hnew, f0, beta0, 0., full_parent_norm)
                    new_obj = float(np.mean(new_resid*new_resid)/va)
                    if reason is None and new_obj > current_obj+1e-12: reason = "objective_increase"
                accepted = reason is None
                seconds = time.perf_counter()-q
                COST["candidate_attempts"] += 1; COST["candidate_seconds"] += seconds
                attempts.append(dict(seed=seed, slot=slot, trial=trial, step_size=rate,
                    raw_gradient_norm=norm, clipped_gradient_norm=float(np.linalg.norm(grad)),
                    candidate_radius=radius, old_anchor_objective=current_obj, candidate_anchor_objective=new_obj,
                    accepted=accepted, reason="accepted" if accepted else reason,
                    design_condition=None if candidate_diag is None else candidate_diag["design_condition"],
                    output_norm=None if candidate_diag is None else candidate_diag["output_norm"], seconds=seconds))
                if accepted:
                    W = candidate; H = Hnew; beta = new_beta; resid = new_resid; diag = candidate_diag
                    a = beta[:-1].copy(); bias = float(beta[-1]); break
            observe(slot, accepted)
        assert len(path) == 301
    finally:
        csv_out(directory/"path.csv", path); csv_out(directory/"attempts.csv", attempts)
        np.savez_compressed(directory/"parameters.npz", W=np.asarray(Ws), a=np.asarray(aa), bias=np.asarray(bb),
            clipped_slot_gradients=np.asarray(grads), gram_eigenvalues=np.asarray(grams),
            raw_gram_eigenvalues=np.asarray(raw_grams), per_unit_chords=np.asarray(chords_all),
            per_unit_cumulative_lengths=np.asarray(lengths_all), survivor_indices=keep, parent_reference=U0)
    # Saved-state interface check, not an additional fit.
    with np.load(directory/"parameters.npz") as z:
        check_errors = []
        for slot in (0, 300):
            output = np.tanh(XE@z["W"][slot])@z["a"][slot]+z["bias"][slot]
            check_errors.append(abs(float(np.mean((output-f0e)**2)/ve)-path[slot]["eval_distortion"]))
        assert max(check_errors) < 1e-11 and z["W"].shape == (301, 5, 7)
        assert float(z["per_unit_chords"].max()) <= .20+1e-10
    assert max(float(row["eval_distortion"]) for row in old_rows) == old_main["max_eval_distortion"]
    common, full = [], []
    for index, row in enumerate(old_rows):
        event = row["event"]; stage, slot = int(row["stage"]), int(row["slot"])
        global_slot = 0 if event == "parent" else 300 if event == "deleted" else 30*(stage-1)+slot
        item = dict(seed=seed, arm="gradual_rho020", event_order=index, global_slot=global_slot,
                    event=event, reduction_fraction=float(row["t"]), resident_width=int(row["resident_width"]),
                    eval_distortion=float(row["eval_distortion"]), anchor_distortion=float(row["anchor_distortion"]))
        full.append(item)
        if event == "parent" or (event == "update_slot" and global_slot < 300) or event == "deleted":
            common.append(item)
    assert len(common) == 301 and [r["global_slot"] for r in common] == list(range(301))
    for row in path:
        item = dict(seed=seed, arm="immediate_rho020", event_order=row["global_slot"], global_slot=row["global_slot"],
            event="post_ls" if row["global_slot"] == 0 else "update_slot", reduction_fraction=1., resident_width=7,
            eval_distortion=row["eval_distortion"], anchor_distortion=row["anchor_distortion"])
        common.append(item); full.append(item)
    csv_out(directory/"common_slot_curves.csv", common); csv_out(directory/"full_event_curves.csv", full)
    summary = dict(seed=seed, chosen_unit=j, valid=True, observations=301, final_width=7,
        active_recovery_peak_width=7, parent_start_width=8,
        pre_ls_injury=injury, slot0_equivalence_error=slot0_error,
        max_saved_recompute_error=max(check_errors),
        gradual_final=old_main["final_eval_distortion"], immediate_final=path[-1]["eval_distortion"],
        gradual_max_all_events=old_main["max_eval_distortion"], immediate_max_post_ls=max(r["eval_distortion"] for r in path),
        immediate_max_including_pre_ls=max(injury["eval_distortion"], max(r["eval_distortion"] for r in path)),
        immediate_final_anchor=path[-1]["anchor_distortion"], gradual_final_anchor=old_main["final_anchor_distortion"],
        immediate_final_task_mse=path[-1]["task_eval_mse"], gradual_final_task_mse=old_main["final_task_eval_mse"],
        gradual_strict_win=old_main["final_eval_distortion"] < path[-1]["eval_distortion"],
        new_ls_calls=e2.COST["ls_calls"]-ls_start, candidate_attempts=len(attempts),
        accepted_updates=sum(row["accepted"] for row in path), rejected_attempts=sum(not r["accepted"] for r in attempts),
        radius_rejections=sum(r["reason"] == "radius" for r in attempts),
        non_radius_rejections=sum(r["reason"] not in ("accepted", "radius") for r in attempts),
        max_radius=max(r["max_chord"] for r in path), cumulative_chord_length=path[-1]["cumulative_chord_length"],
        max_output_amplification=max(r["output_amplification"] for r in path),
        max_design_condition=max(r["design_condition"] for r in path),
        min_gram_eigenvalue=min(r["gram_normalized_min"] for r in path),
        max_ls_orthogonality=max(r["ls_orthogonality"] for r in path),
        historical_gradual_candidate_attempts=old_main["candidate_attempts"],
        historical_gradual_accepted_updates=old_main["accepted_updates"],
        historical_gradual_ls_calls=10+sum(r["candidate_anchor_objective"] != "" for r in read_csv(source/"rho020/attempts.csv")),
        wall_seconds_including_storage=time.perf_counter()-start)
    save_json(directory/"summary.json", summary)
    return summary, common, full


def make_plot(full):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                         "axes.spines.right": False, "svg.fonttype": "none"})
    fig, axes = plt.subplots(2, 2, figsize=(11, 8.5), sharex=True, sharey=True)
    ymax = max(r["eval_distortion"] for r in full)*1.08
    colors = {"gradual_rho020": "#B66A16", "immediate_rho020": "#245A81"}
    for ax, seed in zip(axes.flat, SEEDS):
        for arm, label, style in (("gradual_rho020", "Gradual (historical E2)", "-"),
                                  ("immediate_rho020", "Immediate deletion (new)", "--")):
            rows = [r for r in full if r["seed"] == seed and r["arm"] == arm]
            ax.plot([r["global_slot"] for r in rows], [r["eval_distortion"] for r in rows],
                    color=colors[arm], linestyle=style, linewidth=1.7, label=label)
        ax.set_title(f"Development seed {seed}", loc="left", fontsize=11)
        ax.set_xlim(0, 300); ax.set_ylim(0, ymax); ax.grid(axis="y", color="#DFE3E6", linewidth=.6)
        ax.set_xticks([0, 60, 120, 180, 240, 300])
    for ax in axes[:, 0]: ax.set_ylabel("Evaluation MSE / parent prediction variance")
    for ax in axes[-1]: ax.set_xlabel("Hidden-update slots completed")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(.5, .936), ncol=2, frameon=False)
    fig.suptitle("Schedule ablation on four previously exposed parent networks", x=.08, ha="left", y=.98, fontsize=14)
    fig.text(.08, .055, "Gradual: removal fraction 0.1 to 1 by stage; width 8 until final deletion.\n"
             "Immediate: removal fraction 1 and width 7 throughout. Stage-boundary jumps are retained.\n"
             "Pre-LS deletion injury is reported separately. Equal update opportunities are not equal compute.", fontsize=9, va="bottom")
    fig.subplots_adjust(left=.08, right=.985, bottom=.17, top=.86, wspace=.16, hspace=.28)
    fig.savefig(OUT/"schedule_curves.png", dpi=170)
    fig.savefig(OUT/"schedule_curves.svg")
    plt.close(fig)


def main():
    global np, e2
    OUT.mkdir(exist_ok=False)
    STATUS.update(source_sha256=digest(Path(__file__)), protocol_sha256=digest(HERE/"protocol.md"),
        environment=dict(python=sys.version, executable=sys.executable, platform=platform.platform(),
            thread_limits={k: os.environ[k] for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")}))
    save_json(OUT/"results.json", STATUS)
    lock = (PIVOT/"TRAINING.lock").open("a+b")
    try: fcntl.flock(lock.fileno(), fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:
        STATUS["state"] = "lock_busy_no_compute"; save_json(OUT/"results.json", STATUS); return 75
    start = time.perf_counter(); signal.signal(signal.SIGALRM, timeout); signal.setitimer(signal.ITIMER_REAL, 28)
    try:
        import numpy as np
        e2 = load_e2(); STATUS["control_at_start"] = e2.control()
        STATUS["environment"]["numpy"] = np.__version__
        for name in ("run.py", "protocol.md", "output/results.json"): track(E2/name)
        STATUS["state"] = "running"; common, full = [], []
        for seed in SEEDS:
            e2.control(); result, c, f = seed_run(seed)
            STATUS["seed_results"].append(result); STATUS["new_runs"] += 1
            common.extend(c); full.extend(f); save_json(OUT/"results.json", STATUS)
            print(json.dumps({k: result[k] for k in ("seed", "gradual_final", "immediate_final", "gradual_strict_win")}), flush=True)
        csv_out(OUT/"common_slot_curves.csv", common); csv_out(OUT/"full_event_curves.csv", full)
        paired = [{k:r[k] for k in ("seed", "chosen_unit", "gradual_final", "immediate_final", "gradual_strict_win",
                  "gradual_max_all_events", "immediate_max_post_ls", "candidate_attempts", "new_ls_calls")}
                  for r in STATUS["seed_results"]]
        csv_out(OUT/"paired.csv", paired)
        g = float(np.mean([r["gradual_final"] for r in paired])); i = float(np.mean([r["immediate_final"] for r in paired]))
        wins = sum(r["gradual_strict_win"] for r in paired)
        mean_gate = i > 0 and g <= .90*i
        STATUS["decision"] = dict(gradual_mean_final=g, immediate_mean_final=i,
            gradual_relative_improvement=1-g/i if i > 0 else None, mean_10pct_gate=mean_gate,
            gradual_strict_wins=wins, wins_3of4_gate=wins >= 3,
            continue_gradual_endpoint_advantage=bool(mean_gate and wins >= 3),
            decision="retain_schedule_endpoint_hypothesis" if mean_gate and wins >= 3 else "stop_gradual_endpoint_advantage_claim")
        q = time.perf_counter(); make_plot(full); STATUS["plot_seconds"] = time.perf_counter()-q
        STATUS["source_hashes_unchanged"] = all(digest(E2/name) == sha for name,sha in STATUS["source_inputs"].items())
        assert STATUS["source_hashes_unchanged"]
        STATUS["state"] = "completed"
    except BaseException as exc:
        STATUS["state"] = "failed_or_interrupted"; STATUS["failures"].append(dict(error=repr(exc), traceback=traceback.format_exc()))
        raise
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        STATUS["numeric_seconds"] = time.perf_counter()-start
        fcntl.flock(lock.fileno(), fcntl.LOCK_UN); lock.close()
        STATUS["cost"] = COST
        if "e2" in globals(): STATUS["ls_cost"] = {k:e2.COST[k] for k in ("ls_calls", "ls_seconds")}
        STATUS["process_wall_before_final_json"] = time.perf_counter()-START
        STATUS["process_cpu_before_final_json"] = time.process_time()-CPU_START
        STATUS["peak_rss_native"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        STATUS["peak_rss_unit"] = "bytes" if sys.platform == "darwin" else "KiB"
        STATUS["output_bytes_before_final_json"] = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
        save_json(OUT/"results.json", STATUS)
        print(json.dumps({k:STATUS.get(k) for k in ("state", "new_runs", "numeric_seconds", "output_bytes_before_final_json")}), flush=True)
    return 0


if __name__ == "__main__": sys.exit(main())
