"""Integrate the fixed bank's entire deployment likelihood in each warm leaf.

This calculation never forecasts with or updates the online fixed bank. It uses
the common warm-tree fit, chronological online FTRL and published data adapters.
Evaluate candidate j by integrating each side separately, then multiplying.
Integrate the parent and all candidate likelihoods with their commissioning prior.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np

from prior_deployments import (CalibratedGrowth, FEATURE_NAMES, OnlineLogistic, beijing_rows,
                               bicycle_rows, jersey_rows, traffic_rows)

HERE = Path(__file__).resolve().parent
OFFSETS = np.array([-2., -1., 0., 1., 2.])


def integrate(log_weights, log_likelihoods):
    """Log of the likelihood averaged over the normalized initial posterior."""
    return np.logaddexp.reduce(log_weights + log_likelihoods, axis=-1) - np.logaddexp.reduce(log_weights, axis=-1)


def bank_marginal(rows):
    base = OnlineLogistic()
    warm = CalibratedGrowth(len(FEATURE_NAMES))
    routed = {}
    n_warm = n = 0
    for _, tags, bits, y, deployed in rows:
        q = base.forecast(tags)
        if not deployed:
            n_warm += 1
            _, leaf = warm.forecast(q, bits)
            warm.update(q, bits, y, leaf)
        else:
            n += 1
            node = 0
            while isinstance(warm.nodes[node], tuple):
                feature, left = warm.nodes[node]
                node = left + int(bits[feature])
            logit = math.log(q) - math.log1p(-q)
            routed.setdefault(node, []).append((logit, y, bits))
        base.update(tags, q, y)

    total = frozen = ftrl = 0.
    for node, rows in routed.items():
        logits, labels, bits = zip(*rows)
        leaf = warm.nodes[node]
        shifted = np.array(logits)[:, None] + OFFSETS
        inc = -np.logaddexp(0., shifted*(1-2*np.array(labels)[:, None]))
        bits = np.array(bits, dtype=bool)
        # Work with whole-path log likelihoods in nats, including the base
        # likelihood. Previous training sets the prior only.
        side_increment = np.stack([
            np.stack([inc[bits[:,j] == s].sum(axis=0) for s in (False, True)])
            for j in range(warm.j)
        ])
        parent = integrate(leaf.weights, inc.sum(axis=0))
        branches = integrate(leaf.searches, side_increment).sum(axis=1)
        half_parent = parent - math.log(2)
        half_branches = np.logaddexp.reduce(branches) - math.log(2*warm.j)
        total -= np.logaddexp(half_parent, half_branches)
        frozen -= parent
        ftrl -= inc[:, 2].sum()
    return dict(warmup=n_warm, deployed=n, bank_total_nats=float(total),
                ftrl_total_nats=float(ftrl), frozen_total_nats=float(frozen),
                vs_frozen=dict(nats_saved=float(frozen-total), percent_saved=float(100*(frozen-total)/frozen)),
                vs_ftrl=dict(nats_saved=float(ftrl-total), percent_saved=float(100*(ftrl-total)/ftrl)))


def check_reference(result, reference_bank, reference_ftrl, reference_frozen):
    errors = [abs(result[key]-target) for key,target in (
        ("bank_total_nats",reference_bank), ("ftrl_total_nats",reference_ftrl),
        ("frozen_total_nats",reference_frozen))]
    assert max(errors) < 1.e-7, errors
    result["online_bank_error_nats"] = errors[0]
    result["max_control_error_nats"] = max(errors[1:])


def vs_shared(check, shared):
    return {m:{"nats_saved":n-check["bank_total_nats"],
               "percent_saved":100*(n-check["bank_total_nats"])/n} for m,n in shared.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--historical-only", action="store_true",
                        help="Print the four pre-existing deployments while Jersey inputs are pending.")
    args = parser.parse_args()
    history = json.loads((HERE / "prior_deployments.json").read_text())["deployments"]
    streams = {"Washington":bicycle_rows("Washington"), "Seoul":bicycle_rows("Seoul"),
               "I-94":traffic_rows(), "Beijing":beijing_rows()}
    checks = {}
    for city, rows in streams.items():
        checks[city] = bank_marginal(rows)
        ref = history[city]
        check_reference(checks[city], ref["fixed_bank_secondary"]["total_nats"], ref["ftrl"], ref["frozen"])
        checks[city]["vs_detector_shared"] = vs_shared(checks[city], {
            m:study["shared"] for m,study in ref["detector"].items()
        })
    if not args.historical_only:
        checks["Jersey City"] = bank_marginal(jersey_rows())
        online = json.loads((HERE / "jersey_bank_online.json").read_text())
        primary = json.loads((HERE.parent / "evaluation/results.json").read_text())
        totals = primary["overall"]["cumulative_log_loss"]
        check_reference(checks["Jersey City"], online["online_fixed_bank_nats"], totals["ftrl"], totals["frozen"])
        checks["Jersey City"]["vs_detector_shared"] = vs_shared(checks["Jersey City"], {
            m:totals[m+"_shared"] for m in ("lifetime","reset_once","epoch")
        })
        checks["Jersey City"]["source"] = {
            "amendment":"Verified cross-month duplicates retained in their proper start month.",
            "hourly_counts_sha256":primary["hourly_counts_sha256"],
        }
        assert checks["Jersey City"]["deployed"] == online["n"] == 8782
        (HERE / "bank_marginals.json").write_text(json.dumps(checks, indent=2, allow_nan=False)+"\n")
    print(json.dumps(checks, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
