"""Shared Round 10 forecasting and fresh-confirmation interface."""

from collections import Counter
from itertools import combinations
import math
from numbers import Integral
from pathlib import Path
import random
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "round_09/prototype"))
import stop_head as inherited

prior = inherited.previous
NEW_MODES = ("compressed", "exact", "permutation")
MODES = (*NEW_MODES, "lex64", "early", "linear", "fixed4", "full", "factor")
RHO = -math.expm1(-math.log(2.) / 256)
RETAIN = 1. - RHO


class NominationHead(inherited.StopHead):
    def __init__(self, width, routes, policy, allowed):
        if allowed is None:
            allowed = {r: combinations(range(width), 2) for r in routes}
        super().__init__(width, routes, policy, allowed)
        self.last_nomination = None
        self._eligible_hist = {r: Counter() for r in routes}
        self._unserved_hist = {r: Counter() for r in routes}
        self._search = dict.fromkeys((
            "nominations", "scored_nominations", "nomination_pool_mask_reads",
            "nomination_excluded_previous", "permutation_ids_scanned", "permutation_ids_skipped",
            "statistic_live_labels", "exact_score_updates", "exact_sign_products",
            "projection_dot_terms", "sketch_outer_products", "sketch_coordinate_updates",
            "decoded_pairs", "decode_dot_terms", "ranked_pairs", "initial_rng_draws",
            "permutation_shuffle_items", "peak_nomination_workspace_bound_bytes"), 0)
        self._search_bytes = {"unserved_mask_bytes": 0, "sketch_sign_bytes": 0,
                              "statistic_bytes": 0, "permutation_bytes": 0}
        for r, s in self.states.items():
            s.unserved = np.ones(s.eligible, dtype=bool)
            self._search_bytes["unserved_mask_bytes"] += s.unserved.nbytes
            if policy == "compressed":
                rng = random.Random(910271+r)
                s.S = np.array([[2*rng.getrandbits(1)-1 for _ in range(4)]
                                for _ in range(width)], dtype=np.float64)
                s.S.setflags(write=False)
                s.H = np.zeros((width, 4))
                self._search_bytes["sketch_sign_bytes"] += s.S.nbytes
                self._search_bytes["statistic_bytes"] += s.H.nbytes
                self._search["initial_rng_draws"] += 4*width
            elif policy == "exact":
                s.scores = np.zeros(s.eligible)
                self._search_bytes["statistic_bytes"] += s.scores.nbytes
            else:
                order = list(range(s.eligible))
                random.Random(912271+r).shuffle(order)
                s.order = np.asarray(order, dtype=np.intp)
                s.order.setflags(write=False)
                s.cursor = 0
                self._search_bytes["permutation_bytes"] += s.order.nbytes
                self._search["permutation_shuffle_items"] += s.eligible

    def _record_nomination(self, route, state, free_count, pool_count, score):
        self.last_nomination = dict(step=self._w["update_calls"], route=route, route_visit=state.visits,
                                    pair=state.slot, eligible_count=pool_count,
                                    unserved_count=free_count, score=score)
        self._search["nominations"] += 1
        self._eligible_hist[route][pool_count] += 1
        self._unserved_hist[route][free_count] += 1

    def _begin(self):
        super()._begin()
        for r, s in self.states.items():
            if s.candidate is not None:
                self._record_nomination(r, s, s.eligible, s.eligible, None)

    def _update_statistic(self, route, s, z, residual):
        w = self._search
        if self.policy == "permutation":
            return
        w["statistic_live_labels"] += 1
        if self.policy == "exact":
            ids = self._tables[route]
            products = z[ids[:, 0]] * z[ids[:, 1]]
            s.scores *= RETAIN
            s.scores += (RHO * residual) * products
            w["exact_score_updates"] += len(ids)
            w["exact_sign_products"] += len(ids)
        else:
            projected = z @ s.S
            increment = z[:, None] * projected
            increment -= s.S
            increment *= RHO * residual
            s.H *= RETAIN
            s.H += increment
            size = s.H.size
            w["projection_dot_terms"] += size
            w["sketch_outer_products"] += size
            w["sketch_coordinate_updates"] += size

    def _rank(self, route, s, previous_excluded):
        w = self._search
        if self.policy == "permutation":
            while True:
                idx = int(s.order[s.cursor])
                s.cursor = (s.cursor + 1) % s.eligible
                w["permutation_ids_scanned"] += 1
                if s.unserved[idx] and (not previous_excluded or idx != s.position):
                    return idx, None
                w["permutation_ids_skipped"] += 1
        # Temporarily mask the previous nominee while extracting eligible lexicographic IDs.
        if previous_excluded:
            s.unserved[s.position] = False
        ids = np.flatnonzero(s.unserved)
        if previous_excluded:
            s.unserved[s.position] = True
        w["nomination_pool_mask_reads"] += s.eligible
        w["ranked_pairs"] += len(ids)
        w["scored_nominations"] += 1
        index_bytes = ids.dtype.itemsize
        if self.policy == "exact":
            scores = s.scores[ids]
            bound = (index_bytes + 16)*len(ids)
        else:
            pair = self._tables[route][ids]
            i, j = pair.T
            scores = np.einsum("ij,ij->i", s.H[i], s.S[j])
            scores += np.einsum("ij,ij->i", s.H[j], s.S[i])
            scores *= .125
            w["decoded_pairs"] += len(ids)
            w["decode_dot_terms"] += 8*len(ids)
            bound = (3*index_bytes + 80)*len(ids)
        w["peak_nomination_workspace_bound_bytes"] = max(w["peak_nomination_workspace_bound_bytes"], bound)
        np.abs(scores, out=scores)
        np.round(scores, decimals=12, out=scores)
        best = int(np.argmax(scores))
        return int(ids[best]), float(scores[best])

    def _advance(self, route, s):
        if self.last_test["admitted"]:
            s.unserved[s.position] = False
        s.age = 0
        if len(s.ids) >= s.limit:
            s.slot = s.candidate = s.evidence = None
            return
        free_count = s.eligible - len(s.ids)
        previous_excluded = bool(s.unserved[s.position] and free_count > 1)
        pool_count = free_count - int(previous_excluded)
        self._search["nomination_excluded_previous"] += int(previous_excluded)
        s.position, score = self._rank(route, s, previous_excluded)
        s.slot = tuple(map(int, self._tables[route][s.position]))
        self._extra["slot_advances"] += 1
        self._prepare(s)
        self._record_nomination(route, s, free_count, pool_count, score)

    def update(self, route, base, bits, y, ticket):
        w = self._w
        if (not isinstance(ticket, prior.Ticket) or ticket.owner is not self._owner
                or ticket.step != w["update_calls"] or ticket.route != route or ticket.base != base):
            raise ValueError("expected a current ticket with the same route and base")
        label = prior._target(y)
        if not np.array_equal(prior._signs(self.width, bits), ticket.signs):
            raise ValueError("features changed since forecast")
        s = self.states[route]
        prior._learn(s, ticket.signs, ticket.products, ticket.probability, label)
        w["served_pair_coefficient_updates"] += len(ticket.products)
        w["update_calls"] += 1
        s.visits += 1
        if len(s.ids) >= s.limit:
            w["stopped_capacity_visits"] += 1
            return
        s.age += 1
        self._update_statistic(route, s, ticket.signs, label-ticket.probability)
        s.evidence += prior._log_ratios(ticket.eta, ticket.alternative_logits, label)
        w["shadow_evidence_updates"] += 5
        w["probe_blocks_started"] += int(s.age == 1)
        if s.age == inherited.LENGTH:
            self._close(route, s)

    def accounting(self):
        result = super().accounting()
        result.update(self._search)
        result.update(self._search_bytes)
        fixed = sum(self._search_bytes.values())
        result["state_array_bytes"] += fixed
        result["peak_state_array_bytes"] += fixed
        result["eligible_pool_histogram"] = {str(r): dict(h) for r, h in self._eligible_hist.items()}
        result["unserved_pool_histogram"] = {str(r): dict(h) for r, h in self._unserved_hist.items()}
        # Upper bounds on simultaneously live explicit numeric array payloads for updating the statistic.
        capacity = max(s.eligible for s in self.states.values())
        result["statistic_update_workspace_bound_bytes"] = (
            8*(5*self.width + 4) if self.policy == "compressed" else
            10*capacity if self.policy == "exact" else 0)
        return result


def commission(width, routes, warm_rows, mode, *, allowed_pairs=None):
    """Fit the warm models, then open a fresh, route-local deployment clock."""
    if mode not in MODES or not prior._positive_integer(width) or width < 2:
        raise ValueError("expected a registered mode and an integer width >= 2")
    routes = tuple(routes)
    if (not routes or any(not isinstance(r, Integral) or isinstance(r, (bool, np.bool_)) for r in routes)
            or len(set(routes)) != len(routes)):
        raise ValueError("expected distinct integer route IDs")
    routes = tuple(map(int, routes))
    width = int(width)
    if mode in NEW_MODES:
        head = NominationHead(width, routes, mode, allowed_pairs)
        head._warm = prior._fit_rows(head, warm_rows)
        head._begin()
        return head
    if mode == "factor":
        if allowed_pairs is not None:
            raise ValueError("the fixed controls use the raw dictionary")
        from factor_head import commission_factor
        return commission_factor(width, routes, warm_rows)
    return inherited.commission(width, routes, warm_rows, "fixed64" if mode == "lex64" else mode,
                                allowed_pairs=allowed_pairs)
