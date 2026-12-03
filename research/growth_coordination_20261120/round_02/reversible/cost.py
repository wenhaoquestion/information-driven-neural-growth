"""Summarize logical model operations and numeric storage from the scored replay."""
from hashlib import sha256
import json
from pathlib import Path
import statistics
import sys


HERE = Path(__file__).resolve().parent
FEATURES = 2
SHARED_OFFSET = HERE.parents[2] / "continuation_20261120/application/shared_offset"
sys.path.insert(0, str(SHARED_OFFSET))
from branch import CalibratedGrowth


def buffer_sizes():
    example = CalibratedGrowth(FEATURES)
    leaf = example.nodes[0]
    arrays = (leaf.weights, leaf.searches, leaf.branch_counts, leaf.null_grid)
    return sum(a.nbytes for a in arrays), example.arange.nbytes


LEAF_BYTES, INDEX_BYTES = buffer_sizes()


def arm_counts(c):
    n, depth_sum, any_gate = c["n"], c["local_gate_visits"], c["visits_to_any_local_gate"]
    cut, final = c["warm_width"], c["final_width"]
    gates, forks = c["postcut_promotions"], c["forked_deployment_leaves"]
    sides = c["candidate_side_updates"]
    assert final == cut + gates and 0 <= forks <= min(cut, gates)
    assert 0 <= any_gate <= n and any_gate <= depth_sum
    assert sides % FEATURES == 0 and 0 <= sides <= n * FEATURES
    hard_bytes, frozen_bytes = final * LEAF_BYTES + INDEX_BYTES, cut * LEAF_BYTES + INDEX_BYTES
    arms = {
        "hard": (n, 0, hard_bytes),
        "frozen": (n, 0, frozen_bytes),
        "local": (n + depth_sum, depth_sum, hard_bytes + 48 * gates),
        "global_full": (2 * n, n, hard_bytes + frozen_bytes + 8),
        "global_shared": (n + any_gate, any_gate, hard_bytes + 40 * forks + 8),
    }
    report = {}
    for arm, (calibrations, gate_visits, numeric_bytes) in arms.items():
        side_updates = 0 if arm == "frozen" else sides
        report[arm] = {
            "calibrator_forecast_update_pairs": calibrations, "mixtures_and_odds_updates": gate_visits,
            "candidate_side_updates": side_updates, "candidate_shadow_score_additions": 5 * side_updates,
            "null_grid_score_additions": 33 * (side_updates // FEATURES), "final_numeric_bytes": numeric_bytes,
        }
        if "evidence_reductions" in c:
            report[arm]["eligible_row_reductions"] = 0 if arm == "frozen" else c["evidence_reductions"]
    return report


def verify_visits(row):
    # With two binary features the new split on B exhausts both bits. Recover
    # every extra gate visit from the event row and its route's final count.
    events = [e for e in row["events"] if e["deployment_visit"] is not None]
    assert all(e["feature"] == 1 and e["address"] in ("0", "1") for e in events)
    assert len({e["address"] for e in events}) == len(events)
    after_fork = sum(row["routes"][e["address"]]["visits"] - e["route_visits_since_deployment"]
                     for e in events)
    c = row["cost"]
    assert after_fork == c["local_gate_visits"] == c["visits_to_any_local_gate"]
    assert len(events) == c["forked_deployment_leaves"] == c["postcut_promotions"]
    # Both cut leaves already have >=16 warm visits to each B side; a new
    # grandchild has no varying feature. Eligible rows run through the trigger.
    assert c["evidence_reductions"] == c["n"] - after_fork
    assert c["candidate_side_updates"] == c["n"] * FEATURES


def main():
    source = HERE / "results.json"
    raw = json.loads(source.read_text())
    summaries = {}
    for condition, section in raw["conditions"].items():
        for record in section["seeds"]:
            verify_visits(record)
        rows = [arm_counts(row["cost"]) for row in section["seeds"]]
        summaries[condition] = {
            "seeds": len(rows),
            "mean_per_seed": {
                arm: {key: statistics.mean(row[arm][key] for row in rows) for key in measures}
                for arm, measures in rows[0].items()
            },
        }
    out = {"scored_results_sha256": sha256(source.read_bytes()).hexdigest(),
           "growth_source_sha256": sha256((SHARED_OFFSET / "branch.py").read_bytes()).hexdigest(),
           "feature_count": FEATURES, "leaf_array_bytes": LEAF_BYTES,
           "candidate_index_bytes_per_tree": INDEX_BYTES, "conditions": summaries}
    (HERE / "cost_results.json").write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
