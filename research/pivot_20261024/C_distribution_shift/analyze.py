#!/usr/bin/env python3
"""Aggregate the fixed four-seed development pilot without fitting or tuning."""
import os
os.environ["MPLCONFIGDIR"] = "/private/tmp/c_pivot09_matplotlib"
import csv
import fcntl
import json
import time
from pathlib import Path

import run as experiment  # Sets all BLAS thread limits before importing numpy.
import numpy as np

HERE = Path(__file__).resolve().parent
RUNS = [HERE / "pilot_seed0", HERE / "pilot_seed123"]


def main():
    experiment.controls()
    with (HERE.parent / "TRAINING.lock").open("a+") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("training_lock_busy_no_analysis")
            return 2
        start, cpu_start = time.perf_counter(), time.process_time()
        try:
            records = [r for p in RUNS for r in json.loads((p / "results.json").read_text())]
            metadata = [json.loads((p / "metadata.json").read_text()) for p in RUNS]
            actions = [r for p in RUNS for r in json.loads((p / "actions.json").read_text())]
            assert all(m["status"] == "complete" for m in metadata)
            assert len({m["source_sha256"] for m in metadata}) == 1
            assert len({m["protocol_sha256"] for m in metadata}) == 1
            assert len(records) == 32
            lookup = {(r["seed"], r["condition"], r["method"]): r for r in records}
            assert len(lookup) == 32
            raw, evals = {}, {}
            for p in RUNS:
                with (p / "prequential.csv").open() as f:
                    for row in csv.DictReader(f):
                        key = (int(row["seed"]), row["condition"], row["method"])
                        raw.setdefault(key, []).append(row)
                with (p / "evaluation.csv").open() as f:
                    for row in csv.DictReader(f):
                        key = (int(row["seed"]), row["condition"], row["method"])
                        evals.setdefault(key, []).append(row)
            for key, rows in raw.items():
                assert len(rows) == 900
                assert abs(np.mean([float(r["prequential_mse"]) for r in rows]) - lookup[key]["prequential_mse"]) < 1e-14
                assert sum(int(r["replay_count"]) for r in rows) == 14384
            for seed in range(4):
                a = lookup[(seed, "AAA", "fixed8")]
                assert a["prequential_mse"] == lookup[(seed, "AAA", "replace8")]["prequential_mse"]
                assert a["prequential_mse"] == lookup[(seed, "AAA", "grow8to16")]["prequential_mse"]
                for condition in ("ABA", "AAA"):
                    for method in experiment.METHODS:
                        r = lookup[(seed, condition, method)]
                        assert (r["labels"], r["replay_examples"], r["updates"]) == (14400, 14384, 900)
                        assert r["alarm_steps"] == lookup[(seed, condition, "fixed8")]["alarm_steps"]
                        assert len(r["alarm_steps"]) == (2 if condition == "ABA" else 0)
                source = RUNS[0] if seed == 0 else RUNS[1]
                with np.load(source / f"data_seed{seed}_ABA.npz") as da, np.load(source / f"data_seed{seed}_AAA.npz") as dn:
                    assert np.array_equal(da["replay_idx"], dn["replay_idx"])
                    assert np.array_equal(da["x"][:4800], dn["x"][:4800])
                    assert np.array_equal(da["y"][:4800], dn["y"][:4800])
                    assert np.all((da["replay_idx"] < 0) | (da["replay_idx"] < 16 * np.arange(900)[:, None]))

            metrics = ["prequential_mse", "forgetting_a", "final_risk_a", "final_risk_b", "mean_width",
                       "parameter_updates", "learner_wall_seconds", "eval_wall_seconds",
                       "controller_action_wall_seconds", "shared_data_wall_seconds",
                       "standalone_learning_wall_seconds", "standalone_total_wall_seconds"]
            groups = {}
            for condition in ("ABA", "AAA"):
                groups[condition] = {}
                for method in experiment.METHODS:
                    rs = [lookup[(s, condition, method)] for s in range(4)]
                    group = {k: {"mean": float(np.mean([r[k] for r in rs])),
                                 "min": min(r[k] for r in rs), "max": max(r[k] for r in rs)} for k in metrics}
                    group["phase_mse_mean"] = np.mean([r["phase_mse"] for r in rs], axis=0).tolist()
                    group["alarm_steps_by_seed"] = [r["alarm_steps"] for r in rs]
                    group["final_width_by_seed"] = [r["final_width"] for r in rs]
                    group["recovery_delay_by_seed"] = [r["recovery_delay_batches"] for r in rs]
                    groups[condition][method] = group
            paired = {}
            for base in ("fixed8", "replace8", "fixed16"):
                pairs = {}
                for metric in ("prequential_mse", "forgetting_a", "final_risk_a", "final_risk_b",
                               "standalone_learning_wall_seconds", "standalone_total_wall_seconds"):
                    diff = [lookup[(s, "ABA", "grow8to16")][metric] - lookup[(s, "ABA", base)][metric] for s in range(4)]
                    gm, bm = groups["ABA"]["grow8to16"][metric]["mean"], groups["ABA"][base][metric]["mean"]
                    pairs[metric] = {"grow_minus_baseline": diff, "mean_difference": float(np.mean(diff)),
                                     "grow_lower_count": sum(d < 0 for d in diff),
                                     "relative_difference_of_means": gm / bm - 1}
                paired[base] = pairs
            birth = [a for a in actions if a["kind"] == "birth"]
            replacement = [a for a in actions if a["kind"] == "replace"]
            summary = {"status": "complete", "development_only": True, "seed_count": 4, "groups": groups,
                       "paired_ABA": paired,
                       "verified": {"all_same_labels_replay_updates": True, "alarms_match_across_methods": True,
                                    "AAA_growth_exactly_matches_fixed8": True, "replay_strictly_past": True,
                                    "raw_csv_reproduces_primary_endpoint": True},
                       "actions": {"birth_count": len(birth), "max_birth_prediction_jump_mse": max(a["prediction_jump_mse"] for a in birth),
                                   "replacement_count": len(replacement),
                                   "replacement_current_loss_changes": [a["current_batch_loss_change"] for a in replacement],
                                   "replacement_prediction_jump_mse_mean": float(np.mean([a["prediction_jump_mse"] for a in replacement]))},
                       "run_numerical_wall_seconds": sum(m["numerical_wall_seconds"] for m in metadata),
                       "run_numerical_cpu_seconds": sum(m["numerical_cpu_seconds"] for m in metadata),
                       "run_serialization_wall_seconds": sum(m["serialization_wall_seconds_after_lock"] for m in metadata)}

            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            colors = {"fixed8": "#727980", "fixed16": "#1262a0", "replace8": "#c8811b", "grow8to16": "#009f81"}
            labels = {"fixed8": "Fixed 8", "fixed16": "Fixed 16", "replace8": "Replace 8", "grow8to16": "Grow 8 to 16"}
            fig, axes = plt.subplots(2, 2, figsize=(11.5, 7.5), constrained_layout=True)
            for method in experiment.METHODS:
                loss = np.array([[float(r["prequential_mse"]) for r in raw[(s, "ABA", method)]] for s in range(4)])
                bins = loss.reshape(4, 36, 25).mean(axis=2)
                axes[0, 0].plot(np.arange(36) * 25 + 13, bins.mean(axis=0), color=colors[method], label=labels[method])
                erisk = np.array([[float(r["risk_a"]) for r in evals[(s, "ABA", method)]] for s in range(4)])
                axes[0, 1].plot(np.arange(10, 901, 10), erisk.mean(axis=0), color=colors[method])
                means = [lookup[(s, "ABA", method)]["prequential_mse"] for s in range(4)]
                idx = experiment.METHODS.index(method)
                axes[1, 0].scatter([idx] * 4, means, color=colors[method], s=36, zorder=3)
                axes[1, 0].plot([idx - .18, idx + .18], [np.mean(means)] * 2, color=colors[method], lw=3)
            for seed in range(4):
                axes[1, 0].plot(range(4), [lookup[(seed, "ABA", m)]["prequential_mse"] for m in experiment.METHODS], color="#b5bbc2", lw=.8)
            width = np.array([[int(r["width_used"]) for r in raw[(s, "ABA", "grow8to16")]] for s in range(4)])
            axes[1, 1].plot(range(1, 901), width.mean(axis=0), color=colors["grow8to16"], lw=2.5, label="Grow: ABA")
            axes[1, 1].axhline(8, color=colors["grow8to16"], ls="--", label="Grow: AAA")
            axes[1, 1].axhline(16, color=colors["fixed16"], ls=":", label="Fixed 16")
            axes[0, 0].set(title="Online loss before seeing current labels", ylabel="MSE, 25-batch bins (mean of 4 seeds)", yscale="log")
            axes[0, 1].set(title="Retention on held-out A inputs", ylabel="Noiseless A risk (mean of 4 seeds)", yscale="log")
            axes[1, 0].set(title="Full-stream loss: all four seed results", ylabel="Prequential MSE", xticks=range(4), xticklabels=[labels[m] for m in experiment.METHODS])
            axes[1, 1].set(title="Capacity used for online updates", ylabel="Hidden width", xlabel="Observed batches", ylim=(7, 17), yticks=[8, 12, 16])
            for ax in (axes[0, 0], axes[0, 1], axes[1, 1]):
                ax.axvline(300, color="#b5bbc2", lw=.8)
                ax.axvline(600, color="#b5bbc2", lw=.8)
                ax.set_xlabel("Observed batches; true boundaries shown for reporting only")
            for ax in axes.flat:
                ax.grid(alpha=.16)
                ax.spines[["top", "right"]].set_visible(False)
            axes[0, 0].legend(frameon=False, fontsize=8)
            axes[1, 1].legend(frameon=False, fontsize=8, loc="center left")
            fig.suptitle("C pilot: growth beats width 8; preallocated width 16 remains stronger\nFour development seeds | identical labels and replay | no learner boundary signals", fontsize=13)
            fig.savefig(HERE / "pilot_summary.png", dpi=160)
            fig.savefig(HERE / "pilot_summary.svg")
            plt.close(fig)
            summary["analysis_wall_seconds"] = time.perf_counter() - start
            summary["analysis_cpu_seconds"] = time.process_time() - cpu_start
            summary["all_numerical_wall_seconds"] = summary["analysis_wall_seconds"] + summary["run_numerical_wall_seconds"]
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)
    (HERE / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({"groups": {cond: {m: {k: round(g[k]["mean"], 7) for k in ["prequential_mse", "forgetting_a", "standalone_learning_wall_seconds", "standalone_total_wall_seconds", "mean_width"]} for m, g in methods.items()} for cond, methods in groups.items()},
                      "paired": paired, "actions": summary["actions"], "total_seconds": summary["all_numerical_wall_seconds"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
