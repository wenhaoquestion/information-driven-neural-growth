"""Fixed one-step route banks with a capped, prequentially tested challenger."""

from dataclasses import dataclass
import math
from numbers import Integral
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "round_03/checks"))
from fixed_bank import FixedBank


def _positive_integer(x):
    return isinstance(x, Integral) and not isinstance(x, (bool, np.bool_)) and x > 0


def _base(base):
    if not 0 < base < 1:
        raise ValueError("base must be an interior probability")


def _bit(value):
    if value != 0 and value != 1:
        raise ValueError("expected a binary feature or label")
    return int(value)


def warm_root(feature_count, rows):
    """Fit the sufficient statistics of one frozen route with all warm candidates."""
    if not _positive_integer(feature_count):
        raise ValueError("feature_count must be a positive integer")
    j = int(feature_count)
    weights = np.zeros(5)
    searches = np.zeros((j, 2, 5))
    indices = np.arange(j)
    offsets = np.arange(-2., 3.)
    change = np.expm1(offsets)
    n = 0
    for base, bits, y in rows:
        _base(base)
        raw = np.asarray(bits)
        if raw.shape != (j,) or not np.all((raw == 0) | (raw == 1)):
            raise ValueError("expected one binary feature per candidate")
        increment = _bit(y) * offsets - np.log1p(base * change)
        weights += increment
        searches[indices, raw.astype(int, copy=False)] += increment
        n += 1
    return SimpleNamespace(j=j, nodes=(SimpleNamespace(weights=weights, searches=searches),),
                           warm_accounting={"rows": n, "candidate_forecasts": 0,
                                            "candidate_updates": n*j, "incumbent_updates": n,
                                            "offset_writes": n*(j + 1)*5,
                                            "state_array_bytes": weights.nbytes + searches.nbytes})


@dataclass
class _Slate:
    ids: np.ndarray
    incumbent: np.ndarray
    sides: np.ndarray
    mixture: np.ndarray
    scores: np.ndarray
    block_visits: int = 0


@dataclass(frozen=True, slots=True)
class _Ticket:
    owner: object
    version: int
    base: float
    route: int
    sides: np.ndarray
    components: np.ndarray


def _set_prior(mixture):
    mixture.fill(-math.log(2 * (len(mixture) - 1)))
    mixture[0] = -math.log(2)


def _best_warm_ids(searches, k):
    # Uniform-offset log marginal per side; the common prior cancels in ranking.
    evidence = np.logaddexp.reduce(searches, axis=2).sum(axis=1)
    ids = np.empty(k, dtype=np.intp)
    for i in range(k):
        winner = int(np.argmax(evidence))
        ids[i] = winner
        evidence[winner] = -np.inf
    return ids


class CostBank:
    def __init__(self, warm_tree, mode, budget=4, block=64, margin=math.log(10)):
        self.j = warm_tree.j
        if mode not in ("adaptive", "fixed", "full"):
            raise ValueError("mode must be adaptive, fixed or full")
        if not _positive_integer(budget) or not 2 <= budget <= self.j:
            raise ValueError("budget must be an integer from two through the dictionary size")
        if not _positive_integer(block) or not math.isfinite(margin) or margin < 0:
            raise ValueError("block must be positive and margin finite and nonnegative")
        self.mode = mode
        self.budget = int(budget)
        self.block = int(block)
        self.margin = float(margin)
        self._owner = object()
        self._probe = mode == "adaptive" and budget < self.j
        self._full = FixedBank(warm_tree) if mode == "full" or budget == self.j else None
        self._routers = self._full.routers if self._full else {}
        self._slates = {}
        self.last_promotion = None
        self._work = dict.fromkeys((
            "forecast_calls", "update_calls", "candidate_forecasts", "candidate_updates",
            "incumbent_forecasts", "incumbent_updates", "served_candidate_forecasts",
            "served_candidate_updates", "proposal_forecasts", "proposal_updates",
            "proposal_reviews", "promotions", "proposal_score_additions", "review_score_reads",
            "proposal_membership_comparisons", "proposal_score_reset_writes",
            "proposal_side_reset_writes", "promotion_side_copy_writes", "mixture_reset_writes",
            "mixture_forecast_terms", "mixture_score_updates", "forecast_route_decisions",
            "update_route_decisions", "forecast_candidate_bit_reads", "update_candidate_bit_reads",
            "offset_weight_updates"), 0)
        self._commission = dict.fromkeys(("ranked_candidates", "ranking_offset_entries",
                                          "selection_scan_entries", "side_weights_copied",
                                          "incumbent_weights_copied", "mixture_weights_initialized"), 0)
        if self._full:
            self._offsets = self._full.offsets
            self._indices = self._full.features
            amounts = (0, self.j, len(self._full.banks))
        else:
            self._offsets = np.arange(-2., 3.)
            self._indices = np.arange(self.budget)
            for route, leaf in enumerate(warm_tree.nodes):
                if isinstance(leaf, tuple):
                    self._routers[route] = leaf
                    continue
                ids = _best_warm_ids(leaf.searches, self.budget)
                served = self.budget - int(self._probe)
                mixture = np.empty(1 + served)
                _set_prior(mixture)
                self._slates[route] = _Slate(ids, leaf.weights.copy(), leaf.searches[ids], mixture,
                                             np.zeros(self.budget if self._probe else 0))
            amounts = (self.j, self.budget, len(self._slates))
        ranked, allocated, leaves = amounts
        self._commission.update(ranked_candidates=leaves*ranked, ranking_offset_entries=10*leaves*ranked,
                                selection_scan_entries=leaves*ranked*allocated,
                                side_weights_copied=10*leaves*allocated, incumbent_weights_copied=5*leaves,
                                mixture_weights_initialized=leaves*(1 + allocated - int(self._probe)))
        self._depth = {}
        stack = [(0, 0)]
        while stack:
            node, depth = stack.pop()
            if node in self._routers:
                left = self._routers[node][1]
                stack.extend(((left, depth + 1), (left + 1, depth + 1)))
            else:
                self._depth[node] = depth

    def _route(self, bits):
        node = 0
        while node in self._routers:
            feature, left = self._routers[node]
            node = left + _bit(bits[feature])
        return node

    @staticmethod
    def _sides(bits, ids):
        return np.fromiter((_bit(bits[int(i)]) for i in ids), dtype=np.intp, count=len(ids))

    def forecast(self, base, bits):
        _base(base)
        if len(bits) != self.j:
            raise ValueError("expected one bit per dictionary feature")
        if self._full:
            sides = self._sides(bits, self._indices)
            p, (route, sides, components) = self._full.forecast(base, sides)
            served = len(sides)
        else:
            route = self._route(bits)
            slate = self._slates[route]
            sides = self._sides(bits, slate.ids)
            active = np.vstack((slate.incumbent, slate.sides[self._indices, sides]))
            posterior = np.exp(active - active.max(axis=1, keepdims=True))
            shifted = 1 / (1 + ((1 - base) / base) * np.exp(-self._offsets))
            components = (posterior @ shifted) / posterior.sum(axis=1)
            mass = np.exp(slate.mixture - slate.mixture.max())
            served = len(mass) - 1
            p = float(mass @ components[:served+1] / mass.sum())
        sides.setflags(write=False)
        components.setflags(write=False)
        w = self._work
        w["forecast_calls"] += 1
        w["incumbent_forecasts"] += 1
        w["candidate_forecasts"] += len(sides)
        w["served_candidate_forecasts"] += served
        w["proposal_forecasts"] += len(sides) - served
        w["forecast_candidate_bit_reads"] += len(sides)
        w["forecast_route_decisions"] += self._depth[route]
        w["mixture_forecast_terms"] += served + 1
        return p, _Ticket(self._owner, w["update_calls"], base, route, sides, components)

    def _review(self, route, slate):
        w = self._work
        w["proposal_reviews"] += 1
        w["review_score_reads"] += len(slate.scores) + 1  # argmin served, then compare both scores
        weakest = int(np.argmin(slate.scores[:-1]))
        challenger = int(slate.ids[-1])
        if slate.scores[-1] - slate.scores[weakest] >= self.margin:
            self.last_promotion = dict(step=w["update_calls"], route=route,
                                       outgoing=int(slate.ids[weakest]), incoming=challenger)
            slate.ids[weakest] = challenger
            slate.sides[weakest] = slate.sides[-1]
            _set_prior(slate.mixture)
            w["promotions"] += 1
            w["promotion_side_copy_writes"] += 10
            w["mixture_reset_writes"] += len(slate.mixture) + 1  # fill, then overwrite incumbent
        candidate = challenger
        while True:
            candidate = (candidate + 1) % self.j
            for active in slate.ids[:-1]:
                w["proposal_membership_comparisons"] += 1
                if candidate == active:
                    break
            else:
                break
        slate.ids[-1] = candidate
        slate.sides[-1].fill(0)
        slate.scores.fill(0)
        slate.block_visits = 0
        w["proposal_side_reset_writes"] += 10
        w["proposal_score_reset_writes"] += len(slate.scores)

    def update(self, base, bits, y, ticket):
        w = self._work
        if (not isinstance(ticket, _Ticket) or ticket.owner is not self._owner
                or ticket.version != w["update_calls"] or base != ticket.base):
            raise ValueError("expected a current ticket for this model and baseline")
        label = _bit(y)
        if len(bits) != self.j:
            raise ValueError("expected one bit per dictionary feature")
        route = ticket.route
        if self._full:
            ids = self._indices
        else:
            if self._route(bits) != route:
                raise ValueError("routing bits changed since the forecast")
            ids = self._slates[route].ids
        if not np.array_equal(self._sides(bits, ids), ticket.sides):
            raise ValueError("candidate bits changed since the forecast")
        if self._full:
            self._full.update(base, label, (route, ticket.sides, ticket.components))
            served = len(ids)
        else:
            slate = self._slates[route]
            likelihood = np.log(ticket.components) if label else np.log1p(-ticket.components)
            served = len(slate.mixture) - 1
            slate.mixture += likelihood[:served+1]
            increment = label*self._offsets - np.log1p(base*np.expm1(self._offsets))
            slate.incumbent += increment
            slate.sides[self._indices, ticket.sides] += increment
            if self._probe:
                slate.scores += likelihood[1:]
                slate.block_visits += 1
                w["proposal_score_additions"] += len(slate.scores)
        w["update_calls"] += 1
        w["candidate_updates"] += len(ids)
        w["incumbent_updates"] += 1
        w["served_candidate_updates"] += served
        w["proposal_updates"] += len(ids) - served
        w["update_candidate_bit_reads"] += len(ids)
        w["update_route_decisions"] += 0 if self._full else self._depth[route]
        w["mixture_score_updates"] += served + 1
        w["offset_weight_updates"] += (len(ids) + 1)*5
        if self._probe and slate.block_visits == self.block:
            self._review(route, slate)

    def accounting(self):
        arrays = [self._offsets, self._indices]
        selected, challengers = {}, {}
        if self._full:
            for i, bank in self._full.banks.items():
                arrays.extend((bank.incumbent, bank.sides, bank.log_odds))
                selected[str(i)] = self._indices.tolist()
                challengers[str(i)] = None
        else:
            for i, slate in self._slates.items():
                arrays.extend((slate.ids, slate.incumbent, slate.sides, slate.mixture, slate.scores))
                served = len(slate.mixture) - 1
                selected[str(i)] = slate.ids[:served].tolist()
                challengers[str(i)] = int(slate.ids[-1]) if self._probe else None
        return {**self._work, "mode": self.mode, "budget": self.budget,
                "selected": selected, "challengers": challengers,
                "state_array_bytes": sum(a.nbytes for a in arrays),
                "commission": dict(self._commission),
                "last_promotion": None if self.last_promotion is None else dict(self.last_promotion)}
