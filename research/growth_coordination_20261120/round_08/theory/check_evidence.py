"""Exact block calculations for EVIDENCE.md. --prototype also replays four boundary cases."""

import argparse
import json
import math
from pathlib import Path
import sys


B, PAIRS, CAP = 64, 66, 4
OFFSETS = range(-2, 3)


def sigmoid(x):
    return 1 / (1 + math.exp(-x))


def binomial(n, p):
    return [math.comb(n, k) * p**k * (1-p)**(n-k) for k in range(n+1)]


def fair_wealth(k):
    return sum(math.exp((k-B/2)*d - B*math.log(math.cosh(d/2))) for d in OFFSETS) / 5


def occupied(slots, p):
    # Give each ID independent successes on its nominal slots, then discard
    # successes after its first and truncate total admissions at capacity.
    dist = [1.] + [0.] * CAP
    for j in range(PAIRS):
        n = slots // PAIRS + int(j < slots % PAIRS)
        success = 1 - (1-p)**n
        nxt = [0.] * (CAP+1)
        for filled, mass in enumerate(dist):
            nxt[filled] += (1-success)*mass
            nxt[min(CAP, filled+1)] += success*mass
        dist = nxt
    return {"any": 1-dist[0], "full": dist[-1],
            "mean": sum(i*v for i, v in enumerate(dist))}


def additive_example():
    # True logit -5+5*z1+5*z2. Given the product sign, average over both bit patterns.
    plus, minus = (sigmoid(5) + sigmoid(-15))/2, sigmoid(-5)
    p = (plus+minus)/2
    admission = 0.
    for n, sign_mass in enumerate(binomial(B, .5)):
        # There are n plus signs. The evidence depends on the difference of
        # the two sign groups' success counts and on these sign totals.
        constants = [n*math.log1p(p*math.expm1(d)) +
                     (B-n)*math.log1p(p*math.expm1(-d)) for d in OFFSETS]
        qualifies = {k for k in range(-(B-n), n+1)
                     if sum(math.exp(d*k-c) for d, c in zip(OFFSETS, constants))/5 >= 10}
        negative = binomial(B-n, minus)
        for i, mass in enumerate(binomial(n, plus)):
            admission += sign_mass * mass * sum(v for j, v in enumerate(negative) if i-j in qualifies)
    return {"parent": p, "true_plus": plus, "true_minus": minus, "admission": admission}


def boundary_replay():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
    from pair_head import commission

    results = {}
    for k in (20, 21, 43, 44):
        head = commission(3, [0], [], "growing")
        shadow_log_lr = 0.
        for t in range(B):
            bits = (t % 2, t // 2 % 2, t // 4 % 2)
            sign = 1 if bits[0] == bits[1] else -1
            y = int((sign > 0) == (t < k))
            # Offset the current learned correction to make the actual served
            # forecast fair. Both diagnostic calls precede the label update.
            pilot, _ = head.forecast(0, .5, bits)
            base = 1-pilot
            p, ticket = head.forecast(0, base, bits)
            assert abs(p-.5) < 1e-12
            s = ticket.shadow_probability
            shadow_log_lr += math.log(s/p) if y else math.log((1-s)/(1-p))
            head.update(0, base, bits, y, ticket)
        review = head.last_review
        target = math.log(fair_wealth(k))
        assert abs(shadow_log_lr-target) < 1e-9 and abs(review["log_lr"]-target) < 1e-9
        assert bool(review["admitted"]) == (target >= math.log(10))
        results[k] = {"log_lr": review["log_lr"], "admitted": bool(review["admitted"])}
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prototype", action="store_true")
    args = parser.parse_args()
    masses = binomial(B, .5)
    qualifying = [k for k in range(B+1) if fair_wealth(k) >= 10]
    assert qualifying == [*range(21), *range(44, 65)]
    assert abs(sum(w*fair_wealth(k) for k, w in enumerate(masses))-1) < 1e-12
    rate = sum(masses[k] for k in qualifying)
    result = {"fair_block_fill": rate, "fair_occupancy": {n: occupied(n, rate) for n in (32, 66, 192)},
              "misspecified_additive": additive_example()}
    if args.prototype:
        result["prototype"] = boundary_replay()
    print(json.dumps(result, indent=2))
