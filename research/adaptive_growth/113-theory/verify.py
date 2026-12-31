"""Exact checks from ordered observations. No solver or policy imports."""
import csv
import sys
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import product
from math import isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/"101-theory"
assert sha256((OLD/"field.py").read_bytes()).hexdigest() == (
    "fc841e25c513a7fbe3fc096bb0d33908d30449ed69b1cb093ea59383016862c0")
sys.path.insert(0, str(OLD))
from field import Root

H = Q(1, 2)
SIGNS = (1, -1)
OBS = tuple(product(SIGNS, repeat=3))
COUNTS = [(s, t, k) for s in range(9) for t in range(3) for k in range(3)
          if s+4*t+4*k <= 8]
STATES = [(p, q) for p in (Q(5, 8), Q(7, 8))
          for a, b in [(p-Q(1, 4), min(1, p+Q(1, 4)))]
          for q in (a, (a+b)/2, b)]+[(Q(5, 8), H), (Q(5, 8), Q(3, 4))]


def table(path):
    den = 10**60
    j = isqrt(10*den*den)
    out = {}
    with path.open() as f:
        for name, a, b, lo, hi in list(csv.reader(f))[1:]:
            assert name not in out and Q(hi)-Q(lo) <= Q(1, 10**15)
            for k in (j, j+1):
                assert Q(lo) <= Q(a)+Q(b)*Q(k, den) <= Q(hi)
            out[name] = Root(Q(a), Q(b))
    return out


def vote(o):
    x, z, y = o
    return x*y if x != z else 0


def tied(o):
    return vote(o[0])*vote(o[1]) == 1


def prob(s, o):
    return Q(7 if o[2] == o[0 if s == 1 else 1] else 1, 32)


def avg(u, a, b):
    return u*a+(1-u)*b


def fresh(u, o):
    return avg(u, prob(1, o), prob(-1, o))


@cache
def latent(q, r):
    # Explicitly sum the keep and redraw mechanisms.
    law = {}
    for c, s in product(SIGNS, repeat=2):
        p = q if c == 1 else 1-q
        t = q if s == 1 else 1-q
        law[c, s] = p*((r if c == s else 0)+(1-r)*t)
    assert sum(law.values()) == 1
    return law


@cache
def historical(q, r):
    law = {(i, j): sum(p*prob(c, i)*prob(s, j) for (c, s), p in latent(q, r).items())
           for i, j in product(OBS, repeat=2)}
    assert sum(law.values()) == 1 and min(law.values()) > 0
    if r == 0:
        assert all(w == fresh(q, i)*fresh(q, j) for (i, j), w in law.items())
    return law


@cache
def current(q, r, k=2):
    law = {}
    for o in product(OBS, repeat=k):
        cells = []
        for s in SIGNS:
            mass = 0
            for c in SIGNS:
                term = latent(q, r)[c, s]
                for v in o:
                    term *= prob(c, v)
                mass += term
            cells.append(mass)
        law[o] = tuple(cells)
    assert sum(map(sum, law.values())) == 1
    assert len(law) == 8**k and min(map(sum, law.values())) > 0
    return law


@cache
def loss(u, reads):
    # Conditional least squares by each observed sign pattern. Return
    # actual losses given S, above the oracle, before read charges.
    groups = {o: tuple(o[i] for i in reads) for o in OBS}
    fitted = {}
    for g in set(groups.values()):
        subset = [o for o in OBS if groups[o] == g]
        fitted[g] = (sum(fresh(u, o)*o[2] for o in subset)
                     / sum(fresh(u, o) for o in subset))
    costs = []
    for s in SIGNS:
        terms = {o: 64*prob(s, o)*(o[2]-fitted[groups[o]])**2 for o in OBS}
        for i in reads:
            assert sum(v for o, v in terms.items() if o[i] == 1)*2 == sum(terms.values())
        costs.append(sum(terms.values())-28)
    return tuple(costs)


@cache
def options(u):
    single = [loss(u, (i,)) for i in (0, 1)]
    one = min(single, key=lambda pair: avg(u, *pair))
    both = tuple(v+H+64*Q(1, 32) for v in loss(u, (0, 1)))
    # Installing then skipping adds the fixed charge to the best single.
    skip = tuple(v+H for v in one)
    assert avg(u, *skip) > avg(u, *one)
    return one, both


def check_example(L):
    u = (1+Q(24, 25)*L)/2
    one, both = options(u)
    by_source = [b-a for a, b in zip(one, both)]
    def diff(r):
        return avg((1+Q(24, 25)*r)/2, *by_source)
    assert diff(0) == Root(5, -3)
    assert diff(L) == 0 and diff(1)-diff(0) == Root(0, Q(72, 25))
    print("Conditional B minus A has slope 72 sqrt(10)/25 and zero at contact.")


@cache
def informed(k, r):
    total = 0
    for a, b in current(H, r, k).values():
        u = a/(a+b)
        total += (a+b)*min(avg(u, *pair) for pair in options(u))
    return total


def contact(c):
    L = c["contact"]
    assert 0 < L < c["switch_two"] == L*Q(32, 25) < 1
    assert min(avg(Q(1), *v) for v in options(Q(1))) == 0
    for p, q in STATES:
        for s, t, k in COUNTS:
            assert sum(fresh(p, o) for o in OBS)**s*sum(fresh(q, o) for o in OBS)**t == 1
    # At the fair contact all auxiliary audit and historical likelihoods
    # cancel in the current posterior. Integrate their unit masses.
    risks = {d: informed(d[2], L) for d in COUNTS}
    assert len(risks) == 22 and [d for d in risks if risks[d] == min(risks.values())] == [(0, 0, 2)]
    assert len({informed(k, 0) for k in range(3)}) == 1
    cells = []
    for o, (a, b) in current(H, L).items():
        u = a/(a+b)
        one, both = options(u)
        gap = avg(u, *both)-avg(u, *one)
        assert (gap == 0) if tied(o) else (gap < 0)
        if tied(o):
            assert u != H
            gains = tuple(sum(t*(y-x) for t, x, y in zip(current(H, r)[o], one, both))
                          for r in (0, 1))
            cells.append(gains)
    assert len(cells) == 8 and len(set(cells)) == 1
    left, right = (8*v for v in cells[0])
    assert right-left == c["tie_slope"] and avg(L, right, left) == 0
    print(len(risks), "counts, only (0, 0, 2) at contact,",
          len(cells), "tied probe histories with identical endpoint contrasts")


def coin(pair, z):
    h = vote(pair[0])*vote(pair[1])
    return z if h == 0 else int(h == 1)


def extremal_test(c):
    # Total positive mass of the signed difference on full raw histories.
    law0, law1 = (historical(H, r) for r in (0, 1))
    z, L = c["neutral_decline"], c["contact"]
    slope = level = 0
    for pair, p in law0.items():
        delta = law1[pair]-p
        a = coin(pair, z)
        assert 0 <= a <= 1 and a*delta == max(0, delta)
        level += a*(p+L*delta)
        slope += max(0, delta)
    assert level == c["baseline_decline"] and slope == c["max_test_slope"]
    assert c["rational_required_slope"] == level.b/L.b > slope
    assert c["gain_coefficient"] == slope*c["tie_slope"]
    print(len(law0), "raw pairs, sharp slope", slope, "and exact size matched")


@cache
def branch(r_fit, q, r):
    # Always install, plus the change when declining on each orientation
    # of the two like-vote cells. No moment or drift formula used.
    base = 0
    changes = {1: 0, -1: 0}
    for o, (a, b) in current(H, r_fit).items():
        one, both = options(a/(a+b))
        for p, x, y in zip(current(q, r)[o], one, both):
            base += p*y
            if tied(o):
                changes[vote(o[0])] += p*(x-y)
    return base, changes


def costs(q, r, c, old):
    L, z = c["contact"], c["neutral_decline"]
    base, changes = branch(L, q, r)
    unaided = base+c["baseline_decline"]*sum(changes.values())
    safe = perturbed = asymmetric = unrestricted = 0
    for pair, weight in historical(q, r).items():
        h = vote(pair[0])*vote(pair[1])
        a = coin(pair, z)
        safe += weight*(base+a*sum(changes.values()))
        perturbed += weight*(base+coin(pair, z+Q(1, 100))*sum(changes.values()))
        adjust = 0
        for sign, v in changes.items():
            d = a if h else a-sign*vote(pair[0])*Q(1, 100)
            assert 0 <= d <= 1
            adjust += d*v
        asymmetric += weight*(base+adjust)
        working = [old["minus"], L, old["plus"]][h+1]
        b, w = branch(working, q, r)
        unrestricted += weight*(b+coin(pair, old["linked_neutral_skip"])*sum(w.values()))
    return unaided, safe, perturbed, asymmetric, unrestricted


def grid(c):
    rs = {Q(i, 4) for i in range(5)}
    for name in ("contact", "switch_two"):
        rs.update(c[name]+Q(i, 10**8) for i in (-1, 0, 1))
    for p, q in STATES:
        y = (2*q-1)**2
        if y <= c["contact"]:
            rs.add((c["contact"]-y)/(1-y))
    rs.update((c["perturbed_retention"], c["witness_retention"]))
    return sorted(rs)


def profiles(points):
    path = HERE.parent/"77-theory/profiles.csv"
    assert sha256(path.read_bytes()).hexdigest() == (
        "1ffa81dfec6103487a1fa07aa44c3b45d576513a4f74e588424af3e4c5405233")
    with path.open() as f:
        rows = [row for row in csv.DictReader(f) if row["menu"] == "late"]
    for r in points:
        phase = sum(9*(1-r*m)**2 < fee for m in (Q(24, 25), Q(3, 4))
                    for fee in (2, Q(5, 2)))
        block = [row for row in rows if int(row["phase"]) == phase]
        assert [int(row["probes"]) for row in block] == [0, 1, 2]
        for k, row in enumerate(block):
            a, b, d = (Q(row[f"c{i}"]) for i in range(3))
            assert informed(k, r) == a+b*r+d*r*r
    print("Matched the #81 informed late profiles.")


def deployments(points, c, old):
    L, G = c["contact"], c["gain_coefficient"]
    D = informed(2, 0)-informed(2, 1)
    for k, key in zip(("contact", "baseline_decline", "baseline"),
                      ("lambda_prior", "no_history_skip", "no_history")):
        assert c[k] == old[key]
    assert c["protected"] == c["baseline"]-c["gain_zero"]
    for r in points:
        ref = informed(2, r)
        fair = informed(2, 0)+c["baseline"]-D*r
        for p, q in STATES:
            unaided, safe, bad, full, free = costs(q, r, c, old)
            half = (safe+full)/2
            threshold = safe+100*c["asymmetric_cutoff"]*(full-safe)
            y = (2*q-1)**2
            x = r+(1-r)*y
            assert unaided == fair-D*(x-r)
            assert unaided-safe == G*(x-L)**2 >= 0
            assert full-safe == c["penalty_coefficient"]*y
            assert max(full, half, threshold, safe) <= fair
            assert max(half, threshold, safe)-ref <= c["protected"]
            assert full-ref <= c["protected"]+c["full_penalty_excess"]
            assert free-ref <= old["linked"]
            if q == H:
                assert safe == fair-G*(r-L)**2
                if r in (0, H, 1):
                    key = {0: "gain_zero", H: "gain_half", 1: "gain_one"}[r]
                    assert unaided-safe == c[key]
                if r in (0, 1):
                    assert free-ref == old["linked"] and unaided-ref == c["baseline"]
                if r == L:
                    assert safe == bad == unaided == ref
                if r == H:
                    assert unaided-free == old["midpoint_gain"] < 0
                if r == c["perturbed_retention"]:
                    assert bad-fair == c["perturbed_harm"] > 0
                if r == 0:
                    assert safe-ref == c["protected"]
            if q == Q(3, 4) and r == c["witness_retention"]:
                assert safe == unaided and full-unaided == c["witness_harm"] > 0
                assert half-unaided == c["optimal_witness_harm"] > 0
            if q == r == 1:
                assert threshold-ref == c["protected"]
                assert full-threshold == c["full_penalty_excess"] > 0
    print("Matched #107 unaided coefficients, unrestricted endpoints and adverse midpoint.")
    print(len(points), "retentions,", len(STATES), "populations,",
          len(points)*len(STATES), "paired deployments")
    for name in ("protected", "gain_zero", "gain_one", "gain_half", "perturbed_harm",
                 "optimal_witness_harm", "full_penalty_excess"):
        print(name, *c[name].bounds())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    assert sha256((OLD/"certificate.csv").read_bytes()).hexdigest() == (
        "d9bb638f6c30064c9b1d052802d2cc493c434e150e129f6a66b81c77df9812f3")
    c = table(HERE/"certificate.csv")
    assert len(c) == 21
    check_example(c["contact"])
    contact(c)
    extremal_test(c)
    points = grid(c)
    profiles(points)
    deployments(points, c, table(OLD/"certificate.csv"))
