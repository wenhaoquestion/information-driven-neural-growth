"""Raw reconstruction and rational witnesses, independent of solve.py and interval.py."""
import csv
import importlib.util
from collections import defaultdict
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")
HERE = Path(__file__).resolve().parent
PREV = HERE.parent/"137-theory"
source = PREV/"verify.py"
assert sha256(source.read_bytes()).hexdigest() == (
    "b7941c4de0147d91be6e01b9e216385ff6746314e58b9152903c6e71005d87d3")
assert sha256((PREV/"certificate.csv").read_bytes()).hexdigest() == (
    "321a5924b20d2ae74ac9c1cf89024b0f73d4bb45d3e015cb0a9822292249faaa")
spec = importlib.util.spec_from_file_location("released", source)
prev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
raw = prev.raw
H, L, P, fee, w, zp = prev.H, prev.L, prev.P, prev.F, prev.w, prev.zp
regret = prev.old["no_history"]
TOL = Q(1, 10**12)


def close(x, y):
    assert -TOL < x-y < TOL, (x, y)


def data():
    rows, cut, types = defaultdict(dict), {}, {}
    with (HERE/"certificate.csv").open() as f:
        for mode, when, d, kind, key, a, b in list(csv.reader(f))[1:]:
            lo, hi = Q(a), Q(b)
            assert 0 <= hi-lo <= Q(2, 10**17)
            pair = mode, when == "advance"
            if not d:
                assert (key, kind) == ("radius", "threshold") and pair not in cut
                cut[pair] = lo, hi
                continue
            group = (*pair, Q(d))
            assert types.setdefault(group, kind) == kind and key not in rows[group]
            rows[group][key] = (lo+hi)/2
    assert len(rows) == 36 and len(cut) == 6
    return rows, cut, types


def histories(law):
    # Sum on ordered historical triples before reducing to vote products.
    out = {}
    for o in raw.historical(H, 0):
        pairs = [(r, p*raw.historical(H, h)[o]) for r, h, p in law]
        mass = sum(p for r, p in pairs)
        mean = sum(r*p for r, p in pairs)/mass
        key = prev.sign(o)
        old, accum = out.get(key, (mean, 0))
        assert old == mean
        out[key] = mean, mass+accum
    assert sum(p for t, p in out.values()) == 1
    return out


def example():
    law = [(0, H/2, H/2), (H, H/2, H), (1, 3*H/2, H/2)]
    cov = sum((r-H)*h*p for r, h, p in law)
    mean, mass = histories(law)[1]
    assert (cov, mass, mean) == (Q(1, 16), Q(155, 1024), Q(82, 155))
    print("Public check from raw historical triples", cov, mass, mean)


def prior(d, kind, row):
    # Preserve the mean exactly even for the rounded witness.
    x = row["contact"]
    p0, p1 = row["at_zero"], row["at_one"]
    left = 0
    if kind == "ends":
        p0 = 1-p1-(L-p1)/x
    elif kind == "zero":
        assert p1 == 0
        p0 = 1-L/x
    else:
        assert kind == "split" and p1 == 0
        left = ((1-p0)*x-L)/d
    right = 1-p0-p1-left
    law = [(0, d, p0), (1, 1-d, p1), (x, x-d, right)]
    if left:
        law.append((x-d, x, left))
    assert all(p >= 0 and 0 <= r <= 1 and 0 <= h <= 1 for r, h, p in law)
    assert sum(p*r for r, h, p in law) == L
    for key, val in zip(("at_zero", "at_one", "at_left", "at_right"), (p0, p1, left, right)):
        close(val, row[key])
    close(sum(h*p for r, h, p in law), row["alpha"])
    close(sum((r-L)*h*p for r, h, p in law), row["cov"])
    close((left+right)/(p0+p1), row["slope"])
    return law


def price(mode, early, law, row=None):
    hist = histories(law)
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


def audit_cutoffs(cut):
    for (mode, early), bounds in cut.items():
        for sign, d in zip((1, -1), bounds):
            net = price(mode, early, [(0, d, 1-L), (1, 1-d, L)])
            assert sign*net > 0
        assert price(mode, early, [(0, H, 1-L), (1, H, L)]) == -fee
    print("All six drift cutoffs bracketed by opposite raw Bayes signs. Unrelated link loses fee.")


def comparator(mode, early, slope):
    if early:
        if mode == "same":
            return
        table = prev.advance
        key = "optimal_slope" if mode == "full" else "fixed_slope"
    else:
        table = prev.bounds
        key = dict(full="full", frozen="fixed", same="blind")[mode]+"_slope"
    low, high = table[key]
    assert low <= slope <= high

def weights(mode, early):
    if early:
        return P, 1
    return ((0, 1, 0), H) if mode == "same" else ((0, 0, 1), P[2])


def service(weight, u, z, q, r):
    return sum(p*prev.cost(i, u, z if i == 2 else 0, q, r)
               for i, p in enumerate(weight) if p)


def corners(weight, same, ts, q, z=zp):
    # Current and historical probabilities are separately affine. Integrate
    # ordered pairs at the four corners before interpolating on each grid.
    out = {}
    for r in (0, 1):
        free = service(weight, L, w, q, r)
        costs = [service(weight, t, w if same else a, q, r)
                 for t, a in zip(ts, (0, z, 1))]
        for h in (0, 1):
            prob = prev.classes(q, h)
            out[r, h] = free-fee-sum(p*costs[j+1] for j, p in prob.items())
    return out


def interp(vals, x, y):
    return raw.avg(x, raw.avg(y, vals[1, 1], vals[1, 0]), raw.avg(y, vals[0, 1], vals[0, 0]))


def mapped(q, x):
    return x+(1-x)*(2*q-1)**2


def old_failure():
    def mid(key):
        return sum(prev.bounds[key])/2
    values = corners((0, 0, 1), False, (mid("fit_minus"), L, mid("fit_plus")),
                     H, mid("full_neutral"))
    close(interp(values, H, H), -mid("full_budget"))
    assert interp(values, H, H/2) < -mid("full_budget")-Q(1, 1000)
    print("At r=1/2 and h=1/4 the rounded old selective rule overspends its shared-rate budget.")


def shape(vals, d, kind, row):
    # Fit the actual bilinear response. The diagonal vertex on the right
    # is set at the proposed contact even with rounded parameters.
    B = vals[1, 1]+vals[0, 0]-vals[1, 0]-vals[0, 1]
    c = (vals[0, 0]-vals[0, 1])/B
    x = row["contact"]
    b = B*(1+d-2*x)-(vals[1, 1]-vals[0, 0])
    close(B, row["B"])
    close(c, row["pivot"])
    close(b, row["tilt"])
    assert B > 0

    def curve(r, h):
        return interp(vals, r, h)+b*(r-L)

    # Conservative even when drift clipping removes some points.
    low, r, h = min((curve(x, x-d), x, x-d), (curve(x-d, x), x-d, x))
    assert 0 <= r <= 1 and 0 <= h <= 1
    e0, e1 = curve(0, d), curve(1, 1-d)
    if kind == "split":
        close(curve(x, x-d), curve(x-d, x))
    if kind == "ends":
        close(e0, e1)
    elif d:
        assert e0 < e1
    E, M = min(e0, e1), -low
    close(E, row["gain"])
    close(M, row["budget"])
    close(E/M, row["slope"])
    assert E > 0 and M > 0
    return b, E, M, r, h


def unpaid(weight, b, take, refit):
    def slope(t, z):
        return service(weight, t, z, H, 0)-service(weight, t, z, H, 1)
    if refit:
        C = slope(1, w)-slope(H, w)
        assert C > 0
        eta = b*take/(2*C*(1-take))
        assert 0 < L+eta < 1
        return L+eta, w, (1-take)*C*eta*eta
    z = w+b*take/((slope(L, 1)-slope(L, 0))*(1-take))
    assert 0 < z < 1
    return L, z, 0


@cache
def base(q, r):
    return raw.avg(r, prev.unaided(q, 1), prev.unaided(q, 0))


def deploy(mode, early, d, kind, row, grid):
    ts = (row["low_fit"], L, row["high_fit"])
    weight, mass = weights(mode, early)
    vals = corners(weight, mode == "same", ts, H)
    b, E, M, worst, adverse = shape(vals, d, kind, row)
    if mode != "same":
        steps = [corners(weight, False, ts, H, z) for z in (0, 1)]
        response = [step[1, 1]-step[0, 0] for step in steps]
        coin = zp+b/(response[1]-response[0])
        assert 0 < coin < 1
        close(coin, row["paid_coin"])
        close(mass*M, row["linear_cap"])
        combined = corners(weight, False, ts, H, coin)
        for (r, h), cost in combined.items():
            assert cost == vals[r, h]+b*(r-L)
    take = Q(1, 1000)
    tests = [True, False] if mode == "full" else [mode == "same"]
    corrections = {refit: unpaid(weight, b, take, refit) for refit in tests}
    if d == H/2:
        assert b != 0
    for p, q in raw.STATES:
        actual = corners(weight, mode == "same", ts, q)
        for (r, h), value in actual.items():
            assert value == interp(vals, mapped(q, r), mapped(q, h))
        for refit, (t, z, penalty) in corrections.items():
            # Test actual unpaid refits or changes to the installation coin.
            for r in (0, 1):
                diff = service(weight, L, w, q, r)-service(weight, t, z, q, r)
                assert (1-take)*diff == take*b*(mapped(q, r)-L)-penalty
        for r in grid | {worst, row["contact"], row["contact"]-d}:
            assert 0 <= r <= 1
            x = mapped(q, r)
            fair, old = base(H, r), base(q, r)
            V = raw.informed(2, r)
            assert old <= fair and old-V <= regret
            for h in {max(0, r-d), r, min(1, r+d)}:
                paid = interp(actual, r, h)+b*(x-L)
                assert paid >= -M and old-mass*take*paid-V <= regret-mass*take*E
                if mode != "same":
                    # All eligible cases buy with the revised neutral coin.
                    assert old-mass*paid <= fair+mass*M
                    assert old-mass*paid-V <= regret-mass*E
                for t, z, penalty in corrections.values():
                    bill = old-mass*(take*paid-penalty)
                    assert bill <= fair+mass*(take*M+penalty)
                    assert bill-V <= regret-mass*(take*E-penalty)
    gain = interp(vals, worst, adverse)+b*(worst-L)
    assert gain == -M and -(take+Q(1, 10**8))*gain > take*M
    if d == H/2:
        assert (regret-mass*take*E) < regret


def verify():
    example()
    rows, cut, types = data()
    audit_cutoffs(cut)
    old_failure()
    grid = {Q(0), H, Q(1)}
    for v in (L, prev.prev["switch_two"]):
        grid.update(v+Q(j, 10**8) for j in (-1, 0, 1))
    raw.profiles(grid)
    assert base(H, L) == raw.informed(2, L)
    assert all(base(H, r)-raw.informed(2, r) == regret for r in (0, 1))
    count = defaultdict(int)
    for group, row in rows.items():
        mode, early, d = group
        kind = types[group]
        count[kind] += 1
        if d == 0:
            comparator(mode, early, row["slope"])
        if kind == "off":
            assert d > cut[mode, early][1] and row == {"slope": 0}
            continue
        assert d < cut[mode, early][0]
        law = prior(d, kind, row)
        close(price(mode, early, law, row), 0)
        points = set(grid)
        for r, h, p in law:
            if r not in (0, 1):
                points.update(r+Q(j, 10**8) for j in (-1, 0, 1))
        deploy(mode, early, d, kind, row, points)
    assert rows["full", False, H/2]["slope"] > prev.advance["optimal_slope"][1]
    print("36 cases", sorted(count.items()), "shared-rate benchmarks matched.")
    print("Paid gains, prior values and slopes reconstructed within 1e-12.")
    print("Exact rounded witnesses at take-up 1/1000, eight populations, both drift endpoints.")
    print("Every active case with unrestricted installation also passed at full group take-up.")
    print("Zero purchase passes. Extra corrected take-up 1e-8 violates the exact budget.")


if __name__ == "__main__":
    verify()
