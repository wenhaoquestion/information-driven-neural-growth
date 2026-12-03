"""Literal serving-width growth using the prototype's fixed four-slot numerical bank."""
import math
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'prototype'))
from cost_bank import CostBank, _Slate, _best_warm_ids, _set_prior


class GrowBank(CostBank):
    """Reuse the prototype forecasts, tickets and updates; train every occupied slot."""
    def __init__(self, warm_tree, budget=4, block=64, margin=math.log(10)):
        super().__init__(warm_tree, 'adaptive', budget=budget, block=block, margin=margin)
        self.mode = 'grow'
        self.events = []
        self._work.update(width_increases=0, replacements=0, rotation_candidate_checks=0,
                          shadow_prior_initializations=0, mixture_prior_resets=0)
        if self._full:
            # Unlike the prototype replacement policy, reserve proposal slots even
            # when every dictionary candidate fits. Reorder its copied states by rank.
            for route, bank in self._full.banks.items():
                ids = _best_warm_ids(bank.sides, self.budget)
                self._slates[route] = _Slate(ids, bank.incumbent, bank.sides[ids], np.empty(0),
                                             np.zeros(self.budget))
            leaves = len(self._slates)
            self._commission['ranked_candidates'] += self.j * leaves
            self._commission['ranking_offset_entries'] += 10 * self.j * leaves
            self._commission['selection_scan_entries'] += self.budget * self.j * leaves
            self._commission['side_weights_copied'] += 10 * self.budget * leaves
            self._full = None
        self._probe = True
        # The base constructor pays for its initial mixture. Charge the additional
        # commissioned prior for incumbent + the one initially served candidate.
        for slate in self._slates.values():
            slate.mixture = np.empty(2)
            _set_prior(slate.mixture)
        self._commission['mixture_weights_initialized'] += 2*len(self._slates)
        self._cursor = {route: 0 for route in self._slates}
        self._visits_reviewed = dict.fromkeys(self._slates, 0)

    def _next_shadows(self, route, served, previous):
        chosen = []
        def already_listed(feature, ids):
            for candidate in ids:
                self._work['proposal_membership_comparisons'] += 1
                if candidate == feature:
                    return True
            return False
        for exclude_previous in (True, False):
            for _ in range(self.j):
                j = self._cursor[route]
                self._cursor[route] = (j + 1) % self.j
                self._work['rotation_candidate_checks'] += 1
                if (already_listed(j, served) or already_listed(j, chosen)
                        or (exclude_previous and already_listed(j, previous))):
                    continue
                chosen.append(j)
                if len(served) + len(chosen) == self.budget:
                    return chosen
        raise AssertionError('Unable to fill candidate budget')

    def _review(self, route, slate):
        work = self._work
        n = len(slate.mixture)-1
        self._visits_reviewed[route] += slate.block_visits
        weakest = min(range(n), key=lambda i: (slate.scores[i], slate.ids[i]))
        winner = min(range(n, self.budget), key=lambda i: (-slate.scores[i], slate.ids[i]))
        gain = float(slate.scores[winner] - slate.scores[weakest])
        work['proposal_reviews'] += 1
        work['review_score_reads'] += self.budget+2
        served = list(map(int, slate.ids[:n]))
        previous = list(map(int, slate.ids[n:]))
        if gain >= self.margin:
            incoming = int(slate.ids[winner])
            if n < self.budget-1:
                target, outgoing = n, None
                served.append(incoming)
                work['width_increases'] += 1
                slate.mixture = np.empty(len(served)+1)
            else:
                target, outgoing = weakest, served[weakest]
                served[weakest] = incoming
                work['replacements'] += 1
            if target != winner:
                slate.sides[target] = slate.sides[winner]
                work['promotion_side_copy_writes'] += 10
            _set_prior(slate.mixture)
            work['promotions'] += 1
            work['mixture_reset_writes'] += len(slate.mixture) + 1
            work['mixture_prior_resets'] += 1
            self.last_promotion = {'step': work['update_calls'], 'route': route,
                                   'route_visit': self._visits_reviewed[route], 'incoming': incoming,
                                   'outgoing': outgoing, 'gain_nats': gain,
                                   'width_before': n, 'width_after': len(served)}
            self.events.append(dict(self.last_promotion))
        shadows = self._next_shadows(route, served, previous)
        slate.ids[:] = served + shadows
        slate.sides[len(served):].fill(0.)
        slate.scores.fill(0.)
        slate.block_visits = 0
        work['shadow_prior_initializations'] += len(shadows)
        work['proposal_side_reset_writes'] += 10 * len(shadows)
        work['proposal_score_reset_writes'] += self.budget

    def accounting(self):
        data = super().accounting()
        data['challengers'] = {str(i): s.ids[len(s.mixture)-1:].tolist() for i, s in self._slates.items()}
        data['events'] = [dict(e) for e in self.events]
        data['bytes_scope'] = 'Persistent owned NumPy arrays; Python router, cursor, event and ticket objects excluded'
        data['rotation_membership_unit'] = 'One integer feature-ID equality comparison'
        return data
