"""Finite schedule, single-block detection and post-admission learning bounds."""

from itertools import combinations, product
import json
import math


J, B, M, T, ONSET = 12, 64, 66, 12288, 2049
STEP, LAMBDA, STRENGTH = .2, .65, 1.8
PAIRS = tuple(combinations(range(J), 2))


def sigmoid(logit):
    return 1 / (1 + math.exp(-logit))


def risks():
    cells = list(product((-.4, .4), (-1, 1), (-1, 1)))
    def anchor_gradient(gamma):
        return sum(a * (sigmoid(v + gamma * a) - sigmoid(v + LAMBDA*a + STRENGTH*u))
                   for v, a, u in cells) / len(cells)
    lo, hi = 0., 1.
    for _ in range(60):
        mid = (lo + hi) / 2
        if anchor_gradient(mid) > 0:
            hi = mid
        else:
            lo = mid
    gamma = (lo + hi) / 2
    excess, slope = 0., 0.
    for v, a, u in cells:
        p = sigmoid(v + LAMBDA*a + STRENGTH*u)
        q = sigmoid(v + gamma*a)
        excess += p*math.log(p/q) + (1-p)*math.log((1-p)/(1-q))
        slope += u * (p-q)
    return gamma, excess / len(cells), slope / len(cells)


def ranked_delays():
    # Rank is zero-based. Nominal resident windows skip in full.
    phase = (ONSET-1) // B
    possible_onsets = []
    for rank in range(M):
        formula = B * (1 + (rank-phase) % M)
        # The first post-onset row with a newly trained coefficient is close+2.
        close = next(t for t in range(ONSET-1+B, T+1, B) if (t//B-1) % M == rank)
        assert formula == close-ONSET+1
        possible_onsets.append(formula)
    return possible_onsets


def discovery_certificate(gap, post_admission):
    delays = ranked_delays()
    phase = (ONSET-1)//B
    post_rows = T-ONSET+1
    # On each candidate's best-case admission, charge its first zero row and
    # the subsequent finite learning ramp. At capacity, no new trial occurs.
    by_anchor = []
    for anchor in range(J):
        eligible = [i for i, pair in enumerate(PAIRS) if anchor not in pair]
        early = [i for i in eligible if i < phase]
        costs = {i: delays[i] * gap + post_admission for i in eligible}
        blind_rows = {i: delays[i]+1 for i in eligible}
        def smallest_mean(weights):
            total = sum(weights.values())
            # All eligible pairs have the same prior probability conditional on the anchor.
            # Up to three can have been admitted while leaving discovery open.
            removed = sum(sorted((weights[i] for i in early), reverse=True)[:3])
            return (total-removed) / len(eligible)
        saturated_fraction = 1-min(4,len(early))/len(eligible)
        by_anchor.append({
            "anchor": anchor,
            "min_missing_or_zero_rows": min(smallest_mean(blind_rows), saturated_fraction * post_rows),
            "min_oracle_gap": min(smallest_mean(costs), saturated_fraction * post_rows * gap),
        })
    return {
        "mean_mandatory_missing_or_zero_rows": sum(v["min_missing_or_zero_rows"] for v in by_anchor)/J,
        "mean_risk_lower_bound": sum(v["min_oracle_gap"] for v in by_anchor)/J,
        "at_capacity_before_change_min_missing_rows": post_rows*(1-4/55),
        "by_anchor": by_anchor,
    }


def training_penalty(accumulator, excess, grad):
    terms = []
    for k in range(10000):
        max_abs = STEP * min(k/math.sqrt(accumulator), math.sqrt(k*math.log1p(k/accumulator)))
        risk = max(0., excess - grad*max_abs)
        if risk == 0.:
            return {"positive_lower_bound_rows": k, "excess_nats": math.fsum(terms)}
        terms.append(risk)
    raise AssertionError("finite positive range should have ended")


def block_power(anchor_coefficient, fixed_fraction):
    # The tilted likelihood with d=2 alone contributes at least one fifth
    # of its likelihood to the five-offset mixture.
    increments = []
    for v, a, u in product((-.4, .4), (-1, 1), (-1, 1)):
        law = sigmoid(v + LAMBDA*a + STRENGTH*u)
        parent = sigmoid(v + anchor_coefficient*a)
        tilted = sigmoid(v + anchor_coefficient*a + 2*u)
        for prob, gain in ((law, math.log(tilted/parent)),
                           (1-law, math.log((1-tilted)/(1-parent)))):
            increments.append((prob/8, gain))
    moment = math.fsum(prob*math.exp(-fixed_fraction*gain) for prob,gain in increments)
    miss = math.exp(fixed_fraction*math.log(50) + B*math.log(moment))
    return {"chernoff_exponent":fixed_fraction, "mean_d2_advantage_per_row":
            math.fsum(p*g for p,g in increments), "admission_probability_at_least":1-miss}


def check_pooled_screen():
    # One varying parent and all 66 signed products. Direct observation-wise
    # probabilities and the compressed two-statistic formula share only inputs.
    import random
    rng = random.Random(831277)
    common = {m: 0. for m in (1, 2)}
    signed = [{m: 0. for m in (1, 2)} for _ in PAIRS]
    direct = [[0.] * 5 for _ in PAIRS]
    for _ in range(B):
        z = [rng.choice((-1, 1)) for _ in range(J)]
        logit = rng.uniform(-1.7, 2.1)
        p, y = sigmoid(logit), rng.randrange(2)
        weighted = {}
        for m in (1, 2):
            positive = math.log1p(p*math.expm1(m))
            negative = math.log1p(p*math.expm1(-m))
            common[m] -= (positive+negative)/2
            weighted[m] = y*m - (positive-negative)/2
        for k, (i, j) in enumerate(PAIRS):
            u = z[i]*z[j]
            for m in (1, 2):
                signed[k][m] += u*weighted[m]
            for index, d in enumerate(range(-2, 3)):
                alt = sigmoid(logit + d*u)
                direct[k][index] += math.log(alt/p) if y else math.log((1-alt)/(1-p))
    errors = []
    for k in range(M):
        expected = math.log(sum(math.exp(v) for v in direct[k])/5)
        wealth = (1+sum(2*math.exp(common[m])*math.cosh(signed[k][m]) for m in (1, 2)))/5
        errors.append(abs(expected - math.log(wealth)))
    assert max(errors) < 1e-12
    return {"pairs":M, "rows":B, "max_log_evidence_error":max(errors)}


if __name__ == "__main__":
    gamma, gap, gradient = risks()
    training = {G: training_penalty(G, gap, gradient) for G in (1,100,400)}
    schedule = discovery_certificate(gap, training[1]["excess_nats"])
    print(json.dumps({"linear_anchor":gamma, "per_row_linear_gap":gap, "parity_gradient_magnitude":gradient,
                      "training":training, "schedule":schedule, "compressed_all_pair_gate":check_pooled_screen(),
                      "strong_power_frozen_warm_law":block_power(LAMBDA,.3427),
                      "strong_power_frozen_best_linear":block_power(gamma,.3121)},indent=2))
