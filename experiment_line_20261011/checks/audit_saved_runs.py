"""Reconstruct saved benchmark decisions, tensor shapes, ages, locks and coverage.

Does not evaluate models or inspect predictive test metric values.
Run: PYTHONDONTWRITEBYTECODE=1 .venv/bin/python \
 experiment_line_20261011/checks/audit_saved_runs.py smoke development pilot
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
sys.dont_write_bytecode = True
import numpy as np
from audit_adaptive import reconstruct

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text())


def model_sha(arrays, prefix="p_"):
    return hashlib.sha256(b"".join(np.ascontiguousarray(arrays[prefix + key]).tobytes() for key in ["b", "c", "v", "w"])).hexdigest()


def audit(name):
    directory = ROOT / "results" / name
    freeze = load(directory / "freeze.json")
    completed = load(directory / "completion.json")
    summary = load(directory / "summary.json")
    assert completed["completed"] == len(summary)
    assert completed["failures"] == []
    expected = len(freeze["seeds"]) * len(freeze["methods"]) * len(freeze["lrs"])
    if name == "pilot":
        expected += 2 * len(freeze["seeds"])
    assert len(summary) == expected
    assert len({row["stem"] for row in summary}) == expected
    if name == "pilot":
        expected_pairs = {(seed, method) for seed in freeze["seeds"]
                          for method in freeze["methods"] + ["fixed_final", "fixed_final_cost"]}
        assert {(row["seed"], row["method"]) for row in summary} == expected_pairs
        for row in summary:
            source_method = "fixed32" if row["method"].startswith("fixed_final") else row["method"]
            assert row["lr"] == freeze["selected_learning_rates"][source_method]["lr"]
    else:
        expected_triples = {(seed, method, rate) for seed in freeze["seeds"]
                            for method in freeze["methods"] for rate in freeze["lrs"]}
        assert {(row["seed"], row["method"], row["lr"]) for row in summary} == expected_triples
    assert sha(ROOT / "data" / "split.json") == freeze["split_sha256"]
    for filename, source_hash in freeze["code_sha256"].items():
        assert sha(directory / ("snapshot_" + filename)) == source_hash
    nfit = len(load(ROOT / "data" / "split.json")["fit_ids"])
    checked_decisions = 0
    actions = {"grow": 0, "delete": 0, "continue": 0}
    model_count = 0
    for row in summary:
        stem = row["stem"]
        result = load(directory / (stem + ".json"))
        cfg = result["config"]
        checked_decisions += reconstruct(result)
        with np.load(directory / (stem + ".npz")) as arrays:
            h = result["width"]
            assert arrays["p_w"].shape == (64, h)
            assert arrays["p_b"].shape == (h,)
            assert arrays["p_v"].shape == (h, 10)
            assert arrays["p_c"].shape == (10,)
            for group in ["p", "m", "v", "age"]:
                for key in ["w", "b", "v", "c"]:
                    assert arrays[group + "_" + key].shape == arrays["p_" + key].shape
                    assert np.isfinite(arrays[group + "_" + key]).all()
            assert result["params"] == 75 * h + 10
            assert len(set(arrays["ids"].tolist())) == h
            assert model_sha(arrays) == result["final_model_sha256"]
            steps = int(arrays["step"])
            assert steps == result["step"]
            assert np.all(arrays["age_c"] == steps)
            if result["work_cap"] is not None:
                expected_ages = np.full(h, steps)
                assert result["cost"]["total_work"] <= result["work_cap"]
            else:
                batches = math.ceil(nfit / cfg["batch"])
                birth_epoch = np.where(arrays["born"] == 0, 0,
                                       arrays["born"] * cfg["period"] - cfg["refit_epochs"])
                expected_ages = (cfg["epochs"] - birth_epoch) * batches
                assert steps == cfg["epochs"] * batches
            assert np.array_equal(arrays["age_b"], expected_ages)
            assert np.all(arrays["age_w"] == expected_ages[None, :])
            assert np.all(arrays["age_v"] == expected_ages[:, None])
            final_ids = arrays["ids"].tolist()
        branch_costs = {"continue": 0, "grow": 0, "delete": 0}
        live_ids = list(range(result["history"][0]["width"]))
        born = {i: 0 for i in live_ids}
        with np.load(directory / (stem + "_checkpoints.npz")) as saved:
            for event in result["events"]:
                actions[event["action"]] += 1
                if "candidates" not in event:
                    # Scheduled births are reconstructed through the saved final metadata.
                    continue
                for ranked in event["ablation_ranking"]:
                    assert ranked["id"] in live_ids
                    assert event["event"] - born[ranked["id"]] >= cfg["probation"]
                for candidate in event["candidates"]:
                    branch_costs[candidate["kind"]] += candidate["fit_work"]
                    if candidate["kind"] == "delete":
                        k = len(candidate["changed_ids"])
                        assert candidate["changed_ids"] == [r["id"] for r in event["ablation_ranking"][:k]]
                chosen = event["candidates"][event["selected_order"]]
                prefix = "e" + str(event["epoch"]) + "_"
                assert model_sha(saved, prefix) == chosen["model_sha256"]
                if chosen["kind"] == "grow":
                    for i in chosen["changed_ids"]:
                        assert i not in live_ids
                        born[i] = event["event"]
                        live_ids.append(i)
                elif chosen["kind"] == "delete":
                    for i in chosen["changed_ids"]:
                        live_ids.remove(i)
                assert len(live_ids) == event["width_after"]
            if result["method"].startswith("adaptive"):
                assert live_ids == final_ids
                for kind, total in branch_costs.items():
                    assert total == result["cost"]["work"].get("branch_" + kind, 0)
        model_count += 1
    lock_verified = False
    if name == "pilot":
        lock = load(directory / "evaluation_lock.json")
        for group in ["run_hashes", "model_hashes"]:
            for filename, digest in lock[group].items():
                assert sha(directory / filename) == digest
        assert len(lock["model_hashes"]) == expected
        lock_verified = True
    return {"stage": name, "planned_and_completed_runs": expected, "models_verified": model_count,
            "candidate_decisions_reconstructed": checked_decisions, "selected_action_counts": actions,
            "final_optimizer_coordinate_ages_verified": True,
            "all_rejected_and_selected_branch_fit_costs_reconstructed": True,
            "recorded_failures": len(completed["failures"]), "evaluation_lock_verified": lock_verified}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stages", nargs="+", choices=["smoke", "development", "development_low", "pilot"])
    args = parser.parse_args()
    split = load(ROOT / "data" / "split.json")
    sets = [set(split[key]) for key in ["fit_ids", "structure_ids", "development_ids"]]
    assert set.union(*sets) == set(range(3823))
    assert sum(map(len, sets)) == 3823
    tuning_verified = False
    if "development" in args.stages and "development_low" in args.stages:
        rows = load(ROOT / "results/development/summary.json") + load(ROOT / "results/development_low/summary.json")
        selected = load(ROOT / "configs/selected_learning_rates.json")
        for method, item in selected.items():
            grid = []
            for rate in [.0003, .001, .003, .01, .03]:
                values = [row["ce"] for row in rows if row["method"] == method and row["lr"] == rate]
                assert len(values) == 2
                grid.append((sum(values) / len(values), rate))
            assert min(grid) == (item["mean_development_ce"], item["lr"])
        tuning_verified = True
    outputs = [audit(name) for name in args.stages]
    saved = {"split_counts": list(map(len, sets)), "disjoint_exhaustive_official_training_split": True,
             "pooled_development_learning_rate_selection_verified": tuning_verified,
             "stages": outputs, "predictive_test_metrics_read_or_recomputed": False}
    Path(__file__).with_name("saved_run_audit.json").write_text(json.dumps(saved, indent=2) + "\n")
    print(json.dumps(saved, indent=2))


if __name__ == "__main__":
    main()
