"""Independent count-based scoring of a nested bank, a fixed bank and a fixed 2x2 table.

Run with .venv/bin/python -B and this path. Add --prototype to replay the first
2,048 predictions of the first seed in each condition through the deployed model.
"""
import argparse
import importlib.util
import json
import math
from pathlib import Path
import sys

import numpy as np


FOLDER = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("count_likelihood", FOLDER.parents[1] / "theory/check_delay.py")
count_likelihood = importlib.util.module_from_spec(spec)
spec.loader.exec_module(count_likelihood)
G = np.arange(-2., 3)
Q = 1 / (1 + np.exp(-G))
FINE = 1 / (1 + np.exp(-np.arange(-2, 2.01, 0.125)))
WARM, POST = 256, 32768
SEEDS = range(419000, 419016)


def ce(p, q):
    return -p * np.log(q) - (1 - p) * np.log1p(-q)


def theory(table):
    def best(p, grid):
        return float(ce(p, grid).min())

    def split(parent, children):
        return best(parent, FINE) - np.mean([best(p, Q) for p in children]) - 1 / 2048

    means = [table.mean(axis=1 - j) for j in range(2)]
    shared = table.mean()
    component_losses = [best(shared, Q)] + [np.mean([best(p, Q) for p in m]) for m in means]
    fixed = min(component_losses)
    oracle = float(ce(table, table).mean())
    return {"table": table.tolist(), "root_component_cross_entropies": component_losses,
            "root_proposal_slopes": [split(shared, m) for m in means],
            "child_slopes_after_x": [split(np.mean(row), row) for row in table],
            "fixed_limit": fixed, "refined_limit": oracle, "four_cell_limit": oracle,
            "fixed_bank_approximation_loss": fixed - oracle}


def before(y):
    return np.r_[0, np.cumsum(y)[:-1]] if len(y) else y


def offset_p(y, prior=(0, 0)):
    n = prior[0] + np.arange(len(y))
    k = prior[1] + before(y)
    logits = (k - n / 2)[:, None] * G - n[:, None] * np.log(np.cosh(G / 2))
    odds = np.exp(logits - logits.max(axis=1, keepdims=True))
    return (odds * Q).sum(axis=1) / odds.sum(axis=1)


def posterior_mix(y, forecasts, prior):
    # Each row's model odds only see earlier labels. All components train even
    # when their posterior weight becomes small.
    ps = np.column_stack(forecasts)
    logs = np.zeros_like(ps)
    logs[1:] = np.cumsum(np.where(y[:-1, None], np.log(ps[:-1]), np.log1p(-ps[:-1])), axis=0)
    logs += np.log(prior)
    w = np.exp(logs - logs.max(axis=1, keepdims=True))
    return (w * ps).sum(axis=1) / w.sum(axis=1)


def totals(y):
    return len(y), int(y.sum())


def predict_bank(bits, y, incumbent, warm_bits, warm_y):
    forecasts = [offset_p(y, incumbent)]
    for j in range(2):
        p = np.empty(len(y))
        for side in (0, 1):
            active = bits[:, j] == side
            p[active] = offset_p(y[active], totals(warm_y[warm_bits[:, j] == side]))
        forecasts.append(p)
    return posterior_mix(y, forecasts, [0.5, 0.25, 0.25])


def proposal(bits, y, depth):
    n = np.arange(1, len(y) + 1)
    k = np.cumsum(y)
    scores = []
    for j in range(2):
        b = bits[:, j]
        n1, k1 = np.cumsum(b), np.cumsum(b * y)
        s = count_likelihood.score(n - n1, k - k1, n1, k1)
        scores.append(np.where(np.minimum(n - n1, n1) >= 16, s, -np.inf))
    scores = np.column_stack(scores)
    threshold = math.log(2 / 0.05 * 2**depth * (depth + 1) * (depth + 2))
    hits = np.flatnonzero(scores.max(axis=1) >= threshold)
    if len(hits):
        t = hits[0]
        return int(t + 1), int(scores[t].argmax())
    return None


def sample(seed, table):
    rng = np.random.Generator(np.random.PCG64(seed))
    t = np.arange(WARM)
    bits = np.vstack((np.column_stack((t % 2, t // 2 % 2)), rng.integers(0, 2, size=(POST, 2))))
    p = table[bits[WARM:, 0], bits[WARM:, 1]]
    y = np.r_[t // 4 % 2, rng.random(POST) < p].astype(int)
    return bits, y, p


def forecasts(bits, y):
    events = []
    root_fixed = once = None

    def visit(rows, depth, incumbent, warm_rows):
        nonlocal root_fixed, once
        node = predict_bank(bits[rows], y[rows], incumbent, bits[warm_rows], y[warm_rows])
        hard, local = node.copy(), node.copy()
        if depth == 0:
            root_fixed, once = node, node.copy()
        all_rows = np.r_[warm_rows, rows]
        trigger = proposal(bits[all_rows], y[all_rows], depth)
        if trigger:
            n, j = trigger
            assert n > len(warm_rows)
            t = n - len(warm_rows)
            events.append((int(all_rows[n - 1]) + 1, j, depth))
            history = all_rows[:n]
            for side in (0, 1):
                target = np.flatnonzero(bits[rows[t:], j] == side) + t
                # Inherit the *proposal* shadow on this side, through the trigger.
                inherited = totals(y[history[bits[history, j] == side]])
                c_node, c_hard, c_local = visit(rows[target], depth + 1, inherited, rows[:0])
                hard[target], local[target] = c_hard, c_local
                if depth == 0:
                    once[target] = c_node
            local[t:] = posterior_mix(y[rows[t:]], [node[t:], local[t:]], [0.5, 0.5])
        return node, hard, local

    rows = np.arange(len(y))
    post = rows[WARM:]
    _, hard, local = visit(post, 0, totals(y[:WARM]), rows[:WARM])
    full = np.empty(len(post))
    for a in (0, 1):
        for b in (0, 1):
            mask = (bits[:, 0] == a) & (bits[:, 1] == b)
            active = mask[post]
            full[active] = offset_p(y[post[active]], totals(y[:WARM][mask[:WARM]]))
    return {"fixed": root_fixed, "first_refinement_only": once, "hard": hard, "local": local,
            "global": posterior_mix(y[post], [root_fixed, hard], [0.5, 0.5]),
            "fixed_four_cell": full}, sorted(events)


def audit(bits, y, reference, events):
    sys.path.insert(0, str(FOLDER.parent / "prototype"))
    from bank_growth import BankGrowth
    from branch import CalibratedGrowth

    tree = CalibratedGrowth(2)
    for b, label in zip(bits[:WARM], y[:WARM]):
        _, leaf = tree.forecast(0.5, b)
        tree.update(0.5, b, int(label), leaf)
    assert not tree.events
    model = BankGrowth(tree)
    err = 0.
    inheritance_error = 0.
    histories = {0: list(range(WARM))}
    n = 2048
    for i in range(n):
        b, label = bits[WARM + i], int(y[WARM + i])
        p, ticket = model.forecast(0.5, b)
        recorded = [ticket.fixed_probability, ticket.hard_probability, ticket.global_probability, p]
        err = max(err, *(abs(a - reference[k][i]) for a, k in
                         zip(recorded, ["fixed", "hard", "global", "local"])))
        leaf = ticket.leaf_id
        histories[leaf].append(WARM + i)
        old_events = len(model.tree.events)
        model.update(0.5, b, label, ticket)
        if len(model.tree.events) > old_events:
            j, first = model.tree.nodes[leaf]
            history = np.array(histories.pop(leaf))
            for side in (0, 1):
                rows = history[bits[history, j] == side]
                m, k = totals(y[rows])
                expected = (k - m / 2) * G - m * np.log(np.cosh(G / 2))
                bank = model.banks[first + side]
                inheritance_error = max(inheritance_error, float(np.max(np.abs(bank.incumbent - expected))))
                assert np.all(bank.sides == 0)
                assert np.allclose(np.exp(bank.log_odds), [0.5, 0.25, 0.25], rtol=1e-14, atol=0)
                histories[first + side] = []
    actual = [(e["sample"], e["feature"], e["depth"]) for e in model.tree.events]
    assert actual == [e for e in events if e[0] <= WARM + n] and err < 1e-8 and inheritance_error < 1e-8
    return {"visits": n, "events_as_absolute_visit_feature_depth": actual, "max_forecast_error": err,
            "max_inherited_log_weight_error": inheritance_error}


def condition(table, compare):
    losses, tails, detections = [], [], []
    prototype = None
    for seed in SEEDS:
        bits, y, oracle = sample(seed, table)
        ps, events = forecasts(bits, y)
        ps["oracle"] = oracle
        preq = {k: ce(y[WARM:], p) for k, p in ps.items()}
        losses.append({k: v.mean() for k, v in preq.items()})
        tails.append({k: v[POST // 2:].mean() for k, v in preq.items()})
        detections.append(events)
        if seed == SEEDS.start and compare:
            prototype = audit(bits, y, ps, events)
    def average(rows):
        return {k: float(np.mean([r[k] for r in rows])) for k in rows[0]}
    after_cut = [[t - WARM for t, j, d in events] for events in detections]
    tail_gap = [r["fixed"] - r["first_refinement_only"] for r in tails]
    return {"population": theory(table), "mean_prequential_loss": average(losses),
            "last_half_mean_prequential_loss": average(tails),
            "last_half_fixed_minus_first_refinement_mean": float(np.mean(tail_gap)),
            "last_half_fixed_minus_first_refinement_seed_se": float(np.std(tail_gap, ddof=1) / math.sqrt(len(SEEDS))),
            "root_promotions": sum(bool(e) for e in detections),
            "root_winner_counts": [sum(bool(e) and e[0][1] == j for e in detections) for j in (0, 1)],
            "per_seed_delays_since_change": after_cut,
            "production_check": prototype}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prototype", action="store_true")
    args = parser.parse_args()
    lo, hi = Q[0], Q[-1]
    out = {"warm": WARM, "post": POST, "seeds": [SEEDS.start, SEEDS.stop - 1],
           "noisy_and": condition(np.array([[lo, lo], [lo, hi]]), args.prototype),
           "one_step": condition(np.array([[lo, lo], [hi, hi]]), args.prototype)}
    print(json.dumps(out, indent=2, allow_nan=False))
