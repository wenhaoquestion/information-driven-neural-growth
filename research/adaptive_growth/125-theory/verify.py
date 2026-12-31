"""Reconstruct the primal and dual numerically with exact raw sign sums.

Uses released likelihood and conditional-risk primitives. No solve.py imports.
"""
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
with (HERE/"certificate.csv").open() as f:
    bounds = {name: (Q(lo), Q(hi)) for name, lo, hi in list(csv.reader(f))[1:]}
assert len(bounds) == 25 and all(0 <= hi-lo <= Q(2, 10**14) for lo, hi in bounds.values())
H, F = Q(1, 2), Q(1, 100)
L, w, z_old = (prev[k] for k in ("contact", "baseline_decline", "neutral_decline"))
assert L == old["lambda_prior"] and w == old["no_history_skip"]


def within(key, value):
    lo, hi = bounds[key]
    assert lo <= value <= hi, key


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
def bayes(k, mean, fixed):
    risk = 0
    for o, (p, b) in raw.current(H, mean, k).items():
        u = p/(p+b)
        x, y = raw.current(H, L if fixed else mean, k)[o]
        fit = x/(x+y)
        one, both = raw.options(fit)
        singles = [raw.avg(u, *raw.loss(fit, (i,))) for i in (0, 1)]
        assert min(singles) == raw.avg(u, *one)
        # Installed policies skipping some or all second reads cannot
        # improve on the best late decision. The sign-conditioned risks
        # are checked equal in raw.loss.
        gap = raw.avg(u, *both)-min(singles)
        if k == 2 and raw.tied(o):
            assert (gap < 0) == (mean < L) and (gap > 0) == (mean > L)
        else:
            assert gap < 0
        risk += (p+b)*(min(singles)+min(0, gap))
    return risk


def design(mean, fixed):
    risks = [bayes(k, mean, fixed) for s, t, k in raw.COUNTS]
    assert len(risks) == 22
    assert [d for d, v in zip(raw.COUNTS, risks) if v == min(risks)] == [(0, 0, 2)]
    return min(risks)


def dual(v, fixed=False):
    # Solve for masses by the two moment equations on {0, 1/2, 1}.
    mid = 4*(L-L*L-v)
    prior = {0: 1-L-mid/2, H: mid, 1: L-mid/2}
    assert min(prior.values()) >= 0
    assert sum(p*r for r, p in prior.items()) == L
    assert sum(p*(r-L)**2 for r, p in prior.items()) == v
    grouped = posterior(prior)
    ts = tuple(t for t, weight in (grouped[h] for h in (-1, 0, 1)))
    assert ts[0] < ts[1] == L < ts[2]
    if fixed:
        ts = (L, L, L)
    net = design(L, fixed)-F-sum(p*design(t, fixed) for t, p in grouped.values())
    return ts, net, mid/(1-mid)


def single(t, q, r):
    cost, change = raw.branch(t, q, r)
    return cost+w*sum(change.values())


@cache
def classes(q, r):
    mass = {-1: 0, 0: 0, 1: 0}
    for pair, p in raw.historical(q, r).items():
        mass[sign(pair)] += p
    return mass


def paid(ts, z, q, r):
    cost = F
    for h, prob in classes(q, r).items():
        base, change = raw.branch(ts[h+1], q, r)
        cost += prob*(base+(z if h == 0 else int(h == 1))*sum(change.values()))
    return cost


def gain(ts, z, q, r):
    return single(L, q, r)-paid(ts, z, q, r)


def equalize(ts):
    def diff(z):
        return gain(ts, z, H, 1)-gain(ts, z, H, 0)
    z = -diff(0)/(diff(1)-diff(0))
    assert 0 < z < 1 and diff(z) == 0
    budget = -gain(ts, z, H, H)
    reduction = gain(ts, z, H, 0)
    assert min(budget, reduction) > 0
    return z, budget, reduction


def deploy(ts, z, budget, reduction, grid, label):
    # Interpolate the quadratic from three raw costs and check the
    # full set of population and retention probes, fees included.
    for r in grid:
        informed = raw.informed(2, r)
        fair = single(L, H, r)
        assert fair-informed <= prev["baseline"]
        for p, q in raw.STATES:
            x = r+(1-r)*(2*q-1)**2
            billed = paid(ts, z, q, r)
            saving = single(L, q, r)-billed
            assert saving == 4*(reduction+budget)*(x-H)**2-budget
            assert billed <= fair+budget
            assert billed-informed <= prev["baseline"]-reduction
    print(label, "budget", budget.bounds(10), "reduction", reduction.bounds(10))


def refit_control(ts, z, budget, reduction, grid):
    # Infer unpaid fit sensitivity and paid slope error from actual losses.
    def slope(t):
        return single(t, H, 0)-single(t, H, 1)
    # Use two positive fits. At zero the single tie would always select X
    # in raw.options, changing the single choice on negative orientations.
    C = slope(1)-slope(H)
    assert slope(H)-slope(Q(1, 4)) == C/2
    b = gain(ts, z_old, H, 1)-gain(ts, z_old, H, 0)
    K = b*b/(4*C)
    assert K > 0
    for take in (Q(1, 10000), Q(1, 10), H):
        fit = L-b*take/(2*C*(1-take))
        assert 0 < fit < 1
        penalty = K*take*take/(1-take)
        for r in grid:
            for p, q in raw.STATES:
                actual = raw.avg(take, paid(ts, z_old, q, r), single(fit, q, r))
                target = raw.avg(take, paid(ts, z, q, r), single(L, q, r))
                assert actual-target == penalty
        assert (take*reduction-penalty)/(take*budget+penalty) > bounds["fixed_slope"][1]
    return K


def verify():
    t, p = posterior({0: Q(1, 8), H: Q(3, 4), 1: Q(1, 8)})[1]
    assert (p, t, t-H) == (Q(41, 256), Q(173, 328), Q(9, 328))
    print("Public like-vote example", p, t, t-H)
    grid = {Q(i, 4) for i in range(5)}
    for x in (L, prev["switch_two"]):
        grid.update(x+Q(j, 10**8) for j in (-1, 0, 1))
    raw.profiles(grid)
    assert raw.informed(2, L) == single(L, H, L)
    assert all(single(L, H, r)-raw.informed(2, r) == old["no_history"] for r in (0, 1))
    fixed = (L, L, L)
    assert gain(fixed, z_old, H, L) == -F
    within("mixture_slope", gain(fixed, z_old, H, 0)/F)
    within("contact", L)
    maximum = L*(1-L)
    within("prior_variance_max", maximum)
    # Recover the paid Bayes surplus coefficients using two positive variances.
    full, top, _ = dual(maximum)
    half, mid, _ = dual(maximum/2)
    quadratic = 2*(top-2*mid-F)/(maximum*maximum)
    linear = (top+F)/maximum-quadratic*maximum
    within("linear", linear)
    within("quadratic", quadratic)
    assert linear == prev["gain_coefficient"]
    assert top == old["linked_fee"]-F
    vf = F/linear
    within("fixed_variance", vf)
    test, net, slope = dual(vf, True)
    assert net == 0 and test == fixed
    zf, bf, rf = equalize(test)
    assert rf/bf == slope
    assert dual(maximum, True)[1] == rf
    for key, val in zip(("fixed_slope", "neutral_zero", "fixed_budget", "fixed_plateau"),
                        (slope, zf, bf, rf)):
        within(key, val)
    zmax, bmax, rmax = equalize(full)
    assert zmax == old["linked_neutral_skip"] and rmax == top
    assert bmax == F-old["midpoint_gain"]
    for key, val in zip(("neutral_max", "saturation_budget", "plateau"), (zmax, bmax, rmax)):
        within(key, val)
    zh, bh, rh = equalize(half)
    within("bernstein_middle", 2*zh-(zf+zmax)/2)
    assert rh == mid+(1-4*(maximum/2+(H-L)**2))*(rh+bh)
    # Bracket the irrational first variance by the sign of the raw Bayes gain.
    # Tighten to 24 decimals independently by rational bisection.
    lo, hi = bounds["root"]
    assert dual(lo)[1] < 0 < dual(hi)[1]
    for _ in range(36):
        v = (lo+hi)/2
        if linear*v+quadratic*v*v < F:
            lo = v
        else:
            hi = v
    ts, below, upper = dual(lo)
    assert below < 0 < dual(hi)[1]
    z, budget, reduction = equalize(ts)
    assert 0 < upper-reduction/budget < Q(1, 10**20)
    for key, val in zip(("optimal_slope", "optimal_slope", "first_budget", "first_gain",
                         "take_per_allowance", "neutral_first", "fit_minus", "fit_plus"),
                        (upper, reduction/budget, budget, reduction, 1/budget, z, ts[0], ts[2])):
        within(key, val)
    print("22 designs, 64 raw record pairs. Primal and dual slopes within 1e-20.")
    for policy in ((test, zf, bf, rf, grid, "fixed fits"), (ts, z, budget, reduction, grid, "first"),
                   (half, zh, bh, rh, grid, "interior"), (full, zmax, bmax, rmax, grid, "saturation")):
        deploy(*policy)
    within("refit_penalty", refit_control(ts, z, budget, reduction, grid))
    print("Refit-only construction checked at three purchase probabilities.")
    only, _, _ = dual(Q(3, 50))
    g0, gm, g1 = (gain(only, z_old, H, r) for r in (0, H, 1))
    critical = H-(g1-g0)/(4*(g1+g0-2*gm))
    lowest = gain(only, z_old, H, critical)
    within("paid_only_critical", critical)
    within("paid_only_rate", g1/(-lowest))
    assert lowest < gm < 0 < g1 < g0 and g1/(-lowest) > slope
    for r in grid | {critical}:
        for p, q in raw.STATES:
            cost = paid(only, z_old, q, r)
            assert cost <= single(L, H, r)-lowest
            assert cost-raw.informed(2, r) <= prev["baseline"]-g1
    print("Paid-branch refit alone beats fixed fits. Checked its interior minimum.")
    for eps in (Q(0), Q(1, 10**8), Q(1, 10**5), Q(1, 100)):
        take = eps/budget
        assert 0 <= take <= 1 and take*F <= eps
        for r in grid:
            fair = single(L, H, r)
            for p, q in raw.STATES:
                cost = raw.avg(take, paid(ts, z, q, r), single(L, q, r))
                assert cost <= fair+eps
                assert cost-raw.informed(2, r) <= prev["baseline"]-take*reduction
        if eps:
            assert (take+Q(1, 10**8))*budget > eps
            assert take*reduction > (eps/F)*gain(fixed, z_old, H, 0)
    print(len(grid), "retentions,", len(raw.STATES), "populations, 4 allowances including zero.")
    print("Overpurchase violates protection at one half. Released controls matched.")


if __name__ == "__main__":
    verify()
