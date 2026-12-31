"""Check the two prices and the policy from raw sign laws, without solve.py."""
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
PREV = HERE.parent/"162-theory"
source = PREV/"verify.py"
assert sha256(source.read_bytes()).hexdigest() == (
    "95943fe1c47c34987ee670d2188942118b356468c0fbb6afa7a93a9cd3c9548b")
assert sha256((PREV/"certificate.csv").read_bytes()).hexdigest() == (
    "38131ca41c5eed472b60254da345f027cc8bd286096b5c8381b4451e3df75009")
spec = importlib.util.spec_from_file_location("released", source)
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
raw, svc, L, w, P = prior.raw, prior.prev, prior.L, prior.w, prior.P[2]
close = prior.close
half, limit, fee = Q(1, 2), Q(1, 16), Q(1, 100)
alarm = (Q(1, 8), Q(3, 4))
signs = (1, -1, 0)
flags = (0, 1)


def data():
    rows = defaultdict(dict)
    with (HERE/"certificate.csv").open() as f:
        for mode, key, low, high in list(csv.reader(f))[1:]:
            assert key not in rows[mode] and 0 <= Q(high)-Q(low) <= Q(2, 10**17)
            rows[mode][key] = (Q(low)+Q(high))/2
    assert set(rows) == {"full", "frozen"}
    assert all(len(row) == 39 for row in rows.values())
    return rows


def flow(rate, move=None):
    # Keys contain the original and the delivered ordered vote pair.
    clean = prior.clean(half, rate)
    joint = defaultdict(int, {(cell, cell): prob for cell, prob in clean.items()})
    if move == "swap":
        for k in (1, -1):
            cell = k, k
            joint[cell, cell] -= limit/2
            joint[cell, (-k, -k)] += limit/2
    elif move is not None:
        src, pos = move
        assert src in (-1, 1) and 0 <= pos <= limit
        for i in (1, -1):
            cell = i, i*src
            joint[cell, cell] -= limit/2
            for dst, weight in ((1, pos), (-1, limit-pos)):
                joint[cell, (-i, -i*dst)] += weight*half
    assert min(joint.values()) >= 0
    sent = dict.fromkeys(clean, 0)
    received = dict.fromkeys(clean, 0)
    result = {key: 0 for key in product(flags, clean)}
    changed = 0
    for (x, y), prob in joint.items():
        sent[x] += prob
        received[y] += prob
        changed += prob*(x != y)
        a = alarm[x != y]
        result[0, y] += prob*(1-a)
        result[1, y] += prob*a
    assert changed == (0 if move is None else limit)
    assert sent == clean and prior.margins(received) == prior.margins(clean)
    assert min(result.values()) > 0 and sum(result.values()) == 1
    assert not any(isinstance(v, float) for v in result.values())
    return received, result


def probability(law, bit):
    return sum(p for (b, _), p in law.items() if b == bit)


def example():
    table, original = flow(0)
    swapped, both = flow(0, "swap")
    assert table == swapped and tuple(table.values()) == tuple(
        Q(x, 16) for x in (1, 1, 2, 1, 1, 2, 2, 2, 4))
    assert probability(original, 1) == Q(1, 8)
    assert probability(both, 1) == Q(21, 128)
    assert original[1, (1, 1)]/probability(original, 1) == Q(1, 16)
    assert both[1, (1, 1)]/probability(both, 1) == Q(1, 6)
    # At the same delivered table and same change rate, move the negative cells.
    _, other = flow(0, (-1, 0))
    assert probability(other, 1) == probability(both, 1)
    assert other[1, (1, 1)]/probability(other, 1) == Q(1, 21)
    print("Identical tables. Flag rates 1/8 and 21/128. Conditional ++ 1/16 and 1/6.")
    print("Even holding the latter flag rate fixed, conditional ++ can be 1/21.")


def test_law(z, x, incoming_at_zero):
    p1 = L-z*x
    atoms = [(0, 1-p1-z, (-1, incoming_at_zero)), (1, p1, (1, 0))]
    if z:
        atoms.append((x, z, (1, 0)))
    assert all(p > 0 for _, p, _ in atoms)
    assert sum(r*p for r, p, _ in atoms) == L
    return [(r, p, flow(r, action)[1]) for r, p, action in atoms]


def posterior(atoms, key):
    totals, moment = defaultdict(int), defaultdict(int)
    for r, p, law in atoms:
        for (bit, pair), mass in law.items():
            k = key(bit, pair)
            totals[k] += p*mass
            moment[k] += p*mass*r
    assert sum(totals.values()) == 1
    return {k: (totals[k], moment[k]/totals[k]) for k in totals}


def prices(atoms, frozen=False, blind=False):
    free = posterior(atoms, lambda bit, pair: bit)
    assert all(mean == L for p, mean in free.values())
    cells = posterior(atoms, lambda bit, pair: (bit, pair))
    group = {}
    for (bit, (a, b)), (mass, mean) in cells.items():
        key = bit, a*b
        p, t = group.get(key, (0, mean))
        assert t == mean
        group[key] = p+mass, mean
    cost = svc.decision(L, frozen, blind)
    net = {}
    for bit in flags:
        paid = [(p/free[bit][0], svc.decision(t, frozen, blind))
                for (b, _), (p, t) in group.items() if b == bit]
        net[bit] = [cost[j]-fee-sum(p*d[j] for p, d in paid) for j in range(3)]
    return net, group


def controls():
    # With no changes the free bit is independent. Check the released values.
    for r in (0, half, L, 1):
        _, law = flow(r)
        assert all(p == prior.clean(half, r)[pair]*(alarm[0] if bit else 1-alarm[0])
                   for (bit, pair), p in law.items())
    rows, _, _ = prior.data()
    assert rows["target", "full", False, limit] == {"slope": 0}
    for mode in ("full", "frozen"):
        row = rows["target", mode, False, 0]
        prior.check_prior("target", mode, False, Q(0), "ends", row)
        prior.old.comparator(mode, False, row["slope"])
    # Vary the conditional destination only at rate zero.
    for bit, u in zip(flags, (Q(7, 256), Q(1, 768))):
        atoms = test_law(0, 0, u)
        table = posterior(atoms, lambda b, pair: (b, pair))
        assert all(t == L for (b, _), (_, t) in table.items() if bit == b)
    atoms = test_law(0, 0, Q(1, 128))
    assert all(t == L for _, t in posterior(atoms, lambda bit, pair: pair).values())
    net, group = prices(test_law(0, 0, 0), blind=True)
    assert all(-Q(3, 100) < t-L < Q(3, 100) for _, t in group.values())
    assert max(map(max, net.values())) < -Q(9, 1000)
    print("Clean controls matched. Either flag state alone and unflagged purchase lose the fee.")
    print("Same installation with free refits loses over 0.009 per purchase under the test law.")


def price_check(row, frozen):
    x, z, u = row["X"], row["z"], row["u"]
    p1 = L-z*x
    p0 = 1-z-p1
    close(p1, row["p1"])
    close(p0, row["p0"])
    atoms = test_law(z, x, u/p0)
    net, group = prices(atoms, frozen)
    for bit in flags:
        assert net[bit][0] == -fee and net[bit][1] < -Q(9, 1000)
        close(net[bit][2], 0)
        assert group[bit, 0][1] == L
    for key, prob, shift, sign in (((0, 1), "p", "r", 1), ((0, -1), "q", "s", -1),
                                   ((1, -1), "qq", "t", 1), ((1, 1), "pp", "y", -1)):
        mass, mean = group[key]
        close(mass, row[prob])
        assert sign*(mean-L) > 0
        close(row[shift], 0 if frozen else sign*(mean-L))
    return atoms


def plan(row, take):
    # Infer the unpaid slope from the service primitives at rate 1.
    baseline = svc.baseline(2, half, 1)
    derivative = (baseline-svc.cost(2, L, w+Q(1, 20), half, 1))*20/(1-L)
    for bit, shifts in enumerate(((row["r"], -row["s"]), (-row["y"], row["t"]))):
        buy = take*(row["rho"] if bit else 1)
        unpaid = w+take*row["tilt"]/(derivative*(1-buy))
        assert 0 < unpaid < 1 and 0 < buy < 1
        for i, offset, single in zip(signs, (*shifts, 0), (1-bit, bit, row["coin"])):
            yield bit, i, buy, unpaid, L+offset, single


def service(row, take, q, r):
    score = {}
    before = svc.baseline(2, q, r)
    for bit, i, buy, unpaid, working, single in plan(row, take):
        paid = fee+svc.cost(2, working, single, q, r)
        declined = svc.cost(2, L, unpaid, q, r)
        score[bit, i] = before-raw.avg(buy, paid, declined)
    return score


def gain(law, score):
    return sum(mass*score[b, i*j] for (b, (i, j)), mass in law.items())


def bounds(clean, score):
    # One independent score per original and delivered product.
    # Minimize even over moves that ignore cell capacity and margins.
    unchanged = {i: raw.avg(alarm[0], score[1, i], score[0, i]) for i in signs}
    replacement = {i: raw.avg(alarm[1], score[1, i], score[0, i]) for i in signs}
    base = sum(p*unchanged[i*j] for (i, j), p in clean.items())
    return [base+limit*(replacement[j]-unchanged[i]) for j in signs for i in signs]+[base]


def deploy(row, atoms, mode):
    take = Q(1, 10)
    def curves(r):
        return bounds(prior.clean(half, r), service(row, take, half, r))

    fits = []
    for c, m, end in zip(curves(0), curves(half), curves(1)):
        a = 2*(end+c-2*m)
        assert a > 0
        close(a/take, row["B"])
        b = end-c-a
        vertex = max(0, min(1, -b/(2*a)))
        fits.append((c, b, a, vertex, c+b*vertex+a*vertex**2))
    worst = min(bottom for _, _, _, _, bottom in fits)
    E = min(min(c, c+b+a) for c, b, a, _, _ in fits)
    assert worst < 0 < E
    close(E/take, row["E"])
    close(-worst/take, row["M"])
    close(P*E, row["reduction"])
    close(-P*worst, row["allowance"])
    close(-E/worst, row["slope"])
    close(row["z"]/(1-row["z"]), row["slope"])
    for j, idx in enumerate((3, 4, 5, 9)):
        close(fits[idx][3], row["vertex"+str(j)])
        close((fits[idx][4]-worst)/take, row["slack"+str(j)])
    for r, prob, law in atoms:
        score = service(row, take, half, r)
        value = gain(law, score)
        target = E if r in (0, 1) else worst
        close(value, target)
        if not r:
            # Both destinations must give the same gain at the low endpoint.
            for u in (0, limit):
                close(gain(flow(0, (-1, u))[1], score), E)
        if r == row["X"]:
            extra = service(row, take+Q(1, 10**8), half, r)
            assert -P*gain(law, extra) > row["allowance"]

    grid = {Q(0), half, Q(1)}
    for point in (L, svc.prev["switch_two"], row["X"]):
        grid.update(point+Q(j, 10**8) for j in (-1, 0, 1))
    for p, q in raw.STATES:
        for r in (0, 1):
            x = prior.old.mapped(q, r)
            assert service(row, take, q, r) == service(row, take, half, x)
            assert svc.classes(q, r) == svc.classes(half, x)
        for r in grid:
            x = prior.old.mapped(q, r)
            # Corner checks above extend by affinity of the component bills.
            bill = prior.old.base(q, r)-P*min(c+b*x+a*x*x for c, b, a, _, _ in fits)
            assert bill <= prior.old.base(half, r)-P*worst
            assert bill-raw.informed(2, r) <= prior.old.regret-P*E
    print(mode, "both conditional prices zero within 1e-12, slope", (-E/worst).bounds(12))
    print("Ten quadratics, three contacts, eight populations and excess take-up checked.")


if __name__ == "__main__":
    example()
    controls()
    for mode, row in data().items():
        deploy(row, price_check(row, mode == "frozen"), mode)
    assert prior.old.base(half, L) == raw.informed(2, L)
    raw.profiles({Q(0), half, Q(1), L})
    print("Zero allowance binds at the unaided contact.")
