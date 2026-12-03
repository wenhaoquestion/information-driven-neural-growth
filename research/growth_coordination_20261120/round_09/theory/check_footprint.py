"""Sharp stopping-time floor, exact feasible-grid rank and optional live work audit."""

from fractions import Fraction
from itertools import combinations, product
import json
import math
from pathlib import Path
import sys


OFFSETS = (-2, -1, 1, 2)


def envelope(n, p):
    return sum(math.exp(-n/2 * math.log1p(2*p*(1-p)*(math.cosh(m)-1)))
               for m in (1, 2))/2


def constant_parent_grid():
    # Boundaries are exact minima for an even length and balanced identical
    # sign/label marginals; for any length they are valid lower bounds.
    rows = []
    for p in (.5, .3, .2, .1, .05, .01):
        first = next((n for n in range(8, 64) if envelope(n,p) <= 1/16), None)
        rows.append({"p":p, "first_not_excluded":first, "lower_at_63":envelope(63,p)})
    lo, hi = 0., .5
    for _ in range(60):
        mid = (lo+hi)/2
        if envelope(63, mid) > 1/16:
            lo = mid
        else:
            hi = mid
    assert envelope(17, .5) > 1/16 and envelope(18, .5) < 1/16
    wealth = sum(math.exp(-18*math.log(math.cosh(d/2))) for d in OFFSETS)/4
    assert abs(wealth - envelope(18,.5)) < 1e-15
    return {"universal_17":envelope(17,.5), "attained_18":wealth,
            "rare_probability_boundary":lo, "constant_parent":rows}


def rank(rows):
    work = [[Fraction(x) for x in row] for row in rows]
    lead = 0
    for col in range(len(work[0])):
        pivot = next((i for i in range(lead, len(work)) if work[i][col]), None)
        if pivot is None:
            continue
        work[lead], work[pivot] = work[pivot], work[lead]
        for i in range(lead+1, len(work)):
            factor = work[i][col] / work[lead][col]
            work[i] = [a-factor*b for a,b in zip(work[i],work[lead])]
        lead += 1
    return lead


def dependent_grid():
    grid = [(a,b,c,a*b*c) for a,b,c in product((-1,1),repeat=3)]
    pairs = tuple(combinations(range(4),2))
    def with_pairs(ids):
        return rank([(1, *z, *(z[i]*z[j] for i,j in ids)) for z in grid])
    base = with_pairs(())
    individual = [with_pairs([j])-base for j in pairs]
    duplicate = with_pairs([(0,1),(2,3)])-base
    all_gain = with_pairs(pairs)-base
    assert (base, individual, duplicate, all_gain) == (5,[1]*6,1,3)
    return {"main_rank":base, "individual_gains":individual, "two_admissions_rank_gain":duplicate,
            "all_six_rank_gain":all_gain}


def live_trace(mode, n=768):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"prototype"))
    from stop_head import commission
    # Repeating four-bit cube. The last pair in lexicographic order drives Y.
    model = commission(4, [0], [], mode=mode)
    pairs = tuple(combinations(range(4),2))
    admissions, closes = [], []
    shadow_rows = resident_rows = skipped = stopped = checks = 0
    active = []
    since = 0
    loss = 0.
    for i in range(n):
        x = tuple((i >> j) & 1 for j in range(4))
        y = int(x[2] == x[3])
        p, ticket = model.forecast(0, .5, x)
        if ticket.candidate_pair is not None:
            shadow_rows += 1
            since += 1
            if mode=="early" and 8<=since<=63:
                checks += 1
        elif len(active)==min(4,len(pairs)):
            stopped += 1
        else:
            skipped += 1
        resident_rows += len(active)
        loss -= math.log(p) if y else math.log1p(-p)
        model.update(0,.5,x,y,ticket)
        event = model.last_test
        if event is not None and event["step"] == i+1:
            assert since==event["age"]
            closes.append((i+1, since, event["status"]))
            since = 0
            if event["admitted"]:
                active.append(tuple(event["pair"]))
                admissions.append((i+1, tuple(event["pair"])))
    w = model.accounting()
    assert w["shadow_pair_products"] == shadow_rows
    assert w["shadow_component_forecasts"] == w["shadow_evidence_updates"] == 5*shadow_rows
    assert w["stop_checks"] == checks
    assert w["served_pair_products"] == w["served_pair_coefficient_updates"] == resident_rows
    assert resident_rows == sum(n-t for t,_ in admissions)
    assert w["closed_tests"] == len(closes)
    assert n == shadow_rows + skipped + stopped
    assert w["reviews"] == sum(age==64 for _,age,_ in closes)
    assert shadow_rows == sum(age for _,age,_ in closes) + since
    return {"mode":mode, "rows":n, "loss":loss, "admissions":admissions, "closed_tests":len(closes),
            "abandoned":w["abandoned"], "terminal_reviews":w["reviews"], "stop_checks":checks,
            "shadow_rows":shadow_rows, "component_forecasts_and_updates_each":5*shadow_rows,
            "resident_skip_rows":skipped, "capacity_stopped":stopped, "served_pair_rows":resident_rows,
            "peak_numeric_bytes":w["peak_state_array_bytes"], "end_numeric_bytes":w["state_array_bytes"],
            "final_parameters":w["parameter_count"], "age_of_last_incomplete_probe":since}


def registered_accounting():
    from statistics import mean
    path = Path(__file__).resolve().parents[1]/"prototype"/"results.json"
    study = json.loads(path.read_text())
    n = study["scored_visits"]
    output = {}
    for condition, result in study["conditions"].items():
        arms = {}
        for mode in ("fixed64","early"):
            samples = []
            for seed in result["seeds"]:
                trace = seed["search"][mode]
                work = seed["policies"][mode]["work"]
                tests = trace["tests"]
                admissions = [t for t in tests if t["outcome"] == "admitted"]
                spans = tests + ([trace["partial"]] if trace["partial"] else [])
                q = sum(t["age"] for t in spans)
                u = sum(n-t["end"] for t in admissions)
                checks = sum(max(0,min(t["age"],63)-7) for t in spans) if mode=="early" else 0
                too_soon = sum(max(0,min(t["age"],17)-7) for t in spans) if mode=="early" else 0
                assert all(t["age"] >= 18 for t in tests if t["outcome"]=="abandoned")
                assert q == work["shadow_pair_products"]
                assert 5*q == work["shadow_component_forecasts"] == work["shadow_evidence_updates"]
                assert u == work["served_pair_products"] == work["served_pair_coefficient_updates"]
                assert checks == work["stop_checks"]
                terminal = sum(t["age"]==64 for t in tests)
                assert work["duration_full_visits"] == 64*terminal
                assert work["duration_abandoned_visits"] == sum(t["age"] for t in tests if t["outcome"]=="abandoned")
                assert work["stop_logsumexp_terms"] == 4*checks
                assert work["review_logsumexp_terms"] == 5*terminal
                assert work["diagnostic_e4_terms"] == 4*terminal
                assert work["diagnostic_e5_terms"] == 5*(len(tests)-terminal)
                assert work["evidence_reset_writes"] == 5*work["evidence_resets"]
                assert q + work["skipped_resident_visits"] + work["stopped_capacity_visits"] == n
                target = tuple(sorted((seed["A"],seed["B"])))
                true = sum(tuple(t["pair"])==target and t["end"]>=study["onset"] for t in admissions)
                if not condition.startswith("parity"):
                    true = 0
                samples.append(dict(shadow=q,served=u,total_products=q+u,checks=checks,guaranteed_inactive_checks=too_soon,
                                    tests=len(tests),fills=len(admissions),false=len(admissions)-true,
                                    terminal_parameters=work["parameter_count"],peak_bytes=work["peak_state_array_bytes"],
                                    loss=seed["policies"][mode]["loss_nats"]))
            arms[mode] = {key:mean(s[key] for s in samples) for key in samples[0]}
        diff = {key:arms["early"][key]-arms["fixed64"][key] for key in arms["early"]}
        output[condition] = {"seeds":len(samples),"early_minus_fixed_means":diff,
                             "false_fills_fixed_early":[round(len(samples)*arms[m]["false"])
                                                       for m in ("fixed64","early")]}
    return output


if __name__ == "__main__":
    result = {"envelope":constant_parent_grid(), "rank":dependent_grid()}
    if "--prototype" in sys.argv:
        result["replays"] = [live_trace(m) for m in ("fixed64","early")]
    if "--registered" in sys.argv:
        result["registered"] = registered_accounting()
    print(json.dumps(result,indent=2))
