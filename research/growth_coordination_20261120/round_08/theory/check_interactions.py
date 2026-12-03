"""Finite exact expectations, block likelihoods, and a scalar end-to-end check."""
from itertools import combinations, product
import json
import math
from pathlib import Path
import sys


GRID = (-2, -1, 0, 1, 2)
B = 64


def sig(a):
    return 1 / (1 + math.exp(-a))


def ce(p, q):
    return -p * math.log(q) - (1 - p) * math.log1p(-q)


def lse(x):
    a = max(x)
    return a + math.log(math.fsum(math.exp(v - a) for v in x))


def align_law():
    # By sign symmetry the optimal additive intercept and A/B coefficients
    # vanish. The exogenous base enters with its known fixed unit coefficient.
    states = list(product((-0.4, 0.4), (-1, 1), (-1, 1), (-1, 1)))
    true = [sig(u + 0.65 * z + 1.8 * a * b) for u, z, a, b in states]
    def grad(theta):
        return sum(z * (sig(u + theta * z) - p) for (u, z, _, _), p in zip(states, true)) / len(states)
    lo, hi = -2., 2.
    for _ in range(64):
        mid = (lo + hi) / 2
        if grad(mid) >= 0:
            hi = mid
        else:
            lo = mid
    theta = (lo + hi) / 2
    fitted = [sig(u + theta * z) for u, z, _, _ in states]
    gradient = [sum((q - p) * row[k] for row, q, p in
                    zip([(1, z, a, b) for _, z, a, b in states], fitted, true)) / len(true) for k in range(4)]
    assert max(map(abs, gradient)) < 1e-13
    oracle = sum(ce(p, p) for p in true) / len(true)
    partial = [0.5 * (sig(u + 0.65*z - 1.8) + sig(u + 0.65*z + 1.8)) for u, z, _, _ in states]
    conditional_entropy = sum(ce(m, m) for m in partial) / len(partial)
    additive = sum(ce(p, q) for p, q in zip(true, fitted)) / len(true)
    return {"cells": len(true), "best_additive_anchor": theta, "gradient": gradient,
            "oracle_pair_loss": oracle, "additive_loss": additive, "additive_minus_pair": additive - oracle,
            "conditional_information": conditional_entropy - oracle,
            "penalty_from_restricting_base_coefficient_to_one": additive - conditional_entropy}


def frozen_block():
    qualifying, evidence = [], []
    for k in range(B + 1):
        scores = [k*math.log(2*sig(d)) + (B-k)*math.log(2*sig(-d)) for d in GRID]
        s = lse(scores) - math.log(len(GRID))
        evidence.append(math.exp(s))
        if s >= math.log(10):
            qualifying.append(k)
    def probability(p, ks):
        return math.fsum(math.comb(B, k) * p**k * (1-p)**(B-k) for k in ks)
    null_mean = math.fsum(math.comb(B, k) * 2**(-B) * e for k, e in enumerate(evidence))
    assert abs(null_mean - 1) < 1e-12
    return {"B": B, "agreement_counts_that_qualify": qualifying,
            "null_mean_likelihood_ratio": null_mean, "null_admission": probability(0.5, qualifying),
            "pure_parity_admission_at_1_8": probability(sig(1.8), qualifying)}


def rows(false_fills):
    block_pairs = list(combinations(range(4), 2))
    length = 6 * B if false_fills else B + 2
    for t in range(length):
        x = tuple((t >> j) & 1 for j in range(4))
        z = tuple(2*b - 1 for b in x)
        pair = (block_pairs[t // B] if t < 4*B else (2, 3)) if false_fills else (0, 1)
        yield x, int(z[pair[0]] * z[pair[1]] == 1)


class Reference:
    def __init__(self):
        self.main = [0.] * 5
        self.active = {}
        self.scanned = list(combinations(range(4), 2))
        self.g = 1.
        self.block = []
        self.events = []
        self.ratios = [0.] * len(GRID)
        self.predictive_sum = 0.

    def predict(self, x):
        z = [2*b - 1 for b in x]
        eta = sum(a*b for a, b in zip(self.main, [1] + z))
        eta += sum(w * z[i] * z[j] for (i, j), w in self.active.items())
        return eta, sig(eta)

    def update(self, x, y, step):
        eta, p = self.predict(x)
        z = [2*b - 1 for b in x]
        candidate = self.scanned[((step - 1)//B) % len(self.scanned)]
        self.last_shadow = None
        if len(self.active) < 4 and candidate not in self.active:
            i, j = candidate
            sign = z[i] * z[j]
            old = lse(self.ratios)
            pi = [math.exp(r - old) for r in self.ratios]
            q = [sig(eta + d * sign) for d in GRID]
            alternative = sum(w * value for w, value in zip(pi, q))
            self.last_shadow = alternative
            self.predictive_sum += math.log(alternative/p if y else (1-alternative)/(1-p))
            for k in range(len(q)):
                self.ratios[k] += math.log(q[k]/p if y else (1-q[k])/(1-p))
            self.block.append((eta, sign, y))
        r = y - p
        self.g += r*r
        delta = 0.2*r / math.sqrt(self.g)
        self.main = [w + delta * v for w, v in zip(self.main, [1] + z)]
        for i, j in self.active:
            self.active[i, j] += delta * z[i] * z[j]
        if len(self.block) == B:
            # Fresh batch integration, using the actual changing issued logits.
            batch = []
            for d in GRID:
                batch.append(math.fsum(
                    (y*d*s - math.log1p(math.exp(h+d*s)) + math.log1p(math.exp(h)))
                    for h, s, y in self.block))
            score = lse(batch) - math.log(len(GRID))
            assert abs(score - self.predictive_sum) < 1e-11
            pair = candidate
            acquired = score >= math.log(10)
            self.events.append({"step": step, "candidate": pair, "score": score, "admitted": acquired})
            if acquired:
                self.active[pair] = 0.
            self.block.clear()
            self.predictive_sum = 0.
            self.ratios = [0.] * len(GRID)
        return p


def fixture(false_fills, replay):
    ref = Reference()
    logs = []
    first = {}
    data = list(rows(false_fills))
    counterfactual = {}
    discrepancy = dict(served=0., shadow=0., score=0.)
    charged = dict(served_pair_products=0, shadow_pair_products=0)
    if replay:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
        from pair_head import commission
        head = commission(4, [0], [], "growing")
    for step, (x, y) in enumerate(data, 1):
        charged["served_pair_products"] += len(ref.active)
        p = ref.update(x, y, step)
        charged["shadow_pair_products"] += int(ref.last_shadow is not None)
        if replay:
            actual, ticket = head.forecast(0, 0.5, x)
            discrepancy["served"] = max(discrepancy["served"], abs(actual-p))
            if ref.last_shadow is None:
                assert ticket.candidate_pair is None
            else:
                assert tuple(ticket.candidate_pair) == ref.scanned[((step-1)//B) % len(ref.scanned)]
                discrepancy["shadow"] = max(discrepancy["shadow"], abs(ticket.shadow_probability-ref.last_shadow))
            head.update(0, 0.5, x, y, ticket)
            if ref.events and step == ref.events[-1]["step"]:
                event, verified = head.last_review, ref.events[-1]
                assert tuple(event["pair"]) == verified["candidate"]
                assert event["step"] == step and event["admitted"] == verified["admitted"]
                discrepancy["score"] = max(discrepancy["score"], abs(verified["score"]-event["log_lr"]))
        logs.append(-math.log(p if y else 1-p))
        if step == B:
            assert ref.active == {(0, 1): 0.}
            # Fixed-main continuation gets the actual post-trigger state.
            clone = Reference()
            clone.main, clone.g = ref.main.copy(), ref.g
            first.update(post_trigger_accumulator=ref.g, pair_coefficient_at_admission=ref.active[(0, 1)])
        if step > B and step <= B + 2:
            eta_fixed, p_fixed = clone.predict(x)
            clone.update(x, y, step)
            counterfactual[step] = p_fixed
            first["row_" + str(step)] = {"served": p, "without_birth": p_fixed,
                                         "pair_after_label": ref.active[(0, 1)]}
    assert first["row_65"]["served"] == counterfactual[65]
    assert abs(first["row_66"]["served"] - counterfactual[66]) > 0.001
    if false_fills:
        assert len(ref.active) == 4 and (2, 3) not in ref.active and len(ref.events) == 4
    checked = {"rows": len(data), "total_loss": math.fsum(logs), "first_birth": first,
               "block_results": ref.events, "terminal_active": list(ref.active), "charged": charged}
    if false_fills:
        prefix = data[:4*B]
        agrees = sum(y == int(x[2] == x[3]) for x, y in prefix)
        prob = sig(1.8)
        assert agrees == 128
        checked["blocking_prefix_agreements_with_true_pair"] = agrees
        checked["log_probability_given_specified_covariates"] = agrees*math.log(prob) + (len(prefix)-agrees)*math.log1p(-prob)
        checked["log_probability_iid_fair_bits_and_labels"] = checked["log_probability_given_specified_covariates"] - len(prefix)*4*math.log(2)
    if replay:
        measured = head.accounting()
        for k in charged:
            assert measured[k] == charged[k]
        assert measured["shadow_component_forecasts"] == measured["shadow_evidence_updates"] == 5*charged["shadow_pair_products"]
        assert measured["admissions"] == len(ref.active) and max(discrepancy.values()) < 1e-10
        checked["production_max_errors"] = discrepancy
    return checked


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prototype", action="store_true", help="also replay through the round-eight production API")
    args = parser.parse_args()
    out = {"official_population": align_law(), "fixed_parent_block": frozen_block(),
           "clean": fixture(False, args.prototype), "false_fills": fixture(True, args.prototype)}
    print(json.dumps(out, indent=2, allow_nan=False))
