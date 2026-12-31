"""Enumerate ordered histories and noise outcomes independently of solve.py."""
import csv
import importlib.util
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")
HERE = Path(__file__).resolve().parent
PREV = HERE.parent/"210-theory"
assert sha256((PREV/"verify.py").read_bytes()).hexdigest() == (
    "ab1e4e05ff3b7e1344ab01119a022b04acaea3f73ccc19f40114d5c2d4db9ce4")
assert sha256((PREV/"certificate.csv").read_bytes()).hexdigest() == (
    "ebf44b92deddd3386bace44dbac3dad7a4a46725153198c1e59dcdfd31a9d192")
spec = importlib.util.spec_from_file_location("released", PREV/"verify.py")
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
old, raw, svc, close = prior.old, prior.raw, prior.svc, prior.close
L, w, P, fee, half, H = prior.L, prior.w, prior.P, prior.fee, prior.half, prior.H
cells, flags, W = prior.cells, prior.flags, prior.W


def guessing():
    # Every rule is affine in the error. Test both ends of each segment
    # and require at least one common maximizing rule at its two ends.
    data = ((32, 16, 8, 8, 192), (34, 14, 7, 9, 192))
    def value(rule, e):
        score = 0
        for state, law in enumerate(data):
            for i, mass in enumerate(law):
                obs = (0, 1, 0, 1, 2)[i]
                changed = int(i in (2, 3))
                for flip, p in enumerate((1-e, e)):
                    if rule[2*obs+(changed ^ flip)] == state:
                        score += p*mass
        return score/512
    rules = list(product(flags, repeat=6))
    for a, b in ((Q(0), Q(1, 3)), (Q(1, 3), half)):
        def best(e):
            scores = [value(rule, e) for rule in rules]
            assert max(scores) == max(259-6*e, 257)/Q(512)
            return {i for i, x in enumerate(scores) if x == max(scores)}
        assert best(a) & best(b)
    assert max(value(k, half) for k in rules if k[::2] == k[1::2]) == Q(257, 512)
    print("Guessing: all 64 rules give envelope max(259-6e,257)/512. Bare 257/512.")


def read():
    rows = defaultdict(dict)
    with (HERE/"certificate.csv").open() as f:
        for mode, key, lo, hi in list(csv.reader(f))[1:]:
            assert key not in rows[mode] and 0 <= Q(hi)-Q(lo) <= Q(2, 10**16)
            rows[mode][key] = (Q(lo)+Q(hi))/2
    assert set(rows) == {"advance", "hidden", "fixed"}
    return rows


def observe(tests, error, pooled):
    laws = []
    for joint in tests:
        out = defaultdict(Q)
        for (clean, pair, bit), p in joint.items():
            for flip, prob in enumerate((1-error, error)):
                status = int(clean != pair) ^ flip
                for l in flags:
                    weight = W[l] if pooled else int(l == bit)
                    out[l, pair, status] += weight*p*prob
        assert sum(out.values()) == 1
        laws.append(out)
    means = {}
    for l, o, a in product(flags, cells, (None, 0, 1)):
        p, q = [sum(law[l, o, b] for b in flags if a in (b, None)) for law in laws]
        mass = (1-L)*p+L*q
        if mass > 0:
            means[l, o, a] = mass, L*q/mass
    for l, o, a in product(flags, cells, (None, 0, 1)):
        if (l, o, a) in means:
            assert means[l, o, a][1] == means[l, (1, old.sign(o)), a][1]
    return means


def contracts(tests, row, pooled, fixed):
    # Compare whole contracts at each bit, after conditioning on individual
    # ordered reports. Prices below are gross before either fee.
    E = row["error"]
    perfect = prior.prices(observe(tests, 0, pooled), fixed)
    target = observe(tests, E, pooled)
    for e in (E, E-Q(1, 10**6), E+Q(1, 10**6), half):
        means = observe(tests, e, pooled)
        price = prior.prices(means, fixed)
        for l in flags:
            idx = str(0 if pooled else l)
            close(price[l, 2, 0], fee)
            for k in flags:
                close(price[l, 0, k], 0)
                assert price[l, 1, k] < fee
            extra = price[l, 2, 1]-2*fee
            if e == E:
                close(extra, 0)
                close(price[l, 1, 1], row["small"+idx])
                close(perfect[l, 2, 1]-2*fee, row["perfect"+idx])
                assert perfect[l, 1, 1] < fee
            elif e < E:
                assert 0 < extra <= (1-e/E)*row["perfect"+idx]+old.tol
            else:
                assert extra < 0
                if e == half:
                    close(extra, -fee)
    return prior.plan(row, target, fixed)


def scores(policy, q, r, error, buy):
    # For an intended verification, either pay for a noisy observation
    # or buy bare and simulate with a free coin. Use actual bills.
    costs = {}
    for (l, i), (rate, audit, fits) in policy.items():
        bare, u, v = [svc.cost(2, t, z, q, r) for t, z in fits]
        for a in flags:
            noisy = raw.avg(error, (u, v)[1-a], (u, v)[a])
            verified = raw.avg(buy, noisy+fee, (u+v)/2)
            costs[l, i, a] = rate*(fee+raw.avg(audit, verified, bare))
    return costs


def saving(row, joint, costs, q, r, tau):
    single = svc.cost(2, L, 0, half, 1)-svc.cost(2, L, 1, half, 1)
    unpaid = (w+tau*row["tilt"]*(1-L)/single)/(1-tau*row["take"])
    assert 0 < unpaid < 1
    paid = sum(p*costs[l, old.sign(d), int(c != d)] for (c, d, l), p in joint.items())
    bill = (1-tau*row["take"])*svc.cost(2, L, unpaid, q, r)+tau*paid
    return P*(svc.baseline(2, q, r)-bill)


def endpoint(policy, row, tests):
    for r in flags:
        costs = scores(policy, half, r, row["error"], 1)
        for l, i in product(flags, (-1, 1)):
            ref = costs[l, 0, 0]
            close(ref, costs[l, 0, 1])
            close(ref-costs[l, i, 0], row[("Uplus" if i == 1 else "Uminus")+str(r)])
            close(ref-costs[l, i, 1], row[("Vwarn" if l else "Vclear")+str(r)])
        for pair, alarm, other in product(cells, flags, flags):
            gap = costs[alarm, old.sign(pair), 0]-costs[alarm, 2*r-1, 0]
            benefit = costs[other, -1, 1]-costs[other, 0, 1]
            assert gap+old.tol >= pair.count(0)*max(0, benefit)
        close(saving(row, tests[r], costs, half, r, fee), 0)


def population_check(row, policy, tests):
    E = row["error"]
    eps = Q(1, 10000)
    tau = 6*eps/P
    J = sum(W[l]*policy[l, 0][0]*policy[l, 0][1] for l in flags)
    close(row["checked"], J)
    close(row["take"], sum(W[l]*policy[l, 0][0] for l in flags))
    grid = {Q(0), half, Q(1)}
    for t in (L, svc.prev["switch_two"]):
        grid.update(t+Q(j, 10**8) for j in (-1, 0, 1))
    for r in grid:
        for _, q in raw.STATES:
            # Another feasible reporting law, with only zero-product changes.
            joint = defaultdict(Q)
            swap = {(1, 0): (0, 1), (0, 1): (1, 0)}
            for o, p in old.prev.old.prior.clean(q, r).items():
                if o in swap:
                    joint[o, swap[o], 1] = H*Q(3, 8)
                    joint[o, swap[o], 0] = H*Q(1, 8)
                    p -= H/2
                joint[o, o, 1], joint[o, o, 0] = p/8, p*Q(7, 8)
            assert min(joint.values()) >= 0 and sum(joint.values()) == 1
            laws = [joint]
            if q == half:
                laws.append(old.prev.blend(*tests, r))
            ref = scores(policy, q, r, E, 1)
            x = old.history.mapped(q, r)
            for error in (0, Q(1, 10), E-Q(1, 10**6)):
                buy = (1-2*E)/(1-2*error)
                assert 0 < buy < 1
                close(buy*error+(1-buy)/2, E)
                extra = fee*(1-buy)
                vals = scores(policy, q, r, error, buy)
                for (l, i, a), cost in vals.items():
                    R, t, _ = policy[l, i]
                    close(ref[l, i, a]-cost, R*t*extra)
                for law in laws:
                    gain = saving(row, law, vals, q, r, tau)
                    close(gain-saving(row, law, ref, q, r, tau), P*tau*J*extra)
                    assert gain+old.tol >= P*tau*(J*extra-row["curvature"]*x*(1-x))
                    bill = old.history.base(q, r)-gain
                    assert bill <= old.history.base(half, r)+eps
                    assert bill-raw.informed(2, r) < old.history.regret


def unchanged(tests):
    row = prior.read()["advance"]
    _, means = prior.test(row)
    policy = prior.plan(row, means, False)
    for e in (Q(0), Q(1, 10), Q(13, 100)):
        vals = [saving(row, tests[r], scores(policy, half, r, e, 1), half, r, fee)
                for r in flags]
        if e:
            assert vals[0] > 0 and vals[1] < -Q(55, 10**6)
        else:
            assert min(vals) > 0
        print("Truthful policy unchanged at", e, [v.bounds(11) for v in vals])


def variation():
    # Independently reconstruct an ordered lift attaining the frontier,
    # retaining the warning and every zero. Exercise the kink exactly.
    d = Q(1, 128)
    def tv(left, right):
        return sum(max(left[k]-right[k], right[k]-left[k]) for k in left)/2
    for e in (Q(0), Q(1, 10), Q(1, 8), Q(1, 3), half):
        kink = (1-2*e)*d/(1-e)
        for bare in [d*j/16 for j in range(17)]+[kink]:
            row = dict(p1=prior.p*W[1], n1=prior.n*W[1], d1=d*W[1])
            for l in flags:
                row["m"+str(l)] = prior.M[l]/2
                row["e"+str(l)] = W[l]*(d-bare)
            laws, audits = [], []
            for r in flags:
                joint = old.transport(row, r, False)
                pairs, reports = defaultdict(Q), defaultdict(Q)
                for (c, o, l), weight in joint.items():
                    pairs[l, o] += weight
                    for j in flags:
                        reports[l, o, j] += weight*(1-e if j == int(c != o) else e)
                assert (len(pairs), len(reports)) == (18, 36)
                laws.append(pairs)
                audits.append(reports)
            assert tv(*laws) == bare
            assert tv(*audits) == max(bare, (1-2*e)*(2*d-bare)) >= kink
            if bare == kink:
                assert tv(*audits) == kink
    print("Ordered TV frontier attained on 5 x 18 settings including every kink.")


def main():
    guessing()
    variation()
    old.controls()
    # The released mandatory test also verifies the fixed-installation null.
    all_row = old.read()["all"]
    _, truth = prior.test(all_row)
    old.optimal(all_row, "all", truth)
    prior.single_contract(prior.read()["single"])
    rows = read()
    assert rows["fixed"]["error"] < Q(3, 25) < rows["hidden"]["error"]
    assert rows["hidden"]["error"] < Q(67, 500) < rows["advance"]["error"]
    for mode, row in rows.items():
        pooled = mode == "hidden"
        if pooled:
            prior.split_bits(row)
        tests, truth = prior.test(row, pooled)
        assert observe(tests, 0, pooled) == truth
        policy = contracts(tests, row, pooled, mode == "fixed")
        endpoint(policy, row, tests)
        population_check(row, policy, tests)
        print(mode, "ordered laws, noisy decisions, simulation, eight populations and switches pass.")
        if mode == "advance":
            unchanged(tests)


if __name__ == "__main__":
    main()
