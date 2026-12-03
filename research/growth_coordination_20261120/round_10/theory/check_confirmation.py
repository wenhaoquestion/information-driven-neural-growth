"""Finite checks of selection, fresh confirmation, and permanent-slot occupancy."""
from fractions import Fraction
from itertools import combinations
import argparse
import json
import math
from pathlib import Path
import sys


B = 64
OFFSETS = (-2, -1, 0, 1, 2)


def sig(x):
    return 1 / (1 + math.exp(-x))


def lme(x):
    top = max(x)
    return top + math.log(math.fsum(math.exp(v - top) for v in x)/len(x))


def fair_e(k):
    return math.exp(lme([(k - B/2)*d - B*math.log(math.cosh(d/2)) for d in OFFSETS]))


def select(m):
    """m independent agreement counts; rank by absolute unweighted residual."""
    previous, admission, mean = 0, 0, 0.
    total = 2**(B*m)
    for gap in range(B//2+1):
        choices = {B//2-gap, B//2+gap}
        current = previous + sum(math.comb(B,k) for k in choices)
        ways = current**m - previous**m
        e = fair_e(B//2+gap)
        mean += e * float(Fraction(ways, total))
        if e >= 10:
            admission += ways
        previous = current
    assert previous**m == total
    # Registered EW score magnitude is proportional to the weighted sign sum.
    # Condition on the largest absolute imbalance h among the passing pairs.
    # If all nonpassing pairs' maximal weighted score is below the minimal
    # score of that h, the EW winner must also have passed on reused data.
    weights = sorted(2**(-i/256) for i in range(B))
    def paths_at(h):
        return sum(math.comb(B,k) for k in {B//2-h, B//2+h})
    lower = 0
    passing = [h for h in range(B//2+1) if fair_e(B//2+h) >= 10]
    for h in passing:
        k = B//2+h
        smallest = 2*sum(weights[:k])-sum(weights)
        safe = sum(paths_at(g) for g in range(min(passing))
                   if 2*sum(weights[-(B//2+g):])-sum(weights) < smallest)
        count = safe + sum(paths_at(g) for g in passing if g <= h)
        lower += count**m - (count - paths_at(h))**m
    assert lower <= admission
    return {"pairs": m, "reused_mean_e": mean, "reused_pass": float(Fraction(admission, total)),
            "EW_reused_pass_lower_bound": float(Fraction(lower, total))}


def underfit():
    """True logit -5+5z1+5z2; integrate over the four (product,label) cells."""
    a, b = (sig(-15) + sig(5))/2, sig(-5)
    p = (a+b)/2
    power = 0.
    for n in range(B+1):
        # n fair product signs are positive; the rest are negative.
        offsets = [-n*math.log1p(p*math.expm1(d))-(B-n)*math.log1p(p*math.expm1(-d))
                   for d in OFFSETS]
        passing = {s for s in range(-(B-n), n+1) if lme([d*s+v for d, v in zip(OFFSETS, offsets)]) >= math.log(10)}
        mass = 0.
        for pos_y in range(n+1):
            pos_mass = math.comb(n,pos_y)*a**pos_y*(1-a)**(n-pos_y)
            neg_tail = math.fsum(math.comb(B-n,neg_y)*b**neg_y*(1-b)**(B-n-neg_y)
                                 for neg_y in range(B-n+1) if pos_y-neg_y in passing)
            mass += pos_mass*neg_tail
        power += math.comb(B,n)*2**(-B)*mass
    assert abs(power - 0.97951328022847) < 1e-12
    return {"served_p": p, "P_y1_positive_product": a, "P_y1_negative_product": b,
            "fresh_confirmation_pass": power}


def twin(persist, replay=False):
    # Shared prefix: first lex probe (0,1), signed target (1,2). The two
    # histories diverge only after the second candidate has been nominated.
    pairs = list(combinations(range(3),2))
    track = dict.fromkeys(pairs,0.)
    rho = 1-2**(-1/256)
    coeff, accum, roster = [0.]*4, 1., {}
    candidate = (0,1)
    lr = [0.]*5
    records = []
    forecasts = []
    max_error = 0.
    if replay:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
        from nomination_head import commission
        deployed = commission(3, [0], [], "exact")
    for i in range(130):
        z = [2*((i>>j)&1)-1 for j in range(3)]
        s = z[1]*z[2]
        # Disappearing signal gives each product side equal successes/failures.
        y = int(s==1) if persist or i<64 else i//8%2
        if i == 129:
            y = int(s==-1)  # one possible adverse outcome after learning
        base_design = [1,*z]
        eta = math.fsum(a*v for a,v in zip(coeff,base_design))
        p_main_only = sig(eta)
        eta += math.fsum(a*z[j]*z[k] for (j,k),a in roster.items())
        p = sig(eta)
        if replay:
            bits = [(v+1)//2 for v in z]
            measured, ticket = deployed.forecast(0, .5, bits)
            max_error = max(max_error, abs(p-measured))
            assert tuple(ticket.candidate_pair) == candidate
            deployed.update(0, .5, bits, y, ticket)
        if i >= 128:
            forecasts.append({"visit": i+1, "label": y, "served": p, "without_pair": p_main_only,
                              "extra_loss": math.log((p_main_only if y else 1-p_main_only)/(p if y else 1-p))})
        r = y-p
        accum += r*r
        delta = .2*r/math.sqrt(accum)
        for j,v in enumerate(base_design):
            coeff[j] += delta*v
        for j,k in roster:
            roster[j,k] += delta*z[j]*z[k]
        for j,k in pairs:
            track[j,k] = (1-rho)*track[j,k] + rho*r*z[j]*z[k]
        a,b = candidate
        for k,d in enumerate(OFFSETS):
            shift = d*z[a]*z[b]
            lr[k] += y*shift - math.log1p(p*math.expm1(shift))
        if (i+1)%B == 0:
            log_e = lme(lr)
            if log_e >= math.log(10):
                roster[candidate] = 0.
            pool = [pair for pair in pairs if pair not in roster and pair != candidate]
            next_pair = max(pool, key=lambda pair: round(abs(track[pair]),12))
            if replay:
                assert tuple(deployed.last_nomination["pair"]) == next_pair
                assert deployed.last_test["step"] == i+1
                max_error = max(max_error, abs(log_e - deployed.last_test["log_e5"]))
            records.append({"end": i+1, "tested": candidate, "log_e5": log_e, "next": next_pair})
            candidate = next_pair
            lr = [0.]*5
    assert records[0]["next"] == (1,2) and records[0]["log_e5"] < math.log(10)
    assert (records[1]["log_e5"] >= math.log(10)) == persist
    if persist:
        assert forecasts[0]["extra_loss"] == 0 and forecasts[1]["extra_loss"] > 0
    assert max_error < 1e-10
    return {"reviews": records, "next_forecasts": forecasts,
            "production_max_error": max_error if replay else None}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prototype", action="store_true", help="verify both finite continuations against the deployed head")
    args = parser.parse_args()
    examples = [select(m) for m in (1,6,32)]
    a = examples[0]["reused_pass"]
    assert abs(examples[0]["reused_mean_e"]-1) < 1e-13
    for x in examples:
        assert abs(x["reused_pass"]-(1-(1-a)**x["pairs"])) < 1e-13
    n = 192
    first_four = [math.comb(n,k)*a**k*(1-a)**(n-k) for k in range(4)]
    twins = [twin(v, args.prototype) for v in (True,False)]
    assert twins[0]["reviews"][0] == twins[1]["reviews"][0]
    print(json.dumps({"fair_reuse": examples, "fresh_pass_regardless_of_m": a,
           "192_fresh_opportunities": {"at_least_one_false": 1-first_four[0],
              "all_four_slots_fill": 1-sum(first_four), "expected_filled_slots": sum(
                  i*prob for i,prob in enumerate(first_four)) + 4*(1-sum(first_four))},
           "underfit_additive": underfit(), "exact_nomination_persist_disappear": twins},
           indent=2, allow_nan=False))
