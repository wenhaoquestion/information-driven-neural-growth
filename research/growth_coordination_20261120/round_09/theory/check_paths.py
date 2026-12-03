"""Finite first-passage enumeration. Add --by-visit for the complete probability mass."""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import sys


B = 64
GRID = (-2, -1, 1, 2)


def sigmoid(g):
    return 1 / (1 + math.exp(-g))


def factors(t, k):
    log_lr = [(k - t / 2)*d - t*math.log(math.cosh(d/2)) for d in GRID]
    e4 = math.fsum(math.exp(v) for v in log_lr) / 4
    return e4, (1 + 4*e4) / 5


def paths():
    # Integer multiplicities of alignment sequences still alive before each toss.
    current = {0: 1}
    leaves = []
    for t in range(1, B + 1):
        nxt = defaultdict(int)
        for k, n in current.items():
            nxt[k] += n
            nxt[k+1] += n
        current = {}
        for k, count in nxt.items():
            e4, e5 = factors(t, k)
            if 8 <= t < B and e4 <= 1/16:
                leaves.append((t, k, count, "abandon"))
            elif t == B:
                leaves.append((t, k, count, "admit" if e5 >= 10 else "terminal_reject"))
            else:
                current[k] = count
    assert sum(n*2**(B-t) for t,k,n,kind in leaves) == 2**B
    return leaves


def evaluate(g, leaves, by_visit):
    p = sigmoid(g)
    duration = [0.] * (B + 1)
    rebound = [0.] * (B + 1)
    mass = dict(abandon=0., admit=0., terminal_reject=0.)
    grid_pass = {k for k in range(B+1) if factors(B,k)[1] >= 10}
    expected_stopped_e4 = 0.
    for t, k, count, outcome in leaves:
        w = count * p**k * (1-p)**(t-k)
        duration[t] += w
        mass[outcome] += w
        expected_stopped_e4 += w * factors(t,k)[0]
        if outcome == "abandon":
            # Complete this exact prefix using future independent agreement tosses.
            n = B - t
            continuation = math.fsum(math.comb(n,j)*p**j*(1-p)**(n-j) for j in range(n+1) if k+j in grid_pass)
            rebound[t] += w * continuation
    fixed_power = math.fsum(math.comb(B,k)*p**k*(1-p)**(B-k) for k in grid_pass)
    lost = math.fsum(rebound)
    assert abs(fixed_power - mass["admit"] - lost) < 2e-13
    assert abs(math.fsum(duration) - 1) < 2e-13
    if g == 0:
        assert abs(expected_stopped_e4 - 1) < 1e-12
    if g in GRID:
        assert mass["abandon"] <= 0.25 + 1e-14
    expected = math.fsum(t*w for t,w in enumerate(duration))
    checks = math.fsum(max(0, min(t,63)-7)*w for t,w in enumerate(duration))
    out = {"g": g, "P_full_admission": fixed_power, "P_early_admission": mass["admit"],
           "P_abandon": mass["abandon"], "P_terminal_reject": mass["terminal_reject"],
           "P_abandon_and_would_pass": lost, "P_abandon_given_would_pass": lost / fixed_power,
           "P_would_pass_given_abandon": lost / mass["abandon"],
           "P_admission_given_not_abandoned": mass["admit"] / (1-mass["abandon"]),
           "mean_probe_visits": expected, "mean_saved_visits": B - expected,
           "mean_negative_checks": checks, "mean_terminal_reviews": duration[B],
           "mean_five_component_updates": 5*expected,
           "mean_E4_at_stopping": expected_stopped_e4}
    if by_visit:
        out["probability_stop_at_visit_1_to_64"] = duration[1:]
        out["probability_first_abandon_there_and_full_pass"] = rebound[1:]
    return out


def reference_witness():
    # The first 18 matches alternate success/failure, followed by 46 matches.
    agreements = [i % 2 for i in range(18)] + [1]*46
    k, first = 0, None
    for t, m in enumerate(agreements, 1):
        k += m
        e4, e5 = factors(t,k)
        if first is None and 8 <= t < B and e4 <= 1/16:
            first = {"visit": t, "agreements": k, "E4": e4}
    assert first["visit"] == 18 and k == 55 and e5 > 10
    return {"first_abandon": first, "agreements_at_64": k, "full_E5": e5}


def changing_parent(mode, replay):
    # All bits are supplied before the outcome. This finite prefix has positive
    # probability under an IID noisy parity with any finite signal strength.
    pairs = [(0, 1), (0, 2), (1, 2)]
    main, active, accumulator = [0.]*4, {}, 1.
    slot, age, ratios = 0, 0, [0.]*4
    closures, last_two = [], []
    error, checks, reviews = 0., 0, 0
    if replay:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
        from stop_head import commission
        model = commission(3, [0], [], mode)
    for i in range(66):
        bits = tuple((i >> j) & 1 for j in range(3))
        z = tuple(2*b-1 for b in bits)
        match = bool((i//8 + i//2) % 2) if i < 24 else True
        y = int((z[0]*z[1] == 1) == match)
        base_design = (1,) + z
        eta = math.fsum(w*v for w, v in zip(main, base_design)) + sum(
            w*z[a]*z[b] for (a,b), w in active.items())
        p = sigmoid(eta)
        pair = pairs[slot]
        if replay:
            served, ticket = model.forecast(0, 0.5, bits)
            error = max(error, abs(served - p))
            assert tuple(ticket.candidate_pair) == pair
            model.update(0, 0.5, bits, y, ticket)
        dmu = y - p
        accumulator += dmu*dmu
        delta = 0.2*dmu / math.sqrt(accumulator)
        for j, v in enumerate(base_design):
            main[j] += delta*v
        for (a,b) in active:
            active[a,b] += delta*z[a]*z[b]
        assert pair not in active  # No resident skip in this particular prefix.
        age += 1
        shifted = [d*z[pair[0]]*z[pair[1]] for d in GRID]
        for j, d in enumerate(shifted):
            ratios[j] += y*d - math.log1p(p*math.expm1(d))
        e4 = math.fsum(math.exp(lr) for lr in ratios) / 4
        e5 = (1 + 4*e4)/5
        status = None
        if mode == "early" and 8 <= age <= 63:
            checks += 1
            if e4 <= 1/16:
                status = "abandoned"
        if age == 64:
            reviews += 1
            status = "admitted" if e5 >= 10 else "rejected"
        if status is not None:
            if replay:
                rec = model.last_test
                assert (i+1, pair, age, status) == (rec["step"], tuple(rec["pair"]), rec["age"], rec["status"])
                error = max(error, abs(math.log(e5)-rec["log_e5"]), abs(math.log(e4)-rec["log_e4"]))
            closures.append({"end": i+1, "age": age, "pair": pair, "status": status,
                             "E4": e4, "log_E5": math.log(e5)})
            if status == "admitted":
                active[pair] = 0.
            slot, age, ratios = (slot + 1) % 3, 0, [0.]*4
        if i >= 64:
            last_two.append(p)
    if mode == "early":
        assert closures[0]["status"] == "abandoned" and closures[0]["end"] == 19 and not active
    else:
        assert closures[0]["end"] == 64 and (0,1) in active
    if replay:
        cost = model.accounting()
        assert cost["stop_checks"] == checks and cost["reviews"] == reviews
        assert cost["shadow_component_forecasts"] == cost["shadow_evidence_updates"] == 330
        assert error < 1e-10
    return {"closures": closures, "p65_p66": last_two, "stop_checks": checks,
            "terminal_reviews": reviews, "shadow_component_updates": 330,
            "partial_probe_age": age, "production_max_error": error if replay else None}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--by-visit", action="store_true")
    parser.add_argument("--prototype", action="store_true", help="also replay the 66-row example through the deployed API")
    args = parser.parse_args()
    exact = paths()
    out = {"first_possible_abandon": min(t for t, k, n, kind in exact if kind == "abandon"),
           "signed_match_reference": [evaluate(g, exact, args.by_visit) for g in (0, 0.75, 1, 1.8, 2)],
           "reference_rebound_witness": reference_witness(),
           "changing_parent_witness": {m: changing_parent(m, args.prototype) for m in ("fixed64", "early")}}
    print(json.dumps(out, indent=2, allow_nan=False))
