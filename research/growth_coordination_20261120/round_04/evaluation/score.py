"""Prequential forecast, attribution and resource checks for matched bank growth."""

import math


ARMS = ("ftrl", "frozen", "fixed", "hard", "global", "local")
CONTRASTS = (
    ("local", "fixed"), ("hard", "fixed"), ("global", "fixed"), ("local", "global"),
    ("local", "hard"), ("local", "frozen"), ("local", "ftrl"), ("fixed", "frozen"),
    ("fixed", "ftrl"),
)
LN2 = math.log(2)


def _loss(p, y):
    if not 0 < p < 1:
        raise ValueError("forecast is outside the open unit interval")
    return -math.log(p) if y else -math.log1p(-p)


def _mix_probability(fixed, hard, fixed_loss, hard_loss):
    if fixed == hard:
        return fixed
    ratio = math.exp(-abs(fixed_loss-hard_loss))
    if fixed_loss <= hard_loss:
        return (fixed + ratio*hard)/(1+ratio)
    return (ratio*fixed + hard)/(1+ratio)


def _mix_loss(a, b):
    return min(a, b) + LN2 - math.log1p(math.exp(-abs(a-b)))


class LossGroup:
    def __init__(self):
        self.n = self.positive = 0
        self.loss = dict.fromkeys(ARMS, 0.)
        self.delta = {f"{a}_minus_{b}": 0. for a, b in CONTRASTS}

    def add(self, losses, y):
        self.n += 1
        self.positive += int(y)
        for arm in ARMS:
            self.loss[arm] += losses[arm]
        for a, b in CONTRASTS:
            self.delta[f"{a}_minus_{b}"] += losses[a]-losses[b]

    def report(self):
        return {
            "n": self.n, "positive": self.positive, "cumulative_log_loss": self.loss.copy(),
            "mean_log_loss": {k: v/self.n if self.n else None for k, v in self.loss.items()},
            "paired_cumulative_nats": self.delta.copy(),
            "paired_mean_nats": {k: v/self.n if self.n else None for k, v in self.delta.items()},
        }


def _buffers(tree):
    leaves = [leaf for leaf in tree.nodes if not isinstance(leaf, tuple)]
    return {
        "served_offset_weights_bytes": sum(leaf.weights.nbytes for leaf in leaves),
        "proposal_search_arrays_bytes": sum(leaf.searches.nbytes + leaf.branch_counts.nbytes
                                            + leaf.null_grid.nbytes for leaf in leaves),
        "proposal_index_bytes": tree.arange.nbytes,
    }


class Scoreboard:
    def __init__(self, warm_tree):
        self.cut_groups = {
            i: LossGroup() for i, leaf in enumerate(warm_tree.nodes) if not isinstance(leaf, tuple)
        }
        self.cut_width = len(self.cut_groups)
        self.cut_seen = warm_tree.seen
        self.cut_buffers = _buffers(warm_tree)
        self.cap, self.j = warm_tree.cap, warm_tree.j
        self.whole, self.suffix = LossGroup(), LossGroup()
        self.months, self.years, self.periods = {}, {}, {}
        self.gates = {}
        self.top_count = self.uncapped = self.visit_depth_sum = self.rows_with_gate = 0
        self.max_depth = self.width_sum = 0
        self.peak_width = self.cut_width
        self.route_mixture_total = 0.
        self.last = None
        self.max_errors = {}
        self.first_different, self.n_different = None, 0

    def _check(self, name, a, b, tol=1e-7):
        error = abs(a-b)
        if not error <= tol:
            raise AssertionError(f"{name} at case {self.whole.n}: {a} versus {b}")
        self.max_errors[name] = max(error, self.max_errors.get(name, 0.))

    def observe(self, stamp, y, base_p, frozen_p, fixed_p, cut_leaf, visit, period=None):
        """Score a bank-growth ticket and a separate fixed bank before either updates."""
        if visit.seen != self.cut_seen + self.whole.n or visit.deployment_leaf != cut_leaf:
            raise AssertionError("chronological case or independent deployment leaf mismatch")
        self._check("fixed_component_probability", visit.fixed_probability, fixed_p, 1e-12)
        steps = [(s.node_id, s.parent_probability, s.child_probability) for s in visit.steps]
        if list(visit.bank_ids) != [node for node, _, _ in steps] + [visit.leaf_id]:
            raise AssertionError("visited banks and local gates disagree")
        return self._score(stamp, y, base_p, frozen_p, fixed_p, cut_leaf, visit.hard_probability,
                           visit.local_probability, visit.leaf_id, steps, period, visit.global_probability)

    def _score(self, stamp, y, base_p, frozen_p, fixed_p, cut_leaf, hard_p, local_p,
               hard_leaf, steps, period, emitted_global=None):
        """steps contains (node id, retained parent P, child subtree P), top first."""
        if y not in (0, 1):
            raise ValueError("only observed binary outcomes can be scored")
        stamp = stamp if isinstance(stamp, str) else stamp.isoformat()
        if cut_leaf != (steps[0][0] if steps else hard_leaf):
            raise AssertionError("candidate and fixed routes disagree on the commissioning leaf")
        width = self.cut_width + len(self.gates)
        self.uncapped += int(width < self.cap)
        self.width_sum += width
        self.peak_width = max(width, self.peak_width)
        self.visit_depth_sum += len(steps)
        self.rows_with_gate += bool(steps)
        self.max_depth = max(self.max_depth, len(steps))
        self.last = {
            "timestamp": stamp, "sample": self.cut_seen + self.whole.n + 1,
            "deployment_case": self.whole.n + 1, "cut_leaf": int(cut_leaf),
            "node_id": int(hard_leaf), "parent_gate_node": steps[-1][0] if steps else None,
        }
        if steps:
            self._check("top_parent_tracks_independent_fixed", steps[0][1], fixed_p, 1e-12)
        else:
            self._check("hard_tracks_untouched_fixed", hard_p, fixed_p, 1e-12)
        group = self.cut_groups[cut_leaf]
        global_p = _mix_probability(fixed_p, hard_p, self.whole.loss["fixed"], self.whole.loss["hard"])
        if emitted_global is not None:
            self._check("emitted_global_vs_independent_global", emitted_global, global_p, 1e-10)
            global_p = emitted_global
        separate_p = _mix_probability(fixed_p, hard_p, group.loss["fixed"], group.loss["hard"])
        self.route_mixture_total += _loss(separate_p, y)
        if len(self.gates) <= 1:
            self._check("local_global_with_at_most_one_split", local_p, global_p, 1e-10)
        probs = dict(zip(ARMS, (base_p, frozen_p, fixed_p, hard_p, global_p, local_p)))
        losses = {arm: _loss(p, y) for arm, p in probs.items()}
        served = local_p
        for node, parent, subtree in steps:
            g = self.gates[node]
            implied = _mix_probability(parent, subtree, g["parent_nats"], g["subtree_nats"])
            self._check("gate_forecast_from_past_likelihoods", served, implied, 1e-10)
            g["subsequent_observed_visits"] += 1
            g["parent_nats"] += _loss(parent, y)
            g["subtree_nats"] += _loss(subtree, y)
            g["mixture_nats"] += _loss(served, y)
            self._check("gate_joint_likelihood", g["mixture_nats"],
                        _mix_loss(g["parent_nats"], g["subtree_nats"]))
            served = subtree
        self._check("recursive_route_reaches_hard", served, hard_p, 1e-12)
        self.whole.add(losses, y)
        group.add(losses, y)
        for groups, key in ((self.months, stamp[:7]), (self.years, stamp[:4]),
                            (self.periods, period)):
            if key is not None:
                if key not in groups:
                    groups[key] = LossGroup()
                groups[key].add(losses, y)
        if self.gates:
            self.suffix.add(losses, y)
        if abs(local_p-fixed_p) > 1e-12:
            self.n_different += 1
            if self.first_different is None:
                self.first_different = self.last.copy()
        total = self.whole.loss
        self._check("global_joint_likelihood", total["global"], _mix_loss(total["hard"], total["fixed"]))
        if (total["local"] > total["fixed"] + self.top_count * LN2 + 1e-7
                or total["local"] > total["hard"] + len(self.gates)*LN2 + 1e-7):
            raise AssertionError("local mixture exceeded its pruning bound")
        return probs

    def promotion(self, event):
        expected = self.last
        for k in expected.keys() & event.keys():
            observed = event[k]
            if k == "timestamp" and not isinstance(observed, str):
                observed = observed.isoformat()
            if observed != expected[k]:
                raise ValueError(f"promotion mismatch for {k}")
        node = expected["node_id"]
        if node in self.gates:
            raise ValueError("duplicate promotion")
        self.top_count += int(expected["parent_gate_node"] is None)
        self.gates[node] = {
            **event, **expected, "subsequent_observed_visits": 0, "parent_nats": 0.,
            "subtree_nats": 0., "mixture_nats": 0.,
        }

    def _costs(self, model):
        n = self.whole.n
        gate_count = len(self.gates)
        active_width = self.cut_width + gate_count
        active_ids = {i for i, node in enumerate(model.tree.nodes) if not isinstance(node, tuple)}
        if (set(model.banks) != active_ids | set(self.gates) or len(active_ids) != active_width
                or set(model.gate_odds) != set(self.gates)
                or model.candidate_side_updates != self.uncapped * self.j):
            raise AssertionError("reported final model, promotions or search work inconsistent")
        bytes_by_bank = {i: b.incumbent.nbytes + b.sides.nbytes + b.log_odds.nbytes
                         for i, b in model.banks.items()}
        proposal = _buffers(model.tree)
        proposal_bytes = sum(proposal.values())
        active_bytes = sum(bytes_by_bank[i] for i in active_ids)
        retained_bytes = sum(bytes_by_bank[i] for i in self.gates)
        cut_bytes = sum(bytes_by_bank[i] for i in self.cut_groups)
        top_bytes = sum(bytes_by_bank[i] for i, g in self.gates.items() if g["parent_gate_node"] is None)
        # Standalone global needs the active hard bank and the retained bank at
        # its cut-leaf root. Retained nested parents only serve the local policy.
        arms = {}
        for arm, search, allocated, evals, bank_bytes, odds_bytes in (
                ("ftrl", False, 0, 0, 0, 0),
                ("frozen", False, 0, 0, 0, 0),
                ("fixed", False, self.cut_width, n, cut_bytes, 0),
                ("hard", True, active_width, n, active_bytes, 0),
                ("global", True, active_width + self.top_count, n + self.rows_with_gate,
                 active_bytes + top_bytes, 8),
                ("local", True, len(model.banks), n + self.visit_depth_sum,
                 active_bytes + retained_bytes, 8*gate_count)):
            if arm == "frozen":
                single_calibration = self.cut_buffers["served_offset_weights_bytes"]
                dormant_arrays = self.cut_buffers["proposal_search_arrays_bytes"] + self.cut_buffers["proposal_index_bytes"]
            else:
                single_calibration = dormant_arrays = 0
            helper_bytes = model.offsets.nbytes if allocated else 0
            if arm == "fixed":
                helper_bytes += model.tree.arange.nbytes  # standalone FixedBank owns its index
            arms[arm] = {
                "live_predictive_banks_at_end": allocated,
                "predictive_bank_forecast_update_pairs": evals,
                "bank_component_forecast_update_pairs": (1+self.j)*evals,
                "single_calibration_forecast_update_pairs": n if arm == "frozen" else 0,
                "global_mixture_weight_updates_conceptual": n if arm == "global" else 0,
                "global_mixture_nonshortcircuited_updates": self.rows_with_gate if arm == "global" else 0,
                "retained_local_gate_weight_updates": self.visit_depth_sum if arm == "local" else 0,
                "proposal_leaf_updates": n if search else 0,
                "proposal_candidate_side_updates": model.candidate_side_updates if search else 0,
                "proposal_buffers_bytes": proposal_bytes if search else 0,
                "predictive_bank_array_bytes": bank_bytes,
                "additional_bank_helper_array_bytes": helper_bytes,
                "mixture_odds_value_bytes": odds_bytes,
                "single_calibration_weights_bytes": single_calibration,
                "inactive_capped_copy_search_and_index_bytes": dormant_arrays,
                "counted_numeric_bytes": (proposal_bytes if search else 0) + bank_bytes
                                         + odds_bytes + single_calibration + dormant_arrays + helper_bytes,
            }
        return {
            "by_standalone_arm": arms, "feature_count": self.j, "cut_width": self.cut_width,
            "final_width": active_width, "mean_pre_forecast_hard_width": self.width_sum/n,
            "peak_pre_forecast_hard_width": self.peak_width, "rows_below_cap": self.uncapped,
            "cut_proposal_buffers": self.cut_buffers, "final_proposal_buffers": proposal,
            "retained_parent_bank_array_bytes": retained_bytes,
            "bank_array_bytes_by_node_id": bytes_by_bank,
            "shared_model_bank_forecast_update_pairs": n + self.visit_depth_sum,
            "shared_model_numeric_bytes_excluding_independent_controls": (
                proposal_bytes + sum(bytes_by_bank.values()) + model.offsets.nbytes + 8*(gate_count+1)),
            "rows_with_a_retained_parent": self.rows_with_gate,
            "maximum_retained_parents_on_one_case": self.max_depth,
            "notes": "Predictive bank bytes count incumbent, side and model-log-weight arrays. "
                     "Proposal bytes count active leaf arrays and one candidate index. "
                     "Shared model counts one proposal tree, distinct banks and gate/global log odds. "
                     "Standalone global shares its hard and fixed predictor on unchanged routes. "
                     "Growing arms share bank helpers across all banks and the candidate index with the proposal. "
                     "All exclude shared FTRL, Python "
                     "headers, dictionary keys, routing tuples, transient arrays and diagnostics. "
                     "Frozen bytes describe the original capped-copy implementation. "
                     "Arm work counts are logical forecast/update pairs, independent of replay sharing.",
        }

    def finish(self, model):
        n = self.whole.n
        if not n or model.tree.seen != self.cut_seen+n or model.tree.cap != self.cap:
            raise ValueError("incomplete or mismatched commissioning and deployment history")
        total = self.whole.loss
        self._check("final_global_log_odds", model.global_log_odds, total["fixed"]-total["hard"])
        groups = [self.cut_groups, self.years, self.months]
        if self.periods:
            groups.append(self.periods)
        for partition in groups:
            if sum(g.n for g in partition.values()) != n:
                raise AssertionError("incomplete disjoint partition")
            for arm in ARMS:
                self._check("partition_nats", math.fsum(g.loss[arm] for g in partition.values()),
                            total[arm])
        for a, b in CONTRASTS:
            self._check("paired_difference_nats", self.whole.delta[f"{a}_minus_{b}"], total[a]-total[b])
        routed_loss = math.fsum(_mix_loss(g.loss["fixed"], g.loss["hard"]) for g in self.cut_groups.values())
        self._check("independent_route_mixture_nats", self.route_mixture_total, routed_loss)
        gates = []
        for node, row in self.gates.items():
            odds = model.gate_odds[node]
            self._check("final_gate_log_odds", odds, row["parent_nats"]-row["subtree_nats"])
            ratio = math.exp(-abs(odds))
            gates.append({**row, "final_log_child_odds": odds,
                          "final_child_weight": 1/(1+ratio) if odds >= 0 else ratio/(1+ratio),
                          "child_subtree_minus_parent_nats": row["subtree_nats"]-row["parent_nats"],
                          "mixture_minus_child_nats": row["mixture_nats"]-row["subtree_nats"],
                          "mixture_minus_parent_nats": row["mixture_nats"]-row["parent_nats"]})
        self._check("all_gate_telescoping_local_minus_hard",
                    sum(g["mixture_minus_child_nats"] for g in gates), total["local"]-total["hard"])
        self._check("top_gate_disjoint_local_minus_fixed",
                    sum(g["mixture_minus_parent_nats"] for g in gates if g["parent_gate_node"] is None),
                    total["local"]-total["fixed"])
        return {
            "primary": {"endpoint": "local_minus_fixed", "cumulative_nats": self.whole.delta["local_minus_fixed"],
                        "mean_nats": self.whole.delta["local_minus_fixed"]/n},
            "overall": self.whole.report(), "years": {t: g.report() for t, g in self.years.items()},
            "monthly": {t: g.report() for t, g in self.months.items()},
            "registered_periods": {t: g.report() for t, g in self.periods.items()},
            "by_cut_leaf": {str(i): g.report() for i, g in self.cut_groups.items()},
            "after_first_promotion_next_case_to_end": self.suffix.report(),
            "promotions": gates,
            "attribution": {
                "cut_leaves_with_post_cut_splits": self.top_count, "nested_promotions": len(gates)-self.top_count,
                "independent_cut_leaf_hard_fixed_mixtures_nats": routed_loss,
                "independent_cut_leaf_mixtures_minus_global_nats": routed_loss-total["global"],
                "local_minus_independent_cut_leaf_mixtures_nats": total["local"]-routed_loss,
                "first_local_fixed_difference": self.first_different,
                "local_fixed_different_cases": self.n_different,
                "probability_difference_tolerance": 1e-12,
            },
            "cost": self._costs(model),
            "checks": {"prefixes": n, "max_absolute_errors": self.max_errors.copy()},
        }
