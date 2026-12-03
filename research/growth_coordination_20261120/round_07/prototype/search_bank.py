"""Causal banks with independent per-route clocks and scheduled challenger windows."""

from dataclasses import dataclass
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "round_06/prototype"))
from cost_bank import CostBank, _base, _best_warm_ids, _bit, _positive_integer, warm_root


ARMS = ("dense_share", "square_share", "dense_reset", "square_reset", "dense_append_once",
        "square_append_once", "dense_append_all", "square_append_all", "three_share",
        "four_share", "full_share", "three_bayes", "four_bayes", "full_bayes", "legacy")
OFFSETS = np.arange(-2., 3.)
OFFSET_CHANGE = np.expm1(OFFSETS)
MARGIN = math.log(10)
SHARE = .05
SCORE_TIE_ATOL = 1e-12


def window_id(j, block, visits_before, schedule):
    """Return the dictionary ID scheduled for the next local visit."""
    if schedule not in ("square", "dense") or not _positive_integer(j) or not _positive_integer(block):
        raise ValueError("expected a positive dictionary and block size and a dense or square schedule")
    if visits_before < 0 or int(visits_before) != visits_before:
        raise ValueError("visits_before must be a nonnegative integer")
    sweep, offset = divmod(int(visits_before), j * block)
    if schedule == "square" and math.isqrt(sweep)**2 != sweep:
        return None
    return offset // block


def _log_prior(k):
    w = np.full(k+1, -math.log(2*k))
    w[0] = -math.log(2)
    return w


@dataclass
class _Route:
    ids: np.ndarray
    sides: np.ndarray
    incumbent: np.ndarray
    log_mass: np.ndarray
    visits: int = 0
    probe: int | None = None
    shadow: np.ndarray | None = None
    scores: np.ndarray | None = None

    def array_bytes(self):
        return sum(a.nbytes for a in (self.ids, self.sides, self.incumbent, self.log_mass,
                                      self.shadow, self.scores) if a is not None)


@dataclass(frozen=True, slots=True)
class _Ticket:
    owner: object
    version: int
    base: float
    route: int
    sides: np.ndarray
    components: np.ndarray
    probe_side: int | None
    probe_p: float | None


def _probabilities(active, shifted):
    weights = np.exp(active - active.max(axis=-1, keepdims=True))
    return (weights @ shifted) / weights.sum(axis=-1)


class SearchBank:
    def __init__(self, warm_tree, mode, block=64):
        if mode not in ARMS or not _positive_integer(block) or warm_tree.j < 4:
            raise ValueError("expected a registered policy, integer block >=1 and dictionary >=4")
        self.mode = mode
        self.block = int(block)
        self.j = int(warm_tree.j)
        self._owner = object()
        self.last_event = None
        self._routers = {i: n for i, n in enumerate(warm_tree.nodes) if isinstance(n, tuple)}
        self._depth = {}
        stack = [(0, 0)]
        while stack:
            node, depth = stack.pop()
            if node in self._routers:
                left = self._routers[node][1]
                stack.extend(((left, depth+1), (left+1, depth+1)))
            else:
                self._depth[node] = depth
        self.routes = {}
        self._legacy = None
        self._legacy_visits = dict.fromkeys(self._depth, 0)
        self._legacy_peak = 0
        if mode == "legacy":
            self._legacy = CostBank(warm_tree, "adaptive", budget=4, block=block)
            self._legacy_peak = self._legacy.accounting()["state_array_bytes"]
            return
        self.family, self.rule = mode.split("_", 1)
        self._search = self.family in ("square", "dense")
        self._work = dict.fromkeys((
            "forecast_calls", "update_calls", "served_candidate_forecasts", "served_candidate_updates",
            "proposal_forecasts", "proposal_updates", "proposal_reviews", "promotions", "share_transitions",
            "prior_resets", "proposal_score_additions", "schedule_checks", "membership_comparisons",
            "review_score_reads", "mixture_transition_entries", "forecast_route_decisions",
            "update_route_decisions", "peak_state_array_bytes"), 0)
        self._state_bytes = 0
        ranks = scans = 0
        for route in self._depth:
            leaf = warm_tree.nodes[route]
            k = self.j if self.family == "full" else 4 if self.family == "four" else 3
            if self.family == "full":
                ids = np.arange(self.j)
            else:
                ids = _best_warm_ids(leaf.searches, k)
                ranks += self.j
                scans += k*self.j
            state = _Route(ids, leaf.searches[ids].copy(), leaf.weights.copy(), _log_prior(k))
            self.routes[route] = state
            self._prepare(state)
            self._state_bytes += state.array_bytes()
        self._work["peak_state_array_bytes"] = self._state_bytes
        self._commission = {"ranked_candidates": ranks, "ranking_offset_entries": 10*ranks,
                            "selection_scan_entries": scans}

    def _prepare(self, state):
        state.probe = state.shadow = state.scores = None
        if not self._search or len(state.ids) == self.j or (self.rule == "append_once" and len(state.ids) == 4):
            return
        self._work["schedule_checks"] += 1
        probe = window_id(self.j, self.block, state.visits, self.family)
        if probe is None:
            return
        for resident in state.ids:
            self._work["membership_comparisons"] += 1
            if probe == resident:
                return
        state.probe = probe
        state.shadow = np.zeros((2, 5))
        state.scores = np.zeros(len(state.ids)+1)

    def _route(self, bits):
        route = 0
        while route in self._routers:
            feature, left = self._routers[route]
            route = left + _bit(bits[feature])
        return route

    def _inputs(self, bits):
        if len(bits) != self.j:
            raise ValueError("unexpected feature count")
        route = self._route(bits)
        state = self.routes[route]
        sides = CostBank._sides(bits, state.ids)
        probe_side = None if state.probe is None else _bit(bits[state.probe])
        return route, state, sides, probe_side

    def _record(self, route, n, forecast):
        state = self.routes[route]
        w = self._work
        if forecast:
            w["forecast_calls"] += n
            w["served_candidate_forecasts"] += n*len(state.ids)
            w["proposal_forecasts"] += n*int(state.probe is not None)
            w["forecast_route_decisions"] += n*self._depth[route]
        else:
            w["update_calls"] += n
            w["served_candidate_updates"] += n*len(state.ids)
            w["proposal_updates"] += n*int(state.probe is not None)
            w["update_route_decisions"] += n*self._depth[route]
            if state.probe is not None:
                w["proposal_score_additions"] += n*(len(state.ids)+1)

    def _transition(self, state):
        log_prior = _log_prior(len(state.ids))
        log_posterior = state.log_mass - np.logaddexp.reduce(state.log_mass)
        state.log_mass = np.logaddexp(math.log1p(-SHARE)+log_posterior, math.log(SHARE)+log_prior)
        self._work["share_transitions"] += 1
        self._work["mixture_transition_entries"] += len(log_prior)

    def _finish(self, route, n):
        """Close a chronological prefix of one roster window after its labels."""
        state = self.routes[route]
        state.visits += n
        if state.visits % self.block:
            return
        old_bytes = state.array_bytes()
        if state.probe is not None:
            self._work["proposal_reviews"] += 1
            resident_scores = state.scores[:-1]
            self._work["review_score_reads"] += 2*len(resident_scores)+2
            weakest = int(np.argmax(resident_scores <= resident_scores.min() + SCORE_TIE_ATOL))
            passed = state.scores[-1] - state.scores[weakest] >= MARGIN
            if passed:
                outgoing = None
                if self.rule.startswith("append"):
                    state.ids = np.append(state.ids, state.probe)
                    state.sides = np.concatenate((state.sides, state.shadow[None]))
                    state.log_mass = np.append(state.log_mass, -np.inf)
                else:
                    outgoing = int(state.ids[weakest])
                    state.ids[weakest] = state.probe
                    state.sides[weakest] = state.shadow
                self._work["promotions"] += 1
                self.last_event = dict(step=self._work["update_calls"], route=route,
                                       route_visit=state.visits, incoming=state.probe, outgoing=outgoing)
            if self.rule == "reset":
                if passed:
                    state.log_mass = _log_prior(len(state.ids))
                    self._work["prior_resets"] += 1
            else:
                self._transition(state)
        elif not self._search and self.rule == "share":
            self._transition(state)
        self._prepare(state)
        self._state_bytes += state.array_bytes() - old_bytes
        self._work["peak_state_array_bytes"] = max(self._state_bytes, self._work["peak_state_array_bytes"])

    def forecast(self, base, bits):
        if self._legacy is not None:
            return self._legacy.forecast(base, bits)
        _base(base)
        route, state, sides, probe_side = self._inputs(bits)
        shifted = 1 / (1 + ((1-base)/base)*np.exp(-OFFSETS))
        active = np.vstack((state.incumbent, state.sides[np.arange(len(sides)), sides]))
        components = _probabilities(active, shifted)
        mass = np.exp(state.log_mass-state.log_mass.max())
        probability = float(mass @ components / mass.sum())
        probe_p = None if probe_side is None else float(_probabilities(state.shadow[probe_side], shifted))
        self._record(route, 1, True)
        sides.setflags(write=False)
        components.setflags(write=False)
        return probability, _Ticket(self._owner, self._work["update_calls"], base, route, sides,
                                    components, probe_side, probe_p)

    def update(self, base, bits, y, ticket):
        if self._legacy is not None:
            self._legacy.update(base, bits, y, ticket)
            self._legacy_visits[ticket.route] += 1
            event = self._legacy.last_promotion
            if event is not None and event["step"] == self._legacy._work["update_calls"]:
                self.last_event = {**event, "route_visit": self._legacy_visits[ticket.route]}
            return
        if (not isinstance(ticket, _Ticket) or ticket.owner is not self._owner or ticket.base != base
                or ticket.version != self._work["update_calls"]):
            raise ValueError("expected a current forecast ticket from this model")
        label = _bit(y)
        route, state, sides, probe_side = self._inputs(bits)
        if route != ticket.route or not np.array_equal(sides, ticket.sides) or probe_side != ticket.probe_side:
            raise ValueError("forecast inputs changed")
        ll = np.log(ticket.components) if label else np.log1p(-ticket.components)
        delta = label*OFFSETS - np.log1p(base*OFFSET_CHANGE)
        state.log_mass += ll
        state.incumbent += delta
        state.sides[np.arange(len(sides)), sides] += delta
        if probe_side is not None:
            state.shadow[probe_side] += delta
            state.scores[:-1] += ll[1:]
            state.scores[-1] += math.log(ticket.probe_p) if label else math.log1p(-ticket.probe_p)
        self._record(route, 1, False)
        self._finish(route, 1)

    def accounting(self):
        if self._legacy is not None:
            w = self._legacy.accounting()
            return {**w, "mode": self.mode, "peak_state_array_bytes": self._legacy_peak,
                    "route_visits": {str(k): v for k,v in self._legacy_visits.items()},
                    "share_transitions": 0, "prior_resets": w["promotions"]}
        w = self._work
        f = w["served_candidate_forecasts"] + w["proposal_forecasts"]
        u = w["served_candidate_updates"] + w["proposal_updates"]
        return {**w, "mode": self.mode, "commission": dict(self._commission),
                "candidate_forecasts": f, "candidate_updates": u, "incumbent_forecasts": w["forecast_calls"],
                "incumbent_updates": w["update_calls"], "forecast_candidate_bit_reads": f,
                "update_candidate_bit_reads": u, "offset_weight_updates": 5*(u+w["update_calls"]),
                "mixture_forecast_terms": w["served_candidate_forecasts"]+w["forecast_calls"],
                "mixture_score_updates": w["served_candidate_updates"]+w["update_calls"],
                "state_array_bytes": self._state_bytes,
                "selected": {str(k): v.ids.tolist() for k,v in self.routes.items()},
                "challengers": {str(k): v.probe for k,v in self.routes.items()},
                "route_visits": {str(k): v.visits for k,v in self.routes.items()}}
