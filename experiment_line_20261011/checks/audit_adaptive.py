"""Independent numerical, structural and event audit of the NumPy controller.

Uses synthetic audit inputs only. No benchmark predictive test data is read.
Run: OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 \
 .venv/bin/python experiment_line_20261011/checks/audit_adaptive.py
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "code" / "adaptive.py"
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(SOURCE.parent))
import adaptive as a


def check_close(x, y, tol=1e-12):
    difference = float(np.max(np.abs(np.asarray(x) - np.asarray(y))))
    assert difference < tol, difference
    return difference


def reconstruct(result):
    checked = 0
    for event in result["events"]:
        if "candidates" not in event:
            continue
        candidates = event["candidates"]
        base = np.array(candidates[0]["losses"])
        eligible = []
        for row in candidates:
            loss = np.array(row["losses"])
            delta = base - loss
            mean = sum(delta) / len(delta)
            se = float(np.sqrt(sum((delta - mean) ** 2) / ((len(delta) - 1) * len(delta))))
            cfg = result["config"]
            qualifies = row["kind"] == "continue"
            if row["kind"] == "grow":
                qualifies = mean > cfg["growth_margin"] + cfg["se_multiplier"] * se
            if row["kind"] == "delete":
                qualifies = -mean <= cfg["deletion_tolerance"]
            score = float(sum(loss) / len(loss)) + cfg["width_penalty"] * row["width"]
            check_close(mean, row["mean_gain"])
            check_close(se, row["empirical_se"])
            check_close(score, row["score"])
            assert bool(qualifies) == row["eligible"]
            if qualifies:
                eligible.append((score, row["width"], row["order"]))
            assert row["updates"] == event["end_step"] - event["start_step"]
            d, c = 6, 10
            if row["params"] == (64 + 1 + c) * row["width"] + c:
                d = 64
            assert row["params"] == (d + 1 + c) * row["width"] + c
        assert min(eligible)[2] == event["selected_order"]
        assert len({row["minibatch_sha256"] for row in candidates}) == 1
        assert sum(event["cost_cumulative"]["work"].values()) == event["cost_cumulative"]["total_work"]
        checked += 1
    assert sum(result["cost"]["work"].values()) == result["cost"]["total_work"]
    return checked


def main():
    rng = np.random.default_rng(900271)
    x = rng.normal(size=(31, 6)); y = rng.integers(10, size=31)
    gate_x = rng.normal(size=(17, 6)); gate_y = rng.integers(10, size=17)
    state = a.init(827, 5, d=6, c=10)
    analytic = a.gradients(state, x, y)
    epsilon = 1e-6
    errors = {}
    for key, tensor in state["p"].items():
        largest = 0.
        for index in np.ndindex(tensor.shape):
            old = tensor[index]
            tensor[index] = old + epsilon
            plus = a.losses(state, x, y).mean()
            tensor[index] = old - epsilon
            minus = a.losses(state, x, y).mean()
            tensor[index] = old
            numerical = (plus - minus) / (2 * epsilon)
            largest = max(largest, abs(numerical - analytic[key][index]))
        assert largest < 2e-8, (key, largest)
        errors[key] = largest
    for _ in range(7):
        a.adam(state, a.gradients(state, x, y), .01, 5.)
    frozen = copy.deepcopy(state)
    outgoing = rng.normal(size=(2, 10))
    grown = a.grow(state, outgoing, 3)
    preservation = check_close(a.forward(state, x)[0], a.forward(grown, x)[0])
    assert a.width(grown) == 7 and grown["step"] == state["step"]
    for group in ("p", "m", "v", "age"):
        for key in state[group]:
            if key == "w":
                old_slice, new_slice = grown[group][key][:, :5], grown[group][key][:, 5:]
            elif key in ("b", "v"):
                old_slice, new_slice = grown[group][key][:5], grown[group][key][5:]
            else:
                old_slice, new_slice = grown[group][key], np.zeros(1)
            assert np.array_equal(old_slice, frozen[group][key])
            assert not np.shares_memory(state[group][key], grown[group][key])
            if not (group == "p" and key == "v"):
                assert np.count_nonzero(new_slice) == 0
    assert grown["born"].tolist() == [0] * 5 + [3] * 2
    assert grown["ids"].tolist() == list(range(7))
    gradient_at_birth = a.gradients(grown, x, y)
    assert np.linalg.norm(gradient_at_birth["w"][:, 5:]) > 1e-6
    assert np.count_nonzero(gradient_at_birth["v"][5:]) == 0
    a.adam(grown, gradient_at_birth, .01, 5.)
    for key in ("w", "b", "v"):
        ages = grown["age"][key]
        assert np.all((ages[:, :5] if key == "w" else ages[:5]) == 8)
        assert np.all((ages[:, 5:] if key == "w" else ages[5:]) == 1)
    assert np.all(grown["age"]["c"] == 8)
    # First update to new coordinates has age-one Adam, even after seven old updates.
    grad = gradient_at_birth["w"][:, 5:]
    norm = np.sqrt(sum((v * v).sum() for v in gradient_at_birth.values()))
    grad = grad * min(1., 5. / norm)
    check_close(grown["p"]["w"][:, 5:], -.01 * grad / (np.abs(grad) + 1e-8))
    indices = [1, 5]
    smaller = a.remove(grown, indices)
    masked = copy.deepcopy(grown); masked["p"]["v"][indices] = 0
    deletion_equivalence = check_close(a.forward(masked, x)[0], a.forward(smaller, x)[0])
    keep = np.array([0, 2, 3, 4, 6])
    for group in ("p", "m", "v", "age"):
        for key in ("w", "b", "v"):
            expected = grown[group][key][:, keep] if key == "w" else grown[group][key][keep]
            assert np.array_equal(smaller[group][key], expected)
    assert smaller["ids"].tolist() == keep.tolist()
    assert a.params(grown) - a.params(smaller) == 2 * (6 + 1 + 10)
    cfg = dict(epochs=15, batch=11, max_width=16)
    result, last, _ = a.run(701, "adaptive_full", .01, x, y, gate_x, gate_y, cfg)
    reconstructed = reconstruct(result)
    repeat, last2, _ = a.run(701, "adaptive_full", .01, x, y, gate_x, gate_y, cfg)
    assert a.model_digest(last) == a.model_digest(last2)
    assert result["cost"] == repeat["cost"]
    # Force each structural path with intentionally artificial audit-only tolerances.
    grow_result, _, _ = a.run(701, "adaptive_full", .01, x, y, gate_x, gate_y,
                              cfg | dict(growth_margin=-100., width_penalty=-100.))
    delete_result, _, _ = a.run(701, "adaptive_full", .01, x, y, gate_x, gate_y,
                                cfg | dict(growth_margin=100., deletion_tolerance=100., width_penalty=100., probation=1))
    assert any(e["action"] == "grow" for e in grow_result["events"])
    assert any(e["action"] == "delete" for e in delete_result["events"])
    reconstructed += reconstruct(grow_result) + reconstruct(delete_result)
    # Instrument actual gradient inputs, not merely equality of logged batch hashes.
    observed = {}
    original_gradient = a.gradients
    def recorder(s, bx, by):
        observed.setdefault(id(s), []).append(hashlib.sha256(bx.tobytes() + by.tobytes()).hexdigest())
        return original_gradient(s, bx, by)
    a.gradients = recorder
    traced, _, _ = a.run(817, "adaptive_grow", .01, x, y, gate_x, gate_y, dict(epochs=5, batch=11))
    a.gradients = original_gradient
    sequences = list(observed.values())
    assert len(sequences) == 4, [len(v) for v in sequences]
    # Three common epochs + three alternatives of two replay epochs each.
    assert [len(v) for v in sequences] == [9, 6, 6, 6]
    assert sequences[1] == sequences[2] == sequences[3]
    assert sum(traced["cost"]["example_visits"][k] for k in ("fit", "branch_continue", "branch_grow")) == len(x) * (3 + 3 * 2)
    # Learning API receives no test argument; heldout structural selection is explicit.
    import inspect
    parameters = set(inspect.signature(a.run).parameters)
    assert not any("test" in key for key in parameters)
    cap = 2_000_000
    capped, _, _ = a.run(90, "fixed_final_cost", .01, x, y, gate_x, gate_y, initial_width=8, work_cap=cap)
    assert capped["cost"]["total_work"] <= cap
    summary = {
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "finite_difference_max_abs_errors": errors,
        "birth_max_logit_error": preservation,
        "deletion_vs_zero_output_ablation_max_logit_error": deletion_equivalence,
        "old_optimizer_state_and_ages_preserved": True,
        "new_optimizer_state_zero_and_first_update_age_one": True,
        "physical_parameter_reduction_checked": True,
        "actual_refit_gradient_input_sequences_identical": True,
        "reconstructed_synthetic_decisions": reconstructed,
        "deterministic_repeat_model_and_cost": True,
        "forced_growth_and_deletion_paths_executed": True,
        "cost_capped_synthetic_total": capped["cost"]["total_work"],
        "cost_capped_synthetic_cap": cap,
        "benchmark_predictive_test_data_accessed": False,
    }
    Path(__file__).with_name("adaptive_audit.json").write_text(json.dumps(summary, indent=2) + "\n")
    Path(__file__).with_name("synthetic_audit_trace.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
