"""Route-local logistic heads with fixed rosters or charged, zero-initialized admissions."""

from dataclasses import dataclass
from itertools import combinations
import math
from numbers import Integral
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "round_07/checks"))
from all_bits_model import sigmoid


MODES = ("growing", "fixed4", "full", "linear")
OFFSETS = np.arange(-2., 3.)
LOG_FIVE = math.log(5.)
THRESHOLD = math.log(10.)


def _positive_integer(x):
    return isinstance(x, Integral) and not isinstance(x, (bool, np.bool_)) and x > 0


def _signs(width, bits):
    raw = np.asarray(bits)
    if raw.shape != (width,) or np.any((raw != 0) & (raw != 1)):
        raise ValueError("expected one binary value per input feature")
    return 2*raw.astype(np.int8, copy=False) - 1


def _target(y):
    if y != 0 and y != 1:
        raise ValueError("expected a binary label")
    return int(y)


def _all_ids(width):
    return np.asarray(list(combinations(range(width), 2)), dtype=np.intp).reshape(-1, 2)


def _next_slot(width, pair):
    i, j = pair
    if j+1 < width:
        return i, j+1
    if i+2 < width:
        return i+1, i+2
    return 0, 1


@dataclass
class _State:
    main: np.ndarray
    accumulator: np.ndarray
    ids: np.ndarray
    pair_weights: np.ndarray
    visits: int = 0
    slot: tuple = (0, 1)
    candidate: tuple | None = None
    evidence: np.ndarray | None = None

    def nbytes(self):
        return (self.main.nbytes + self.accumulator.nbytes + self.ids.nbytes + self.pair_weights.nbytes
                + (0 if self.evidence is None else self.evidence.nbytes))


@dataclass(frozen=True, slots=True)
class Ticket:
    owner: object
    step: int
    route: int
    base: float
    signs: np.ndarray
    products: np.ndarray
    probability: float
    eta: float
    candidate_pair: tuple | None
    shadow_probability: float | None
    alternative_logits: np.ndarray | None


def _served(state, base, signs):
    if not 0 < base < 1:
        raise ValueError("expected an interior base probability")
    ids = state.ids
    products = signs[ids[:, 0]] * signs[ids[:, 1]]
    eta = (math.log(base) - math.log1p(-base) + state.main[0]
           + float(state.main[1:] @ signs))
    if len(products):
        # A left-to-right reduction preserves the pre-admission sum bit-for-bit
        # when the new, zero coefficient is appended to the old roster.
        eta += np.add.accumulate(state.pair_weights * products)[-1]
    return products, float(eta), sigmoid(eta)


def _learn(state, signs, products, p, y):
    residual = y-p
    state.accumulator[0] += residual*residual
    delta = .2*residual / math.sqrt(state.accumulator[0])
    state.main[0] += delta
    state.main[1:] += delta*signs.astype(float, copy=False)
    if len(products):
        state.pair_weights += delta*products.astype(float, copy=False)


def _log_ratios(eta, alternative_logits, y):
    # Log probabilities from logits remain finite even if sigmoid rounds to an endpoint.
    sign = 1 - 2*y
    return np.logaddexp(0., sign*eta) - np.logaddexp(0., sign*alternative_logits)


def _new_state(width, ids):
    pairs = np.array(ids, dtype=np.intp, copy=True).reshape(-1, 2)
    return _State(np.zeros(width+1), np.ones(1), pairs, np.zeros(len(pairs)))


def _fit_rows(head, rows):
    """Replay fit-only warm rows without advancing the deployment clocks."""
    n = products_done = 0
    for route, base, bits, y in rows:
        state = head.states[route]
        signs = _signs(head.width, bits)
        products, _, p = _served(state, base, signs)
        _learn(state, signs, products, p, _target(y))
        n += 1
        products_done += len(products)
    return {"fit_visits": n, "fit_main_bit_reads": head.width*n, "fit_pair_products": products_done,
            "fit_predictions": n, "fit_main_slope_updates": head.width*n, "fit_bias_updates": n,
            "fit_accumulator_updates": n, "fit_pair_coefficient_updates": products_done}


def _warm_selection(width, routes, rows):
    ids = _all_ids(width)
    backbones = {r: _new_state(width, ()) for r in routes}
    scores = {r: np.zeros((len(ids), 5)) for r in routes}
    n = 0
    for route, base, bits, y in rows:
        label = _target(y)
        state = backbones[route]
        signs = _signs(width, bits)
        empty, eta, p = _served(state, base, signs)
        products = signs[ids[:, 0]]*signs[ids[:, 1]]
        # Uniform symmetric offsets give the same five numbers, reversed for
        # product -1. Every candidate still needs its own five evidence additions.
        positive = _log_ratios(eta, eta+OFFSETS, label)
        scores[route] += np.where(products[:, None] > 0, positive, positive[::-1])
        _learn(state, signs, empty, p, label)
        n += 1
    selected = {}
    for route, table in scores.items():
        rank_score = np.round(np.logaddexp.reduce(table, axis=1) - LOG_FIVE, 12)
        order = np.argsort(-rank_score, kind="stable")[:4]
        selected[route] = ids[np.sort(order)]
    selection = {"selection_visits": n, "selection_main_bit_reads": n*width,
                 "selection_parent_predictions": n, "selection_main_slope_updates": n*width,
                 "selection_bias_updates": n, "selection_accumulator_updates": n,
                 "selection_pair_products": n*len(ids), "selection_product_operand_reads": 2*n*len(ids),
                 "selection_offset_likelihoods_evaluated": 5*n,
                 "selection_pair_offset_evidence_additions": 5*n*len(ids),
                 "selection_ranked_pairs": len(routes)*len(ids),
                 "selection_evidence_and_id_bytes": ids.nbytes + sum(s.nbytes for s in scores.values()),
                 "selection_backbone_bytes": sum(s.nbytes() for s in backbones.values())}
    return selected, selection


class PairHead:
    def __init__(self, width, routes, mode, block, selected):
        self.mode, self.width, self.block = mode, width, block
        self.capacity = min(4, width*(width-1)//2)
        self.states = {r: _new_state(width, selected[r]) for r in routes}
        self._owner = object()
        self.last_event = self.last_review = None
        self._warm = {}
        self._peak = 0
        self._bytes = sum(s.nbytes() for s in self.states.values())
        self._w = dict.fromkeys((
            "forecast_calls", "update_calls", "served_pair_products", "served_pair_coefficient_updates",
            "shadow_pair_products", "shadow_component_forecasts", "shadow_evidence_updates",
            "shadow_mixture_terms", "reviews", "admissions", "evidence_resets", "evidence_reset_writes",
            "probe_blocks_started", "skipped_resident_blocks", "skipped_resident_visits",
            "stopped_capacity_visits", "schedule_membership_comparisons", "review_logsumexp_terms",
            "admission_old_coefficient_copies", "admission_old_index_copies"), 0)

    def _prepare(self, state):
        state.candidate = state.evidence = None
        if self.mode != "growing" or len(state.ids) >= self.capacity:
            return
        for i, j in state.ids:
            self._w["schedule_membership_comparisons"] += 1
            if (i,j) == state.slot:
                return
        state.candidate = state.slot
        state.evidence = np.zeros(5)
        self._w["evidence_resets"] += 1
        self._w["evidence_reset_writes"] += 5

    def _begin(self):
        for state in self.states.values():
            self._prepare(state)
        self._bytes = sum(s.nbytes() for s in self.states.values())
        self._peak = self._bytes

    def forecast(self, route, base, bits):
        state = self.states[route]
        signs = _signs(self.width, bits)
        products, eta, p = _served(state, base, signs)
        alt = shadow = None
        if state.candidate is not None:
            i, j = state.candidate
            alt = eta + OFFSETS * (signs[i]*signs[j])
            hypotheses = np.exp(-np.logaddexp(0., -alt))
            weights = np.exp(state.evidence-state.evidence.max())
            shadow = float(weights @ hypotheses / weights.sum())
            alt.setflags(write=False)
            self._w["shadow_pair_products"] += 1
            self._w["shadow_component_forecasts"] += 5
            self._w["shadow_mixture_terms"] += 5
        self._w["forecast_calls"] += 1
        self._w["served_pair_products"] += len(products)
        signs.setflags(write=False)
        products.setflags(write=False)
        return p, Ticket(self._owner, self._w["update_calls"], route, base, signs, products,
                         p, eta, state.candidate, shadow, alt)

    def _close_window(self, route, state):
        old_bytes = state.nbytes()
        if state.candidate is not None:
            log_lr = float(np.logaddexp.reduce(state.evidence) - LOG_FIVE)
            admitted = log_lr >= THRESHOLD
            self.last_review = dict(step=self._w["update_calls"], route=int(route), route_visit=state.visits,
                                    pair=state.candidate, log_lr=log_lr, admitted=admitted)
            self._w["reviews"] += 1
            self._w["review_logsumexp_terms"] += 5
            if admitted:
                self._w["admission_old_coefficient_copies"] += len(state.pair_weights)
                self._w["admission_old_index_copies"] += state.ids.size
                state.ids = np.vstack((state.ids, state.candidate)).astype(np.intp, copy=False)
                state.pair_weights = np.append(state.pair_weights, 0.)
                self.last_event = dict(self.last_review)
                self._w["admissions"] += 1
        state.slot = _next_slot(self.width, state.slot)
        self._prepare(state)
        self._bytes += state.nbytes() - old_bytes
        self._peak = max(self._peak, self._bytes)

    def update(self, route, base, bits, y, ticket):
        if (not isinstance(ticket, Ticket) or ticket.owner is not self._owner or ticket.step != self._w["update_calls"]
                or ticket.route != route or ticket.base != base):
            raise ValueError("expected a current forecast ticket with the same route and base")
        label = _target(y)
        if not np.array_equal(_signs(self.width, bits), ticket.signs):
            raise ValueError("features changed since forecast")
        state = self.states[route]
        _learn(state, ticket.signs, ticket.products, ticket.probability, label)
        w = self._w
        w["served_pair_coefficient_updates"] += len(ticket.products)
        w["update_calls"] += 1
        state.visits += 1
        if self.mode != "growing":
            return
        if len(state.ids) == self.capacity:
            w["stopped_capacity_visits"] += 1
            return
        starts = (state.visits-1) % self.block == 0
        if state.evidence is not None:
            state.evidence += _log_ratios(ticket.eta, ticket.alternative_logits, label)
            w["shadow_evidence_updates"] += 5
            w["probe_blocks_started"] += int(starts)
        else:
            w["skipped_resident_visits"] += 1
            w["skipped_resident_blocks"] += int(starts)
        if state.visits % self.block == 0:
            self._close_window(route, state)

    def accounting(self):
        w = self._w
        params = sum(self.width+1+len(s.ids) for s in self.states.values())
        return {**w, "mode": self.mode, "width": self.width, "block": self.block,
                "forecast_bit_reads": self.width*w["forecast_calls"],
                "validation_bit_reads": self.width*w["update_calls"],
                "served_product_operand_reads": 2*w["served_pair_products"],
                "shadow_product_operand_reads": 2*w["shadow_pair_products"],
                "issued_predictions": w["forecast_calls"], "main_slope_updates": self.width*w["update_calls"],
                "intercept_updates": w["update_calls"], "accumulator_updates": w["update_calls"],
                "parameter_count": params, "state_array_bytes": self._bytes, "peak_state_array_bytes": self._peak,
                "selected": {str(r): s.ids.tolist() for r,s in self.states.items()},
                "route_visits": {str(r): s.visits for r,s in self.states.items()},
                "warm": dict(self._warm)}


def commission(width, routes, warm_rows, mode, block=64):
    if not _positive_integer(width) or width < 2 or not _positive_integer(block) or mode not in MODES:
        raise ValueError("expected width >=2, a positive integer block and a registered mode")
    width, block = int(width), int(block)
    routes = tuple(routes)
    if (not routes or any(not isinstance(r, Integral) or isinstance(r,(bool,np.bool_)) for r in routes)
            or len(set(routes)) != len(routes)):
        raise ValueError("expected distinct integer route IDs")
    routes = tuple(int(r) for r in routes)
    selection = {}
    if mode == "fixed4":
        # The second pass must see the original values, including for generators
        # whose producer recycles a mutable feature buffer.
        warm_rows = [(r, b, np.array(x, copy=True), _target(y)) for r,b,x,y in warm_rows]
        selected, selection = _warm_selection(width, routes, warm_rows)
        selection["buffered_warm_rows"] = len(warm_rows)
        selection["buffered_warm_feature_bytes"] = sum(x.nbytes for _,_,x,_ in warm_rows)
    else:
        shared = _all_ids(width) if mode == "full" else ()
        selected = dict.fromkeys(routes, shared)
    head = PairHead(width, routes, mode, block, selected)
    head._warm = {**selection, **_fit_rows(head, warm_rows)}
    head._begin()
    return head
