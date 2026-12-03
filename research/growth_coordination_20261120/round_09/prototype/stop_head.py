"""Variable-duration pair probes on top of the round-eight model and optimizer."""

import math
from numbers import Integral
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "round_08/prototype"))
import pair_head as previous


MODES = ("fixed64", "early", "fixed4", "full", "linear")
LOG_FOUR = math.log(4.)
REJECTION = -math.log(16.)
LENGTH = 64


def _log_four(evidence):
    return float(np.logaddexp.reduce(evidence[[0, 1, 3, 4]]) - LOG_FOUR)


def _log_five(evidence):
    return float(np.logaddexp.reduce(evidence) - previous.LOG_FIVE)


def _pair_table(width, rows):
    pairs = []
    for row in rows:
        i, j = row
        if (not isinstance(i, Integral) or not isinstance(j, Integral)
                or isinstance(i, (bool, np.bool_)) or isinstance(j, (bool, np.bool_))
                or not 0 <= i < j < width or (pairs and (i, j) <= pairs[-1])):
            raise ValueError("expected distinct lexicographically ordered integer pairs 0 <= i < j < width")
        pairs.append((int(i), int(j)))
    table = np.asarray(pairs, dtype=np.intp).reshape(-1, 2)
    table.setflags(write=False)
    return table


class StopHead(previous.PairHead):
    def __init__(self, width, routes, policy, allowed_pairs):
        super().__init__(width, routes, "growing", LENGTH, dict.fromkeys(routes, ()))
        self.policy = policy
        self._tables = None
        if allowed_pairs is not None:
            if set(allowed_pairs) != set(routes):
                raise ValueError("allowed_pairs must specify exactly the supplied warm routes")
            self._tables = {r: _pair_table(width, allowed_pairs[r]) for r in routes}
        self._dictionary_bytes = 0 if self._tables is None else sum(t.nbytes for t in self._tables.values())
        self._extra = dict.fromkeys(("stop_checks", "stop_logsumexp_terms", "abandoned", "closed_tests",
                                     "terminal_rejections", "slot_advances", "diagnostic_e4_terms",
                                     "diagnostic_e5_terms", "duration_full_visits", "duration_abandoned_visits"), 0)
        self.last_test = None
        for route, state in self.states.items():
            state.age = 0
            state.position = 0
            state.eligible = width*(width-1)//2 if self._tables is None else len(self._tables[route])
            state.limit = min(4, state.eligible)
            if self._tables is not None:
                state.slot = tuple(map(int, self._tables[route][0])) if state.eligible else None

    def _prepare(self, state):
        if len(state.ids) >= state.limit:
            state.candidate = state.evidence = None
        else:
            super()._prepare(state)

    def _advance(self, route, state):
        state.position = (state.position + 1) % state.eligible
        if self._tables is None:
            state.slot = previous._next_slot(self.width, state.slot)
        else:
            state.slot = tuple(map(int, self._tables[route][state.position]))
        state.age = 0
        self._extra["slot_advances"] += 1
        self._prepare(state)

    def _close(self, route, state, abandoned_log_four=None):
        old_bytes = state.nbytes()
        if state.candidate is not None:
            e5 = _log_five(state.evidence)
            if abandoned_log_four is None:
                self._w["reviews"] += 1
                self._w["review_logsumexp_terms"] += 5
                e4 = _log_four(state.evidence)
                self._extra["diagnostic_e4_terms"] += 4
                self._extra["duration_full_visits"] += LENGTH
                status = "admitted" if e5 >= previous.THRESHOLD else "rejected"
                self._extra["terminal_rejections"] += int(status == "rejected")
            else:
                self._extra["abandoned"] += 1
                self._extra["diagnostic_e5_terms"] += 5
                self._extra["duration_abandoned_visits"] += state.age
                status = "abandoned"
                e4 = abandoned_log_four
            self.last_test = dict(step=self._w["update_calls"], route=int(route), route_visit=state.visits,
                                  start_route_visit=state.visits-state.age+1, age=state.age,
                                  pair=state.candidate, status=status, log_e4=e4, log_e5=e5,
                                  log_lr=e5, admitted=status == "admitted")
            self._extra["closed_tests"] += 1
            if status != "abandoned":
                self.last_review = self.last_test.copy()
            if status == "admitted":
                # Admission follows the 64th incumbent update. The challenger
                # accumulators never train a served coefficient.
                self._w["admission_old_coefficient_copies"] += len(state.pair_weights)
                self._w["admission_old_index_copies"] += state.ids.size
                state.ids = np.vstack((state.ids, state.candidate)).astype(np.intp, copy=False)
                state.pair_weights = np.append(state.pair_weights, 0.)
                self._w["admissions"] += 1
                self.last_event = self.last_test.copy()
        self._advance(route, state)
        self._bytes += state.nbytes() - old_bytes
        self._peak = max(self._peak, self._bytes)

    def update(self, route, base, bits, y, ticket):
        w = self._w
        if (not isinstance(ticket, previous.Ticket) or ticket.owner is not self._owner
                or ticket.step != w["update_calls"] or ticket.route != route or ticket.base != base):
            raise ValueError("expected a current ticket with the same route and base")
        label = previous._target(y)
        if not np.array_equal(previous._signs(self.width, bits), ticket.signs):
            raise ValueError("features changed since forecast")
        state = self.states[route]
        previous._learn(state, ticket.signs, ticket.products, ticket.probability, label)
        w["served_pair_coefficient_updates"] += len(ticket.products)
        w["update_calls"] += 1
        state.visits += 1
        if len(state.ids) == state.limit:
            w["stopped_capacity_visits"] += 1
            return
        state.age += 1
        if state.evidence is None:
            w["skipped_resident_visits"] += 1
            w["skipped_resident_blocks"] += int(state.age == 1)
        else:
            state.evidence += previous._log_ratios(ticket.eta, ticket.alternative_logits, label)
            w["shadow_evidence_updates"] += 5
            w["probe_blocks_started"] += int(state.age == 1)
            if self.policy == "early" and 8 <= state.age < LENGTH:
                self._extra["stop_checks"] += 1
                self._extra["stop_logsumexp_terms"] += 4
                e4 = _log_four(state.evidence)
                if e4 <= REJECTION:
                    self._close(route, state, abandoned_log_four=e4)
                    return
        if state.age == LENGTH:
            self._close(route, state)

    def window(self, route):
        state = self.states[route]
        stopped = len(state.ids) >= state.limit
        kind = "stopped" if stopped else "resident_skip" if state.candidate is None else "probe"
        return {"kind": kind, "age": state.age, "slot": None if stopped else state.slot,
                "candidate_pair": state.candidate, "route_visit": state.visits,
                "log_e4": None if state.evidence is None else _log_four(state.evidence),
                "log_e5": None if state.evidence is None else _log_five(state.evidence)}

    def accounting(self):
        result = super().accounting()
        result.update(self._extra)
        result.update(mode=self.policy, dictionary_id_bytes=self._dictionary_bytes,
                      eligible_pair_counts={str(r): s.eligible for r,s in self.states.items()},
                      partial_windows={str(r): self.window(r) if s.age else None for r,s in self.states.items()})
        result["state_array_bytes"] += self._dictionary_bytes
        result["peak_state_array_bytes"] += self._dictionary_bytes
        return result


def commission(width, routes, warm_rows, mode, *, allowed_pairs=None):
    """Commission a common warm linear search head or one of the original fixed controls."""
    if mode not in MODES or not previous._positive_integer(width) or width < 2:
        raise ValueError("expected a registered mode and integer dictionary width >= 2")
    routes = tuple(routes)
    if (not routes or len(set(routes)) != len(routes)
            or any(not isinstance(r, Integral) or isinstance(r, (bool, np.bool_)) for r in routes)):
        raise ValueError("expected distinct integer route IDs")
    routes = tuple(int(r) for r in routes)
    if mode in ("fixed4", "full", "linear"):
        if allowed_pairs is not None:
            raise ValueError("the fixed controls use the raw dictionary")
        return previous.commission(width, routes, warm_rows, mode)
    head = StopHead(int(width), routes, mode, allowed_pairs)
    head._warm = previous._fit_rows(head, warm_rows)
    head._begin()
    return head
