"""Exact primal and dual checks from raw sign histories. No solver imports."""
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


def public_example():
    plus = [o for o in probes(2) if all(x != z and x == y for x, z, y in o)]
    for r, expected in [(0, Q(1456, 25)), (1, Q(3824, 125))]:
        law = joint(2, H, r)
        mass = sum(sum(law[o]) for o in plus)
        err = sum(p*64*raw(s, h)*(Q(3, 5)*h[0]-h[2])**2
                  for o in plus for s, p in zip(SIGNS, law[o]) for h in TRIPLES)
        assert mass == Q(25, 256) and err/mass == expected
        print("++", mass, "retention", r, "conditional squared loss", err/mass)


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


def best(u, mode):
    one, both, skip = options(u)
    a, b, c = (avg(u, v) for v in (one, both, skip))
    assert min(a, b, c) == min(a, b)
    return {"decline": a, "mandatory": b, "optional": min(b, c),
            "late": min(a, b)}[mode]


@cache
def bayes(k, r, mode):
    risk = sum(sum(pair)*best(fit(k, r)[o], mode)
               for o, pair in joint(k, H, r).items())
    if mode in ("mandatory", "optional"):
        assert risk < bayes(k, r, "decline")
    return risk


def rule(r, mode, w):
    costs = {}
    for o, u in fit(2, r).items():
        one, both, skip = options(u)
        # Only ++ and -- have two like disagreements.
        tied = all(x != z for x, z, y in o) and len({x*y for x, z, y in o}) == 1
        use = skip if mode == "optional" else one
        costs[o] = tuple(w*v+(1-w)*b for v, b in zip(use, both)) if tied else both
    return costs


def risk(costs, q, r):
    return sum(a*b for o, pair in joint(2, q, r).items()
               for a, b in zip(pair, costs[o]))


def known(r, mode):
    return bayes(2, r, mode)


def minimum_at_witness(mode, r):
    vals = [bayes(k, r, mode) for s, t, k in COUNTS]
    assert [d for d, loss in zip(COUNTS, vals) if loss == min(vals)] == [(0, 0, 2)]
    return min(vals)


def deterministic(l, upper):
    # At a displaced prior, refit optimally and allow all actions outside
    # the eight raw same-vote records. j counts those on which purchase is declined.
    baseline = known(0, "late")
    d = baseline-known(1, "late")
    floors = []
    for j in range(9):
        r = l + (1 if j <= 7 else -1)*Q(1, 1000)
        freedom = Q(0)
        cells = []
        for o, u in fit(2, r).items():
            m = sum(joint(2, H, r)[o])
            if abs(u-H) > Q(9, 20)*r:
                cells.append((m*best(u, "decline"), m*best(u, "mandatory")))
            else:
                freedom += m*best(u, "late")
        assert len(cells) == 8 and len(set(cells)) == 1
        single, both = cells[0]
        floors.append(freedom+j*single+(8-j)*both-baseline+d*r)
    floors.extend(bayes(k, l, "late")-baseline+d*l for k in (0, 1))
    assert min(floors) > upper+Q(1, 100000)
    print("Deterministic late excess over randomized optimum exceeds 0.00001")


def verify(row, points):
    mode, ref = row["menu"], row["reference"]
    d, l, h, wl, wh, lo, hi = map(Q, [row[k] for k in
        ("slope", "left", "right", "skip_left", "skip_right", "lower", "upper")])
    assert 0 < l <= h < 1 and h-l <= Q(1, 10**15)
    assert 0 <= wh <= wl <= 1 and 0 <= hi-lo <= Q(2, 10**15)
    b0 = known(0, ref)
    assert b0 == Q(41, 2) and d == b0-known(1, ref)
    floor = minimum_at_witness(mode, l)-b0+d*l
    assert lo <= floor <= hi
    for t, w in ((l, wl), (h, wh)):
        costs = rule(t, mode, w)
        ends = [risk(costs, H, r)-known(r, ref) for r in (0, 1)]
        assert ends[0] == ends[1]
        if mode != "mandatory":
            saving = [risk(rule(t, mode, prob), H, 0)-risk(rule(t, mode, prob), H, 1)
                      for prob in [0, 1]]
            assert saving[0] < d < saving[1]
            # The first crossing is bracketed, the other cells still buy.
            for o, u in fit(2, t).items():
                one, two, skip = options(u)
                alt = skip if mode == "optional" else one
                switch = (abs(u-H) > Q(9, 20)*t and t == h)
                assert (avg(u, two) > avg(u, alt)) == switch
                assert avg(u, two) != avg(u, alt)
        else:
            assert l == h and w == 0
    policy = rule(l, mode, wl)
    upper = risk(policy, H, 0)-b0
    assert floor <= upper <= hi
    for r in points:
        fair = risk(policy, H, r)
        assert fair-b0 == upper-d*r
        assert fair-known(r, ref) <= upper
        for p, q in STATES:
            deployed = risk(policy, q, r)
            assert deployed == fair-(1-r)*(2*q-1)**2*d and deployed <= fair
    print(mode, "vs", ref, row["lower"], row["upper"])
    if mode == "late":
        deterministic(l, hi)


def released(path, points):
    assert sha256(path.read_bytes()).hexdigest() == (
        "1ffa81dfec6103487a1fa07aa44c3b45d576513a4f74e588424af3e4c5405233")
    with path.open() as f:
        rows = list(csv.DictReader(f))
    for r in points:
        phase = sum(9*(1-r*m)**2 < charge
                    for charge in (Q(5, 2), 2) for m in (Q(3, 4), Q(24, 25)))
        for entry in rows:
            if int(entry["phase"]) != phase:
                continue
            k = int(entry["probes"])
            mode = entry["menu"] if entry["menu"] != "one" else "decline"
            a, b, c = [Q(entry[f"c{i}"]) for i in range(3)]
            assert bayes(k, r, mode) == a+b*r+c*r*r
    print("Matched released #81 coefficients for all menus and counts.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    public_example()
    assert len(COUNTS) == 22 and len(STATES) == 7
    assert best(Q(1), "late") == best(Q(0), "late") == 0
    for p, q in STATES:
        for s, t, k in COUNTS:
            assert sum(fresh(p, h) for h in TRIPLES)**s*sum(fresh(q, h) for h in TRIPLES)**t == 1
    with Path(__file__).with_name("certificates.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert [(row["menu"], row["reference"]) for row in rows] == [
        ("late", "late"), ("optional", "late"), ("mandatory", "late"),
        ("optional", "optional"), ("mandatory", "mandatory")]
    grid = {Q(i, 4) for i in range(5)}
    for row in rows[:2]:
        # The 3/4 magnitude switch is 32/25 times the 24/25 one.
        grid.update(Q(row[key])*ratio for key in ("left", "right")
                    for ratio in (1, Q(32, 25)))
    for row in rows:
        verify(row, sorted(grid))
    print(len(COUNTS), "designs,", len(STATES), "states,", len(grid),
          "retentions,", len(rows)*len(grid)*len(STATES), "deployment checks")
    if len(sys.argv) > 1:
        released(Path(sys.argv[1]), grid)
