"""Run from project root with .venv/bin/python -B followed by this script's path.

All inputs are deterministic. Print the checks as JSON. Losses use natural logs.
"""
import copy
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "reversible"))
from reversible import CalibratedGrowth, ReversibleGrowth


def loss(p, y):
    return -math.log(p) if y else -math.log1p(-p)


def sum_loss(losses, priors):
    """Negative log of the portfolio's wealth, computed in shifted log space."""
    low = min(losses)
    return low - math.log(sum(w * math.exp(low - x) for w, x in zip(priors, losses)))


def weighted_p(forecasts, losses):
    low = min(losses)
    weights = [math.exp(low - x) for x in losses]
    return sum(w * p for w, p in zip(weights, forecasts)) / sum(weights)


class Offset:
    """Independent five-expert forecast, scoring absolute Bernoulli probabilities."""
    def __init__(self):
        self.losses = [0.] * 5

    def probs(self, base):
        return [base / (base + (1 - base) * math.exp(-g)) for g in range(-2, 3)]

    def predict(self, base):
        return weighted_p(self.probs(base), self.losses)

    def update(self, base, y):
        for i, p in enumerate(self.probs(base)):
            self.losses[i] += loss(p, y)


def fixture(kind):
    disjoint = kind.startswith("disjoint")
    length = 544 if disjoint else (149 if kind == "nested_reversal" else 240)
    for index in range(length):
        x, z = index % 2, index // 2 % 2
        if disjoint:
            base = 0.5
            y = x if index < 32 else z
            if kind == "disjoint_mixed" and index >= 96 and x == 1:
                y = 1
        elif kind == "nested_reversal" and index >= 115:
            base, y = 0.5, int(not (x or z))
        else:
            base = (0.35, 0.45, 0.55, 0.65, 0.5)[index % 5]
            y = x if index < 64 else int(x or z)
        yield base, (x, z), y


def update_hard(model, base, bits, y):
    p, leaf = model.forecast(base, bits)
    model.update(base, bits, y, leaf)
    return p


def log_gate_probabilities(model, node_id):
    """Log (parent weight, child weight), including the unexposed prior."""
    odds = model.gates[node_id].log_child_odds if node_id in model.gates else 0.
    adjust = math.log1p(math.exp(-abs(odds)))
    return -max(odds, 0) - adjust, min(odds, 0) - adjust


def run(kind):
    disjoint = kind.startswith("disjoint")
    cut = 32 if disjoint else 0
    cap = 4 if disjoint else 3
    source = CalibratedGrowth(2, cap=cap)
    # The first 32 rows cause the natural hard root split, in all four fixtures.
    # Grandchildren inherit shadows whose histories begin on the following row.
    root = Offset()
    children = [Offset(), Offset()]
    grandchildren = [[Offset(), Offset()] for _ in range(2)]
    if disjoint:
        names = ["FF", "FH", "HF", "HH"]  # left and right deployment leaves
        priors = [0.25] * 4
        gate_ids = [1, 2]
    else:
        names = ["F", "M", "H"]  # root stop, root continue/left stop, always continue
        priors = [0.5, 0.25, 0.25]
        gate_ids = [0, 1]
    cumulative = [0.] * len(names)
    worst_error = {}
    gates = {}
    opening_rows, first_active_rows = {}, {}
    score_local = score_global = score_hard = score_frozen = 0.

    def check(name, a, b):
        error = abs(a - b)
        worst_error[name] = max(error, worst_error.get(name, 0.))
        assert error < 1e-8, (kind, t, name, a, b)

    for t, (base, bits, y) in enumerate(fixture(kind), 1):
        x, z = bits
        if t == cut + 1:
            model = ReversibleGrowth.at_deployment(source)
            hard, frozen = copy.deepcopy(source), copy.deepcopy(source)
            frozen.cap = len(frozen.events) + 1
        if t <= cut:
            update_hard(source, base, bits, y)
        else:
            # Rebuild fixed pruning forecasts without reading the gate forecasts.
            # Comparators share the actual forecast on the triggering observation.
            parent = root.predict(base)
            depth_one = children[x].predict(base) if t > 32 else parent
            if disjoint:
                active = t > (95, 96)[x]
                branch = grandchildren[x][z].predict(base) if active else depth_one
                forecasts = [branch if policy[x] == "H" else depth_one for policy in names]
                active_ids = [1 + x] if active else []
            else:
                active = x == 0 and t > 115
                branch = grandchildren[x][z].predict(base) if active else depth_one
                forecasts = [parent, depth_one, branch]
                active_ids = ([0] if t > 32 else []) + ([1] if active else [])
            p, visit = model.forecast(base, bits)
            assert [s.node_id for s in visit.steps] == active_ids
            global_p = weighted_p([forecasts[0], forecasts[-1]], [score_frozen, score_hard])
            p_h = update_hard(hard, base, bits, y)
            p_f = update_hard(frozen, base, bits, y)
            check("frozen_forecast", p_f, forecasts[0])
            check("hard_forecast", p_h, forecasts[-1])
            for i, q in enumerate(forecasts):
                cumulative[i] += loss(q, y)
            score_local += loss(p, y)
            score_global += loss(global_p, y)
            score_frozen += loss(p_f, y)
            score_hard += loss(p_h, y)
            check("local_pruning_wealth", score_local, sum_loss(cumulative, priors))
            check("global_two_arm_wealth", score_global, sum_loss([score_frozen, score_hard], [0.5, 0.5]))
            for s in visit.steps:
                first_active_rows.setdefault(s.node_id, t)
                gate = gates.setdefault(s.node_id, [0., 0., 0.])
                u = model.gates[s.node_id].child_weight
                served = (1 - u) * s.parent_probability + u * s.child_probability
                for i, q in enumerate([s.parent_probability, s.child_probability, served]):
                    gate[i] += loss(q, y)
                check("gate_wealth", gate[2], sum_loss(gate[:2], [0.5, 0.5]))
                check("gate_price", gate[2] - min(gate[:2]),
                      math.log(2) - math.log1p(math.exp(-abs(gate[0] - gate[1]))))
            old_gates = set(model.gates)
            model.update(base, bits, y, visit)
            for opening in set(model.gates) - old_gates:
                assert opening not in active_ids and model.gates[opening].log_child_odds == 0.
                opening_rows[opening] = t
            # Evaluate the posterior form of log(global wealth / local wealth)
            # in log space to preserve tiny weights in opposing directions.
            lp, lc = log_gate_probabilities(model, gate_ids[0])
            rp, rc = log_gate_probabilities(model, gate_ids[1])
            if disjoint:
                log_terms = [math.log(2) + lp + rp, math.log(2) + lc + rc]
            else:
                log_terms = [lp, math.log(2) + lc + rc]
            delta_from_weights = -sum_loss([-v for v in log_terms], [1, 1])
            check("local_minus_global_gate_formula", score_local - score_global, delta_from_weights)
        root.update(base, y)
        children[x].update(base, y)
        if t > 32:
            grandchildren[x][z].update(base, y)

    assert model.hard.events == hard.events
    expected_events = [(32, 0), (95, 1), (96, 1)] if disjoint else [(32, 0), (115, 1)]
    assert [(e["sample"], e["feature"]) for e in hard.events] == expected_events
    assert set(gates) == set(gate_ids)
    best = min(range(len(names)), key=cumulative.__getitem__)
    prices = {}
    for node_id, (parent, child, mixed) in gates.items():
        price = mixed - min(parent, child)
        prices[node_id] = {"trigger_visit": opening_rows[node_id],
                           "first_visit_using_gate": first_active_rows[node_id],
                           "posterior_child_weight": model.gates[node_id].child_weight,
                           "parent_loss": parent, "child_served_loss": child,
                           "parent_minus_child": parent - child, "price_over_better": price}
    if disjoint:
        check("sum_of_gate_prices", score_local - cumulative[best],
              sum(g["price_over_better"] for g in prices.values()))
    return {"deployment_after_visit": cut, "scored_visits": t - cut,
            "hard_opens_at_absolute_visits": [e["sample"] for e in hard.events],
            "post_cut_gate_ids": gate_ids,
            "pruning_losses": dict(zip(names, cumulative)), "pruning_priors": dict(zip(names, priors)),
            "hard_loss": score_hard, "frozen_loss": score_frozen,
            "local_loss": score_local, "global_loss": score_global,
            "local_minus_global": score_local - score_global, "best_pruning": names[best],
            "local_over_best_pruning": score_local - cumulative[best],
            "global_over_better_endpoint": score_global - min(score_frozen, score_hard),
            "gate_checks": prices, "largest_errors_over_prefixes": worst_error}


if __name__ == "__main__":
    kinds = ["disjoint_mixed", "disjoint_aligned", "nested_reversal", "nested_lasting"]
    print(json.dumps({k: run(k) for k in kinds}, indent=2, allow_nan=False))
