"""Independent reconstruction from raw ordered signs. No solver import."""
import csv
import importlib.util
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREV = HERE.parent/"113-theory"
EARLY = HERE.parent/"101-theory"


def checked(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    return path


if not __debug__:
    raise RuntimeError("Enable assertions")
source = checked(PREV/"verify.py",
                 "467b3311ab36aa5b12c407d7dc80d45cbb359fca30d568c0de26cf40421822ea")
spec = importlib.util.spec_from_file_location("raw", source)
raw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(raw)
prev = raw.table(checked(PREV/"certificate.csv",
                         "5fdbb6108a4f26a53ee5cb7dbd8359f1d9d92b693282bf63f4cb0a37e03001d6"))
old = raw.table(checked(EARLY/"certificate.csv",
                        "d9bb638f6c30064c9b1d052802d2cc493c434e150e129f6a66b81c77df9812f3"))


def sign(pair):
    return raw.vote(pair[0])*raw.vote(pair[1])


def posterior(prior):
    # Condition on each ordered record before grouping.
    grouped = {}
    for pair in raw.historical(H, 0):
        joint = {r: v*raw.historical(H, r)[pair] for r, v in prior.items()}
        mass = sum(joint.values())
        mean = sum(r*p for r, p in joint.items())/mass
        t, weight = grouped.get(sign(pair), (mean, 0))
        assert t == mean
        grouped[sign(pair)] = (t, weight+mass)
    assert sum(v for t, v in grouped.values()) == 1
    return grouped


@cache
def classes(q, r):
    mass = {-1: 0, 0: 0, 1: 0}
    for pair, p in raw.historical(q, r).items():
        mass[sign(pair)] += p
    return mass



def intervals(path):
    with path.open() as f:
        rows = list(csv.reader(f))[1:]
    result = {name: (Q(lo), Q(hi)) for name, lo, hi in rows}
    assert len(rows) == len(result)
    assert all(0 <= hi-lo <= Q(2, 10**14) for lo, hi in result.values())
    return result


bounds = intervals(HERE/"certificate.csv")
advance = intervals(checked(HERE.parent/"125-theory/certificate.csv",
                            "d40d4a3e003acbb59ad7d75a3a19647cef6a4a58ee089ee4f25a8623d352ada1"))
seen = set()
H, F = Q(1, 2), Q(1, 100)
L, w, zp = (prev[k] for k in ("contact", "baseline_decline", "neutral_decline"))
assert L == old["lambda_prior"] and w == old["no_history_skip"]
P = (Q(39, 128), H, Q(25, 128))
groups = range(3)


def within(key, value):
    lo, hi = bounds[key]
    assert lo <= value <= hi, key
    seen.add(key)


def index(o):
    return abs(sum(map(raw.vote, o)))


def example():
    law = raw.current(H, 1)
    assert len(law) == 64
    like = sum(sum(v) for o, v in law.items() if raw.tied(o))
    a, b = map(sum, zip(*(v for o, v in law.items() if sum(map(raw.vote, o)) == 2)))
    one = sum(sum(v) for o, v in law.items() if index(o) == 1)
    assert (like, (a-b)/(a+b), one) == (P[2], Q(24, 25), P[1])
    print("Like votes, source mean on ++, exactly one zero", like, (a-b)/(a+b), one)
    assert [sum(index(o) == i for o in law) for i in groups] == [24, 32, 8]
    for o, cells in law.items():
        assert all(sum(raw.current(H, r)[o]) == sum(cells) for r in (0, H, L))


@cache
def decision(t, fixed, blind):
    # All current histories with the same index must have identical
    # conditional Bayes risk. Compare both singles and both inputs.
    risk = {}
    for o, (a, b) in raw.current(H, t).items():
        i = index(o)
        u = a/(a+b)
        x, y = raw.current(H, L if fixed else t)[o]
        fit = x/(x+y)
        single = min(raw.avg(u, *raw.loss(fit, (k,))) for k in (0, 1))
        one, both = raw.options(fit)
        assert single == raw.avg(u, *one)
        install = raw.avg(u, *both)
        if i == 2:
            assert (install > single) == (t > L)
            assert (install < single) == (t < L)
        else:
            assert install < single
        value = raw.avg(w if i == 2 else 0, single, install) if blind else min(single, install)
        assert risk.setdefault(i, value) == value
    return risk


def prior(v, mode="full"):
    mid = 4*(L-L*L-v)
    weights = {0: 1-L-mid/2, H: mid, 1: L-mid/2}
    assert min(weights.values()) >= 0
    assert sum(p*r for r, p in weights.items()) == L
    assert sum(p*(r-L)**2 for r, p in weights.items()) == v
    law = posterior(weights)
    ts = tuple(law[h][0] for h in (-1, 0, 1))
    assert ts[0] < ts[1] == L < ts[2]
    fixed, blind = mode == "fixed", mode == "blind"
    cost = decision(L, fixed, blind)
    net = [cost[i]-F-sum(p*decision(t, fixed, blind)[i] for t, p in law.values())
           for i in groups]
    assert net[0] == -F
    return (L, L, L) if fixed else ts, net, mid/(1-mid)


@cache
def branches(t, q, r):
    # Integrate exact losses by service source and raw probe history.
    masses, base, change = [0]*3, [0]*3, [0]*3
    for o, (a, b) in raw.current(H, t).items():
        i = index(o)
        one, both = raw.options(a/(a+b))
        for p, x, y in zip(raw.current(q, r)[o], one, both):
            masses[i] += p
            base[i] += p*y
            change[i] += p*(x-y)
    assert tuple(masses) == P
    return base, change


def cost(i, t, z, q, r):
    base, change = branches(t, q, r)
    return (base[i]+z*change[i])/P[i]


def baseline(i, q, r, t=L):
    return cost(i, t, w if i == 2 else 0, q, r)


@cache
def unaided(q, r):
    return sum(P[i]*baseline(i, q, r) for i in groups)


@cache
def gain(i, ts, z, q, r):
    paid = F
    for h, prob in classes(q, r).items():
        decline = z if h == 0 else int(h == 1)
        paid += prob*cost(i, ts[h+1], decline if i == 2 else 0, q, r)
    return baseline(i, q, r)-paid


def tilt(i, ts, z):
    return gain(i, ts, z, H, 1)-gain(i, ts, z, H, 0)


def neutral(ts):
    low = tilt(2, ts, 0)
    return -low/(tilt(2, ts, 1)-low)


def centered(i, ts, z):
    b = tilt(i, ts, z)
    M = -gain(i, ts, z, H, H)+b*(H-L)
    E = gain(i, ts, z, H, 0)+b*L
    assert min(M, E) > 0
    return M, E


def prices():
    within("contact", L)
    within("published_neutral", zp)
    U = L*(1-L)
    full, top, _ = prior(U)
    _, mid, _ = prior(U/2)
    quad = 2*(top[2]-2*mid[2]-F)/(U*U)
    linear = (top[2]+F)/U-quad*U
    one = (top[1]+F)/(U*U)
    same = (prior(U, "blind")[1][2]+F)/(U*U)
    assert 0 < same < one < quad
    for name, value in zip(("linear", "quadratic", "one_quadratic", "blind_like_quadratic"),
                           (linear, quad, one, same)):
        within(name, value)
    assert P[2]*linear == prev["gain_coefficient"]
    within("neutral_at_max", neutral(full))
    assert neutral(full) > 1
    # An advance purchase averages all conditional gains before thresholding.
    for endpoint, signum in zip(advance["root"], (-1, 1)):
        net = prior(endpoint)[1]
        assert signum*sum(P[i]*net[i] for i in groups) > 0
    assert advance["optimal_slope"][1] < bounds["fixed_slope"][0]
    assert bounds["blind_slope"][1] < advance["optimal_slope"][0]
    return linear, quad, one


def bracket(mode, i, linear, quad):
    left, right = bounds[mode+"_root"]
    assert prior(left, mode)[1][i] < 0 < prior(right, mode)[1][i]
    for _ in range(38):
        v = (left+right)/2
        if linear*v+quad*v*v < F:
            left = v
        else:
            right = v
    ts, net, dual = prior(left, mode)
    above = prior(right, mode)[1]
    assert max(net) == net[i] < 0 < above[i]
    assert all(above[j] < 0 for j in groups if j != i)
    within(mode+"_root", left)
    if i == 2:
        within("one_net_at_full", net[1])
        within("fit_minus", ts[0])
        within("fit_plus", ts[2])
    M, E = centered(i, ts, zp)
    assert 0 < dual-E/M < Q(1, 10**20)
    for key, value in (("slope", dual), ("slope", E/M), ("budget", M), ("gain", E)):
        within(mode+"_"+key, value)
    return ts, M, E

def deploy(grid, ts, z, M, E):
    assert 0 < z < 1 and tilt(2, ts, z) == 0
    for r in grid:
        informed = raw.informed(2, r)
        fair = unaided(H, r)
        for p, q in raw.STATES:
            x = r+(1-r)*(2*q-1)**2
            paid = gain(2, ts, z, q, r)
            assert paid == 4*(E+M)*(x-H)**2-M
            base = unaided(q, r)
            assert base <= fair and fair-informed <= old["no_history"]
            for eps in (Q(0), Q(1, 10**8), Q(1, 10**5), Q(1, 1000), P[2]*M):
                take = eps/(P[2]*M)
                assert 0 <= take <= 1 and P[2]*take*F <= eps
                bill = base-P[2]*take*paid
                assert bill <= fair+eps
                assert bill-informed <= old["no_history"]-eps*E/M
                if q == H:
                    assert (bill == fair+eps) == (r == H or eps == 0)
                    assert (bill-informed == old["no_history"]-eps*E/M) == (r in (0, 1))
                    if r == H and 0 < take < 1:
                        extra = take+Q(1, 10**8)
                        assert extra < 1 and base-P[2]*extra*paid > fair+eps


def refit(grid, mode, i, ts, M, E):
    # Recover the tilt and the response to refitting from actual costs.
    b = tilt(i, ts, zp)
    assert b < 0 if i == 2 else b > 0

    def slope(t):
        return baseline(i, H, 0, t)-baseline(i, H, 1, t)

    C = slope(1)-slope(H)
    assert C > 0 and slope(H)-slope(Q(1, 4)) == C/2
    penalty = b*b/(4*C)
    within(mode+"_penalty", penalty)
    for take in (Q(1, 10**8), Q(1, 1000), Q(1, 10), H):
        t = L-b*take/(2*C*(1-take))
        assert 0 < t < 1
        loss = penalty*take*take/(1-take)
        eps, reduction = P[i]*(take*M+loss), P[i]*(take*E-loss)
        assert 0 < reduction/eps < E/M
        if take == Q(1, 10**8):
            assert E/M-reduction/eps < Q(1, 10**9)
        for r in grid:
            for p, q in raw.STATES:
                x = r+(1-r)*(2*q-1)**2
                paid = gain(i, ts, zp, q, r)
                free = baseline(i, q, r)-baseline(i, q, r, t)
                net = raw.avg(take, paid, free)
                assert net == take*(4*(E+M)*(x-H)**2-M)-loss
                bill = unaided(q, r)-P[i]*net
                assert bill <= unaided(H, r)+eps
                assert bill-raw.informed(2, r) <= old["no_history"]-reduction


def verify():
    example()
    grid = {Q(0), Q(1, 4), Q(3, 4), Q(1)}
    for point in (L, H, prev["switch_two"]):
        grid.update(point+Q(j, 10**8) for j in (-1, 0, 1))
    raw.profiles(grid)
    assert raw.informed(2, L) == unaided(H, L)
    linear, quad, one = prices()
    vf = F/linear
    fixed, net, upper = prior(vf, "fixed")
    assert net == [-F, -F, 0]
    zf = neutral(fixed)
    Mf, Ef = centered(2, fixed, zf)
    assert Ef/Mf == upper
    for key, value in (("slope", upper), ("root", vf), ("neutral", zf), ("budget", P[2]*Mf)):
        within("fixed_"+key, value)
    ts, M, E = bracket("full", 2, linear, quad)
    blind, Mb, Eb = bracket("blind", 1, 0, one)
    z = neutral(ts)
    within("full_neutral", z)
    within("full_cap", P[2]*M)
    print("64 current pairs and 64 records. Three conditional classes. Advance root bracketed.")
    print("Primal and dual slopes within 1e-20, before the refit penalty. Exact for fixed fits.")
    deploy(grid, fixed, zf, Mf, Ef)
    deploy(grid, ts, z, M, E)
    print(len(grid), "rates x", len(raw.STATES), "populations. Five budgets each, full and fixed fits.")
    print("A conditional purchase increase of 1e-8 breaks protection at 1/2.")
    refit(grid, "full", 2, ts, M, E)
    refit(grid, "blind", 1, blind, Mb, Eb)
    assert seen == set(bounds)
    print("Both refit controls checked at four take-up levels.", len(seen), "intervals matched.")


if __name__ == "__main__":
    verify()
