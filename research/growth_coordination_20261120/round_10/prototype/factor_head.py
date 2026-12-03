"""Fixed rank-one logistic factorization machine on route-local signed bits."""

from dataclasses import dataclass
import math
from numbers import Integral
import random

import numpy as np


INITIAL_SEED = 913271
INITIAL_SCALE = 0.05
ZERO_REPLACEMENT = 0.025
MAIN_RATE = 0.2
FACTOR_RATE = 0.1
FACTOR_RIDGE = 1e-4
GRADIENT_LIMIT = 2.0


def _integer(x):
    return isinstance(x, Integral) and not isinstance(x, (bool, np.bool_))


def _signs(width, bits):
    raw = np.asarray(bits)
    if raw.shape != (width,) or np.any((raw != 0) & (raw != 1)):
        raise ValueError("expected one binary value per input feature")
    return 2 * raw.astype(np.int8, copy=False) - 1


def _target(y):
    if y != 0 and y != 1:
        raise ValueError("expected a binary label")
    return int(y)


@dataclass
class _State:
    main: np.ndarray
    accumulator: np.ndarray
    factors: np.ndarray
    factor_accumulator: np.ndarray
    visits: int = 0

    def nbytes(self):
        return sum(a.nbytes for a in (self.main, self.accumulator, self.factors,
                                      self.factor_accumulator))


def _new_state(width, route):
    rng = random.Random(INITIAL_SEED + route)
    factors = np.fromiter((rng.uniform(-INITIAL_SCALE, INITIAL_SCALE) for _ in range(width)),
                          dtype=np.float64, count=width)
    factors[factors == 0.] = ZERO_REPLACEMENT
    return _State(np.zeros(width + 1), np.ones(1), factors, np.ones(width))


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
    candidate_pair: None = None
    shadow_probability: None = None


def _served(state, base, signs):
    if not 0 < base < 1:
        raise ValueError("expected an interior base probability")
    projection = float(state.factors @ signs)
    norm_squared = float(state.factors @ state.factors)
    eta = (math.log(base) - math.log1p(-base) + state.main[0]
           + float(state.main[1:] @ signs) + 0.5 * (projection * projection - norm_squared))
    exp = math.exp(-abs(eta))
    p = 1 / (1 + exp) if eta >= 0 else exp / (1 + exp)
    return p, float(eta), projection


def _learn(state, signs, p, projection, label):
    residual = label - p
    gradient = residual * (projection * signs - state.factors) - FACTOR_RIDGE * state.factors
    np.clip(gradient, -GRADIENT_LIMIT, GRADIENT_LIMIT, out=gradient)
    state.accumulator[0] += residual * residual
    delta = MAIN_RATE * residual / math.sqrt(state.accumulator[0])
    state.main[0] += delta
    state.main[1:] += delta * signs
    state.factor_accumulator += gradient * gradient
    state.factors += FACTOR_RATE * gradient / np.sqrt(state.factor_accumulator)


def _factor_work(width, forecasts, updates):
    n = width * updates
    return {
        "factor_projection_terms": width * forecasts,
        "factor_norm_terms": width * forecasts,
        "factor_projection_squares": forecasts,
        "factor_gradient_coordinates": n,
        "factor_ridge_coordinates": n,
        "factor_clip_coordinates": n,
        "factor_accumulator_updates": n,
        "factor_parameter_updates": n,
    }


class FactorHead:
    mode = "factor"
    last_event = last_review = last_test = None

    def __init__(self, width, routes, warm_rows):
        self.width = width
        self.states = {route: _new_state(width, route) for route in routes}
        self._owner = object()
        self._forecasts = self._updates = 0
        n = 0
        for route, base, bits, y in warm_rows:
            state = self.states[route]
            signs = _signs(width, bits)
            p, _, projection = _served(state, base, signs)
            _learn(state, signs, p, projection, _target(y))
            n += 1
        self._warm = {
            "fit_visits": n, "fit_main_bit_reads": n * width, "fit_pair_products": 0,
            "fit_predictions": n, "fit_main_slope_updates": n * width, "fit_bias_updates": n,
            "fit_accumulator_updates": n, "fit_pair_coefficient_updates": 0,
            "initial_factor_draws": len(routes) * width,
            **{"fit_" + k: v for k, v in _factor_work(width, n, n).items()},
        }

    def forecast(self, route, base, bits):
        signs = _signs(self.width, bits)
        p, eta, projection = _served(self.states[route], base, signs)
        signs.setflags(write=False)
        self._forecasts += 1
        return p, Ticket(self._owner, self._updates, route, base, signs, p, eta, projection)

    def update(self, route, base, bits, y, ticket):
        if (not isinstance(ticket, Ticket) or ticket.owner is not self._owner
                or ticket.step != self._updates or ticket.route != route or ticket.base != base):
            raise ValueError("expected a current forecast ticket with the same route and base")
        label = _target(y)
        if not np.array_equal(_signs(self.width, bits), ticket.signs):
            raise ValueError("features changed since forecast")
        state = self.states[route]
        _learn(state, ticket.signs, ticket.probability, ticket.projection, label)
        state.visits += 1
        self._updates += 1

    def accounting(self):
        width, n, m = self.width, self._forecasts, self._updates
        state_bytes = sum(state.nbytes() for state in self.states.values())
        return {
            "mode": self.mode, "width": width, "forecast_calls": n, "update_calls": m,
            "issued_predictions": n, "forecast_bit_reads": width * n,
            "validation_bit_reads": width * m, "main_slope_updates": width * m,
            "intercept_updates": m, "accumulator_updates": m,
            "served_pair_products": 0, "served_product_operand_reads": 0,
            "served_pair_coefficient_updates": 0, "shadow_pair_products": 0,
            "shadow_product_operand_reads": 0, "shadow_component_forecasts": 0,
            "shadow_mixture_terms": 0, "shadow_evidence_updates": 0, "reviews": 0,
            "admissions": 0, "parameter_count": len(self.states) * (2 * width + 1),
            "optimizer_scalar_count": len(self.states) * (width + 1),
            "state_array_bytes": state_bytes, "peak_state_array_bytes": state_bytes,
            "ticket_array_bytes_per_forecast": width, **_factor_work(width, n, m),
            "selected": {str(route): [] for route in self.states},
            "route_visits": {str(route): state.visits for route, state in self.states.items()},
            "warm": dict(self._warm),
        }


def commission_factor(width, routes, warm_rows):
    if not _integer(width) or width < 2:
        raise ValueError("expected integer width >= 2")
    routes = tuple(routes)
    if not routes or any(not _integer(r) for r in routes) or len(set(routes)) != len(routes):
        raise ValueError("expected distinct integer route IDs")
    return FactorHead(int(width), tuple(int(r) for r in routes), warm_rows)
