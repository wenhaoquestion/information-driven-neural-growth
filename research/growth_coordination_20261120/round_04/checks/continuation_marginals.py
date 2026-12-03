"""Batch validation of fixed and expanding bank trajectories on the 2021–2022 deployment.

The source of every marginal is the published hourly aggregate. This checker
does not call the online bank, local gate, detector, or evaluation scorer.
"""
import csv
from datetime import datetime, timedelta, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
PROJECT = ROUND.parent
sys.path[:0] = [str(PROJECT / "round_03/checks"), str(PROJECT / "checks")]
from bank_marginals import integrate
from prior_deployments import OnlineLogistic, feature_bits, location_tags
from replay_traffic import FINE, OFFSETS, likelihoods, schedule

CUT = 2021
LN2 = math.log(2)


def series(paths):
    hourly = {}
    for path in paths:
        with gzip.open(path, "rt", newline="") as file:
            for row in csv.DictReader(file):
                stamp = datetime.fromisoformat(row["timestamp"])
                count = int(row["count"])
                if stamp in hourly and hourly[stamp] != count:
                    raise ValueError(f"Conflicting aggregates at {stamp}")
                hourly[stamp] = count
    times = sorted(hourly)
    ftrl = OnlineLogistic()
    labels, logits, bits = [], [], []
    for t in times:
        if t.year not in range(2019, 2023) or t.tzinfo is None:
            raise ValueError(f"Unexpected hourly timestamp {t}")
        lag = hourly.get(t.astimezone(timezone.utc) - timedelta(hours=1))
        scaled = 5 * lag if lag is not None else None
        work = t.weekday() < 5
        tags = location_tags(t, work, scaled)
        bits.append(feature_bits(t, work, scaled))
        q = ftrl.forecast(tags)
        logits.append(math.log(q) - math.log1p(-q))
        y = int(hourly[t] >= 40)
        labels.append(y)
        ftrl.update(tags, q, y)
    cut = next(i for i,t in enumerate(times) if t.year == CUT)
    assert cut == 8758+8782 and len(times) - cut == 2*8758, (cut, len(times))
    return times, cut, np.array(bits, dtype=bool), np.array(logits), np.array(labels)


def side_sums(coarse, bits, indices):
    return np.array([[coarse[indices[bits[indices,j] == s]].sum(axis=0) for s in (False, True)]
                     for j in range(bits.shape[1])])


def marginals(coarse, bits, rows, incumbent, side_priors):
    """Return integrated bank loss and single-calibrator loss over the same rows."""
    parent = integrate(incumbent, coarse[rows].sum(axis=0))
    side_scores = integrate(side_priors, side_sums(coarse, bits, rows)).sum(axis=1)
    all_candidates = np.logaddexp.reduce(side_scores) - math.log(len(side_scores))
    return float(LN2 - np.logaddexp(parent, all_candidates)), float(-parent)


def combine(left, right):
    return float(LN2 - np.logaddexp(-left, -right))


def replay_boundaries(coarse, bits, cut, events):
    routes, gate_details = {}, {}
    # Node IDs are insertion-order indices and binary addresses are route paths.
    ids = {"":0}
    for k,(a,_) in enumerate(sorted(events.items(), key=lambda pair:pair[1])):
        ids[a+"0"], ids[a+"1"] = 2*k+1, 2*k+2

    def visit(addr, rows, inherited, cut_leaf):
        stop, gate = events.get(addr, (len(bits), None))
        historical = rows[rows < cut]
        observed = rows[rows >= cut]
        past = rows[rows <= stop]
        future = rows[rows > stop]
        if stop >= cut:
            # Warm bank uses inherited served posterior plus data since birth.
            # Candidate shadows use data since birth only. New banks get zero
            # side priors; their incumbents inherit from the proposal's winner.
            side_prior = side_sums(coarse, bits, historical)
            prior = inherited + coarse[historical].sum(axis=0)
            fixed, frozen_single = marginals(coarse, bits, observed, prior, side_prior)
            hard = local = fixed
        if gate is not None:
            hard_child = local_child = 0.
            for side in (0, 1):
                child = addr + str(side)
                initial = coarse[past[bits[past,gate] == side]].sum(axis=0)
                subrows = future[bits[future,gate] == side]
                child_at_cut = stop < cut <= events.get(child, (len(bits), None))[0]
                h, l = visit(child, subrows, initial, child_at_cut)
                hard_child += h
                local_child += l
            if stop < cut:
                return hard_child, local_child
            before = observed[observed <= stop]
            pre_loss, _ = marginals(coarse, bits, before, prior, side_prior)
            continued_parent = fixed - pre_loss
            mixed = combine(continued_parent, local_child)
            hard, local = pre_loss+hard_child, pre_loss+mixed
            gate_details[addr] = dict(node=ids[addr], visits=len(future), parent=continued_parent,
                                      hard_children=hard_child, local_children=local_child, mix=mixed)
        if cut_leaf:
            routes[addr] = dict(node=ids[addr], n=len(observed), ftrl=float(-coarse[observed,2].sum()),
                                single=frozen_single, fixed=fixed, hard=hard, local=local)
        return hard, local

    visit("", np.arange(len(bits)), np.zeros(coarse.shape[1]),
          events.get("", (len(bits), None))[0] >= cut)
    total = {k:math.fsum(r[k] for r in routes.values()) for k in ("ftrl","single","fixed","hard","local")}
    total["global"] = combine(total["fixed"], total["hard"])
    assert sum(r["n"] for r in routes.values()) == len(bits)-cut
    return total, routes, gate_details


def collect():
    evaluation = ROUND / "evaluation"
    data = evaluation / "data"
    counts = data / "hourly_counts.csv.gz"
    source_digest = hashlib.sha256(counts.read_bytes()).hexdigest()
    manifest = json.loads((data / "source_manifest.json").read_text())
    assert source_digest == manifest["hourly_counts_sha256"]
    times, cut, bits, logits, labels = series([counts])
    coarse = likelihoods(logits, labels, OFFSETS)
    events = schedule(bits, coarse, likelihoods(logits, labels, FINE))
    totals, routes, gates = replay_boundaries(coarse, bits, cut, events)
    decisions = [dict(address=a, sample=k+1, timestamp=times[k].isoformat(), feature=j)
                 for a,(k,j) in sorted(events.items(), key=lambda kv:kv[1])]
    flat = math.fsum(combine(r["fixed"],r["hard"]) for r in routes.values())
    return dict(aggregate_sha256=source_digest, cut=cut, scored=len(labels)-cut,
                total_nats=totals, local_minus_fixed=totals["local"]-totals["fixed"],
                per_cut_leaf=routes, gates=gates, all_proposals=decisions,
                flat_minus_global=flat-totals["global"], local_minus_flat=totals["local"]-flat)


def crosscheck(result):
    recorded = json.loads((ROUND / "evaluation/results.json").read_text())
    groups = recorded["by_cut_leaf"]
    aliases = {arm: ("frozen" if arm == "single" else arm) for arm in result["total_nats"]}
    assert result["scored"] == recorded["overall"]["n"]
    assert {str(r["node"]) for r in result["per_cut_leaf"].values()} == set(groups)
    route_errors = []
    for route in result["per_cut_leaf"].values():
        ref = groups[str(route["node"])]
        assert ref["n"] == route["n"]
        for arm in ("ftrl","single","fixed","hard","local"):
            route_errors.append(abs(route[arm] - ref["cumulative_log_loss"][aliases[arm]]))
    total_errors = [abs(n-recorded["overall"]["cumulative_log_loss"][aliases[arm]])
                    for arm,n in result["total_nats"].items()]
    events = {e["node_id"]:e for e in recorded["promotions"]}
    combined = recorded["warm_splits"] + recorded["promotions"]
    assert [(e["sample"],e["feature"],e["timestamp"]) for e in result["all_proposals"]] == [
        (e["sample"],e["feature"],e["timestamp"]) for e in combined
    ]
    assert {e["node"] for e in result["gates"].values()} == set(events)
    gate_errors = []
    timed = {e["address"]:e for e in result["all_proposals"]}
    for address, gate in result["gates"].items():
        separate = events[gate["node"]]
        event = timed[address]
        assert (event["sample"],event["feature"],event["timestamp"]) == (
            separate["sample"],separate["feature"],separate["timestamp"])
        assert separate["subsequent_observed_visits"] == gate["visits"]
        for actual,expected in (("parent","parent_nats"), ("local_children","subtree_nats"), ("mix","mixture_nats")):
            gate_errors.append(abs(gate[actual]-separate[expected]))
    checks = dict(max_whole_path_discrepancy_nats=max(total_errors),
                  max_deployment_leaf_discrepancy_nats=max(route_errors),
                  max_gate_subsequence_discrepancy_nats=max(gate_errors, default=0.))
    assert max(checks.values()) < 1e-7, checks
    result["checks"] = checks
    return result


if __name__ == "__main__":
    result = crosscheck(collect())
    (HERE / "continuation_marginals.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
    print(json.dumps({k:result[k] for k in ("cut","scored","total_nats","local_minus_fixed","checks")}, indent=2))
