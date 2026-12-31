"""Rebuild from ordered sign histories and the decimal certificate. No solver import."""
import csv
import importlib.util
from collections import defaultdict
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import product
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")
HERE = Path(__file__).resolve().parent
PREV = HERE.parent/"186-theory"
assert sha256((PREV/"verify.py").read_bytes()).hexdigest() == (
    "c62016f6787399cae09d4a5bc88635c95f0f0ef449d97b8d0cf2174955b4941c")
assert sha256((PREV/"laws.csv").read_bytes()).hexdigest() == (
    "da38112a839150a16ed652ced91cf3a5f9d85d450c658545866204c52a0b2658")
spec = importlib.util.spec_from_file_location("released", PREV/"verify.py")
prev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
raw, svc = prev.raw, prev.svc
L, w, P, fee, half, H = prev.L, prev.w, prev.P, prev.fee, prev.half, prev.H
cells, flags = prev.cells, prev.flags
W, M = (Q(107, 128), Q(21, 128)), (Q(1, 64), Q(3, 64))
history = prev.old.prior.old
tol = Q(1, 10**11)


def close(x, y):
    assert -tol < x-y < tol, (x, y)


def sign(v):
    return v[0]*v[1]


def controls():
    # Reuse the released same-law erasure and exact clean triple primitives.
    clean = [prev.original(r) for r in flags]
    neg = [sum(x for c, x in table.items() if sign(c) < 0) for table in clean]
    p, q = neg[0]-H, neg[1]
    assert ((p+q)/2, q/(p+q), (1-q)/(2-p-q), p-q) == (
        Q(15, 256), Q(7, 15), Q(121, 241), Q(1, 128))
    print("Unchanged disagreement at equal weights: 15/256, 7/15, 121/241, TV 1/128.")
    tests = defaultdict(dict)
    with (PREV/"laws.csv").open() as f:
        for name, r, i, j, k, l, b, x in list(csv.reader(f))[1:]:
            if name == "unchanged":
                tests[int(r)][(int(i), int(j)), (int(k), int(l)), int(b)] = Q(x)
    obs = [prev.inspect(tests[r], r, H, 1, 0) for r in flags]
    assert obs[0] == obs[1]
    for o, likelihood in raw.current(half, L).items():
        assert sum(likelihood) > 0
        for r in flags:
            assert sum(raw.current(half, r)[o]) == sum(likelihood)
    prior = raw.avg(L, history.base(half, 1)-raw.informed(2, 1),
                    history.base(half, 0)-raw.informed(2, 0))
    assert prior == history.regret
    assert history.base(half, L) == raw.informed(2, L)
    print("No audit: erasure on 18 reports. All 64 probe pairs have full support at contact.")


def read():
    rows = defaultdict(dict)
    with (HERE/"certificate.csv").open() as f:
        for mode, key, lo, hi in list(csv.reader(f))[1:]:
            assert key not in rows[mode] and 0 <= Q(hi)-Q(lo) <= Q(2, 10**15)
            rows[mode][key] = (Q(lo)+Q(hi))/2
    assert set(rows) == {"all", "select", "fixed_all", "fixed_select"}
    return rows


def transport(row, r, fixed_select):
    # Split intact flags from actual residual cells. On product switches
    # flip only the second sign. On unchanged products flip both.
    joint = defaultdict(Q)
    remove = 2*r-1
    pos = row["p1"]+(r-L)*row["d1"]
    neg = row["n1"]-(r-L)*row["d1"]
    warn = {1: pos, -1: neg, 0: W[1]-M[1]-pos-neg}
    for c, mass in prev.original(r).items():
        moved = sign(c) == remove
        keep = mass-H/2 if moved else mass
        alarm = warn[sign(c)]/2 if sign(c) else warn[0]*mass*Q(4, 3)
        joint[c, c, 1], joint[c, c, 0] = alarm, keep-alarm
        if moved:
            for b in flags:
                m = row[f"m{b}"]+(r-L)*row[f"e{b}"]
                if fixed_select and r:
                    close(m, M[b])
                    m = M[b]  # Exact boundary. No positive arrivals.
                for s, amount in ((1, M[b]-m), (-1, m)):
                    i = -c[0] if remove == s else c[0]
                    joint[c, (i, i*s), b] += amount/2
    prev.inspect(joint, r, H, 1, 1)
    return joint


def reports(joint):
    values = defaultdict(Q)
    for (c, d, bit), prob in joint.items():
        values[bit, d, int(c != d)] += prob
    return values


def post(laws):
    # Condition separately on each ordered delivered pair before grouping.
    output = {}
    for b, d, audit in product(flags, cells, (None, 0, 1)):
        p, q = [sum(law[b, d, a] for a in flags if audit in (None, a)) for law in laws]
        mass = raw.avg(L, q, p)
        if mass > 0:
            output[b, d, audit] = mass, L*q/mass
    for b, i, a in product(flags, (-1, 0, 1), (None, 0, 1)):
        vals = {output[b, d, a][1] for d in cells if sign(d) == i and (b, d, a) in output}
        assert len(vals) == (0 if a == 1 and i == 0 else 1)
    return output


def optimal(row, mode, means):
    fixed, force = mode.startswith("fixed"), mode.endswith("all")
    baseline = svc.decision(L, fixed, False)
    for b, j in product(flags, range(3)):
        paid = free = blind = 0
        for d in cells:
            mass, mean = means[b, d, None]
            skip = mass*svc.decision(mean, fixed, False)[j]
            audit = 0
            for a in flags:
                if (b, d, a) in means:
                    weight, t = means[b, d, a]
                    assert 0 <= t < Q(53, 100)
                    audit += weight*svc.decision(t, fixed, False)[j]
                    blind += weight*svc.decision(t, False, True)[j]
            free += audit
            check = audit+mass*row["price"]
            if j == 2 and not force:
                if sign(d) < 0 or (sign(d) > 0 and not fixed):
                    close(skip, check)
                else:
                    assert check > skip
            paid += check if force else min(skip, check)
        net = baseline[j]-fee-paid/W[b]
        if j == 2:
            close(net, 0)
            if mode == "all":
                assert baseline[j]-blind/W[b] < Q(2, 1000)
        else:
            assert net < -Q(3, 1000)
            close(baseline[j]-free/W[b], row[f"small{b}"] if j else 0)


def plans(row, mode, means):
    fixed, force = mode.startswith("fixed"), mode.endswith("all")
    policy = {}
    for b, i in product(flags, (-1, 0, 1)):
        d = (1, i)
        prob = row["ratio"] if b else 1
        z = row[f"z{b}"]
        if not i:
            policy[b, i] = prob, int(force), [(L, z)]*3
            continue
        t = row[("plus" if i == 1 else "minus")+str(b)]
        fits = []
        for a in (None, 0, 1):
            mean = means[b, d, a][1]
            single = int(mean > L) if mean != L else z
            fits.append((L if fixed else mean, single))
        policy[b, i] = prob, t, fits
    return policy


def scores(policy, c, q, r):
    # Conditional bills on j=m. Include the audit only on paths that take it.
    out = {}
    both = svc.cost(2, L, 0, q, r)
    for (b, i), (rate, audit, fits) in policy.items():
        skip, same, changed = [svc.cost(2, u, z, q, r) for u, z in fits]
        for a, bill in enumerate((same, changed)):
            out[b, i, a] = rate*(both-fee-raw.avg(audit, bill+c, skip))
    return out


def saving(policy, row, joint, c, q, r, take):
    scores_at_r = scores(policy, c, q, r)
    single = svc.cost(2, L, 0, half, 1)-svc.cost(2, L, 1, half, 1)
    unpaid = (w+take*row["tilt"]*(1-L)/single)/(1-take*row["take"])
    assert 0 < unpaid < 1
    paid = sum(p*scores_at_r[b, sign(d), int(o != d)] for (o, d, b), p in joint.items())
    actual = svc.baseline(2, q, r)-raw.avg(take*row["take"], svc.cost(2, L, 0, q, r),
                                             svc.cost(2, L, unpaid, q, r))+take*paid
    x = history.mapped(q, r)
    close(actual, take*(paid+row["tilt"]*(x-L)))
    return actual*P


def endpoint(row, policy, tests, mode):
    for r in flags:
        vals = scores(policy, row["price"], half, r)
        u = []
        for i, name in ((1, "Uplus"), (-1, "Uminus")):
            for b in flags:
                ref = vals[b, 0, 0]
                close(vals[b, 0, 1], ref)
                value = vals[b, i, 0]-ref
                close(value, row[name+str(r)])
                if not b:
                    u.append(value)
                worst = row[("Vwarn" if b else "Vclear")+str(r)]
                extra = vals[b, i, 1]-ref
                if mode == "fixed_select" and i == 1 and r == 1:
                    assert extra > worst
                else:
                    close(extra, worst)
        # Exhaust all signs of a deleted product, including one or two
        # zeros. At most two zero-containing destinations per such loss.
        for cut, alarm, other in product(cells, flags, flags):
            gap = u[1-r]-(vals[alarm, sign(cut), 0]-vals[alarm, 0, 0])
            saving_on_zero = max(0, vals[other, -1, 1]-vals[other, 0, 0])
            assert gap+tol >= cut.count(0)*saving_on_zero
        close(saving(policy, row, tests[r], row["price"], half, r, Q(1, 100)), 0)
    # Interpolating full test laws leaves slack above the lower envelope.
    for r in (half, L):
        joint = prev.blend(*tests, r)
        prev.inspect(joint, r, H, 1, 1)
        gain = saving(policy, row, joint, row["price"], half, r, Q(1, 100))
        assert gain > -P*Q(1, 100)*row["curvature"]*r*(1-r)
        vals = scores(policy, row["price"], half, r)
        clean_value = sum(p*(vals[0, sign(o), 0]-vals[0, 0, 0])
                          for o, p in prev.original(r).items())
        cut = raw.avg(r, row["Uplus1"], row["Uminus0"])
        arrival = sum(M[b]*raw.avg(r, row[key+"1"], row[key+"0"])
                      for b, key in enumerate(("Vclear", "Vwarn")))
        constant = sum(W[b]*vals[b, 0, 0] for b in flags)
        bound = constant+clean_value-H*cut+arrival+row["tilt"]*(r-L)
        close(bound, -row["curvature"]*r*(1-r))


def population_check(row, policy):
    take = Q(1, 100)
    eps = P*take/4
    grid = {Q(0), half, Q(1)}
    for t in (L, svc.prev["switch_two"]):
        grid.update(t+Q(j, 10**8) for j in (-1, 0, 1))
    # Use an alternative corruption of the clean pair with zero-product
    # changes only. Preserve both vote marginals by a balanced swap.
    for r in grid:
        V = raw.informed(2, r)
        W0 = history.base(half, r)
        for _, q in raw.STATES:
            clean = prev.old.prior.clean(q, r)
            joint = defaultdict(Q)
            swap = {(1, 0): (0, 1), (0, 1): (1, 0)}
            for o, p in clean.items():
                if o in swap:
                    joint[o, swap[o], 1] = H*Q(3, 8)
                    joint[o, swap[o], 0] = H*Q(1, 8)
                    p -= H/2
                joint[o, o, 1], joint[o, o, 0] = p/8, p*Q(7, 8)
            assert min(joint.values()) >= 0 and sum(joint.values()) == 1
            gain = saving(policy, row, joint, 0, q, r, take)
            x = history.mapped(q, r)
            assert gain >= P*take*(row["price"]/25-x*(1-x))-tol
            bill = history.base(q, r)-gain
            assert bill <= W0+eps and bill-V < history.regret


def main():
    controls()
    rows = read()
    for mode, row in rows.items():
        tests = [transport(row, r, mode == "fixed_select") for r in flags]
        means = post([reports(law) for law in tests])
        optimal(row, mode, means)
        policy = plans(row, mode, means)
        endpoint(row, policy, tests, mode)
        population_check(row, policy)
        print(mode, "ordered laws, optimal bills, audit choices, tilt and endpoint bounds pass.")
    assert rows["all"]["price"] < fee < rows["fixed_select"]["price"]
    print("Eight populations, endpoints, contact, switch and neighbors pass.")
    print("Price 0.01 separates mandatory from selective auditing, even with fixed fits.")


if __name__ == "__main__":
    main()
