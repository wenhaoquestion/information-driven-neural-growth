"""Score local parent/child gates opened after the locked I-94 deployment cut.

Run with the project .venv/bin/python -B. Reuses the real-stream verifier's
archive loader, original FTRL and growth backbone, and the reversible prototype.
"""

from collections import Counter
import copy
from datetime import datetime, timedelta
import fcntl
import hashlib
import json
import math
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
EVALUATION = HERE.parent / "evaluation"
APP = HERE.parents[2] / "continuation_20261120" / "application"
sys.path[:0] = [str(EVALUATION), str(HERE.parent / "reversible"),
                str(APP / "shared_offset"), str(APP)]
from verify import archive_observations
from benchmark import LOCK, OnlineLogistic, location_tags, logloss
from branch import CalibratedGrowth
from features import FEATURE_NAMES, feature_bits
from reversible import ReversibleGrowth


DIGEST = "b99aeabcbd6cc86f642da3a79d90883425798f58abd3b3302da2fa19dda73768"


def traffic_rows():
    archive = EVALUATION / "data/metro.zip"
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == DIGEST
    prior_stamp = prior_count = None
    observations, _ = archive_observations(archive)
    for stamp, count in sorted(observations.items()):
        lag = None
        if prior_stamp is not None and stamp - prior_stamp == timedelta(hours=1):
            lag = prior_count // 20
        weekday = stamp.weekday() < 5
        tags = location_tags(stamp, weekday, lag)
        bits = feature_bits(stamp, weekday, lag)
        yield stamp, tags, bits, int(count >= 4000), stamp >= datetime(2016, 1, 1)
        prior_stamp, prior_count = stamp, count


def replay(rows):
    tree = CalibratedGrowth(len(FEATURE_NAMES))
    base = OnlineLogistic()
    guarded = None
    totals = dict.fromkeys(("ftrl", "hard", "frozen", "local_gate"), 0.0)
    gate_events = []
    gate_visits = Counter()
    root_gates = rows_with_gate = max_active_gates = scored_rows = 0
    max_identity_error = 0.0
    for stamp, tags, bits, y, scored in rows:
        b = base.forecast(tags)
        if not scored:
            _, leaf = tree.forecast(b, bits)
            tree.update(b, bits, y, leaf)
            base.update(tags, b, y)
            continue

        if guarded is None:
            guarded = ReversibleGrowth.at_deployment(tree)
            frozen = copy.deepcopy(tree)
            frozen.cap = len(tree.events) + 1
            del tree

        p_guard, visit = guarded.forecast(b, bits)
        p_frozen, fixed_leaf = frozen.forecast(b, bits)
        if visit.steps:
            # The top post-cut gate's live parent is the deployed frozen leaf.
            top = visit.steps[0]
            assert top.node_id == fixed_leaf and abs(top.parent_probability - p_frozen) < 1e-12
        else:
            assert visit.hard_probability == p_frozen == p_guard
        for key, p in (("ftrl", b), ("hard", visit.hard_probability),
                       ("frozen", p_frozen), ("local_gate", p_guard)):
            totals[key] += logloss(p, y)
        scored_rows += 1
        rows_with_gate += int(bool(visit.steps))
        max_active_gates = max(max_active_gates, len(visit.steps))
        gate_visits.update(step.node_id for step in visit.steps)
        assert totals["local_gate"] <= totals["frozen"] + root_gates * math.log(2) + 1e-8
        assert totals["local_gate"] <= totals["hard"] + len(guarded.gates) * math.log(2) + 1e-8
        if len(guarded.gates) <= 1:
            # With at most one new gate, the two deployment trajectories
            # coincide on every visit outside that gate and before its birth.
            hard, fixed = totals["hard"], totals["frozen"]
            exact = min(hard, fixed) + math.log(2) - math.log1p(math.exp(-abs(hard - fixed)))
            max_identity_error = max(max_identity_error, abs(totals["local_gate"] - exact))
            assert max_identity_error < 1e-8

        guarded.update(b, bits, y, visit)
        frozen.update(b, bits, y, fixed_leaf)
        base.update(tags, b, y)
        if len(guarded.gates) > len(gate_events):
            root_gates += int(not visit.steps)
            gate_events.append(dict(node=visit.leaf_id, date=stamp.isoformat(),
                                    **guarded.hard.events[-1]))

    if not scored_rows:
        raise ValueError("Empty scored segment")
    for event in gate_events:
        node = event["node"]
        event.update(subsequent_visits=gate_visits[node],
                     final_child_weight=guarded.gates[node].child_weight)
    return {
        "archive_sha256": DIGEST,
        "scored_hours": scored_rows,
        "leaves_at_cut": frozen.cap,
        "leaves_at_end": len(guarded.hard.events) + 1,
        "total_nats": totals,
        "mean_nats": {k: loss / scored_rows for k, loss in totals.items()},
        "hard_minus_frozen_nats": totals["hard"] - totals["frozen"],
        "local_gate_minus_frozen_nats": totals["local_gate"] - totals["frozen"],
        "local_gate_minus_hard_nats": totals["local_gate"] - totals["hard"],
        "added_parent_calibration_forecasts_and_updates": sum(gate_visits.values()),
        "hours_with_any_gate": rows_with_gate,
        "maximum_gates_visited_in_one_hour": max_active_gates,
        "opened_gates": len(guarded.gates),
        "cut_leaves_with_gates": root_gates,
        "extra_persistent_numeric_bytes_excluding_instrumentation_and_headers":
            sum(g.weights.nbytes + 8 for g in guarded.gates.values()),
        "extra_candidate_searches": 0,
        "max_global_mixture_identity_error_while_at_most_one_gate": max_identity_error,
        "post_cut_promotions": gate_events,
    }


if __name__ == "__main__":
    with LOCK.open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        result = replay(traffic_rows())
    primary = json.loads((EVALUATION / "results.json").read_text())
    assert result["scored_hours"] == primary["evaluation"]["n"]
    controls = {"hard": "growing", "frozen": "frozen", "ftrl": "ftrl"}
    if result["opened_gates"] <= 1:
        controls["local_gate"] = "mixture"
    errors = {arm: abs(result["total_nats"][arm] - primary["cumulative_log_loss"][other])
              for arm, other in controls.items()}
    assert max(errors.values()) < 1e-8
    result["abs_total_discrepancy_against_specialist"] = errors
    output = json.dumps(result, indent=2, allow_nan=False)
    (HERE / "transfer_results.json").write_text(output + "\n")
    print(output)
