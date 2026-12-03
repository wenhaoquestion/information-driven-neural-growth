"""Paired prequential scoring and resource accounting for the three detector policies."""

from collections import Counter
import math


MODES = ("lifetime", "reset_once", "epoch")
COMPONENTS = ("hard", "local", "global", "shared")
ARMS = ("ftrl", "frozen") + tuple(f"{m}_{arm}" for m in MODES for arm in COMPONENTS)
PRIMARY = "epoch_shared_minus_lifetime_shared"
COMPARATORS = ("lifetime_shared", "reset_once_shared", "frozen", "ftrl")
PRIOR = (0.25, 0.25, 0.5)  # frozen, hard, recursive local


def _mixture(losses, prior):
    terms = [math.log(weight) - loss for weight, loss in zip(prior, losses)]
    high = max(terms)
    masses = [math.exp(x - high) for x in terms]
    mass = math.fsum(masses)
    return [x / mass for x in masses], -(high + math.log(mass))


def _forecast(weights, predictions):
    if min(predictions) == max(predictions):
        return predictions[0]
    weighted = math.fsum(w * p for w, p in zip(weights, predictions))
    return min(max(predictions), max(min(predictions), weighted))


def _loss(p, y):
    if not 0 < p < 1 or y not in (0, 1):
        raise ValueError("scoring requires an interior forecast and an observed binary label")
    return -math.log(p) if y else -math.log1p(-p)


class LossGroup:
    def __init__(self):
        self.n = self.positives = 0
        self.loss = dict.fromkeys(ARMS, 0.)
        self.paired = dict.fromkeys(COMPARATORS, 0.)

    def add(self, losses, y):
        self.n += 1
        self.positives += int(y)
        for arm in ARMS:
            self.loss[arm] += losses[arm]
        for ref in COMPARATORS:
            self.paired[ref] += losses["epoch_shared"] - losses[ref]

    def report(self):
        return {
            "n": self.n, "positives": self.positives, "cumulative_log_loss": self.loss.copy(),
            "mean_log_loss": {k: v/self.n if self.n else None for k, v in self.loss.items()},
            "paired_cumulative_nats": {
                f"epoch_shared_minus_{k}": v for k, v in self.paired.items()},
            "paired_mean_nats": {
                f"epoch_shared_minus_{k}": v/self.n if self.n else None for k, v in self.paired.items()},
        }


def _buffers(tree):
    leaves = [node for node in tree.nodes if not isinstance(node, tuple)]
    return {
        "served_weights_bytes": sum(leaf.weights.nbytes for leaf in leaves),
        "candidate_search_arrays_bytes": sum(leaf.searches.nbytes + leaf.branch_counts.nbytes
                                             + leaf.null_grid.nbytes for leaf in leaves),
        "candidate_index_bytes": tree.arange.nbytes,
    }


class Scoreboard:
    """Commission with the warm tree. observe() precedes every model's update()."""

    def __init__(self, cut_tree, cap=32):
        self.whole = LossGroup()
        self.months = {}
        self.periods = {}
        self.cut_groups = {
            i: LossGroup() for i, node in enumerate(cut_tree.nodes) if not isinstance(node, tuple)
        }
        self.cut_seen = cut_tree.seen
        self.cut_width = len(self.cut_groups)
        self.cut_node_count = len(cut_tree.nodes)
        self.cut_buffers = _buffers(cut_tree)
        self.j = cut_tree.j
        # A caller can pass the original warmed or capped frozen tree. The
        # actual common post-cut budget is supplied by the three fitted policies.
        self.cap = cap
        self.events = {m: [] for m in MODES}
        self.work = {m: Counter() for m in MODES}
        self.last_route = {}
        self.first_difference = dict.fromkeys(COMPARATORS)
        self.different = dict.fromkeys(COMPARATORS, 0)
        self.max_errors = Counter()
        self.epoch_at = {node: 1 for node in self.cut_groups}
        self.visits_in_epoch = dict.fromkeys(self.cut_groups, 0)
        self.epoch_boundary_now = False
        self.expected_epoch_resets = 0

    def _check(self, label, observed, expected, tolerance):
        error = abs(observed - expected)
        if not error <= tolerance:
            raise AssertionError(f"{label} at case {self.whole.n}: {observed} versus {expected}")
        self.max_errors[label] = max(error, self.max_errors[label])

    def observe(self, stamp, y, base_p, frozen_p, modes, cut_leaf=None, period=None):
        """Score one observed label and return every pre-update probability for the ledger."""
        if set(modes) != set(MODES):
            raise ValueError("expected forecasts from all three registered detectors")
        stamp = stamp if isinstance(stamp, str) else stamp.isoformat()
        case = self.whole.n + 1
        sample = self.cut_seen + case
        probs = {"ftrl": base_p, "frozen": frozen_p}
        for mode in MODES:
            shared_p, visit, width = modes[mode]
            route = visit.route
            inferred_cut = route.steps[0].node_id if route.steps else route.leaf_id
            if cut_leaf is None:
                cut_leaf = inferred_cut
            if (inferred_cut != cut_leaf or cut_leaf not in self.cut_groups
                    or route.seen != sample - 1 or width != self.cut_width + len(self.events[mode])):
                raise AssertionError(f"{mode} routing, width or observed-label clock diverged")
            self._check("frozen_component", visit.frozen_probability, frozen_p, 1e-12)
            prefix = self.whole.loss
            past_losses = (prefix["frozen"], prefix[f"{mode}_hard"], prefix[f"{mode}_local"])
            weights, _ = _mixture(past_losses, PRIOR)
            predictions = (frozen_p, visit.hard_probability, visit.local_probability)
            self._check("shared_forecast", shared_p, _forecast(weights, predictions), 1e-10)
            global_weights, _ = _mixture(past_losses[:2], (0.5, 0.5))
            probs.update({
                f"{mode}_hard": visit.hard_probability,
                f"{mode}_local": visit.local_probability,
                f"{mode}_global": _forecast(global_weights, predictions[:2]),
                f"{mode}_shared": shared_p,
            })
            if not route.steps:
                for p in (*predictions, shared_p):
                    self._check("unchanged_cut_leaf", p, frozen_p, 1e-12)
            cost = self.work[mode]
            cost["pre_forecast_leaf_sum"] += width
            cost["peak_pre_forecast_leaves"] = max(width, cost["peak_pre_forecast_leaves"])
            cost["below_cap_rows"] += int(width < self.cap)
            cost["retained_parent_visits"] += len(route.steps)
            cost["rows_with_gate"] += int(bool(route.steps))
            cost["max_gates_on_one_path"] = max(cost["max_gates_on_one_path"], len(route.steps))
            self.last_route[mode] = {
                "timestamp": stamp, "sample": sample, "deployment_case": case,
                "cut_leaf": int(cut_leaf), "node_id": int(route.leaf_id),
                "parent_gate_node": int(route.steps[-1].node_id) if route.steps else None,
            }
            if mode == "epoch":
                self.epoch_boundary_now = False
                if width < self.cap:
                    node = route.leaf_id
                    e = self.epoch_at[node]
                    self.visits_in_epoch[node] += 1
                    if self.visits_in_epoch[node] == math.ceil(128 * (1 + math.log(e))):
                        self.epoch_boundary_now = True
                        self.expected_epoch_resets += 1
                        self.epoch_at[node] += 1
                        self.visits_in_epoch[node] = 0

        losses = {arm: _loss(probs[arm], y) for arm in ARMS}
        self.whole.add(losses, y)
        month = stamp[:7]
        if month not in self.months:
            self.months[month] = LossGroup()
        self.months[month].add(losses, y)
        if period is not None:
            if period not in self.periods:
                self.periods[period] = LossGroup()
            self.periods[period].add(losses, y)
        self.cut_groups[cut_leaf].add(losses, y)
        for ref in COMPARATORS:
            if abs(probs["epoch_shared"] - probs[ref]) > 1e-12:
                self.different[ref] += 1
                if self.first_difference[ref] is None:
                    self.first_difference[ref] = {
                        "timestamp": stamp, "sample": sample, "deployment_case": case,
                        "cut_leaf": int(cut_leaf),
                    }
        for mode in MODES:
            total = self.whole.loss
            components = (total["frozen"], total[f"{mode}_hard"], total[f"{mode}_local"])
            _, shared = _mixture(components, PRIOR)
            _, global_loss = _mixture(components[:2], (0.5, 0.5))
            self._check("shared_joint_loss_nats", total[f"{mode}_shared"], shared, 1e-7)
            self._check("global_joint_loss_nats", total[f"{mode}_global"], global_loss, 1e-7)
        return probs

    def promotion(self, mode, event):
        """Call immediately after the update that added an event to the mode's tree."""
        current = self.last_route[mode]
        for key in current.keys() & event.keys():
            observed = event[key]
            if key == "timestamp" and not isinstance(observed, str):
                observed = observed.isoformat()
            if observed != current[key]:
                raise ValueError(f"{mode} promotion has unexpected {key}")
        if self.events[mode] and self.events[mode][-1]["sample"] == current["sample"]:
            raise ValueError("promotion was already registered")
        if mode == "epoch":
            node = current["node_id"]
            e = self.epoch_at.pop(node)
            visits = self.visits_in_epoch.pop(node)
            if self.epoch_boundary_now:
                self.expected_epoch_resets -= 1  # promoted endpoints never reset
                e -= 1
                visits = math.ceil(128 * (1 + math.log(e)))
            if event["epoch"] != e or event["visits"] != visits:
                raise AssertionError("event differs from independently counted epoch/visits")
            first_child = self.cut_node_count + 2*len(self.events[mode])
            for child in (first_child, first_child + 1):
                self.epoch_at[child] = 1
                self.visits_in_epoch[child] = 0
        self.events[mode].append({**event, **current})

    def finish(self, models, frozen_tree):
        n = self.whole.n
        if not n or frozen_tree.seen != self.cut_seen + n:
            raise ValueError("expected a nonempty deployment followed by all learner updates")
        if frozen_tree.cap != self.cut_width or _buffers(frozen_tree) != self.cut_buffers:
            raise AssertionError("frozen routing or its allocated buffers changed")
        mode_reports = {}
        for mode in MODES:
            policy = models[mode]
            hard = policy.local.hard
            gates = policy.local.gates
            events = self.events[mode]
            cost = self.work[mode]
            if (hard.seen != frozen_tree.seen or hard.policy_mode != mode
                    or len(events) != len(gates) or hard.cap != self.cap
                    or 1 + len(hard.events) != self.cut_width + len(events)):
                raise AssertionError(f"{mode} observed-label count, cap or event count differs")
            if (hard.candidate_side_updates != cost["below_cap_rows"] * self.j
                    or hard.cut_resets != (0 if mode == "lifetime" else self.cut_width)
                    or hard.epoch_resets != (self.expected_epoch_resets if mode == "epoch" else 0)
                    or hard.epoch_index != (self.epoch_at if mode == "epoch" else {})):
                raise AssertionError(f"{mode} search work, epoch counters or reset counts differ")
            total = self.whole.loss
            component_loss = (total["frozen"], total[f"{mode}_hard"], total[f"{mode}_local"])
            posterior, _ = _mixture(component_loss, PRIOR)
            self._check("hard_log_odds", policy.hard_log_odds,
                        component_loss[0]-component_loss[1], 1e-7)
            self._check("local_log_odds", policy.local_log_odds,
                        math.log(2)+component_loss[0]-component_loss[2], 1e-7)
            buffers = _buffers(hard)
            gate_bytes = sum(g.weights.nbytes + 8 for g in gates.values())
            search_bytes_per_leaf = self.cut_buffers["candidate_search_arrays_bytes"] // self.cut_width
            mode_reports[mode] = {
                "promotions": [{**e, "final_child_weight": gates[e["node_id"]].child_weight}
                               for e in events],
                "posterior_weights_frozen_hard_local": posterior,
                "at_cut_leaves": self.cut_width, "final_leaves": 1+len(hard.events),
                "mean_pre_forecast_leaves": cost["pre_forecast_leaf_sum"]/n,
                "peak_pre_forecast_leaves": cost["peak_pre_forecast_leaves"],
                "candidate_side_updates": hard.candidate_side_updates,
                "searched_rows_below_cap": cost["below_cap_rows"],
                "cut_resets": hard.cut_resets, "epoch_resets": hard.epoch_resets,
                "search_array_bytes_zeroed_on_resets": search_bytes_per_leaf * (
                    hard.cut_resets + hard.epoch_resets),
                "new_leaf_search_banks_initialized": 2*len(events),
                "epoch_index_at_end": dict(hard.epoch_index),
                "hard_leaf_forecast_update_pairs": n,
                "retained_parent_forecast_update_pairs": cost["retained_parent_visits"],
                "max_gates_visited_on_one_row": cost["max_gates_on_one_path"],
                "shared_prior_mixes_and_posterior_updates": cost["rows_with_gate"],
                "shared_prior_no_gate_shortcut_rows": n - cost["rows_with_gate"],
                "hard_tree_buffers": buffers, "retained_parent_numeric_bytes": gate_bytes,
                "shared_prior_log_odds_value_bytes": 16,
                "shared_policy_counted_numeric_bytes": sum(buffers.values()) + gate_bytes + 16,
            }
        partitions = [self.cut_groups, self.months]
        if self.periods:
            partitions.append(self.periods)
        for groups in partitions:
            if sum(g.n for g in groups.values()) != n:
                raise AssertionError("disjoint groups do not cover the deployment")
            for arm in ARMS:
                self._check("disjoint_partition_nats", math.fsum(g.loss[arm] for g in groups.values()),
                            self.whole.loss[arm], 1e-7)
        for ref in COMPARATORS:
            self._check("paired_difference_nats", self.whole.paired[ref],
                        self.whole.loss["epoch_shared"]-self.whole.loss[ref], 1e-7)
        return {
            "primary": {"endpoint": PRIMARY, "cumulative_nats": self.whole.paired["lifetime_shared"],
                        "mean_nats": self.whole.paired["lifetime_shared"]/n},
            "overall": self.whole.report(), "monthly": {m: g.report() for m, g in self.months.items()},
            "registered_periods": {k: g.report() for k, g in self.periods.items()},
            "by_cut_leaf": {str(i): g.report() for i, g in self.cut_groups.items()},
            "mode_diagnostics": mode_reports,
            "forecast_divergence": {"absolute_probability_tolerance": 1e-12,
                                    "epoch_shared_first_difference_vs": self.first_difference,
                                    "epoch_shared_different_rows_vs": self.different},
            "cost_scope": {
                "frozen_leaf_forecast_update_pairs": n, "frozen_candidate_side_updates": 0,
                "frozen_tree_buffers": self.cut_buffers,
                "numeric_bytes": "Tree NumPy buffers, one retained offset vector and one "
                    "8-byte log odds value per post-cut gate, plus two 8-byte shared-prior log odds. "
                    "Epoch indices are reported by leaf ID and excluded from byte totals. "
                    "The totals also exclude scalar counters, FTRL state, routing tuples, event logs, "
                    "instrumentation, containers, object headers, and temporaries.",
            },
            "prefix_checks": {"prefixes_per_mode": n, "max_absolute_errors": dict(self.max_errors)},
        }
