"""Route-local rank growth with fresh exact-residual confirmation and fixed references."""
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
import math
from pathlib import Path
import random
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "round_10/prototype"))
import factor_head as factor
import nomination_head as nomination

pair = nomination.prior
stop = nomination.inherited
MODES = ("selected", "blind", "explicit", "rank1", "rank2", "cut", "exact", "linear", "full_scaled")
GATED = ("selected", "blind", "explicit")


def _pair_index(width, i, j):
    if not factor._integer(i) or not factor._integer(j) or not 0 <= i < j < width:
        raise ValueError("expected feature indices 0 <= i < j < width")
    return i * (2 * width - i - 1) // 2 + j - i - 1


def _tables(width, routes, allowed):
    if allowed is None:
        allowed = {r: combinations(range(width), 2) for r in routes}
    if set(allowed) != set(routes):
        raise ValueError("expected one dictionary per commissioned route")
    return {r: stop._pair_table(width, allowed[r]) for r in routes}


def _singleton(state, width, coordinate):
    state.coordinate = coordinate
    state.second_factors = np.zeros(width)
    state.second_factors[coordinate] = 1. / math.sqrt(width - 1)
    state.second_factor_accumulator = np.ones(width)
    state.fresh_singleton = True


def _dense_second(state, width, route):
    rng = random.Random(914271 + route)
    values = np.fromiter((rng.uniform(-.05, .05) for _ in range(width)), dtype=float, count=width)
    values[values == 0.] = factor.ZERO_REPLACEMENT
    state.second_factors, state.second_factor_accumulator = values, np.ones(width)


def _quadratic_score(state, base, z):
    """Keep the original first-factor summation order, with a single sigmoid per issued prediction."""
    if state.second_factors is None and state.explicit is None:
        p, eta, projection = factor._served(state, base, z)
        return p, eta, projection, None, None
    if not 0 < base < 1:
        raise ValueError("expected an interior base probability")
    v = state.factors
    projection = float(v @ z)
    eta = (math.log(base) - math.log1p(-base) + state.main[0] + float(state.main[1:] @ z)
           + .5 * (projection * projection - float(v @ v)))
    second_projection = explicit_product = None
    if state.second_factors is not None:
        v2 = state.second_factors
        if state.fresh_singleton:
            second_projection = float(v2[state.coordinate] * z[state.coordinate])
        else:
            second_projection = float(v2 @ z)
            eta += .5 * (second_projection * second_projection - float(v2 @ v2))
    if state.explicit is not None:
        i, j = state.explicit_pair
        explicit_product = int(z[i] * z[j])
        if state.explicit[0] != 0.:
            eta += state.explicit[0] * explicit_product
    return pair.sigmoid(eta), float(eta), projection, second_projection, explicit_product


def _learn(state, z, p, projection, projection2, product, label):
    # The two factors have disjoint storage. Only the issued residual and each vector's own
    # pre-update values enter its gradient, so no coordinate observes another update.
    residual = label - p
    if state.second_factors is not None:
        v = state.second_factors
        g = residual * (projection2 * z - v) - factor.FACTOR_RIDGE * v
        np.clip(g, -factor.GRADIENT_LIMIT, factor.GRADIENT_LIMIT, out=g)
        state.second_factor_accumulator += g * g
        v += factor.FACTOR_RATE * g / np.sqrt(state.second_factor_accumulator)
        state.fresh_singleton = False
    if state.explicit is not None:
        weight, accumulator = state.explicit
        g = min(2., max(-2., residual * product - factor.FACTOR_RIDGE * weight))
        accumulator += g * g
        state.explicit[:] = (weight + factor.FACTOR_RATE * g / math.sqrt(accumulator), accumulator)
    factor._learn(state, z, p, projection, label)


@dataclass(frozen=True, slots=True)
class Ticket:
    owner: object
    step: int
    route: int
    base: float
    signs: np.ndarray
    probability: float
    eta: float
    projection: float
    second_projection: float | None
    explicit_product: int | None
    candidate_pair: tuple | None
    shadow_probability: float | None
    alternative_logits: np.ndarray | None


class BirthHead(factor.FactorHead):
    # These two original methods operate only on the per-route exact table and counters.
    policy = "exact"
    _update_statistic = nomination.NominationHead._update_statistic
    _rank = nomination.NominationHead._rank

    def __init__(self, width, routes, warm_rows, mode, allowed):
        self.mode = mode
        super().__init__(width, routes, () if mode == "rank2" else warm_rows)
        self.last_birth = self.last_event = self.last_review = self.last_test = self.last_nomination = None
        for route, state in self.states.items():
            state.second_factors = state.second_factor_accumulator = None
            state.coordinate = state.blind_coordinate = None
            state.explicit = state.explicit_pair = None
            state.fresh_singleton = False
            state.endpoint_bits = state.scores = state.unserved = state.evidence = None
            state.candidate = None
            state.age = state.eligible = state.position = 0
            if mode == "rank2":
                _dense_second(state, width, route)
        if mode == "rank2":
            n = 0
            for route, base, bits, y in warm_rows:
                state = self.states[route]
                z = factor._signs(width, bits)
                p, _, s1, s2, product = _quadratic_score(state, base, z)
                _learn(state, z, p, s1, s2, product, factor._target(y))
                n += 1
            self._warm.update(fit_visits=n, fit_predictions=n, fit_bias_updates=n, fit_accumulator_updates=n,
                              fit_main_bit_reads=width*n, fit_main_slope_updates=width*n,
                              initial_factor_draws=2*width*len(routes), fit_second_factor_updates=n,
                              fit_second_factor_forecasts=n)
            self._warm.update({"fit_"+k: v for k,v in factor._factor_work(width, 2*n, 2*n).items()})
        self._tables = _tables(width, routes, allowed) if mode in (*GATED, "cut") else {}
        self._counts = dict.fromkeys((
            "second_factor_forecasts","second_factor_updates","singleton_forecasts","explicit_pair_forecasts",
            "explicit_pair_updates","statistic_live_labels","exact_score_updates","exact_sign_products",
            "nomination_pool_mask_reads","nomination_excluded_previous","scored_nominations","ranked_pairs",
            "peak_nomination_workspace_bound_bytes","nominations","shadow_pair_products","shadow_component_forecasts",
            "shadow_mixture_terms","shadow_evidence_updates","closed_tests","reviews","admissions",
            "review_logsumexp_terms","diagnostic_e4_terms","terminal_rejections","probe_blocks_started",
            "evidence_resets","evidence_reset_writes","endpoint_bit_draws","blind_coordinate_draws",
            "blind_endpoint_operand_reads","blind_distinct_endpoint_count","birth_endpoint_lookups",
            "factor_births","explicit_births","cut_installations","stopped_gate_visits"),0)
        self._search = self._counts  # The Round 10 rank/statistic kernels charge their native work here.
        self._hist = {r: Counter() for r in routes}
        for route, table in self._tables.items():
            state = self.states[route]
            state.eligible = len(table)
            if mode == "selected":
                rng = random.Random(916271 + route)
                n = width*(width-1)//2
                state.endpoint_bits = np.fromiter((rng.getrandbits(1) for _ in range(n)), dtype=np.uint8, count=n)
                self._counts["endpoint_bit_draws"] += n
            if mode in ("blind", "cut") and len(table):
                endpoints = sorted({int(x) for x in table.flat})
                state.blind_coordinate = random.Random(915271 + route).choice(endpoints)
                self._counts["blind_coordinate_draws"] += 1
                self._counts["blind_endpoint_operand_reads"] += table.size
                self._counts["blind_distinct_endpoint_count"] += len(endpoints)
            if mode == "cut" and len(table):
                _singleton(state, width, state.blind_coordinate)
                self._counts["cut_installations"] += 1
            if mode in GATED:
                state.scores = np.zeros(len(table))
                state.unserved = np.ones(len(table), dtype=bool)
                if len(table):
                    self._open(route, state, 0, None, len(table))
        dictionary_rows = sum(len(table) for table in self._tables.values())
        dictionary_bytes = sum(table.nbytes for table in self._tables.values())
        self._warm.update(commission_dictionary_pair_id_rows=dictionary_rows,
                          commission_dictionary_index_writes=2*dictionary_rows,
                          commission_dictionary_array_bytes=dictionary_bytes,
                          commission_released_cut_dictionary_bytes=dictionary_bytes if mode == "cut" else 0,
                          commission_endpoint_bit_draws=self._counts["endpoint_bit_draws"],
                          commission_blind_coordinate_draws=self._counts["blind_coordinate_draws"],
                          commission_blind_endpoint_operand_reads=self._counts["blind_endpoint_operand_reads"],
                          commission_blind_distinct_endpoint_count=self._counts["blind_distinct_endpoint_count"])
        # The cut stores only the installed factor and coordinate for deployment.
        if mode == "cut":
            self._tables.clear()
        self._peak = self._array_bytes()

    def _open(self, route, state, idx, score, pool):
        state.position = idx
        state.candidate = tuple(map(int, self._tables[route][idx]))
        state.evidence = np.zeros(5)
        state.age = 0
        self._counts["nominations"] += 1
        self._counts["evidence_resets"] += 1
        self._counts["evidence_reset_writes"] += 5
        self._hist[route][pool] += 1
        self.last_nomination = dict(step=self._updates, route=route, route_visit=state.visits,
                                    pair=state.candidate, eligible_count=pool, unserved_count=state.eligible, score=score)

    def forecast(self, route, base, bits):
        state = self.states[route]
        z = factor._signs(self.width, bits)
        p, eta, s1, s2, product = _quadratic_score(state, base, z)
        alt = shadow = None
        w = self._counts
        if state.candidate is not None:
            i, j = state.candidate
            alt = eta + pair.OFFSETS * (z[i]*z[j])
            hypotheses = np.exp(-np.logaddexp(0., -alt))
            weights = np.exp(state.evidence - state.evidence.max())
            shadow = float(weights @ hypotheses / weights.sum())
            alt.setflags(write=False)
            w["shadow_pair_products"] += 1
            w["shadow_component_forecasts"] += 5
            w["shadow_mixture_terms"] += 5
        self._forecasts += 1
        w["second_factor_forecasts"] += int(s2 is not None)
        w["singleton_forecasts"] += int(state.fresh_singleton)
        w["explicit_pair_forecasts"] += int(product is not None)
        z.setflags(write=False)
        return p, Ticket(self._owner, self._updates, route, base, z, p, eta, s1, s2, product,
                         state.candidate, shadow, alt)

    def update(self, route, base, bits, y, ticket):
        if (not isinstance(ticket, Ticket) or ticket.owner is not self._owner or ticket.step != self._updates
                or ticket.route != route or ticket.base != base):
            raise ValueError("expected a current forecast ticket with the same route and base")
        label = factor._target(y)
        if not np.array_equal(factor._signs(self.width, bits), ticket.signs):
            raise ValueError("features changed since forecast")
        state = self.states[route]
        _learn(state, ticket.signs, ticket.probability, ticket.projection, ticket.second_projection,
               ticket.explicit_product, label)
        w = self._counts
        w["second_factor_updates"] += int(ticket.second_projection is not None)
        w["explicit_pair_updates"] += int(ticket.explicit_product is not None)
        self._updates += 1
        state.visits += 1
        if state.candidate is None:
            w["stopped_gate_visits"] += int(self.mode in GATED)
            return
        state.age += 1
        self._update_statistic(route, state, ticket.signs, label-ticket.probability)
        state.evidence += pair._log_ratios(ticket.eta, ticket.alternative_logits, label)
        w["shadow_evidence_updates"] += 5
        w["probe_blocks_started"] += int(state.age == 1)
        if state.age == stop.LENGTH:
            self._review(route, state)

    def _review(self, route, state):
        w = self._counts
        e4, e5 = stop._log_four(state.evidence), stop._log_five(state.evidence)
        admitted = e5 >= pair.THRESHOLD
        confirmed = state.candidate
        self.last_test = self.last_review = dict(step=self._updates, route=route, route_visit=state.visits,
            start_route_visit=state.visits-state.age+1, age=state.age, pair=confirmed,
            status="admitted" if admitted else "rejected", log_e4=e4, log_e5=e5, log_lr=e5, admitted=admitted)
        w["reviews"] += 1
        w["closed_tests"] += 1
        w["review_logsumexp_terms"] += 5
        w["diagnostic_e4_terms"] += 4
        if not admitted:
            w["terminal_rejections"] += 1
            omit = state.eligible > 1
            w["nomination_excluded_previous"] += int(omit)
            idx, score = self._rank(route, state, omit)
            self._open(route, state, idx, score, state.eligible-int(omit))
            return
        self.last_event = dict(self.last_test)
        w["admissions"] += 1
        state.candidate = state.evidence = None
        state.age = 0
        coordinate = None
        if self.mode == "explicit":
            state.explicit_pair = confirmed
            state.explicit = np.array([0., 1.])
            w["explicit_births"] += 1
        else:
            if self.mode == "selected":
                bit = state.endpoint_bits[_pair_index(self.width, *confirmed)]
                coordinate = confirmed[int(bit)]
            else:
                coordinate = state.blind_coordinate
            _singleton(state, self.width, coordinate)
            w["birth_endpoint_lookups"] += 1
            w["factor_births"] += 1
        self.last_birth = dict(step=self._updates, route=route, route_visit=state.visits, pair=confirmed,
                               coordinate=coordinate)
        self._peak = max(self._peak, self._array_bytes())

    def birth_coordinate(self, route):
        return self.states[route].coordinate

    def effective_pair(self, route, i, j):
        _pair_index(self.width, i, j)
        s = self.states[route]
        result = s.factors[i] * s.factors[j]
        if s.second_factors is not None:
            result += s.second_factors[i] * s.second_factors[j]
        if s.explicit_pair == (i, j):
            result += s.explicit[0]
        return float(result)

    def window(self, route):
        s = self.states[route]
        return dict(kind="probe" if s.candidate is not None else "stopped", age=s.age,
                    slot=s.candidate, candidate_pair=s.candidate, route_visit=s.visits,
                    log_e4=stop._log_four(s.evidence) if s.evidence is not None else None,
                    log_e5=stop._log_five(s.evidence) if s.evidence is not None else None)

    def _array_bytes(self):
        return (sum(t.nbytes for t in self._tables.values()) + sum(s.nbytes() + sum(x.nbytes for x in (
            s.second_factors, s.second_factor_accumulator, s.explicit, s.scores, s.unserved,
            s.endpoint_bits, s.evidence) if x is not None) for s in self.states.values()))

    def accounting(self):
        out = super().accounting()
        w = self._counts
        states = self.states
        width = self.width
        seconds = sum(s.second_factors is not None for s in states.values())
        scalars = sum(s.explicit is not None for s in states.values())
        extra = width*seconds + scalars
        work = factor._factor_work(width, self._forecasts + w["second_factor_forecasts"] - w["singleton_forecasts"],
                                   self._updates + w["second_factor_updates"])
        out.update(w)
        out.update(work)
        out.pop("ticket_array_bytes_per_forecast")
        out.update(
            mode=self.mode, parameter_count=out["parameter_count"]+extra,
            optimizer_scalar_count=out["optimizer_scalar_count"]+extra,
            state_array_bytes=self._array_bytes(), peak_state_array_bytes=self._peak,
            optimizer_bytes=8*(out["optimizer_scalar_count"]+extra),
            dictionary_id_bytes=sum(t.nbytes for t in self._tables.values()),
            statistic_bytes=sum(s.scores.nbytes for s in states.values() if s.scores is not None),
            unserved_mask_bytes=sum(s.unserved.nbytes for s in states.values() if s.unserved is not None),
            endpoint_bit_bytes=sum(s.endpoint_bits.nbytes for s in states.values() if s.endpoint_bits is not None),
            evidence_bytes=sum(s.evidence.nbytes for s in states.values() if s.evidence is not None),
            ticket_sign_array_bytes_per_forecast=width,
            issued_ticket_array_bytes=width*self._forecasts+40*w["shadow_pair_products"],
            peak_issued_ticket_array_bytes=(width if self._forecasts else 0)+40*int(w["shadow_pair_products"]>0),
            served_pair_products=w["explicit_pair_forecasts"], served_product_operand_reads=2*w["explicit_pair_forecasts"],
            served_pair_coefficient_updates=w["explicit_pair_updates"], shadow_product_operand_reads=2*w["shadow_pair_products"],
            explicit_accumulator_updates=w["explicit_pair_updates"], explicit_clip_coordinates=w["explicit_pair_updates"],
            explicit_ridge_coordinates=w["explicit_pair_updates"], singleton_projection_scalar_products=w["singleton_forecasts"],
            eligible_pair_counts={str(r):s.eligible for r,s in states.items()},
            birth_coordinates={str(r):s.coordinate for r,s in states.items()},
            selected={str(r):([] if s.explicit_pair is None else [list(s.explicit_pair)]) for r,s in states.items()},
            eligible_pool_histogram={str(r):dict(self._hist[r]) for r in states},
            partial_windows={str(r):self.window(r) if s.age else None for r,s in states.items()},
            statistic_update_workspace_bound_bytes=10*max((s.eligible for s in states.values()), default=0)
                if self.mode in GATED else 0,
            warm=dict(self._warm))
        return out


class ScaledFull(pair.PairHead):
    def __init__(self, width, routes, warm):
        ids = pair._all_ids(width)
        super().__init__(width, routes, "full", 64, dict.fromkeys(routes, ids))
        self.rate = .2 * math.sqrt((width+1)/(width+1+len(ids)))
        n = 0
        for route, base, bits, label in warm:
            state = self.states[route]
            z = pair._signs(width, bits)
            products, _, p = pair._served(state, base, z)
            self._fit(state, z, products, p, pair._target(label))
            n += 1
        self._warm = dict(fit_visits=n, fit_main_bit_reads=width*n, fit_pair_products=len(ids)*n,
                          fit_predictions=n, fit_main_slope_updates=width*n, fit_bias_updates=n,
                          fit_accumulator_updates=n, fit_pair_coefficient_updates=len(ids)*n)
        self._begin()

    def _fit(self, state, z, products, p, label):
        residual = label - p
        state.accumulator[0] += residual*residual
        delta = self.rate * residual / math.sqrt(state.accumulator[0])
        state.main[0] += delta
        state.main[1:] += delta*z
        state.pair_weights += delta*products

    def update(self, route, base, bits, y, ticket):
        if (not isinstance(ticket, pair.Ticket) or ticket.owner is not self._owner
                or ticket.step != self._w["update_calls"] or ticket.route != route or ticket.base != base):
            raise ValueError("expected a current ticket with the same route and base")
        label = pair._target(y)
        if not np.array_equal(pair._signs(self.width,bits),ticket.signs):
            raise ValueError("features changed since forecast")
        state = self.states[route]
        self._fit(state, ticket.signs, ticket.products, ticket.probability, label)
        self._w["update_calls"] += 1
        self._w["served_pair_coefficient_updates"] += len(ticket.products)
        state.visits += 1


class Native:
    last_birth = None

    def __init__(self, mode, head):
        self.mode = mode
        self._head = head
        self.forecast, self.update = head.forecast, head.update

    def __getattr__(self, name):
        return getattr(self._head, name)

    def birth_coordinate(self, route):
        self.states[route]
        return None

    def effective_pair(self, route, i, j):
        idx = _pair_index(self.width, i, j)
        state = self.states[route]
        if self.mode == "rank1":
            return float(state.factors[i]*state.factors[j])
        if self.mode == "full_scaled":
            return float(state.pair_weights[idx])
        for k, (left, right) in enumerate(state.ids):
            if i == left and j == right:
                return float(state.pair_weights[k])
        return 0.

    def accounting(self):
        out = self._head.accounting()
        count = out.get("optimizer_scalar_count", len(self.states))
        out.update(mode=self.mode, optimizer_scalar_count=count, optimizer_bytes=8*count,
                   birth_coordinates={str(r):None for r in self.states})
        return out


def commission(width, routes, warm_rows, mode, *, allowed_pairs=None):
    if not factor._integer(width) or width < 2 or mode not in MODES:
        raise ValueError("expected integer width >= 2 and a registered mode")
    routes = tuple(routes)
    if not routes or any(not factor._integer(r) for r in routes) or len(set(routes)) != len(routes):
        raise ValueError("expected distinct integer route IDs")
    width, routes = int(width), tuple(map(int, routes))
    if allowed_pairs is not None and mode not in (*GATED, "cut", "exact"):
        raise ValueError("this fixed mode uses its full raw input")
    if mode in (*GATED, "cut", "rank2"):
        return BirthHead(width, routes, warm_rows, mode, allowed_pairs)
    if mode == "rank1":
        head = factor.commission_factor(width, routes, warm_rows)
    elif mode == "full_scaled":
        head = ScaledFull(width, routes, warm_rows)
    else:
        head = nomination.commission(width, routes, warm_rows, mode, allowed_pairs=allowed_pairs)
    return Native(mode, head)
