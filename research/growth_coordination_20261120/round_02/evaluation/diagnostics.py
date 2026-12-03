"""Deployment-only accounting for the five paired forecast paths."""

from collections import Counter
import math


ARMS = ("ftrl", "hard", "frozen", "local", "global")
PAIRS = (("local", "global"), ("local", "frozen"), ("local", "hard"),
         ("local", "ftrl"), ("hard", "frozen"))
LOG_TWO = math.log(2)
LOSS_TOLERANCE = 1e-7  # Absolute cumulative nats, including summation roundoff.


def _totals():
    return dict.fromkeys(ARMS, 0.0)


def _differences(losses):
    return {f"{a}_minus_{b}": losses[a] - losses[b] for a, b in PAIRS}


def _loss(p, y):
    return -math.log(p) if y else -math.log1p(-p)


def _mixture_loss(loss_a, loss_b):
    """Equal-prior joint marginal for two cumulative expert losses."""
    return min(loss_a, loss_b) + LOG_TWO - math.log1p(math.exp(-abs(loss_a - loss_b)))


def _buffers(tree):
    leaves = [node for node in tree.nodes if not isinstance(node, tuple)]
    weights = sum(leaf.weights.nbytes for leaf in leaves)
    search = sum(leaf.searches.nbytes + leaf.branch_counts.nbytes + leaf.null_grid.nbytes
                 for leaf in leaves)
    index = tree.arange.nbytes
    return {"leaves": len(leaves), "served_weights_bytes": weights,
            "allocated_search_arrays_bytes": search, "candidate_index_bytes": index,
            "total_bytes": weights + search + index}


class Diagnostics:
    """Call observe before the models update, then promote after any hard split."""

    def __init__(self, frozen_tree):
        self.cut_buffers = _buffers(frozen_tree)
        self.by_leaf = {
            node_id: {"cut_leaf": node_id, "n": 0, "cumulative_log_loss": _totals()}
            for node_id, node in enumerate(frozen_tree.nodes) if not isinstance(node, tuple)
        }
        self.cut_seen = frozen_tree.seen
        self.cut_width = len(self.by_leaf)
        if frozen_tree.cap != self.cut_width:
            raise ValueError("freeze the copied tree at its current width before starting")
        self.j = frozen_tree.j
        self.n = self.uncapped_rows = self.leaf_visits = 0
        self.peak_width = self.cut_width
        self.gate_depth_counts = Counter()
        self.gates = {}
        self.root_gates = 0
        self.last_fixed = self.last_hard = self.last_gate = None
        self.losses = _totals()
        self.max_errors = Counter()

    def _check(self, name, a, b, tol=LOSS_TOLERANCE):
        error = abs(a - b)
        if not error <= tol:
            raise AssertionError(f"{name} at deployment case {self.n}: {a} vs {b}")
        self.max_errors[name] = max(self.max_errors[name], error)

    def observe(self, fixed_leaf, visit, probabilities, losses, width, cap, y, local_model):
        self.n += 1
        if visit.seen != self.cut_seen + self.n - 1:
            raise ValueError("forecast visit out of chronological sequence")
        if width != self.cut_width + len(self.gates) or cap != local_model.hard.cap:
            raise ValueError("inconsistent hard-tree budget or missed promotion")
        self.leaf_visits += width
        self.peak_width = max(self.peak_width, width)
        self.uncapped_rows += int(width < cap)
        self.gate_depth_counts[len(visit.steps)] += 1
        self.last_fixed, self.last_hard = fixed_leaf, visit.leaf_id
        self.last_gate = visit.steps[-1].node_id if visit.steps else None
        group = self.by_leaf[fixed_leaf]
        group["n"] += 1
        for arm in ARMS:
            self._check("forecast_loss", losses[arm], _loss(probabilities[arm], y), 1e-12)
            self.losses[arm] += losses[arm]
            group["cumulative_log_loss"][arm] += losses[arm]

        self._check("hard_probability", probabilities["hard"], visit.hard_probability, 1e-12)
        if visit.steps:
            top = visit.steps[0]
            if top.node_id != fixed_leaf:
                raise AssertionError("top retained parent must be the warmed leaf")
            self._check("top_parent_probability", top.parent_probability,
                        probabilities["frozen"], 1e-12)
        else:
            self._check("untouched_frozen_probability", probabilities["hard"],
                        probabilities["frozen"], 1e-12)

        # Each child forecast already includes all gate mixtures below it.
        served = probabilities["local"]
        for step in visit.steps:
            gate = local_model.gates[step.node_id]
            parent_p, child_p = step.parent_probability, step.child_probability
            self._check("gate_probability", served, (1-gate.child_weight)*parent_p
                        + gate.child_weight*child_p, 1e-12)
            row = self.gates[step.node_id]
            self._check("gate_log_odds", gate.log_child_odds, row["log_odds_from_labels"])
            parent_loss, child_loss = _loss(parent_p, y), _loss(child_p, y)
            row["subsequent_visits"] += 1
            row["parent_nats"] += parent_loss
            row["child_subtree_nats"] += child_loss
            row["mixture_nats"] += _loss(served, y)
            row["log_odds_from_labels"] += parent_loss - child_loss
            self._check("gate_joint_loss", row["mixture_nats"],
                        _mixture_loss(row["parent_nats"], row["child_subtree_nats"]))
            served = child_p
        self._check("route_ends_at_hard_leaf", served, probabilities["hard"], 1e-12)

        self._check("global_joint_loss", self.losses["global"],
                    _mixture_loss(self.losses["hard"], self.losses["frozen"]))
        if len(self.gates) <= 1:
            self._check("local_global_at_most_one_gate", probabilities["local"],
                        probabilities["global"], 1e-11)
        for comparator, gates in (("hard", len(self.gates)), ("frozen", self.root_gates)):
            bound = self.losses[comparator] + gates * LOG_TWO
            if self.losses["local"] > bound + LOSS_TOLERANCE:
                raise AssertionError(f"local versus {comparator} prefix bound exceeded")

    def promote(self, event):
        node = event["node"]
        if (node in self.gates or node != self.last_hard or event["cut_leaf"] != self.last_fixed
                or event["sample"] != self.cut_seen + self.n):
            raise ValueError("promotion does not correspond to the last scored forecast")
        if (self.last_gate is None) != (node == self.last_fixed):
            raise AssertionError("promotion ancestry and frozen routing disagree")
        self.root_gates += int(self.last_gate is None)
        self.gates[node] = {
            **event, "parent_gate_node": self.last_gate, "subsequent_visits": 0,
            "parent_nats": 0.0, "child_subtree_nats": 0.0, "mixture_nats": 0.0,
            "log_odds_from_labels": 0.0,
        }

    def finish(self, local_model, frozen_tree):
        if not self.n:
            raise ValueError("empty deployment")
        if self.gates.keys() != local_model.gates.keys():
            raise ValueError("registered gates differ from fitted gates")
        if frozen_tree.seen != self.cut_seen + self.n or local_model.hard.seen != frozen_tree.seen:
            raise ValueError("arms were not updated on all scored rows")
        by_leaf = []
        for row in self.by_leaf.values():
            by_leaf.append({**row, "differences": _differences(row["cumulative_log_loss"])})
        for arm in ARMS:
            self._check("cut_leaf_partition", sum(x["cumulative_log_loss"][arm] for x in by_leaf),
                        self.losses[arm])
        gates = []
        for node, row in self.gates.items():
            gate = local_model.gates[node]
            self._check("gate_log_odds", gate.log_child_odds, row["log_odds_from_labels"])
            gates.append({**row, "final_child_weight": gate.child_weight,
                          "final_log_child_odds": gate.log_child_odds,
                          "child_minus_parent_nats": row["child_subtree_nats"] - row["parent_nats"],
                          "mixture_minus_parent_nats": row["mixture_nats"] - row["parent_nats"],
                          "mixture_minus_child_nats": row["mixture_nats"] - row["child_subtree_nats"]})
        self._check("all_gates_telescope_local_minus_hard",
                    sum(g["mixture_minus_child_nats"] for g in gates),
                    self.losses["local"]-self.losses["hard"])
        self._check("top_gates_partition_local_minus_frozen",
                    sum(g["mixture_minus_parent_nats"] for g in gates if g["parent_gate_node"] is None),
                    self.losses["local"]-self.losses["frozen"])
        hard, frozen = _buffers(local_model.hard), _buffers(frozen_tree)
        if frozen != self.cut_buffers or hard["leaves"] != self.cut_width + len(gates):
            raise AssertionError("final hard or frozen allocations are inconsistent")
        gate_bytes = sum(g.weights.nbytes + 8 for g in local_model.gates.values())
        parent_updates = sum(g["subsequent_visits"] for g in gates)
        if parent_updates != sum(k*v for k, v in self.gate_depth_counts.items()):
            raise AssertionError("gate/update accounting disagrees")
        searches = self.j * self.uncapped_rows
        # Standalone arms each pay once for their own incoming FTRL. The paired
        # replay shares it and also reuses hard forecasts inside the local arm.
        by_arm = {}
        for arm, leaves_updated, sides, parents, storage in (
                ("ftrl", 0, 0, 0, 0),
                ("hard", self.n, searches, 0, hard["total_bytes"]),
                ("frozen", self.n, 0, 0, frozen["total_bytes"]),
                ("local", self.n, searches, parent_updates, hard["total_bytes"]+gate_bytes),
                ("global", 2*self.n, searches, 0, hard["total_bytes"]+frozen["total_bytes"]+8)):
            by_arm[arm] = {
                "routed_leaf_forecasts_and_updates": leaves_updated,
                "candidate_side_updates": sides,
                "retained_parent_forecasts_and_updates": parents,
                "mixture_weight_updates": parent_updates if arm == "local" else self.n if arm == "global" else 0,
                "final_tree_and_mixture_numeric_bytes": storage,
            }
        cost = {
            "standalone_arms": by_arm, "rows": self.n, "candidates_per_leaf": self.j,
            "growing_rows_below_cap_at_update": self.uncapped_rows,
            "mean_growing_leaves_before_forecast": self.leaf_visits / self.n,
            "peak_growing_leaves_before_forecast": self.peak_width,
            "peak_growing_leaves_including_final_update": hard["leaves"],
            "cut_tree": self.cut_buffers, "final_hard_tree": hard, "final_frozen_tree": frozen,
            "retained_gate_numeric_bytes": gate_bytes,
            "rows_with_any_gate": self.n - self.gate_depth_counts[0],
            "rows_by_number_of_gates_on_path": dict(sorted(self.gate_depth_counts.items())),
            "maximum_gates_on_one_path": max(self.gate_depth_counts),
            "scope": "Standalone marginal tree and mixture resources beyond each arm's FTRL. "
                     "Numeric bytes count leaf and index buffers plus 8 per mixture log odds. "
                     "Frozen trees retain inactive search arrays. Routing and event records, "
                     "Python/NumPy headers, diagnostics, temporaries and the baseline are excluded.",
        }
        return {"by_cut_leaf": by_leaf, "gates": gates, "cost": cost,
                "checks": {"checked_prefixes": self.n, "cumulative_tolerance_nats": LOSS_TOLERANCE,
                           "max_absolute_errors": dict(self.max_errors)}}
