"""Synthetic frozen-panel checks. Run with .venv/bin/python -B and this file.

No data files, forecast ledgers or trial code are accessed.
"""
import copy
import json
import math
from pathlib import Path
import pickle
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "round_04/prototype"))
from bank_growth import BankGrowth, CalibratedGrowth


def log_obs(p, y):
    return math.log(p) if y else math.log1p(-p)


def log_sum(log_values):
    largest = max(log_values)
    return largest + math.log(math.fsum(math.exp(x - largest) for x in log_values))


def weights(log_odds):
    # Return parent and child weights from log(child/parent).
    norm = log_sum([0, log_odds])
    return math.exp(-norm), math.exp(log_odds - norm)


def losses(ps, labels):
    return -math.fsum(log_obs(p, y) for p, y in zip(ps, labels, strict=True))


def contrast_interval(local, fixed, labels):
    # Local minus fixed loss is log(fixed outcome mass/local outcome mass).
    contrasts = [[log_obs(f, y) - log_obs(l, y) for y in (0, 1)]
                 for l, f in zip(local, fixed, strict=True)]
    lower = math.fsum(min(row) for row in contrasts)
    upper = math.fsum(max(row) for row in contrasts)
    for bound, select in ((lower, min), (upper, max)):
        target = [row.index(select(row)) for row in contrasts]
        assert abs((losses(local, target) - losses(fixed, target)) - bound) < 1e-10
    actual = losses(local, labels) - losses(fixed, labels)
    assert lower - 1e-10 <= actual <= upper + 1e-10
    return {"lower": lower, "upper": upper, "local_minus_fixed": actual}


def marginals_joint(rows, labels, prior):
    """Check the sealed marginals and the joint by a separate posterior update."""
    assert abs(sum(prior) - 1) < 1e-14
    learner = [math.log(w) for w in prior]
    online = 0.
    marginal = []
    for arm_ps, y in zip(rows, labels, strict=True):
        marginal.append(sum(w * p for w, p in zip(prior, arm_ps)))
        posterior = [math.exp(x - log_sum(learner)) for x in learner]
        online -= log_obs(sum(w * p for w, p in zip(posterior, arm_ps)), y)
        learner = [x + log_obs(p, y) for x, p in zip(learner, arm_ps)]
    arms = [losses(col, labels) for col in zip(*rows)]
    joint = -log_sum([math.log(w) - l for w, l in zip(prior, arms)])
    issued = losses(marginal, labels)
    assert abs(joint - online) < 1e-9
    return {"arm_losses": arms, "issued_marginal_loss": issued, "one_draw_joint_loss": joint,
            "feedback_on_frozen_arms_loss": online, "issued_minus_joint": issued - joint,
            "issued_over_best_arm": issued - min(arms)}, marginal


def abstract():
    p = 0.9
    rows = [[p, 1 - p]] * 8
    same, _ = marginals_joint(rows, [1] * 8, (0.5, 0.5))
    balanced, _ = marginals_joint(rows, [1, 0] * 4, (0.5, 0.5))
    assert abs(same["issued_over_best_arm"] - 8 * math.log(2 * p)) < 1e-12
    assert same["issued_minus_joint"] > 0 > balanced["issued_minus_joint"]
    return {"probabilities": rows[0], "all_ones_8": same, "alternating_8": balanced}


def trained(n):
    # Round-one two-level synthetic fixture opens the root at 32 and its left
    # child at 115. All learning here precedes the issue snapshot.
    model = BankGrowth(CalibratedGrowth(2))
    for i in range(n):
        bits = (i % 2, i // 2 % 2)
        base = (0.35, 0.45, 0.55, 0.65, 0.5)[i % 5]
        y = bits[0] if i < 64 else int(any(bits))
        _, visit = model.forecast(base, bits)
        model.update(base, bits, y, visit)
    assert [e["sample"] for e in model.tree.events] == ([32] if n == 32 else [32, 115])
    return model


def first_gate():
    model = trained(32)
    assert model.global_log_odds == model.gate_odds[0] == 0
    serialized = pickle.dumps(model)
    rows, ps = [], []
    for _ in range(744):
        p, visit = model.forecast(0.5, (1, 0))
        assert p == visit.global_probability
        rows.append([visit.fixed_probability, visit.hard_probability])
        ps.append(p)
    assert pickle.dumps(model) == serialized
    result, reference = marginals_joint(rows, [1] * len(rows), (0.5, 0.5))
    assert np.max(np.abs(np.array(reference) - ps)) < 1e-14
    per_row = math.log(rows[0][0] / ps[0])
    first = math.floor(math.log(2) / per_row) + 1
    assert first == 7
    interval = contrast_interval(ps, [row[0] for row in rows], [1] * len(rows))
    assert abs(interval["local_minus_fixed"] - interval["upper"]) < 1e-10
    return {"rows": len(rows), "base": 0.5, "bits": [1, 0], "all_labels": 1,
            "first_row_probabilities_fixed_hard_local": rows[0] + [ps[0]],
            "first_prefix_above_ln2": first, "regret_at_previous_prefix": (first - 1) * per_row,
            "regret_at_crossing": first * per_row, "sharp_local_minus_fixed_interval": interval,
            **result}


def bank_p(bank, base, bits):
    """Read bank parameters, reconstruct pre-label probability from scratch."""
    g = np.arange(-2., 3.)
    q = base / (base + (1 - base) * np.exp(-g))
    w = np.vstack([bank.incumbent, *(bank.sides[j, b] for j, b in enumerate(bits))])
    r = np.exp(w - w.max(axis=1, keepdims=True))
    probs = (r * q).sum(axis=1) / r.sum(axis=1)
    a = np.exp(bank.log_odds - bank.log_odds.max())
    return float(a @ probs / a.sum())


def nested():
    model = trained(115)
    serialized = pickle.dumps(model)
    parent, child = weights(model.gate_odds[0])
    stop, cont = weights(model.gate_odds[1])
    prior = [parent, child * stop, child * cont]
    monthsize = 96
    covariates = [((0.3, 0.5, 0.7)[i % 3], (i % 2, i // 2 % 2)) for i in range(monthsize)]
    issues, rows, paths = [], [], []
    for b, bits in covariates:
        p, step = model.forecast(b, bits)
        fixed, middle = [bank_p(model.banks[node], b, bits) for node in [0, 1 + bits[0]]]
        hard = bank_p(model.banks[step.leaf_id], b, bits)
        assert max(abs(fixed - step.fixed_probability), abs(hard - step.hard_probability)) < 1e-14
        rows.append([fixed, middle, hard])
        issues.append(p)
        paths.append(step.steps)
    assert pickle.dumps(model) == serialized
    # All labels are possible. Cycle between the two contexts' original rule
    # and its reversal to expose differences between issued and replayed scores.
    labels = [int(any(bits)) ^ (i // 24 % 2) for i, (_, bits) in enumerate(covariates)]
    result, reference = marginals_joint(rows, labels, prior)
    assert np.max(np.abs(np.array(reference) - issues)) < 1e-14
    interval = contrast_interval(issues, [row[0] for row in rows], labels)
    outside = next(i for i, (p, (f, _, h)) in enumerate(zip(issues, rows))
                   if p > max(f, h) + 1e-6 or p < min(f, h) - 1e-6)
    f, m, h = rows[outside]
    witness = {"panel_visit": outside + 1, "bits": covariates[outside][1],
               "base": covariates[outside][0], "fixed": f, "middle": m, "hard": h,
               "local": issues[outside]}
    checked = {}
    for choice, name in enumerate(("root_stop", "left_stop", "continue_all")):
        gate_terms = [0., 0.]
        costs = [0., 0.]
        counts = [0, 0]
        for p, steps, y in zip(issues, paths, labels):
            root = steps[0]
            selected = root.parent_probability if choice == 0 else root.child_probability
            gate_terms[0] += log_obs(selected, y) - log_obs(p, y)
            costs[0] -= math.log(parent if choice == 0 else child)
            counts[0] += 1
            if choice > 0 and len(steps) == 2:
                sub = steps[1]
                selected = sub.parent_probability if choice == 1 else sub.child_probability
                gate_terms[1] += log_obs(selected, y) - log_obs(root.child_probability, y)
                costs[1] -= math.log(stop if choice == 1 else cont)
                counts[1] += 1
        regret = result["issued_marginal_loss"] - result["arm_losses"][choice]
        assert abs(sum(gate_terms) - regret) < 1e-11
        assert all(v <= bound + 1e-12 for v, bound in zip(gate_terms, costs))
        checked[name] = {"visits_per_gate": counts, "signed_regret_per_gate": gate_terms,
                         "negative_log_weights_per_visit_summed": costs, "total_regret": regret}

    live = copy.deepcopy(model)
    replay_ps = []
    for (b, bits), y in zip(covariates, labels):
        p, visit = live.forecast(b, bits)
        replay_ps.append([visit.fixed_probability, visit.hard_probability, visit.global_probability, p])
        live.update(b, bits, y, visit)
    actual = [losses(col, labels) for col in zip(*replay_ps)]
    gprior = weights(model.global_log_odds)
    replay_identity = -log_sum([math.log(w) - l for w, l in zip(gprior, actual[:2])])
    assert abs(actual[2] - replay_identity) < 1e-10
    assert pickle.dumps(model) == serialized
    return {"model_seen_at_issue": model.tree.seen, "rows": monthsize,
            "three_pruning_weights": prior, **result, "pruning_gate_decompositions": checked,
            "sharp_local_minus_fixed_interval": interval, "outside_endpoint_example": witness,
            "updated_replay_losses_fixed_hard_global_local": actual,
            "replay_seen_after_training": live.tree.seen}


if __name__ == "__main__":
    print(json.dumps({"two_arms": abstract(), "trained_first_split": first_gate(),
                      "trained_nested": nested()}, indent=2, allow_nan=False))
