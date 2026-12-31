"""Reconstruct from ordered signs, actual coupling witnesses and service losses."""
import csv
import importlib.util
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import product
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")
HERE = Path(__file__).resolve().parent
PREV = HERE.parent/"149-theory"
source = PREV/"verify.py"
assert sha256(source.read_bytes()).hexdigest() == (
    "7bb05fd3c94a71fa4d0636af525d89db58636844d94e452dbbd1ef314b251d0f")
assert sha256((PREV/"certificate.csv").read_bytes()).hexdigest() == (
    "7cd5d02dd7403b659da6ccede380b0626f54b434f3fa4d1c646bb81486bf5b20")
spec = importlib.util.spec_from_file_location("released", source)
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
prev, raw = old.prev, old.raw
H, L, P, fee, w, zp = old.H, old.L, old.P, old.fee, old.w, old.zp
close = old.close
K = Q(9, 16)
VOTES = (1, -1, 0)
CELLS = tuple(product(VOTES, repeat=2))
# Signed changes (plus mass, minus mass) per unit of targeted budget.
MOVES = ((1, -1), (-1, 1), (H, 0), (0, H), (-H, 0), (0, -H))


def data():
    rows, cut, types = defaultdict(dict), {}, {}
    with (HERE/"certificate.csv").open() as f:
        for model, mode, when, e, kind, key, a, b in list(csv.reader(f))[1:]:
            lo, hi = Q(a), Q(b)
            assert 0 <= hi-lo <= Q(2, 10**17)
            pair = model, mode, when == "advance"
            if not e:
                assert key == "fraction" and pair not in cut
                cut[pair] = lo, hi
                continue
            group = (*pair, Q(e))
            assert types.setdefault(group, kind) == kind and key not in rows[group]
            rows[group][key] = (lo+hi)/2
    assert len(rows) == 72 and len(cut) == 12
    return rows, cut, types


def margins(law):
    assert min(law.values()) >= 0 and sum(law.values()) == 1
    return tuple(tuple(sum(p for pair, p in law.items() if pair[i] == u)
                       for u in VOTES) for i in (0, 1))


@cache
def clean(q, r):
    law = dict.fromkeys(CELLS, 0)
    for (u, v), p in raw.historical(q, r).items():
        law[raw.vote(u), raw.vote(v)] += p
    a, b = margins(law)
    assert a == b and a[-1] == H
    return law


def changed(P, R):
    return sum(max(0, P[k]-R[k]) for k in P)


def mixture_cost(P, R):
    return max(1-R[k]/P[k] for k in P if P[k])


def shift(P, a, b):
    # Lift a product-mass change to an actual fair three-by-three table.
    diff = {(1, 1): a/2, (-1, -1): a/2, (-1, 1): b/2, (1, -1): b/2,
            (0, 0): a+b}
    R = {k: P[k]+diff.get(k, -(a+b)/2) for k in P}
    assert margins(R) == margins(P)
    return R


def mix(P, eta, i):
    # Three extremal replacement laws at fair q.
    if i:
        R = {(u, v): (H if u == v == 0 else H/2 if u*v == i else 0) for u, v in P}
    else:
        R = {(u, v): H/2 if (u == 0) != (v == 0) else 0 for u, v in P}
    assert margins(R) == margins(P)
    return {k: raw.avg(eta, R[k], P[k]) for k in P}


def laws(model, eta, r):
    P = clean(H, r)
    if model == "target":
        out = [shift(P, a*eta, b*eta) for a, b in MOVES]
        assert all(changed(P, R) == eta for R in out)
    else:
        out = [mix(P, eta, i) for i in VOTES]
        assert all(mixture_cost(P, R) <= eta for R in out)
    return out


def example():
    P = clean(H, 0)
    R = dict(zip(CELLS, (Q(t, 16) for t in (0, 2, 2, 2, 0, 2, 2, 2, 4))))
    assert margins(P) == margins(R) == ((H/2, H/2, H),)*2
    assert (changed(P, R), mixture_cost(P, R)) == (Q(1, 8), 1)
    print("Public example: marginals (1/4,1/4,1/2), coupling 1/8, independent mixture 1.")


def histories(model, eta, law):
    # Conditional means computed for each delivered cell separately.
    out = {}
    items = [(r, p, laws(model, eta, r)[int(h < r)]) for r, h, p in law]
    for cell in CELLS:
        mass = sum(p*R[cell] for r, p, R in items)
        mean = sum(p*r*R[cell] for r, p, R in items)/mass
        key = cell[0]*cell[1]
        t, accum = out.get(key, (mean, 0))
        assert t == mean
        out[key] = mean, mass+accum
    assert sum(p for t, p in out.values()) == 1
    return out


def price(model, mode, early, eta, law, row=None):
    hist = histories(model, eta, law)
    same, fixed = mode == "same", mode == "frozen"
    cost = prev.decision(L, fixed, same)
    paid = {i: prev.decision(t, fixed, same) for i, (t, p) in hist.items()}
    net = [cost[j]-fee-sum(p*paid[i][j] for i, (t, p) in hist.items()) for j in range(3)]
    assert net[0] == -fee
    if row:
        for key, sign in (("low_fit", -1), ("high_fit", 1)):
            close(row[key], L if fixed else hist[sign][0])
        if not early:
            assert max(net) == net[1 if same else 2] and min(net[1:]) < 0
    return sum(p*y for p, y in zip(P, net)) if early else max(net)


def effective(model, eta):
    return 8*eta/K if model == "target" else 2*eta/(K*(1-eta))


def audit_cutoffs(cut):
    for (model, mode, early), bounds in cut.items():
        for sign, eta in zip((1, -1), bounds):
            d = effective(model, eta)
            assert 0 < d < H
            value = price(model, mode, early, eta, [(0, d, 1-L), (1, 1-d, L)])
            assert sign*value > 0
        # At full replacement use an independent pair for both states.
        for r in (0, 1):
            assert margins(clean(H, r)) == margins(clean(H, 0))
            assert mixture_cost(clean(H, r), clean(H, 0)) <= 1
    print("All twelve cutoffs bracketed by opposite raw price signs.")


def check_prior(model, mode, early, eta, kind, row):
    d = effective(model, eta)
    close(row["effective"], d)
    law = old.prior(d, kind, row)
    close(price(model, mode, early, eta, law, row), 0)
    return law

def actions(mode, early, row, q):
    weight, mass = old.weights(mode, early)
    ts = (row["low_fit"], L, row["high_fit"])
    def by_rate(r):
        base = old.service(weight, L, w, q, r)
        return {i: base-fee-old.service(weight, t, w if mode == "same" else z, q, r)
                for i, t, z in zip((-1, 0, 1), ts, (0, zp, 1))}
    return by_rate(0), by_rate(1)


def at(ends, x):
    return {i: raw.avg(x, ends[1][i], ends[0][i]) for i in VOTES}


def payoff(law, score):
    return sum(p*score[u*v] for (u, v), p in law.items())


def challenge():
    # Fixed-fit selective policy. Equalize the endpoints on the clean law.
    def gain(z, r, law):
        weight = (0, 0, 1)
        base = old.service(weight, L, w, H, r)
        return payoff(law, {i: base-fee-old.service(weight, L, Lz, H, r)
                            for i, Lz in zip(VOTES, (1, 0, z))})

    def difference(z):
        return gain(z, 1, clean(H, 1))-gain(z, 0, clean(H, 0))
    z = difference(0)/(difference(0)-difference(1))
    assert 0 < z < 1 and difference(z) == 0
    P0 = clean(H, H)
    baseline = gain(z, H, P0)
    lo, hi = prev.bounds["fixed_budget"]
    assert lo <= -baseline*P[2] <= hi
    assert gain(z, 1, clean(H, 1)) > 0
    for model in ("target", "mixture"):
        R = laws(model, Q(1, 64), H)[1]
        assert margins(R) == margins(P0)
        assert gain(z, H, R) < baseline < 0
        prob = lambda A: sum(p*(z if u*v == 0 else int(u*v == 1)) for (u, v), p in A.items())
        assert prob(R) < prob(P0)
        # Two conditional experiments have the same pooled joint table
        # but opposite posterior preferences after ++.
        eta = Q(1, 64)
        lo, hi = L-eta, L+eta
        tables = [laws(model, eta, r) for r in (lo, hi)]
        first = (tables[0][1], tables[1][0])
        second = (tables[0][0], tables[1][1])
        for cell in CELLS:
            assert sum(A[cell] for A in first) == sum(A[cell] for A in second)
        assert first[0][1, 1] < first[1][1, 1] and second[0][1, 1] > second[1][1, 1]
    print("Same marginals, different bills. Same pooled pair law, opposite actions after ++.")


def polynomials(model, eta, ends, row):
    # Reconstruct a gain quadratic for each extreme coupling separately.
    vals = [[payoff(R, at(ends, r)) for R in laws(model, eta, r)] for r in (0, H, 1)]
    curves = []
    for c, m, e in zip(*vals):
        a = 2*(c+e-2*m)
        assert a > 0
        curves.append((a, e-c-a, c))
    X = row["contact"]
    B, linear, _ = curves[1]
    b = -linear-2*B*X
    close(B, row["B"])
    close(b, row["tilt"])
    ds = [y[1]-y[-1] for y in ends]
    pivot = -ds[0]/(ds[1]-ds[0])
    g = at(ends, pivot)
    assert g[1] == g[-1]
    close(pivot, row["pivot"])
    close((g[0]-g[1])/(ds[1]-ds[0]), row["neutral_drop"])
    if model == "target" and eta and row["neutral_drop"] > Q(1, 10**10):
        # At the pivot an adversary can lower the gain by moving zeros.
        values = [payoff(R, g) for R in laws(model, eta, pivot)]
        assert min(values) < values[0] == values[1]
    minima = []
    E = 1
    for a, lin, c in curves:
        assert a == B
        vertex = max(0, min(1, -(lin+b)/(2*a)))
        minima.append((a*vertex**2+lin*vertex+c+b*(vertex-L), vertex))
        E = min(E, c-b*L, a+lin+c+b*(1-L))
    low, r = min(minima)
    M = -low
    assert M > 0 and E > 0
    close(E, row["gain"])
    close(M, row["budget"])
    close(E/M, row["slope"])
    return b, E, M, r, curves


def deploy(model, mode, early, eta, row, grid):
    weight, mass = old.weights(mode, early)
    ends = actions(mode, early, row, H)
    b, E, M, worst, curves = polynomials(model, eta, ends, row)
    if eta == Q(1, 64):
        assert b != 0
    take = Q(1, 1000)
    controls = [False, True] if mode == "full" else [mode == "same"]
    fixes = [old.unpaid(weight, b, take, refit) for refit in controls]
    for t, z, penalty in fixes:
        assert take*E > penalty
    # Check actual current and unpaid responses at all population settings.
    # They are affine in current r. The historical clean law is affine too.
    for p, q in raw.STATES:
        costs = actions(mode, early, row, q)
        for r in (0, 1):
            x = old.mapped(q, r)
            assert costs[r] == at(ends, x)
            assert prev.classes(q, r) == at((prev.classes(H, 0), prev.classes(H, 1)), x)
            for t, z, penalty in fixes:
                diff = old.service(weight, L, w, q, r)-old.service(weight, t, z, q, r)
                assert (1-take)*diff == take*b*(x-L)-penalty
    for r in grid | {worst, row["pivot"]}:
        assert 0 <= r <= 1
        informed = raw.informed(2, r)
        fair = old.base(H, r)
        assert fair-informed <= old.regret
        for p, q in raw.STATES:
            x = old.mapped(q, r)
            # The fair projected vertices give outer bounds at nonfair q.
            paid = min(a*x*x+lin*x+c for a, lin, c in curves)+b*(x-L)
            if q == H and (r == worst or r in (0, 1)):
                actual = min(payoff(R, at(ends, r)) for R in laws(model, eta, r))
                assert actual+b*(r-L) == paid
                if r == worst:
                    assert paid == -M and -(take+Q(1, 10**8))*paid > take*M
            base = old.base(q, r)
            assert base <= fair
            for t, z, penalty in fixes:
                bill = base-mass*(take*paid-penalty)
                assert bill <= fair+mass*(take*M+penalty)
                assert bill-informed <= old.regret-mass*(take*E-penalty)


def verify():
    example()
    rows, cut, types = data()
    audit_cutoffs(cut)
    failed = price("mixture", "full", False, Q("0.06169084128517305"),
                   [(0, 1, 1-L), (1, 0, L)])
    assert failed > Q(86, 1000)
    print("Superseded mixture cutoff fails", failed.bounds(17))
    challenge()
    grid = {Q(0), H, Q(1)}
    for v in (L, prev.prev["switch_two"]):
        grid.update(v+Q(j, 10**8) for j in (-1, 0, 1))
    raw.profiles(grid)
    assert old.base(H, L) == raw.informed(2, L)
    assert all(old.base(H, r)-raw.informed(2, r) == old.regret for r in (0, 1))
    shared = old.data()[0]
    for group, row in rows.items():
        model, mode, early, eta = group
        if types[group] == "off":
            assert eta > cut[model, mode, early][1] and row == {"slope": 0}
            continue
        assert eta < cut[model, mode, early][0]
        if not eta:
            assert row["slope"] == shared[mode, early, 0]["slope"]
            old.comparator(mode, early, row["slope"])
        law = check_prior(*group, types[group], row)
        points = set(grid)
        for r, h, p in law:
            if r not in (0, 1):
                points.update(r+Q(j, 10**8) for j in (-1, 0, 1))
        deploy(*group, row, points)
    print("72 cases", sorted(Counter(types.values()).items()), "shared-rate slopes matched.")
    print("All active policy slopes before any refit penalty reconstructed within 1e-12.")
    print("Eight population settings. Vertices, switches and contact neighbors checked.")
    print("Zero allowance passes unaided. Extra corrected take-up 1e-8 breaks a tight budget.")


if __name__ == "__main__":
    verify()
