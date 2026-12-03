"""Independent coefficient, likelihood, admission and causality checks on technical fixtures."""

import copy
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import sys
import unittest

import numpy as np


HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parents[1] / "round_07/checks"
sys.path.insert(0, str(ORIGINAL))
from all_bits_model import AllBits
from pair_head import commission


J, B = 5, 64
BITS = list(itertools.product((0, 1), repeat=J))
PAIRS = list(itertools.combinations(range(J), 2))
BASES = (.19, .47, .78)
OFFSETS = (-2, -1, 0, 1, 2)
CHECKS = {}


def sigmoid(eta):
    return 1 / (1 + math.exp(-eta))


def logit(p):
    return math.log(p) - math.log1p(-p)


def signs(x):
    return [2*int(v) - 1 for v in x]


def product(x, pair):
    a, b = pair
    return 1 if x[a] == x[b] else -1


class Reference:
    """Independent Python scalar AdaGrad over a design vector in canonical order."""

    def __init__(self, pairs=()):
        self.pairs = list(pairs)
        self.weights = [0.] * (1 + J + len(self.pairs))
        self.accum = 1.

    def design(self, x):
        return [1, *signs(x), *(product(x, pair) for pair in self.pairs)]

    def forecast(self, base, x):
        return sigmoid(logit(base) + math.fsum(w*v for w, v in zip(self.weights, self.design(x), strict=True)))

    def update(self, base, x, y):
        p = self.forecast(base, x)
        g = y - p
        self.accum += g*g
        rate = .2*g/math.sqrt(self.accum)
        self.weights = [w + rate*v for w, v in zip(self.weights, self.design(x), strict=True)]
        return rate

    def append(self, pair):
        self.pairs.append(pair)
        self.weights.append(0.)


def warm_rows(routes=(1, 7)):
    rng = random.Random(735017)
    rows = []
    for t in range(223 * len(routes)):
        route = routes[t % len(routes)]
        x = tuple(rng.getrandbits(1) for _ in range(J))
        q = float(rng.choice(BASES))
        tilt = .8 * (2*x[3]-1) + 1.6 * product(x, (1, 4) if route == routes[0] else (0, 3))
        rows.append((route, q, x, int(rng.random() < sigmoid(logit(q)+tilt))))
    return rows


def batch_evidence(records, pair):
    """Integrate the five fixed, whole-window likelihoods directly after all rows."""
    if not records:
        return 0.
    component_totals = []
    parent_ll = math.fsum(math.log(p if y else 1-p) for p, x, y in records)
    for d in OFFSETS:
        pointwise = []
        for p, x, y in records:
            shifted = sigmoid(logit(p) + d*product(x, pair))
            pointwise.append(math.log(shifted if y else 1-shifted))
        component_totals.append(math.fsum(pointwise) - parent_ll)
    top = max(component_totals)
    return top + math.log(math.fsum(math.exp(v-top) for v in component_totals)/len(OFFSETS))


def independent_rank(rows, route):
    reference = Reference()
    records = []
    for r, q, x, y in rows:
        if r == route:
            records.append((reference.forecast(q, x), x, y))
            reference.update(q, x, y)
    return sorted(PAIRS, key=lambda pair: (-round(batch_evidence(records, pair), 12), pair))


def fixtures(blocks=17, seed=17008015):
    """First sweep admits one, then its slot is skipped and the second sweep fills capacity."""
    rng = random.Random(seed)
    rows = []
    for block in range(blocks):
        group = BITS * 2
        rng.shuffle(group)
        for t, x in enumerate(group):
            target = PAIRS[block % len(PAIRS)]
            if block == 0 or block in (11, 12, 13):
                y = int(product(x, target) > 0)
            else:
                y = x[0] ^ x[2] ^ x[4]
            rows.append((1, BASES[t % 3], x, y))
    return rows


def teach(model, row):
    r, q, x, y = row
    p, ticket = model.forecast(r, q, x)
    model.update(r, q, x, y, ticket)
    return p


def event_log(model, rows):
    probs, events = [], []
    for t, row in enumerate(rows, start=1):
        probs.append(teach(model, row))
        if model.last_event and model.last_event["step"] == t:
            events.append(copy.deepcopy(model.last_event))
    return probs, events


class PairHeadChecks(unittest.TestCase):
    def test_fixed_selection_fitting_and_original_linear(self):
        routes = (1, 7, 13)
        warm = warm_rows(routes[:2])
        scores = {}
        for mode in ("growing", "linear", "fixed4", "full"):
            model = commission(J, routes, iter(warm), mode)
            stocks = {}
            for r in routes:
                if mode == "fixed4":
                    pairs = sorted(independent_rank(warm, r)[:4])
                else:
                    pairs = PAIRS if mode == "full" else []
                self.assertEqual(pairs, list(map(tuple, model.accounting()["selected"][str(r)])))
                stocks[r] = Reference(pairs)
            original = AllBits(J, routes)
            for r, q, x, y in warm:
                stocks[r].update(q, x, y)
                _, ticket = original.forecast(r, q, x)
                original.update(r, q, x, y, ticket)
            max_oracle = max_original = 0.
            for r in routes:
                state = model.states[r]
                self.assertLess(max(abs(a-b) for a,b in zip(stocks[r].weights,
                                [*state.main, *state.pair_weights], strict=True)), 1e-12)
                self.assertAlmostEqual(float(state.accumulator[0]), stocks[r].accum, places=11)
                for i, x in enumerate(BITS):
                    q = BASES[i%3]
                    p, ticket = model.forecast(r, q, x)
                    pred = stocks[r].forecast(q, x)
                    max_oracle = max(max_oracle, abs(p-pred))
                    if mode in ("growing", "linear"):
                        base_p, orig_ticket = original.forecast(r, q, x)
                        max_original = max(max_original, abs(p-base_p))
                        original.update(r, q, x, x[0], orig_ticket)
                    model.update(r, q, x, x[0], ticket)
                    stocks[r].update(q, x, x[0])
            self.assertLess(max_oracle, 2e-13)
            self.assertLess(max_original, 2e-13)
            scores[mode] = dict(max_probability_error_vs_pure_python=max_oracle,
                                selected=model.accounting()["selected"])
            if mode in ("growing", "linear"):
                scores[mode]["max_probability_error_vs_original_all_bits"] = max_original
        CHECKS["independent_warm_replays"] = scores

    def test_independent_likelihood_clock_partial_skip_and_capacity(self):
        warm = warm_rows((1,))
        model = commission(J, [1], warm, "growing")
        rows = fixtures()
        ref = Reference()
        for r, q, x, y in warm:
            ref.update(q, x, y)
        visited, episodes = [], []
        # For the shadow, use normalized posterior weights in probability space.
        evidence_error = shadow_error = model_error = 0.
        probes = used = skipped = full_rows = 0
        for visit, (r, q, x, y) in enumerate(rows, start=1):
            pos = (visit-1) % B
            slot = (visit-1)//B % len(PAIRS)
            pair = PAIRS[slot]
            resident = len(ref.pairs)
            candidate = None if resident == 4 or pair in ref.pairs else pair
            if pos == 0:
                records, mass = [], [1/5]*5
            p, ticket = model.forecast(r, q, x)
            if candidate is not None:
                pp = [sigmoid(logit(p) + d*product(x, pair)) for d in OFFSETS]
                expected = math.fsum(w*v for w,v in zip(mass, pp, strict=True))
                shadow_error = max(shadow_error, abs(ticket.shadow_probability-expected))
                unnormalized = [w*(v if y else 1-v) for w,v in zip(mass, pp, strict=True)]
                weight = math.fsum(unnormalized)
                mass = [w/weight for w in unnormalized]
                records.append((p, x, y))
                probes += 1
            else:
                self.assertIsNone(ticket.shadow_probability)
                skipped += int(resident < 4)
                full_rows += int(resident == 4)
            self.assertEqual(ticket.candidate_pair, candidate)
            model_error = max(model_error, abs(p-ref.forecast(q,x)))
            ref.update(q, x, y)
            used += resident
            model.update(r, q, x, y, ticket)
            if pos == B-1 and candidate is not None:
                llr = batch_evidence(records, pair)
                review = model.last_review
                observed = review["log_lr"]
                expected_admit = llr >= math.log(10)
                self.assertEqual(tuple(review["pair"]), candidate)
                self.assertEqual(review["route_visit"], visit)
                self.assertEqual(review["admitted"], expected_admit)
                evidence_error = max(evidence_error, abs(llr-observed))
                episodes.append([visit, list(pair), llr, expected_admit])
                if expected_admit:
                    visited.append((visit, candidate))
                    ref.append(candidate)
            work = model.accounting()
            self.assertEqual(work["served_pair_products"], used)
            self.assertEqual(work["served_pair_coefficient_updates"], used)
            self.assertEqual(work["shadow_pair_products"], probes)
            self.assertEqual(work["shadow_component_forecasts"], 5*probes)
            self.assertEqual(work["shadow_evidence_updates"], 5*probes)
            self.assertEqual(work["admissions"], len(visited))
            self.assertEqual(work["reviews"], len(episodes))
        self.assertEqual(len(visited), 4)
        self.assertGreaterEqual(skipped, B)
        self.assertGreaterEqual(full_rows, B)
        self.assertLess(evidence_error, 2e-12)
        self.assertLess(shadow_error, 2e-13)
        self.assertLess(model_error, 2e-13)
        # The last charged but incomplete window has no closing decision.
        partial = commission(J, [1], warm, "growing")
        for row in rows[:B-1]:
            teach(partial, row)
        cost = partial.accounting()
        self.assertEqual(cost["reviews"], 0)
        self.assertEqual(cost["shadow_evidence_updates"], (B-1)*5)
        CHECKS["cold_search"] = dict(visits=len(rows), reviews=episodes, admissions=visited,
            max_log_lr_error_direct_integral=evidence_error, max_shadow_probability_error=shadow_error,
            max_served_probability_error=model_error, shadow_visits=probes, skipped_resident_visits=skipped,
            visits_after_capacity=full_rows, served_products=used, partial_window=B-1)

    def test_function_preservation_and_new_coordinate(self):
        model = commission(J,[1],warm_rows((1,)),"growing")
        largest_unchanged = largest_derivative = largest_later = 0.
        derivative_min = 1.
        min_changed_probability = 1.
        visits, ranks, trials = [], [], 0
        for visit, row in enumerate(fixtures(), start=1):
            r, q, x, y = row
            state = model.states[r]
            before = np.r_[state.main, state.pair_weights]
            accum = float(state.accumulator[0])
            roster = [tuple(v) for v in state.ids]
            p, ticket = model.forecast(r, q, x)
            model.update(r,q,x,y,ticket)
            if model.last_event is None or model.last_event["step"] != visit:
                continue
            # Build the post-label parent directly without admitting the shadow.
            old = Reference(roster)
            old.weights, old.accum = before.tolist(), accum
            old.update(q,x,y)
            state = model.states[r]
            expected = np.r_[old.weights, 0.]
            np.testing.assert_allclose(np.r_[state.main, state.pair_weights], expected, rtol=0., atol=1e-14)
            self.assertEqual(float(state.pair_weights[-1]), 0.)
            self.assertAlmostEqual(float(state.accumulator[0]),old.accum,places=12)
            pair = tuple(model.last_event["pair"])
            visits.append(visit)
            old_design = np.array([old.design(bits) for bits in BITS])
            new_column = np.array([product(bits,pair) for bits in BITS])
            np.testing.assert_array_equal(old_design.T @ new_column,np.zeros(old_design.shape[1]))
            r0 = int(np.linalg.matrix_rank(old_design))
            r1 = int(np.linalg.matrix_rank(np.column_stack((old_design,new_column))))
            self.assertEqual(r1,r0+1)
            ranks.append((r0,r1))
            # Evaluate the actual children and the exact implementation with the new coordinate removed.
            child = copy.deepcopy(model)
            parent = copy.deepcopy(model)
            par_state = parent.states[r]
            par_state.ids = par_state.ids[:-1].copy()
            par_state.pair_weights = par_state.pair_weights[:-1].copy()
            eps = 1e-5
            for bits, base in itertools.product(BITS, BASES):
                pc, _ = child.forecast(r, base, bits)
                pp, _ = parent.forecast(r, base, bits)
                largest_unchanged = max(largest_unchanged, abs(pc-pp))
                self.assertEqual(pc, pp)
                self.assertAlmostEqual(pc, old.forecast(base,bits), places=14)
                s = child.states[r]
                s.pair_weights[-1] = eps
                p_plus, _ = child.forecast(r, base, bits)
                s.pair_weights[-1] = -eps
                p_minus, _ = child.forecast(r, base, bits)
                s.pair_weights[-1] = 0.
                v = product(bits,pair)
                for label in (0, 1):
                    lp = -math.log(p_plus) if label else -math.log1p(-p_plus)
                    lm = -math.log(p_minus) if label else -math.log1p(-p_minus)
                    expected_grad = (pc-label)*v
                    derivative_min = min(derivative_min, abs(expected_grad))
                    largest_derivative = max(largest_derivative, abs((lp-lm)/(2*eps)-expected_grad))
                    trials += 1
            # On the next route label the common parameters must take the same step.
            label = 1-y
            first, tc = child.forecast(r,q,x)
            also_first, tp = parent.forecast(r,q,x)
            self.assertEqual(first, also_first)
            delta = .2*(label-first)/math.sqrt(old.accum+(label-first)**2)
            child.update(r,q,x,label,tc)
            parent.update(r,q,x,label,tp)
            one, two = child.states[r], parent.states[r]
            np.testing.assert_array_equal(one.main, two.main)
            np.testing.assert_array_equal(one.pair_weights[:-1], two.pair_weights)
            np.testing.assert_array_equal(one.accumulator, two.accumulator)
            self.assertAlmostEqual(float(one.pair_weights[-1]),delta*product(x,pair),places=14)
            for bits, base in itertools.product(BITS, BASES):
                pc, _ = child.forecast(r,base,bits)
                pp, _ = parent.forecast(r,base,bits)
                expected_difference = delta*product(x,pair)*product(bits,pair)
                largest_later = max(largest_later,abs(logit(pc)-logit(pp)-expected_difference))
                min_changed_probability = min(min_changed_probability,abs(pc-pp))
        self.assertEqual(len(visits),4)
        self.assertLess(largest_derivative,2e-9)
        self.assertLess(largest_later,1e-12)
        self.assertGreater(min_changed_probability,0.)
        CHECKS["function_preserving_admissions"] = dict(admission_visits=visits, signs_per_admission=len(BITS),
             full_factorial_tangent_ranks=ranks,
             baselines=list(BASES), labels_per_gradient=2, derivative_trials=trials,
             max_first_forecast_discrepancy=largest_unchanged,
             max_new_loss_gradient_error_central_difference=largest_derivative,
             min_absolute_new_loss_gradient=derivative_min,
             max_following_logit_difference_error=largest_later,
             min_following_probability_change=min_changed_probability)

    def test_route_clocks_and_unvisited_cold_start(self):
        routes = (1,7)
        warm = warm_rows(routes)
        shared = commission(J, routes, warm, "growing")
        separate = {r:commission(J, [r], [v for v in warm if v[0]==r], "growing") for r in routes}
        rows = fixtures()
        local = dict.fromkeys(routes,0)
        for i in range(927):
            route = 7 if (i%11) in (1,4,9) else 1
            _,q,x,y = rows[local[route]]
            a, ta = shared.forecast(route,q,x)
            b, tb = separate[route].forecast(route,q,x)
            self.assertEqual(a,b)
            self.assertEqual(ta.candidate_pair,tb.candidate_pair)
            self.assertEqual(ta.shadow_probability,tb.shadow_probability)
            shared.update(route,q,x,y,ta)
            separate[route].update(route,q,x,y,tb)
            local[route] += 1
            event = shared.last_event
            if event is not None and event["step"] == i+1:
                self.assertEqual(event["route_visit"],local[route])
                self.assertEqual(tuple(event["pair"]),tuple(separate[route].last_event["pair"]))
        work = shared.accounting()
        self.assertEqual(work["route_visits"],{str(k):v for k,v in local.items()})
        for k in ("reviews","admissions","shadow_pair_products","served_pair_products"):
            self.assertEqual(work[k],sum(m.accounting()[k] for m in separate.values()))
        CHECKS["interleaved_routes"] = dict(visits=work["route_visits"],reviews=work["reviews"],
                                              admissions=work["admissions"])

    def test_ticket_discipline_and_readonly_forecasts(self):
        q, x = .43, BITS[6]
        for mode in ("linear","full","fixed4","growing"):
            h = commission(J, [0,1], [], mode)
            foreign = commission(J, [0,1], [], mode)
            n = h.accounting()
            p, t = h.forecast(0,q,x)
            p2, t2 = h.forecast(0,q,x)
            self.assertEqual(p,p2)
            self.assertEqual(t.shadow_probability,t2.shadow_probability)
            _, bad = foreign.forecast(0,q,x)
            for args in ((0,q,x,1,bad),(1,q,x,1,t),(0,.6,x,1,t),(0,q,BITS[5],1,t),(0,q,x,3,t)):
                with self.assertRaises((ValueError,TypeError)):
                    h.update(*args)
            self.assertEqual(h.accounting()["update_calls"],n["update_calls"])
            self.assertEqual(h.accounting()["forecast_calls"]-n["forecast_calls"],2)
            h.update(0,q,x,1,t2)
            with self.assertRaises((ValueError,TypeError)):
                h.update(0,q,x,1,t)
            self.assertEqual(h.accounting()["update_calls"]-n["update_calls"],1)
            other, _ = foreign.forecast(0,q,x)
            self.assertEqual(p,other)
            CHECKS["ticket_checks"]="repeated predictions, wrong owner/step/route/base/bits/label"

    def test_small_dictionary_and_recycled_warm_buffer(self):
        frozen = [(0,.5,(i%2,(i//2)%2),int(i%2==(i//2)%2)) for i in range(128)]
        def recycled():
            shared = np.zeros(2,dtype=np.uint8)
            for r,q,x,y in frozen:
                shared[:] = x
                yield r,q,shared,y
        fixed = commission(2,[0],recycled(),"fixed4")
        full = commission(2,[0],frozen,"full")
        for row in frozen:
            self.assertEqual(teach(fixed,row),teach(full,row))
        grow = commission(2,[0],[],"growing")
        for row in frozen:
            teach(grow,row)
        work = grow.accounting()
        self.assertEqual(work["selected"],{"0":[[0,1]]})
        self.assertEqual(work["admissions"],1)
        self.assertEqual(work["stopped_capacity_visits"],64)
        CHECKS["one_pair_dictionary"] = dict(occupied=1,stopped_visits=64,
              fixed4_matches_full_with_mutable_warm_input=True)

    def test_replay_and_first_changed_label(self):
        warm = warm_rows((1,))
        rows = fixtures(5)
        pivot = 123
        altered = rows[:pivot]+[(r,b,x,1-y) for r,b,x,y in rows[pivot:]]
        for mode in ("growing","fixed4","full","linear"):
            original = commission(J,[1],warm,mode)
            repeat = commission(J,[1],iter(warm),mode)
            future = commission(J,[1],warm,mode)
            p, admissions = event_log(original,rows)
            rp, revents = event_log(repeat,rows)
            fp, fevents = event_log(future,altered)
            self.assertEqual(p,rp)
            self.assertEqual(admissions,revents)
            self.assertEqual(original.accounting(),repeat.accounting())
            self.assertEqual(p[:pivot+1],fp[:pivot+1])
            self.assertNotEqual(p[pivot+1:],fp[pivot+1:])
            self.assertEqual([e for e in admissions if e["step"]<=pivot],
                             [e for e in fevents if e["step"]<=pivot])
        CHECKS["causal_replay"] = dict(modes=4, common_issued_prefix=pivot+1, deployed_visits=len(rows))


if __name__ == "__main__":
    receipt = "--receipt" in sys.argv
    if receipt:
        sys.argv.remove("--receipt")
    suite = unittest.main(exit=False).result
    if suite.wasSuccessful() and receipt:
        files = (Path(__file__).resolve(),HERE/"pair_head.py",ORIGINAL/"all_bits_model.py")
        payload = dict(status="PASS", tests=suite.testsRun, fixture="Technical synthetic fixtures only",
                       checks=CHECKS,sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
        (HERE/"verification.json").write_text(json.dumps(payload,indent=2,allow_nan=False)+"\n")
    sys.exit(int(not suite.wasSuccessful()))
