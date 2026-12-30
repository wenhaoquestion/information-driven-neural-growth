"""Raw decision and deployment checks. Shares only field arithmetic with solve.py.

Raw sign helpers adapted from 89-theory/verify.py. No formula for the
posterior probe mean, linked likelihood or tangent savings is needed here.
"""
from field import Root
from math import isqrt
import csv
import sys
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import product
from pathlib import Path

H = Q(1, 2)
SIGNS = (1, -1)
TRIPLES = tuple(product(SIGNS, repeat=3))
COUNTS = [(s, t, k) for s in range(9) for t in range(3) for k in range(3)
          if s+4*t+4*k <= 8]
STATES = [(p, q) for p in (Q(5, 8), Q(7, 8))
          for a, b in [(p-Q(1, 4), min(1, p+Q(1, 4)))]
          for q in (a, (a+b)/2, b)]+[(Q(5, 8), H)]


def raw(s, obs):
    x, z, y = obs
    return Q(7 if (x if s == 1 else z) == y else 1, 32)


def avg(q, pair):
    return q*pair[0]+(1-q)*pair[1]


def fresh(q, h):
    return avg(q, (raw(1, h), raw(-1, h)))


@cache
def probes(k):
    res = {}
    for o in product(TRIPLES, repeat=k):
        a = b = Q(1)
        for h in o:
            a *= raw(1, h)
            b *= raw(-1, h)
        res[o] = a, b
    assert len(res) == 8**k and all(sum(col) == 1 for col in zip(*res.values()))
    return res


@cache
def joint(k, q, r):
    # Mass of each pair (history, realized service source), by retention and redraw.
    law = {}
    for o, (a, b) in probes(k).items():
        redraw = (1-r)*avg(q, (a, b))
        law[o] = q*(r*a+redraw), (1-q)*(r*b+redraw)
        assert sum(law[o]) == avg(q, (a, b))
    assert tuple(map(sum, zip(*law.values()))) == (q, 1-q)
    return law


@cache
def conditional(u, reads):
    # Predictor by conditioning on each possible observed input tuple.
    def get(h):
        return tuple(h[i] for i in reads)
    fit = {}
    for cell in product(SIGNS, repeat=len(reads)):
        rows = [h for h in TRIPLES if get(h) == cell]
        fit[cell] = (sum(fresh(u, h)*h[2] for h in rows) /
                     sum(fresh(u, h) for h in rows))
    out = []
    for s in SIGNS:
        terms = {h: 64*raw(s, h)*(h[2]-fit[get(h)])**2 for h in TRIPLES}
        loss = sum(terms.values())
        for i in reads:
            assert sum(w for h, w in terms.items() if h[i] == 1) == loss/2
        out.append(loss-28)
    return tuple(out)


@cache
def options(u):
    one = min((conditional(u, (0,)), conditional(u, (1,))), key=lambda p: avg(u, p))
    both = tuple(x+H+64*Q(1, 32) for x in conditional(u, (0, 1)))
    skip = tuple(x+H for x in one)
    return one, both, skip


@cache
def fit(k, r):
    return {o: a/(a+b) for o, (a, b) in joint(k, H, r).items()}


def vote(h):
    x, z, y = h
    return x*y if x != z else 0


def category(o):
    return vote(o[0])*vote(o[1])


@cache
def history(q, r):
    # One calibration triple, then a service triple under the same law.
    weights = joint(1, q, r)
    out = {}
    for x, y in product(TRIPLES, repeat=2):
        a, b = weights[(x,)]
        out[x, y] = a*raw(1, y)+b*raw(-1, y)
    assert len(out) == 64 and sum(out.values()) == 1
    for i in (0, 1):
        for h in TRIPLES:
            assert sum(v for o, v in out.items() if o[i] == h) == fresh(q, h)
    if r == 0:
        assert all(v == fresh(q, x)*fresh(q, y) for (x, y), v in out.items())
    return out


def public_example():
    e = [sum(v for o, v in history(H, r).items() if category(o) == 1)
         for r in (0, 1)]
    assert e == [Q(1, 8), Q(25, 128)] and e[1]/sum(e) == Q(25, 41)
    print("Like historical votes at fair mix", *e, "equal-prior posterior", e[1]/sum(e))


@cache
def choices(u):
    one, both, skip = [avg(u, v) for v in options(u)]
    # Optional use after the first sign. Both signs give the same risks.
    assert min(one, both, skip) == min(one, both)
    return one, both, min(both, skip)


@cache
def bayes(k, r):
    # Given historical evidence at the fair mix, the remaining experiment
    # is the conditional mixture of the two endpoint experiments.
    total = 0
    for o, pair in joint(k, H, r).items():
        assert pair == tuple((1-r)*u+r*v for u, v in
                             zip(joint(k, H, 0)[o], joint(k, H, 1)[o]))
        total += sum(pair)*min(choices(fit(k, r)[o]))
    return total


def minimum(r):
    costs = [bayes(k, r) for s, t, k in COUNTS]
    best = min(costs)
    ties = [d for d, v in zip(COUNTS, costs) if v == best]
    assert ties == ([(0, 0, 2)] if r > 0 else COUNTS)
    return best


def posterior(c, linked):
    lam = c["lambda_prior"]
    l0 = history(H, 0)
    l1 = history(H, int(linked))
    by_class = {}
    for o, u in l0.items():
        mass = (1-lam)*u+lam*l1[o]
        t = lam*l1[o]/mass
        h = category(o) if linked else 0
        assert t == [c["minus"], lam, c["plus"]][h+1]
        assert u > 0 and l1[o] > 0
        assert (l1[o] == u) == (h == 0)
        old, weight = by_class.get(h, (t, 0))
        assert t == old
        by_class[h] = t, weight+mass
    assert sum(v for t, v in by_class.values()) == 1
    assert sum(t*v for t, v in by_class.values()) == lam
    return by_class


def lower(c, linked):
    mix = posterior(c, linked)
    lam = c["lambda_prior"]
    benchmark = (1-lam)*minimum(0)+lam*minimum(1)
    optimal = sum(p*minimum(t) for t, p in mix.values())
    # Verify the only prior-optimal freedom that can affect midpoint risk.
    # Within tied cells the action costs at either true endpoint agree
    # across orientations, hence so do their affine interpolants.
    ties = []
    for h, (t, _) in mix.items():
        for o, u in fit(2, t).items():
            one, both, _ = options(u)
            assert (avg(u, one) == avg(u, both)) == (h == 0 and category(o) == 1)
            if h == 0 and category(o) == 1:
                ties.append(tuple(avg(fit(2, r)[o], v)
                                  for r in (0, 1) for v in (one, both)))
    assert len(ties) == 8 and len(set(ties)) == 1
    target = c["linked"] if linked else c["unrelated"]
    assert optimal-benchmark == target
    if not linked:
        assert minimum(lam)-benchmark == c["no_history"] == target
        return
    # Force the install/decline decision to ignore history, allow refitting
    # and (in the optional menu) history-dependent second reads.
    for index, key in [(1, "fixed_purchase_gap"), (2, "optional_fixed_purchase_gap")]:
        constrained = 0
        for o, pair in joint(2, H, 0).items():
            fixed = [sum(p*choices(fit(2, t)[o])[i] for t, p in mix.values())
                     for i in (0, index)]
            constrained += sum(pair)*min(fixed)
        assert constrained-optimal == c[key] > 0
        for k in (0, 1):
            assert sum(p*bayes(k, t) for t, p in mix.values()) > constrained
        print(key, *c[key].bounds())


def rule(t, w):
    assert 0 <= w <= 1
    out = {}
    for o, u in fit(2, t).items():
        one, both, _ = options(u)
        skip = w if category(o) == 1 else 0
        costs = tuple(skip*a+(1-skip)*b for a, b in zip(one, both))
        assert avg(u, costs) == min(choices(u))
        out[o] = costs
    return out


def deploy(policy, q, r):
    return sum(p*v for o, pair in joint(2, q, r).items()
               for p, v in zip(pair, policy[o]))


def linked_risk(rules, q, r):
    # Sum over all ordered historical and current raw observations.
    costs = {h: deploy(pol, q, r) for h, pol in rules.items()}
    return sum(p*costs[category(o)] for o, p in history(q, r).items())


def upper(c, points):
    base = rule(c["lambda_prior"], c["no_history_skip"])
    policies = {-1: rule(c["minus"], 0), 1: rule(c["plus"], 1)}
    delta = minimum(0)-minimum(1)
    for z, key in [(0, "residual_zero"), (1, "residual_one"),
                   (c["linked_neutral_skip"], None)]:
        policies[0] = rule(c["lambda_prior"], z)
        err = linked_risk(policies, H, 0)-linked_risk(policies, H, 1)-delta
        assert err == (c[key] if key else 0)
    assert c["residual_zero"] < 0 < c["residual_one"]
    a, b, d = (c[k] for k in ("alpha", "beta", "gamma"))
    assert b+d == delta and 0 < d < delta and -a == c["linked"]
    for r in points:
        ref = minimum(r)
        for p, q in STATES:
            x = r+(1-r)*(2*q-1)**2
            old, new = deploy(base, q, r), linked_risk(policies, q, r)
            assert old == minimum(0)+c["no_history"]-delta*x
            assert new == minimum(0)-(a+b*x+d*x*x)
            if q == H and r == H:
                assert old-new == c["midpoint_gain"] < 0
            for actual, name in ((old, "no_history"), (new, "linked")):
                assert actual-ref <= c[name]
                assert (actual-ref == c[name]) == (r == 1 or (r == 0 and q == H))
    assert c["linked_fee"] == c["no_history"]-c["linked"] > 0
    assert c["unrelated_fee"] == c["no_history"]-c["unrelated"] == 0
    for name in ("no_history", "unrelated", "linked", "linked_fee", "midpoint_gain"):
        print(name, *c[name].bounds())


def released(c, profiles, prior):
    assert sha256(profiles.read_bytes()).hexdigest() == (
        "1ffa81dfec6103487a1fa07aa44c3b45d576513a4f74e588424af3e4c5405233")
    assert sha256(prior.read_bytes()).hexdigest() == (
        "32f17121d5db6a9539c11020a6e5216c6b4da827b388907d3461905102a776e5")
    with prior.open() as f:
        late, optional = list(csv.DictReader(f))[:2]
    assert late["reference"] == late["menu"] == "late" and optional["menu"] == "optional"
    assert Q(late["lower"]) <= c["no_history"] <= Q(late["upper"])
    assert Q(late["skip_right"]) < c["no_history_skip"] < Q(late["skip_left"])
    assert Q(late["left"]) < c["lambda_prior"] < Q(late["right"])
    points = {Q(i, 4) for i in range(5)}
    with profiles.open() as f:
        rows = [row for row in csv.DictReader(f) if row["menu"] == "late"]
    for s in (late, optional):
        for factor in (1, Q(32, 25)):
            points.update(factor*Q(s[j]) for j in ("left", "right"))
    for r in points:
        phase = sum(9*(1-r*m)**2 < fee
                    for fee in (Q(5, 2), 2) for m in (Q(3, 4), Q(24, 25)))
        block = [row for row in rows if int(row["phase"]) == phase]
        assert [int(row["probes"]) for row in block] == [0, 1, 2]
        for k, row in enumerate(block):
            v = [Q(row[f"c{i}"]) for i in range(3)]
            assert bayes(k, r) == v[0]+v[1]*r+v[2]*r*r
    print("Matched #81 late profiles and #94 late certificate")
    return sorted(points)


def read(path):
    out = {}
    scale = 10**60
    floor = isqrt(10*scale*scale)
    with path.open() as f:
        for key, a, b, lo, hi in list(csv.reader(f))[1:]:
            v = Root(Q(a), Q(b))
            assert key not in out and Q(hi)-Q(lo) <= Q(1, 10**15)
            for j in (floor, floor+1):
                assert Q(lo) <= v.a+v.b*Q(j, scale) <= Q(hi)
            out[key] = v
    assert len(out) == 18
    return out


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    public_example()
    assert len(COUNTS) == 22 and len(STATES) == 7
    assert min(choices(Q(1))) == min(choices(Q(0))) == 0
    for p, q in STATES:
        for s, t, k in COUNTS:
            assert sum(fresh(p, h) for h in TRIPLES)**s*sum(fresh(q, h) for h in TRIPLES)**t == 1
    here = Path(__file__).parent
    c = read(here/"certificate.csv")
    paths = list(map(Path, sys.argv[1:])) or [
        here.parent/"77-theory/profiles.csv", here.parent/"89-theory/certificates.csv"]
    grid = released(c, *paths)
    lower(c, False)
    lower(c, True)
    upper(c, grid)
    print(len(COUNTS), "allocations,", len(grid), "retentions,", len(STATES),
          "population states,", len(grid)*len(STATES), "paired deployments")
