"""Independent explicit-pair, finite-difference and lifecycle fixtures, with no study inputs."""

import argparse
from hashlib import sha256
from itertools import combinations, product
import json
import math
from pathlib import Path
import random
import sys
from unittest.mock import patch

import numpy as np

from factor_head import commission_factor


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "round_08/prototype"))
from pair_head import commission as commission_original


class Expanded:
    """Scalar reference forms every pair and accumulates its two derivatives."""
    def __init__(self, width, route):
        generator = random.Random(913271 + route)
        self.a = 0.
        self.w = [0.] * width
        self.g = 1.
        self.v = [generator.uniform(-.05, .05) or .025 for _ in range(width)]
        self.h = [1.] * width
        self.pairs = list(combinations(range(width), 2))

    def score(self, base, bits):
        z = [2 * int(x) - 1 for x in bits]
        eta = (math.log(base / (1 - base)) + self.a
               + math.fsum(w * x for w, x in zip(self.w, z))
               + math.fsum(self.v[i] * self.v[j] * z[i] * z[j] for i, j in self.pairs))
        derivative = [0.] * len(z)
        for i, j in self.pairs:
            derivative[i] += self.v[j] * z[i] * z[j]
            derivative[j] += self.v[i] * z[i] * z[j]
        return eta, 1. / (1. + math.exp(-eta)), z, derivative

    def step(self, base, bits, y):
        eta, p, z, derivative = self.score(base, bits)
        residual = y - p
        gradients = [max(-2., min(2., residual * d - .0001 * v))
                     for d, v in zip(derivative, self.v)]
        self.g += residual ** 2
        delta = .2 * residual / math.sqrt(self.g)
        self.a += delta
        for j, grad in enumerate(gradients):
            self.w[j] += delta * z[j]
            self.h[j] += grad ** 2
            self.v[j] += .1 * grad / math.sqrt(self.h[j])
        return eta, p

    def flat(self):
        return [self.a, *self.w, self.g, *self.v, *self.h]


def flat(state):
    return np.concatenate((state.main, state.accumulator, state.factors, state.factor_accumulator))


def maxdiff(first, second):
    return float(np.max(np.abs(np.asarray(first) - np.asarray(second))))


def example_rows(width, routes, count):
    rng = random.Random(51981723)
    for _ in range(count):
        yield (rng.choice(routes), rng.uniform(.1, .9),
               tuple(rng.randrange(2) for _ in range(width)), rng.randrange(2))


def expanded_path():
    width, routes = 8, (13, -2, 7)
    rows = list(example_rows(width, routes, 270))
    cut = 43
    references = {r: Expanded(width, r) for r in routes}
    model = commission_factor(width, routes, iter(rows[:cut]))
    for r, base, bits, y in rows[:cut]:
        references[r].step(base, bits, y)
    max_state = max(maxdiff(flat(model.states[r]), ref.flat()) for r, ref in references.items())
    max_logit = max_probability = 0.
    for r, base, bits, y in rows[cut:]:
        p, ticket = model.forecast(r, base, bits)
        eta_ref, p_ref = references[r].step(base, bits, y)
        max_logit = max(max_logit, abs(ticket.eta - eta_ref))
        max_probability = max(max_probability, abs(p - p_ref))
        model.update(r, base, bits, y, ticket)
        max_state = max(max_state, maxdiff(flat(model.states[r]), references[r].flat()))
    assert max(max_logit, max_probability, max_state) < 2e-12
    counts = model.accounting()
    n = len(rows) - cut
    assert counts["forecast_calls"] == counts["update_calls"] == n
    assert counts["warm"]["fit_visits"] == cut
    assert counts["warm"]["initial_factor_draws"] == len(routes) * width
    for key in ("factor_projection_terms", "factor_norm_terms", "factor_gradient_coordinates",
                "factor_ridge_coordinates", "factor_clip_coordinates", "factor_accumulator_updates",
                "factor_parameter_updates"):
        assert counts[key] == width * n and counts["warm"]["fit_" + key] == width * cut
    assert counts["parameter_count"] == len(routes) * (2 * width + 1)
    assert counts["optimizer_scalar_count"] == len(routes) * (width + 1)
    assert counts["state_array_bytes"] == counts["peak_state_array_bytes"] == 8 * len(routes) * (3 * width + 2)
    assert sum(counts["route_visits"].values()) == n
    assert counts["served_pair_products"] == counts["warm"]["fit_pair_products"] == 0
    return dict(warm=cut, deployment=n, routes=list(routes), width=width,
                max_logit_error=max_logit, max_probability_error=max_probability, max_state_error=max_state)


def gradient_check():
    width, route = 5, 7
    ref = Expanded(width, route)
    ref.v[:] = [.31, -.58, -.02, .47, .13]
    base = .63
    h = 1e-5
    worst = 0.
    for bits in product((0, 1), repeat=width):
        for label in (0, 1):
            model = commission_factor(width, [route], [])
            state = model.states[route]
            state.factors[:] = ref.v
            p, ticket = model.forecast(route, base, bits)
            model.update(route, base, bits, label, ticket)
            # Recover the signed, post-ridge direction using the actual parameter step and H.
            observed = (state.factors - ref.v) * np.sqrt(state.factor_accumulator) / .1
            for j in range(width):
                original = ref.v[j]
                objectives = []
                for offset in (h, -h):
                    ref.v[j] = original + offset
                    eta = ref.score(base, bits)[0]
                    objectives.append(-float(np.logaddexp(0., (1 - 2 * label) * eta))
                                      - .00005 * math.fsum(v * v for v in ref.v))
                ref.v[j] = original
                numerical = (objectives[0] - objectives[1]) / (2 * h)
                worst = max(worst, abs(numerical - observed[j]))
    assert worst < 1e-9
    return dict(rows=2 ** (width + 1), coordinates=width * 2 ** (width + 1),
                difference_step=h, max_gradient_error=worst)


def clipping_check():
    worst = 0.
    hits = set()
    bits, base = (1, 1, 1, 1), .5
    for sign in (1., -1.):
        model = commission_factor(4, [0], [])
        state = model.states[0]
        ref = Expanded(4, 0)
        ref.v[:] = [sign * x for x in (2.1, 1.9, 2.2, 2.3)]
        state.factors[:] = ref.v
        _, p, _, derivatives = ref.score(base, bits)
        raw = [-p * d - .0001 * v for v, d in zip(ref.v, derivatives)]
        assert all(abs(g) > 2 for g in raw)
        hits.update(math.copysign(1., g) for g in raw)
        _, ticket = model.forecast(0, base, bits)
        model.update(0, base, bits, 0, ticket)
        ref.step(base, bits, 0)
        assert np.array_equal(state.factor_accumulator, np.full(4, 5.))
        assert np.max(np.abs(state.factors)) > 2.
        worst = max(worst, maxdiff(flat(state), ref.flat()))
    assert hits == {-1., 1.} and worst < 1e-13
    return dict(saturated_coordinates=8, verified_clip_bounds=[-2, 2], max_state_error=worst)


def raises(call, exc=ValueError):
    try:
        call()
    except exc:
        return
    raise AssertionError("invalid operation accepted")


def interface_check():
    width, routes = 4, (-5, 2)
    model = commission_factor(width, (np.int64(r) for r in routes), iter(()))
    other = commission_factor(width, reversed(routes), [])
    for r in routes:
        assert np.array_equal(model.states[r].factors, Expanded(width, r).v)
        assert np.array_equal(model.states[r].factors, other.states[r].factors)
    with patch("factor_head.random.Random.uniform", return_value=0.):
        fallback = commission_factor(width, [0], [])
        assert np.array_equal(fallback.states[0].factors, np.full(width, .025))
    bits = np.array([1, 1, 1, 0], dtype=np.int8)
    p, ticket = model.forecast(2, .4, bits)
    _, stale = model.forecast(-5, .4, bits)
    assert not ticket.signs.flags.writeable
    before = flat(model.states[2])
    raises(lambda: other.update(2, .4, bits, 1, ticket))
    raises(lambda: model.update(-5, .4, bits, 1, ticket))
    raises(lambda: model.update(2, .41, bits, 1, ticket))
    raises(lambda: model.update(2, .4, bits, 2, ticket))
    bits[0] = 0
    assert ticket.signs[0] == 1
    raises(lambda: model.update(2, .4, bits, 1, ticket))
    assert np.array_equal(before, flat(model.states[2]))
    bits[0] = 1
    model.update(2, .4, bits, 1, ticket)
    raises(lambda: model.update(2, .4, bits, 1, ticket))
    raises(lambda: model.update(-5, .4, bits, 1, stale))
    assert np.array_equal(flat(model.states[-5]), flat(other.states[-5]))
    for bad in (0, 1, True, 2.5):
        raises(lambda: commission_factor(bad, [0], []))
    for invalid in ([], [0, 0], [True], [1.5]):
        raises(lambda: commission_factor(3, invalid, []))
    for invalid_base in (0., 1., np.nan):
        raises(lambda: model.forecast(2, invalid_base, bits))
    for invalid_bits in ([0, 1], [0, 1, 2, 0], [0, 1, np.nan, 0]):
        raises(lambda: model.forecast(2, .4, invalid_bits))
    raises(lambda: model.forecast(123456, .4, bits), KeyError)
    return dict(private_rng_order_invariant=True, zero_draw_replacement=.025,
                ticket_tests_pass=True, route_isolation=True, first_probability=p)


def warm_cut_and_main_check():
    width, routes = 5, (0, 1)
    rows = list(example_rows(width, routes, 33))
    cut = 14
    buffer = np.zeros(width)
    def reused_warm():
        for r, b, bits, y in rows[:cut]:
            buffer[:] = bits
            yield r, b, buffer, y
    warm = commission_factor(width, routes, reused_warm())
    online = commission_factor(width, routes, [])
    original = commission_original(width, routes, [], "linear")
    zeroed = commission_factor(width, routes, [])
    for state in zeroed.states.values():
        state.factors.fill(0.)
    max_main_error = 0.
    for index, (r, b, bits, y) in enumerate(rows):
        _, ticket = online.forecast(r, b, bits)
        if index >= cut:
            _, twin = warm.forecast(r, b, bits)
            assert twin.eta == ticket.eta
            warm.update(r, b, bits, y, twin)
        online.update(r, b, bits, y, ticket)
        p0, t0 = zeroed.forecast(r, b, bits)
        p1, t1 = original.forecast(r, b, bits)
        max_main_error = max(max_main_error, abs(p0 - p1), abs(t0.eta - t1.eta))
        original.update(r, b, bits, y, t1)
        zeroed.update(r, b, bits, y, t0)
        max_main_error = max(max_main_error, maxdiff(zeroed.states[r].main, original.states[r].main),
                             maxdiff(zeroed.states[r].accumulator, original.states[r].accumulator))
    assert all(np.array_equal(flat(warm.states[r]), flat(online.states[r])) for r in routes)
    assert max_main_error == 0.
    return dict(rows=len(rows), warm_cut=cut, whole_path_equals_split=True,
                zero_factor_main_reference_max_error=max_main_error)


def reference_fixture():
    """Small portable transcript independently generated using the explicit-pair reference."""
    width, route = 4, 3
    rows = [(.42, [1, 0, 1, 0], 1), (.63, [1, 1, 0, 1], 0), (.35, [0, 0, 0, 1], 1)]
    ref = Expanded(width, route)
    model = commission_factor(width, [route], [])
    fixture = {"width": width, "route": route, "initial_factors": list(ref.v), "rows": []}
    for base, bits, y in rows:
        eta, p = ref.step(base, bits, y)
        actual, t = model.forecast(route, base, bits)
        model.update(route, base, bits, y, t)
        assert max(abs(actual - p), abs(t.eta - eta), maxdiff(flat(model.states[route]), ref.flat())) < 1e-14
        fixture["rows"].append(dict(base=base, bits=bits, label=y, eta=eta, probability=p,
                                    post_main=[ref.a, *ref.w], post_main_accumulator=ref.g,
                                    post_factors=list(ref.v), post_factor_accumulators=list(ref.h)))
    return fixture


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true", help="write factor_verification.json")
    options = parser.parse_args()
    receipt = {
        "scope": "Standalone deterministic numerical fixtures, with no registered data.",
        "expanded_path": expanded_path(), "finite_difference": gradient_check(),
        "clipping": clipping_check(), "interface": interface_check(),
        "warm_and_original_main": warm_cut_and_main_check(), "reference_fixture": reference_fixture(),
        "sha256": {name: sha256((HERE / name).read_bytes()).hexdigest()
                   for name in ("factor_head.py", "FACTOR.md", "test_factor.py")},
        "passed": True,
    }
    body = json.dumps(receipt, indent=2, allow_nan=False) + "\n"
    if options.receipt:
        (HERE / "factor_verification.json").write_text(body)
    print(body, end="")


if __name__ == "__main__":
    main()
