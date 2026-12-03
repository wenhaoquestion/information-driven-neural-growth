#!/usr/bin/env python3
"""Read-only aggregation/figure of completed L1 fits; no model training."""
import os
import sys
sys.dont_write_bytecode = True
from pathlib import Path
HERE = Path(__file__).resolve().parent
os.environ["MPLCONFIGDIR"] = str(HERE / ".mplconfig")
os.environ["XDG_CACHE_HOME"] = str(HERE / ".cache")
import run as experiment
import csv
import fcntl
import json
import time
np = experiment.np


def main():
    experiment.controls()
    if (HERE / "analysis_summary.json").exists():
        raise RuntimeError("refusing_to_overwrite_analysis")
    with (HERE.parent / "TRAINING.lock").open("a+") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("training_lock_busy_no_analysis")
            return 2
        start, cpu0 = time.perf_counter(), time.process_time()
        try:
            metas = [json.loads((HERE / mode / "metadata.json").read_text()) for mode in ("smoke", "evaluation")]
            assert all(m["status"] == "complete" for m in metas)
            assert metas[0]["source_sha256"] == metas[1]["source_sha256"]
            assert metas[0]["protocol_sha256"] == metas[1]["protocol_sha256"]
            prior_cost = sum(m["numerical_wall_seconds"] for m in metas)
            guard = experiment.Guard(300 - prior_cost)
            summary = json.loads((HERE / "evaluation/summary.json").read_text())
            with (HERE / "evaluation/block_risk_curves.csv").open() as f:
                curves = list(csv.DictReader(f))
            means = []
            for age in (0, 1, 64):
                for arm in ("aged-state", "aged-reset", "fresh", "aged-zerohead", "fresh-zerohead"):
                    for step in (0, 50, 200, 400):
                        rows = [r for r in curves if int(r["age"]) == age and r["arm"] == arm and int(r["step"]) == step]
                        assert len(rows) == 4
                        means.append({"age": age, "arm": arm, "step": step,
                                      **{metric: float(np.mean([float(r[metric]) for r in rows])) for metric in ("normalized_train_mse", "normalized_eval_mse", "train_mse", "eval_mse")}})
            all_blocks, all_fits = [], []
            for mode in ("smoke", "evaluation"):
                all_blocks += json.loads((HERE / mode / "blocks.json").read_text())
                all_fits += json.loads((HERE / mode / "fits.json").read_text())
            costs = {"training_and_initial_aggregation_wall_seconds": prior_cost,
                     "training_and_initial_aggregation_cpu_seconds": sum(m["numerical_cpu_seconds"] for m in metas),
                     "historical_training_wall_seconds": sum(b["history_wall_seconds"] for b in all_blocks),
                     "data_generation_wall_seconds": sum(b["data_generation_wall_seconds"] for b in all_blocks),
                     "probe_wall_seconds_including_diagnostics": sum(f["wall_seconds"] for f in all_fits),
                     "probe_diagnostic_wall_seconds": sum(f["diagnostic_wall_seconds"] for f in all_fits),
                     "serialization_wall_seconds": sum(m["serialization_wall_seconds"] for m in metas),
                     "physical_history_tasks": sum(m["historical_tasks_completed"] for m in metas),
                     "history_updates": sum(b["history_updates"] for b in all_blocks),
                     "physical_probe_fits": len(all_fits), "probe_updates": sum(f["updates"] for f in all_fits),
                     "cached_cross_age_reuses": sum(b["cached_age_references_reused"] for b in all_blocks)}
            assert costs["history_updates"] == 64000 and costs["probe_updates"] == 44000
            assert costs["physical_probe_fits"] == 110 and costs["cached_cross_age_reuses"] == 40
            m = summary["means"]
            effects = {"age64_reset_relative_excess_vs_fresh": m["aged_reset_64"] / m["fresh"] - 1,
                       "age64_zerohead_relative_excess_vs_fresh_zerohead": m["aged_zerohead_64"] / m["fresh_zerohead"] - 1,
                       "fresh_fractional_improvement_ratio_of_means": 1 - m["fresh"] / m["fresh_start"],
                       "age64_state_minus_reset_eval": m["aged_state_64"] - m["aged_reset_64"],
                       "age1_reset_minus_fresh_eval": m["aged_reset_1"] - m["fresh"]}
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            fig, axes = plt.subplots(2, 2, figsize=(11.5, 7.5), constrained_layout=True)
            metric_names = ("fresh", "aged_reset_1", "aged_reset_64", "aged_state_64")
            positions = range(4)
            for block in summary["block_metrics"]:
                axes[0, 0].plot(positions, [block[k] for k in metric_names], color="#9ca3ad", marker="o", ms=4, alpha=.65)
            axes[0, 0].plot(positions, [m[k] for k in metric_names], color="#1262a0", marker="D", lw=2, label="Mean of 4 blocks")
            axes[0, 0].set(xticks=list(positions), xticklabels=["Fresh", "Reset age 1", "Reset age 64", "State age 64"],
                           ylabel="Normalized evaluation MSE at 400", title="No consistent late-history learning deficit")
            axes[0, 0].legend(frameon=False, fontsize=8)
            deltas = ("late_reset_minus_fresh", "late_minus_early_reset", "late_zerohead_minus_fresh_zerohead")
            thresholds = (.01, .005, .01)
            for j, key in enumerate(deltas):
                axes[0, 1].scatter([j] * 4, [b[key] for b in summary["block_metrics"]], color="#007f70", s=35)
                axes[0, 1].plot([j - .16, j + .16], [m[key]] * 2, color="#007f70", lw=3)
                axes[0, 1].plot([j - .22, j + .22], [thresholds[j]] * 2, color="#c77910", ls="--", lw=2)
            axes[0, 1].axhline(0, color="#777", lw=.8)
            axes[0, 1].set(xticks=[0, 1, 2], xticklabels=["Reset64 - fresh", "Reset64 - reset1", "Zero64 - zero fresh"],
                           ylabel="Block-paired normalized risk difference", title="Dots: blocks; orange: absolute gate thresholds")
            def plot_curve(ax, arms, colors, title):
                for arm, color in zip(arms, colors):
                    rows = sorted([r for r in means if r["age"] == 64 and r["arm"] == arm], key=lambda r: r["step"])
                    ax.plot([r["step"] for r in rows], [r["normalized_eval_mse"] for r in rows], color=color, marker="o", label=arm)
                    ax.plot([r["step"] for r in rows], [r["normalized_train_mse"] for r in rows], color=color, ls="--", alpha=.65)
                ax.set(yscale="log", xlabel="Probe updates", ylabel="Mean block-normalized MSE", title=title, xticks=[0, 50, 200, 400])
                ax.legend(frameon=False, fontsize=8)
            plot_curve(axes[1, 0], ("fresh", "aged-reset", "aged-state"), ("#727980", "#1262a0", "#c77910"), "Normal readout: evaluation solid, training dashed")
            plot_curve(axes[1, 1], ("fresh-zerohead", "aged-zerohead"), ("#727980", "#007f70"), "Common zero readout: little remaining mean difference")
            for ax in axes.flat:
                ax.spines[["top", "right"]].set_visible(False)
                ax.grid(alpha=.15)
                ax.tick_params(axis="x", labelsize=8)
            fig.suptitle("L1 precondition: the frozen long-history degradation gates did not pass\n4 evaluation seed blocks, 2 paired probes each; smoke excluded; no structural algorithm", fontsize=13)
            fig.savefig(HERE / "result.png", dpi=160)
            fig.savefig(HERE / "result.svg")
            plt.close(fig)
            guard.check()
            costs["analysis_and_plot_wall_seconds"] = time.perf_counter() - start
            costs["analysis_and_plot_cpu_seconds"] = time.process_time() - cpu0
            costs["all_numerical_wall_seconds"] = prior_cost + costs["analysis_and_plot_wall_seconds"]
            costs["all_numerical_cpu_seconds"] = costs["training_and_initial_aggregation_cpu_seconds"] + costs["analysis_and_plot_cpu_seconds"]
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)
    experiment.write_csv(HERE / "mean_risk_curves.csv", means)
    (HERE / "analysis_summary.json").write_text(json.dumps({"costs": costs, "effects": effects, "all_gates_pass": summary["all_gates_pass"], "decision": summary["decision"]}, indent=2) + "\n")
    print(json.dumps({"costs": costs, "effects": effects}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
