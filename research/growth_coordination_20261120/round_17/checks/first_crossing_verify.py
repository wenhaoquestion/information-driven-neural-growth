"""Verify first-crossing reachability using independent binary completions, with no site data."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import file_digest
from itertools import product
import json
import math
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
BARRIER = math.log(10)
SEED = 917421


def sigmoid(eta):
    return 1 / (1 + math.exp(-eta))


def row_gain(row, beta, y):
    eta, sign, _ = row
    p, q = sigmoid(eta), sigmoid(eta + beta * sign)
    # Direct Bernoulli likelihood ratio, evaluated using the assigned outcome.
    return math.log(q / p) if y else math.log((1 - q) / (1 - p))


def compact(rows, beta):
    """A separate log-partition implementation to supply the solver's inputs."""
    fixed, low = [], []
    for eta, sign, y in rows:
        change = beta * sign
        penalty = math.log1p(math.exp(eta + change)) - math.log1p(math.exp(eta))
        if y is None:
            low.append(min(0., change) - penalty)
        else:
            fixed.append(y * change - penalty)
    return math.fsum(fixed), math.fsum(low), len(low)


def enumerate_paths(panels, beta, horizon, threshold=BARRIER):
    steps = panels[:horizon]
    flags = [dict(release=i+1, upper=False, lower=False, alive=False) for i in range(len(steps))]
    # Work directly with each individual missing label. Do not use compact block
    # minima, common lattice spacing or the other solver's threshold search.
    outstanding = sum(y is None for panel in steps for _, _, y in panel)
    assert outstanding <= 12
    gain = [[(row_gain(row,beta,0), row_gain(row,beta,1), row[2]) for row in panel] for panel in steps]
    events = Counter()
    nearest = float('inf')
    for fill in product((0,1), repeat=outstanding):
        labels = iter(fill)
        seen = []
        event = ('no_releases', 0)
        for t, panel in enumerate(gain, 1):
            for g0,g1,y in panel:
                value = next(labels) if y is None else y
                seen.append(g1 if value else g0)
            total = math.fsum(seen)
            nearest = min(nearest, abs(abs(total) - threshold))
            if total >= threshold:
                event = ('upper', t)
            elif total <= -threshold:
                event = ('lower', t)
            else:
                event = ('alive', t)
            flags[t-1][event[0]] = True
            if event[0] != 'alive':
                break
        if event[0] == 'alive':
            event = ('expired' if len(steps)==horizon else 'censored', event[1])
        events[event] += 1
    return flags, events, nearest, 1 << outstanding


def repeat(y, n, eta=-.5, z=1):
    return [(eta,z,y)] * n


def fixture_sets():
    fixed = [
        ("one_release_both_barriers_and_expiry", [repeat(None,6)], 1., 1),
        ("one_release_negative_beta", [repeat(None,6,.5)], -1., 1),
        ("three_way_first_then_late_cross", [repeat(None,6), repeat(1,4)]+[[]]*6, 1., 8),
        ("discrete_survivor_upper", [repeat(None,6), repeat(1,1,2.)]+[[]]*6, 1., 8),
        ("untrimmed_extrema_spurious_upper", [repeat(None,6)+repeat(1,2), repeat(0,1)]+[[]]*6, 1., 8),
        ("guaranteed_first_upper_then_negative", [repeat(1,6),repeat(0,12)]+[[]]*6, 1., 8),
        ("all_eight_known_empty", [[] for _ in range(8)], .625, 8),
        ("zero_release", [], .25, 8),
        ("terminal_none_hit", [[],repeat(0,1),repeat(None,1)], .25, 8),
        ("terminal_three_ways", [repeat(None,6)], 1., 8),
        ("asymmetric_signed_rows", [
            [(2.4,-1,None), (-2.1,1,0), (.75,-1,1), (.2,1,None)],
            [(-2.,1,None),(-.5,-1,1)]+repeat(0,3,1.85),
            [],[(2.2,-1,0), (.6,1,None)]], -.625, 8),
        ("cross_on_eighth_known_positive", [[]]*7+[repeat(1,5)], 1., 8),
        ("cross_on_eighth_known_negative", [[]]*7+[repeat(0,5)], 1., 8),
        ("ignore_releases_beyond_horizon", [[],repeat(None,6)], 1., 1),
    ]
    yield from fixed
    rng = random.Random(SEED)
    for case in range(160):
        horizon = (1,8)[case % 2]
        count = rng.randint(1,9)
        beta = rng.choice((-.125,.125,-.25,.25,-.625,.625,-1.,1.))
        room = 10
        blocks = []
        for _ in range(count):
            rows = []
            for _ in range(rng.randrange(8)):
                eta = rng.choice((-2.641,-1.513,-.387,.219,1.178,2.312))
                z = rng.choice((-1,1))
                y = rng.randrange(2)
                if room and rng.random() < .32:
                    y = None
                    room -= 1
                rows.append((eta,z,y))
            blocks.append(rows)
        yield f"seeded_{case:03d}", blocks, beta, horizon


def enumerate_blocks(blocks, step, horizon, threshold):
    """Direct aggregate check for exact binary64 endpoint fixtures (dyadic inputs)."""
    steps = blocks[:horizon]
    flags = [dict(release=i+1,upper=False,lower=False,alive=False) for i in range(len(steps))]
    for counts in product(*(range(n+1) for _,_,n in steps)):
        increments = []
        for (fixed,low,_),k,flags_t in zip(steps,counts,flags,strict=True):
            increments.extend((fixed,low,k*step))
            g = math.fsum(increments)
            side = 'upper' if g >= threshold else 'lower' if g <= -threshold else 'alive'
            flags_t[side] = True
            if side != 'alive':
                break
    return flags


def summarize(reachable):
    named_cases = {}
    nseries = npaths = nrelease = 0
    categories = Counter()
    case_coverage = Counter()
    closest = float('inf')
    for name,p,coef,h in fixture_sets():
        actual,events,margin,assignments = enumerate_paths(p,coef,h)
        inputs = [compact(b,coef) for b in p]
        if reachable:
            ret = reachable(inputs,abs(coef),horizon=h,threshold=BARRIER)
            assert ret == actual, (name, actual, ret)
        closest = min(closest,margin)
        nseries += 1
        npaths += assignments
        nrelease += len(actual)
        categories.update({event:sum(v for (side,_),v in events.items() if side==event)
                           for event in {side for side,_ in events}})
        for side,_ in events:
            case_coverage[str(h)+":"+side] += 1
        if not name.startswith('seeded_'):
            named_cases[name] = dict(horizon=h, available=len(p), step=abs(coef), release_flags=actual,
                                    stops={f"{side}@{t}":v for (side,t),v in sorted(events.items())})
    # Discrete survivors after R1 can move to R2 without crossing in this case.
    flags = named_cases["discrete_survivor_upper"]["release_flags"]
    assert flags[0]==dict(release=1,upper=True,lower=True,alive=True)
    assert flags[1]==dict(release=2,upper=False,lower=False,alive=True)
    f = named_cases["three_way_first_then_late_cross"]["release_flags"]
    assert f[1] == dict(release=2,upper=True,lower=False,alive=True)
    assert not any(named_cases["guaranteed_first_upper_then_negative"]["release_flags"][1][j]
                   for j in ('upper','lower','alive'))
    assert closest>1e-8
    lim = .5
    near = math.nextafter(lim,0.)
    outside = math.nextafter(lim,math.inf)
    endpoint_cases = [([(0.,-.5,2)], .5, 1, lim)]
    for boundary in (lim, near, outside, BARRIER, math.nextafter(BARRIER,0.), math.nextafter(BARRIER,math.inf)):
        threshold = BARRIER if boundary>1 else lim
        for sign in (-1,1):
            endpoint_cases.append(([(sign*boundary,0.,0)]+[(0.,0.,0)]*7, .25, 8, threshold))
    for inputs,step,h,threshold in endpoint_cases:
        expected = enumerate_blocks(inputs,step,h,threshold)
        if reachable:
            assert reachable(inputs,step,horizon=h,threshold=threshold)==expected, inputs
    precision_cases = {}
    for side, known, low in (
        ('upper',BARRIER-.25,math.nextafter(-.25,-math.inf)),
        ('lower',-BARRIER+.25,math.nextafter(-.25,math.inf)),
    ):
        margins = [Fraction(known)+Fraction(low)+k*Fraction(.5) for k in range(2)]
        exact = dict(release=1,upper=max(margins)>=Fraction(BARRIER),
                     lower=min(margins)<=-Fraction(BARRIER),
                     alive=any(-Fraction(BARRIER)<v<Fraction(BARRIER) for v in margins))
        actual = reachable([(known,low,1)],.5,threshold=BARRIER)[0] if reachable else None
        if reachable:
            assert actual == exact, (side, actual, exact)
        distance = Fraction(BARRIER)-max(margins) if side=='upper' else min(margins)+Fraction(BARRIER)
        precision_cases[side] = dict(inputs=[[known,low,1]], step=.5, threshold=BARRIER,
                                     exact_dyadic=exact, solver=actual, margin_inside=str(distance))
    return dict(scope="Constructed cases and seeded signs only; no public source or site replay.",
                mode="lead_solver_checked" if reachable else "independent_enumeration_only",
                seed=SEED, fabricated_row_series=nseries, binary_completions=npaths,
                release_records_compared=nrelease, boundary_api_cases=len(endpoint_cases),
                minimum_margin_separation_in_row_fixtures=closest,
                terminal_event_counts=dict(sorted(categories.items())),
                horizon_stop_times_by_kind=dict(sorted(case_coverage.items())),
                adversarial_binary64_sum_diagnostics=precision_cases,
                named_fixtures=named_cases)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--enumerate-only',action='store_true')
    args=parser.parse_args()
    solver=None
    if not args.enumerate_only:
        from first_crossing import reachable
        solver=reachable
    result=summarize(solver)
    with Path(__file__).open('rb') as f:
        result['verification_code_sha256']=file_digest(f,'sha256').hexdigest()
    if solver:
        with (HERE/'first_crossing.py').open('rb') as f:
            result['tested_solver_sha256']=file_digest(f,'sha256').hexdigest()
        (HERE/'first_crossing_verify.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print({k:v for k,v in result.items() if k!='named_fixtures'})
