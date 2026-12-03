#!/usr/bin/env python3
"""Verify saved states and make a descriptive figure; no training or model selection."""
import os
for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
            "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[key] = "1"
os.environ["MPLCONFIGDIR"] = "/tmp/pivot09_b_mplconfig"
import fcntl
import json
import time
from pathlib import Path
import numpy as np
import run

HERE = Path(__file__).resolve().parent
OUT = HERE / "pilot_v1"
run.check_control()
report = json.loads((OUT/"results.json").read_text())
lock = open(HERE.parent/"TRAINING.lock", "a+")
try:
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
except BlockingIOError:
    print("Analysis skipped: lock busy; no numerical work performed.")
    raise SystemExit(75)
start = time.perf_counter()
analysis = {"source_results_sha256": run.digest(OUT/"results.json"),
            "checks": [], "costs": {}, "instant_damage": []}
try:
    for seed in report["seeds"]:
        run.check_control()
        z = np.load(OUT/f"{seed['seed']}_raw.npz")
        checkpoint = {k: z[f"checkpoint__p__{k}"] for k in ("w", "b", "a", "c")}
        j = seed["selected_unit"]
        pred, h = run.forward(checkpoint, z["x_eval"])
        removed = h[:, j]*checkpoint["a"][j]
        damage_identity = float(np.mean((z["y_eval"]-pred)*removed)+.5*np.mean(removed**2))
        analysis["instant_damage"].append(dict(seed=seed["seed"], value=damage_identity))
        for arm in run.ARMS:
            action = {k: z[f"{arm}__action__p__{k}"] for k in checkpoint}
            final = {k: z[f"{arm}__final__p__{k}"] for k in checkpoint}
            rows = [r for r in report["rows"] if r["seed"] == seed["seed"] and r["arm"] == arm]
            for step, p in ((0, action), (400, final)):
                original = next(r["eval_loss"] for r in rows if r["step"] == step)
                assert abs(run.loss(p, z["x_eval"], z["y_eval"])-original) < 1e-14
            if "replacement" in arm:
                assert abs(rows[0]["delta_from_checkpoint"]-damage_identity) < 1e-14
            for group in ("m", "v", "age"):
                for k in checkpoint:
                    expected = z[f"checkpoint__{group}__{k}"].copy()
                    if arm == "optimizer_all_reset":
                        expected[...] = 0
                    elif arm != "continue":
                        if k == "w":
                            expected[:, j] = 0
                        elif k in ("a", "b"):
                            expected[j] = 0
                    assert np.array_equal(expected, z[f"{arm}__action__{group}__{k}"])
        analysis["checks"].append(dict(seed=seed["seed"], action_and_final_risks="pass",
                                     state_reset_scope="pass", damage_identity="pass"))
    for arm in run.ARMS:
        costs = [s["arms"][arm] for s in report["seeds"]]
        analysis["costs"][arm] = {field: float(np.mean([c[field] for c in costs]))
            for field in ("action_seconds", "charged_selection_seconds", "fit_seconds", "eval_seconds")}
        analysis["costs"][arm]["mean_warmup_plus_action_selection_recovery_seconds"] = float(np.mean([
            s["warmup_seconds"]+s["arms"][arm]["action_seconds"]+
            s["arms"][arm]["charged_selection_seconds"]+s["arms"][arm]["fit_seconds"]
            for s in report["seeds"]]))
    analysis["actual_warmup_seconds"] = sum(s["warmup_seconds"] for s in report["seeds"])
    analysis["actual_recovery_seconds"] = sum(s["arms"][a]["fit_seconds"] for s in report["seeds"] for a in run.ARMS)
    analysis["actual_action_seconds"] = sum(s["arms"][a]["action_seconds"] for s in report["seeds"] for a in run.ARMS)
    analysis["actual_selection_seconds"] = sum(s["selection_seconds"] for s in report["seeds"])
    analysis["numeric_analysis_seconds"] = time.perf_counter()-start
finally:
    fcntl.flock(lock, fcntl.LOCK_UN)
    lock.close()

# Plotting is output rendering; computation above already produced all summaries.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
tick = time.perf_counter()
names = {"continue":"Continue", "optimizer_local_reset":"Local Adam reset",
         "random_replacement":"Random replacement", "residual_replacement":"Residual replacement",
         "optimizer_all_reset":"Full Adam reset"}
colors = ["#7f8792", "#b29032", "#5386bf", "#aa508a", "#299974"]
fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.5), layout="constrained")
steps = report["config"]["eval_steps"]
for arm, color in zip(run.ARMS, colors):
    values = [report["summary"][str(s)][arm]["mean"]*1e3 for s in steps]
    axes[0].plot(steps, values, marker="o", ms=4, lw=1.8, color=color, label=names[arm])
axes[0].axvline(100, color="#cccccc", lw=.8, ls="--")
axes[0].set(xlabel="Recovery updates", ylabel="Mean held-out half MSE (× 10⁻³)",
            title="Same width, same minibatches, same updates")
axes[0].legend(fontsize=8, frameon=False)
contrasts = ["continue", "optimizer_local_reset", "random_replacement", "optimizer_all_reset"]
for i, arm in enumerate(contrasts):
    stats = report["summary"]["100"][f"residual_minus_{arm}"]
    axes[1].scatter([i+(-.12+.048*j) for j in range(6)],
                    [v*1e3 for v in stats["values"]], color=colors[3], s=24, alpha=.8)
    axes[1].scatter(i, stats["mean"]*1e3, color="black", marker="_", s=180, zorder=3)
axes[1].axhline(0, color="#555555", lw=.8)
axes[1].set_xticks(range(4), ["Continue", "Local reset", "Random", "Full reset"], rotation=18)
axes[1].set(ylabel="Residual minus comparator loss (× 10⁻³)",
            title="Primary endpoint: 100 updates\nDots = paired seeds; bar = mean; lower favors residual")
for ax in axes:
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=.15)
fig.suptitle("B replacement pilot · 6 development seeds · stationary tanh teacher–student", fontsize=12)
fig.savefig(OUT/"pilot_summary.png", dpi=180)
plt.close(fig)
analysis["plot_render_seconds"] = time.perf_counter()-tick
analysis["status"] = "verified"
(OUT/"analysis.json").write_text(json.dumps(analysis, indent=2))
print(json.dumps(analysis, indent=2))
