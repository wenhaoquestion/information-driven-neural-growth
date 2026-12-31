"""Reconstruct targeted mislabels, observations and service bills without solve.py."""
import csv
import sys
import importlib.util
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")
HERE = Path(__file__).resolve().parent
PREV = HERE.parent/"222-theory"
assert sha256((PREV/"verify.py").read_bytes()).hexdigest() == (
    "03c77659f811d491b8403dcccc00f53aeaecfd7cdc6561f3b088409a598a4f43")
assert sha256((PREV/"certificate.csv").read_bytes()).hexdigest() == (
    "237ba125c44905077c629f1d1fa354ba61381b1496abf96b5767c6f90c1853e8")
spec = importlib.util.spec_from_file_location("released", PREV/"verify.py")
independent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(independent)
old, raw, svc, close = independent.old, independent.raw, independent.svc, independent.close
L, w, P, fee, half, H = independent.L, independent.w, independent.P, independent.fee, independent.half, independent.H
cells, flags, W = independent.cells, independent.flags, independent.W


prior = independent.prior
M = prior.M
d = Q(1, 128)


def read():
    rows = defaultdict(dict)
    with (HERE/"certificate.csv").open() as f:
        for mode, key, lo, hi in list(csv.reader(f))[1:]:
            assert key not in rows[mode] and 0 <= Q(hi)-Q(lo) <= Q(2, 10**16)
            rows[mode][key] = (Q(lo)+Q(hi))*half
    assert set(rows) == {"full", "hidden", "fixed"}
    return rows


def tv(p, q):
    return sum(max(p[k]-q[k], q[k]-p[k]) for k in p)*half


def inspect(law, r, err):
    pairs, reports, wrong = defaultdict(Q), dict.fromkeys(product(flags, cells, flags), Q(0)), [0, 0]
    for (c, o, l, a), x in law.items():
        assert x >= 0 and a in flags
        pairs[c, o, l] += x
        reports[l, o, a] += x
        s = int(c != o)
        wrong[s] += x*int(s != a)
    assert wrong == [(1-H)*err, H*err]
    bare = old.prev.inspect(pairs, r, H, 1, 1)
    assert all(sum(reports[l, o, a] for a in flags) == bare[l, o] for l, o in bare)
    return bare, reports


def lift(row, r, kind, bare=None):
    # Allocate by ordered clean cell. On a product switch flip only
    # the second vote. On a within-product change flip both.
    err = row["error"]
    add, miss = err*(1-H), err*H
    top = 2*r-1
    law = defaultdict(Q)
    clean = old.prev.original(r)
    # In each sign group R0/R1 are the desired report masses. Fill
    # warning first, then take residuals for clear reports.
    z = dict()
    for i in (1, -1):
        z[i] = sum(v for k, v in clean.items() if old.sign(k) == i)
        z[i] += miss if i != top else -H-add
    cap = H+add-miss
    u, v = {}, {}
    if kind == "full":
        # Enforce exact boundary at r=1 instead of rounding the flow.
        close(row["g1"], -miss)
        fp, fn = (Q(0), miss) if r else (row["g0"], Q(0))
        slope = -miss-row["g0"]
        u[1] = {1: row["p1"]+(r-L)*row["d1"],
                -1: row["n1"]-(r-L)*(row["d1"]+slope)}
        v[1] = {-1: row["m1"], 1: M[1]+fp-fn-row["m1"]}
        neg = row["m0"]+row["m1"]+(r-L)*row["e0"]
    elif kind == "hidden":
        # Use one group here and insert the actual warning given true status below.
        fp = fn = Q(0)
        u[1] = {1: Q(0), -1: Q(0)}
        v[1] = u[1].copy()
        neg = row["m0"]+(r-L)*row["e0"]
    else:
        # Frontier lift. Each bare/verified difference splits in proportion to W.
        fp, fn = W[1]*add, W[1]*miss
        u[1] = {i: W[1]*z[i] for i in z}
        slope = d-err-bare
        neg = cap/2+(r-L)*slope
        v[1] = {-1: (M[1]+fp-fn)/2+(r-L)*W[1]*slope}
        v[1][1] = M[1]+fp-fn-v[1][-1]
    u[0] = {i: z[i]-u[1][i] for i in z}
    v[0] = {-1: neg-v[1][-1], 1: cap-neg-v[1][1]}
    for l in flags:
        f, g = (fp, fn) if l else (add-fp, miss-fn)
        w = (1-l) if kind == "hidden" else W[l]
        rest = w-sum(u[l].values())-sum(v[l].values())
        for c, weight in clean.items():
            i = old.sign(c)
            if i == 0:
                law[c, c, l, 0] = rest*weight*Q(4, 3)
                continue
            law[c, c, l, 0] = (u[l][i]-g*int(i != top))*half
            law[c, c, l, 1] = f*int(i == top)*half
            if i == top:
                for j in (i, -i):
                    first = c[0] if j != i else -c[0]
                    o = first, first*j
                    law[c, o, l, 1] = (v[l][j]-f*int(j == i))*half
                    law[c, o, l, 0] = g*int(j != i)*half
    if kind == "hidden":
        for (c, o, l, a), weight in list(law.items()):
            if not l:
                p = Q(1, 8) if c == o else Q(3, 4)
                law[c, o, 0, a], law[c, o, 1, a] = (1-p)*weight, p*weight
    inspect(law, r, err)
    return law


def flip(law, e, target):
    alpha = (target-e)/(1-2*e)
    assert 0 <= alpha <= half
    out = defaultdict(Q)
    for (c, o, l, a), p in law.items():
        out[c, o, l, a] += (1-alpha)*p
        out[c, o, l, 1-a] += alpha*p
    return out


def erased(e):
    laws = [flip(lift(dict(error=d), r, "tv", 0), d, e) for r in flags]
    assert inspect(laws[0], 0, e) == inspect(laws[1], 1, e)
    return laws


def witness():
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("r clean1 clean2 delivered1 delivered2 warning audit probability".split())
    for r, law in enumerate(erased(Q(1, 10))):
        for (c, o, l, a), p in sorted(law.items()):
            if hasattr(p, "b"):
                assert p.b == 0
                p = p.a
            if p:
                out.writerow([r, *c, *o, l, a, p])


def frontier():
    for err in (Q(0), d/8, Q(1, 512), d/2, d):
        for j in range(17):
            bare = (d-err)*j/16
            tables = [inspect(lift(dict(error=err), r, "tv", bare), r, err) for r in flags]
            assert tv(tables[0][0], tables[1][0]) == bare
            assert tv(tables[0][1], tables[1][1]) == 2*(d-err)-bare
    for e in (d, Q(1, 10), half):
        lo, hi = erased(e)
        for r in (L, half, Q(3, 4)):
            law = {k: raw.avg(r, hi[k], lo[k]) for k in lo.keys() | hi.keys()}
            assert inspect(law, r, e) == inspect(lo, 0, e)
    print("85 TV settings and all 36 verified cells at erasure, 10% and 50% pass.")


def small_check():
    # Exhaust both status budgets on a 1/32 lattice in units of 1/256.
    # Coarsen to the event {reported intact positive or changed negative}.
    possible = []
    for p, n, c, m, z in ((32, 16, 8, 8, 192), (34, 14, 7, 9, 192)):
        values = []
        for fp, fn in product(range(16), range(16)):
            if fp+fn > 15:
                continue
            for neg in flags:
                x, y, a, b = [Q(j, 32) for j in (fp, fn, 1-neg, neg)]
                extra = Q(15, 32)-x-y
                values.append(dict(enumerate((p-x+a, n-y+b, c+x-a, m+y-b, z-extra, extra))))
        possible.append(values)
    bound = min(row[0]+row[3] for row in possible[1])-max(row[0]+row[3] for row in possible[0])
    assert bound == 2
    # Hit the same lower bound for the entire observation.
    assert min(tv(a, b) for a in possible[0] if a[0]+a[3] == 32+8+half
               for b in possible[1] if b[0]+b[3] == 34+9-half) == bound
    print("Public guessing example: minimum TV 2/256 = 1/128.")


def observed(laws, pooled):
    full = []
    for law in laws:
        out = defaultdict(Q)
        for (c, o, bit, a), p in law.items():
            for l in flags:
                out[l, o, a] += p*(W[l] if pooled else int(l == bit))
        full.append(out)
    means = {}
    for l, o, a in product(flags, cells, (None, 0, 1)):
        p, q = [sum(law[l, o, j] for j in flags if a in (None, j)) for law in full]
        mass = raw.avg(L, q, p)
        if mass > 0:
            means[l, o, a] = mass, L*q/mass
    for (l, o, a), (_, t) in means.items():
        assert t == means[l, (1, old.sign(o)), a][1]
    return means


def policy(row, laws, mode):
    means = observed(laws, mode == "hidden")
    fixed = mode == "fixed"
    prices = prior.prices(means, fixed)
    for l in flags:
        j = str(l if mode == "full" else 0)
        for a in flags:
            close(prices[l, 2, a], fee*(1+a))
            close(prices[l, 0, a], 0)
            assert prices[l, 1, a] < fee
        close(prices[l, 1, 1], row["small"+j])
    if mode == "full":
        # Warned disagreement reporting change is exactly at the tie.
        assert means[1, (1, -1), 1][1] == L
    else:
        row.update(audit1=row["audit0"], ratio=1, Vwarn0=row["Vclear0"], Vwarn1=row["Vclear1"])
    out = {}
    for l, i in product(flags, (-1, 0, 1)):
        choices = []
        for a in (None, 0, 1):
            t = L if not i else means[l, (1, i), a][1]
            if not i:
                single = row[f"z{l}"]
            elif t == L:
                assert (mode, l, i, a) == ("full", 1, -1, 1)
                single = row["mix"]
            else:
                single = int(t > L)
                assert single == int((i == 1) != (a == 1))
            choices.append((L if fixed else t, single))
        out[l, i] = row["ratio"] if l else 1, row[f"audit{l}"], choices
    return out


def score_and_save(row, plan, law, q, r, tau):
    # The last score index now denotes the actual audit report, even for a mistake.
    scores = old.scores(plan, fee, q, r)
    paid = sum(p*scores[l, old.sign(o), a] for (c, o, l, a), p in law.items())
    diff = svc.cost(2, L, 0, half, 1)-svc.cost(2, L, 1, half, 1)
    unpaid = (w+tau*row["tilt"]*(1-L)/diff)/(1-tau*row["take"])
    assert 0 < unpaid < 1
    spent = raw.avg(tau*row["take"], svc.cost(2, L, 0, q, r), svc.cost(2, L, unpaid, q, r))
    gain = P*(svc.baseline(2, q, r)-spent+tau*paid)
    return scores, gain


def endpoints(row, plan, laws, mode):
    E = row["error"]
    h = Q(1, 10**6)
    above = [flip(law, E, E+h) for law in laws]
    for r, law in enumerate(above):
        inspect(law, r, E+h)
    price = prior.prices(observed(above, mode == "hidden"), mode == "fixed")
    for l in flags:
        close(price[l, 2, 0], fee)
        assert price[l, 2, 1] < 2*fee
    for r, law in enumerate(laws):
        scores, gain = score_and_save(row, plan, law, half, r, fee)
        close(gain, 0)
        for l in flags:
            ref = scores[l, 0, 0]
            close(ref, scores[l, 0, 1])
            for i, label in ((1, "Uplus"), (-1, "Uminus")):
                close(scores[l, i, 0]-ref, row[label+str(r)])
                close(scores[l, i, 1]-ref, row[("Vwarn" if l else "Vclear")+str(r)])
        v = [scores[l, 1, 1]-scores[l, 0, 0] for l in flags]
        u = [scores[0, i, 0]-scores[0, 0, 0] for i in (1, -1)]
        assert u[r] < 0 and u[1-r] > 0
        for o, l, j in product(cells, flags, flags):
            deletion_gap = scores[l, 2*r-1, 0]-scores[l, old.sign(o), 0]
            assert deletion_gap+old.tol >= o.count(0)*max(0, v[j])
        slope = (1-H)*(u[1-r]-min(v))+H*(max(v)-u[r])
        close(slope, row["relief"+str(r)])
        assert slope > 2
        # Repair a common fraction of the mislabels on each endpoint
        # without changing either historical pair or its warning.
        for e in (Q(0), Q(1, 1000), E-h):
            less = defaultdict(Q)
            for (c, o, l, a), prob in law.items():
                less[c, o, l, a] += prob*e/E
                less[c, o, l, int(c != o)] += prob*(1-e/E)
            inspect(less, r, e)
            _, gain = score_and_save(row, plan, less, half, r, fee)
            assert gain+old.tol >= P*fee*slope*(E-e)
            assert gain > 0
    close(row["take"], sum(W[l]*plan[l, 0][0] for l in flags))
    close(row["checked"], sum(W[l]*plan[l, 0][0]*plan[l, 0][1] for l in flags))


def interiors(row, plan):
    tau = Q(1, 100)
    eps = P*tau/4
    grid = {Q(0), half, Q(1)}
    for t in (L, svc.prev["switch_two"]):
        grid.update(t+Q(j, 10**8) for j in (-1, 0, 1))
    for r in grid:
        for _, q in raw.STATES:
            # Different admissible law. Change only zero products and
            # concentrate each status's mistakes inside the warning.
            law = defaultdict(Q)
            swap = {(1, 0): (0, 1), (0, 1): (1, 0)}
            e = Q(1, 1000)
            for c, p in old.prev.old.prior.clean(q, r).items():
                if c in swap:
                    law[c, swap[c], 0, 1] = H/8
                    law[c, swap[c], 1, 1] = H*(Q(3, 4)-e)/2
                    law[c, swap[c], 1, 0] = H*e/2
                    p -= H/2
                law[c, c, 0, 0] = p*Q(7, 8)
                law[c, c, 1, 0] = p*(Q(1, 8)-e)
                law[c, c, 1, 1] = p*e
            assert sum(law.values()) == 1 and min(law.values()) >= 0
            if q == half:
                inspect(law, r, e)
            _, gain = score_and_save(row, plan, law, q, r, tau)
            x = old.history.mapped(q, r)
            slope = raw.avg(x, row["relief1"], row["relief0"])
            assert gain+old.tol >= P*tau*(slope*(row["error"]-e)-row["curvature"]*x*(1-x))
            bill = old.history.base(q, r)-gain
            assert bill <= old.history.base(half, r)+eps
            assert bill-raw.informed(2, r) < old.history.regret


def main():
    small_check()
    frontier()
    old.controls()
    # Reprice the independent channel under its own common law and
    # check the truthful fixed-installation bound.
    ref = independent.read()["advance"]
    tests, _ = prior.test(ref)
    independent.contracts(tests, ref, False, False)
    truth = old.read()["all"]
    _, means = prior.test(truth)
    old.optimal(truth, "all", means)
    rows = read()
    assert rows["full"]["error"] < d < Q(1, 10) < ref["error"]
    assert rows["fixed"]["error"] < Q(14, 10000) < rows["hidden"]["error"]
    assert rows["hidden"]["error"] < Q(155, 100000) < rows["full"]["error"]
    print("Independent gain and targeted complete erasure at 10%, fixed installation null.")
    for kind, row in rows.items():
        laws = [lift(row, r, kind, d-row["error"]-row["e0"]) for r in flags]
        plan = policy(row, laws, kind)
        endpoints(row, plan, laws, kind)
        interiors(row, plan)
        print(kind, "two ordered endpoint laws, costs, error perturbations, eight populations pass.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--witness"]:
        witness()
    else:
        assert len(sys.argv) == 1
        main()
