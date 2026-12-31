"""Second optimizer with literal outcomes, unconditional masses and Python integers."""
from fractions import Fraction as F
from itertools import product
from math import prod

from replay import HIGH, MODELS, RULES, evaluate, read

R, D = 2**17, 2**24
SIZE = 4*8**4
SLOT = D//32*R**3
CREATE = D//64*R**3 + R**2
WRITE = D//256*R**3 + R
FLIP = D//256*R**3 + 1
PAIRS = ("++", "+-", "-+", "--")
SHAPES = [(4, 0), (0, 4), (4, 1), (4, 2), (4, 3), (4, 4), (1, 4), (2, 4), (3, 4)]
TUPLES = [(a, b, u, v) for a, b in SHAPES for u, v in product(range(5), repeat=2)]
I = range(len(TUPLES))
BASE = TUPLES.index((4, 0, 2, 2))


def unpack(v, mass=SIZE):
    v, flips = divmod(v, R)
    v, writes = divmod(v, R)
    v, creates = divmod(v, R)
    return F(v, mass*D), F(creates, mass), F(writes, mass), F(flips, mass)


def error(a, b, d):
    # x is twice the input, both predicted and true labels in thirty-seconds.
    return sum(t*(abs(x)*(a if x > 0 else b)-16*max(0, x*d*f))**2
               for x in (-3, -1, 1, 3) for t, f in ((7, 1), (1, -1)))


ERROR = {(a, b): (error(a, b, 1), error(a, b, -1)) for a, b in product(range(33), repeat=2)}


def matrices(k):
    weights = {d: 8**(4-len(k))*prod(7 if x == y else 1 for x, y in zip(k, d*2))
               for d in PAIRS}
    mass = sum(weights.values())

    def task(j, sign):
        pos = sum(w for d, w in weights.items() if d[j] == "+")
        costs = {uv: (p*pos + q*(mass-pos))*(D//(4*4*8*32**2))*R**3
                 for uv, (p, q) in ERROR.items()}
        # Reflect each task's input identically in both slots.
        uv = [(a*w[j], b*w[j]) if sign == "+" else (b*w[j], a*w[j])
              for a, b, *w in TUPLES]
        single = [costs[x] for x in uv]
        return [[min(costs[0, 0], x, y, costs[a+c, b+e]) for (c, e), y in zip(uv, single)]
                for (a, b), x in zip(uv, single)]

    tasks = {(j, s): task(j, s) for j in (0, 1) for s in "+-"}
    return mass, {s: [[x+y for x, y in zip(l, r)]
                      for l, r in zip(tasks[0, s[0]], tasks[1, s[1]])] for s in PAIRS}


def update(m, cost):
    # Symmetry allows retaining either tuple while replacing its partner.
    best = [min(row)+cost for row in m]
    return [[min(v, best[i], best[j]) for j, v in enumerate(row)] for i, row in enumerate(m)]


def terminal(k, rule, prior):
    size, risks = matrices(k)
    result = {}
    for p in prior:
        singles, doubles = [], []
        for s in prior:
            flips = (p[0] != s[0]) + (p[1] != s[1])
            if flips == 2 and rule != "independent":
                continue
            raw = risks[s]
            single = [row[0] for row in raw]
            fee = size*flips*FLIP
            if flips and rule == "shared":
                moved = raw
            else:
                moved = update(raw, size*WRITE)
                minimum = min(single) + size*WRITE
                single = [min(x, minimum) for x in single]
            singles.append([x+fee for x in single])
            doubles.append([[x+fee for x in row] for row in moved])
        one = list(map(min, zip(*singles)))
        two = [list(map(min, zip(*rows))) for rows in zip(*doubles)]
        result[p] = (one, two, size)
    return result


def opt(h, rule):
    signs = ("++",) if rule == "decline" else PAIRS
    last = [terminal(h+b, rule, signs) for b in PAIRS]
    size, risks = matrices(h)
    preload, branches = [], []
    for s in signs:
        f = s.count("-")
        if rule != "independent" and f > 1:
            continue
        fee = f*size*FLIP
        later = [row[s] for row in last]
        now = risks[s]
        both = [[fee + now[i][j] + sum(t[i][j] for _, t, _ in later) for j in I] for i in I]
        writable = not (f and rule == "shared")
        init = update(both, size*WRITE)[BASE] if writable else both[BASE]
        preload.append(init)
        early = init[0] + size*(2*SLOT+CREATE)
        options = {m: [] for m in ("One", "Wait", "Late")}
        for i in I if writable else (BASE,):
            start = fee + now[i][0] + size*WRITE*(i != BASE)
            no = [one[i] for one, _, _ in later]
            # The zero-output clone can keep its original shape until its
            # first write. All empty tuples have the same value.
            yes = [two[i][0]+mass*(CREATE+SLOT) for _, two, mass in later]
            options["One"].append(start+sum(no))
            options["Late"].append(start+sum(yes))
            options["Wait"].append(start+sum(map(min, no, yes)))
        row = {m: min(x) for m, x in options.items()}
        row.update(Early=early, Adaptive=min(row["Wait"], early))
        branches.append(row)
    return ({m: min(row[m] for row in branches) for m in branches[0]},
            list(map(min, zip(*preload))))


def check(panel, means, rule):
    keys = panel["menus"][rule]
    rows = []
    for h in PAIRS:
        values, preloads = opt(h, rule)
        rows.append((values, preloads))
        if h[0] != h[1]:
            print(rule, h, "One Wait Early before reservation", end=" ")
            for m in ("One", "Wait", "Early"):
                cost = unpack(values[m], SIZE//4)[0] + F(3, 32)+F(12, 8192)
                assert cost == means[h][keys[m]].total()
                print(cost, end=" " if m != "Early" else "\n")
    preload = list(map(sum, zip(*(p for _, p in rows))))
    j = preload.index(min(preload))
    assert panel["policies"][keys["Resident"]]["preload"] == j
    for m, digest in keys.items():
        value = preload[j] if m == "Resident" else sum(b[m] for b, _ in rows)
        cost, splits, writes, flips = unpack(value)
        bill = cost + F(6 if m == "Resident" else 3, 32) + F(12, 8192)
        assert (bill, splits, writes, flips) == means["all"][digest].key()
    print(rule, "six minima and all counts verified, resident preload in quarters", TUPLES[j])


def thresholds(panel, means):
    menus = panel["menus"]
    assert menus["fused"] == menus["independent"]
    print("fused and independent policies identical in all six classes")
    for rule in RULES:
        yes, no = menus[rule], menus["decline"]
        assert yes["Adaptive"] == yes["Wait"] == yes["One"]
        for m in (*MODELS, "Commit"):
            date = "One" if m == "Commit" else m
            if m == "Commit":
                for keys in (yes, no):
                    assert means[keys["One"]].total() < min(means[keys[d]].total()
                                                           for d in ("Early", "Late"))
            take, skip = means[yes[date]], means[no[date]]
            r = (skip.total()-take.total())/3
            assert take.total(r) == skip.total()
            tie = "reserve" if take.key(r) < skip.key() else "decline"
            print(rule, m, "threshold", r, "tie", tie)
            for high, price in enumerate((0, HIGH)):
                chosen = rule if take.key(price) < skip.key() else "decline"
                assert panel["choices"][rule+str(high)][m] == [chosen, date]
    shared = means[menus["shared"]["One"]]
    adaptive = means[menus["decline"]["Adaptive"]]
    fused = means[menus["fused"]["One"]]
    print("shared high price, One minus Adaptive", shared.total(HIGH)-adaptive.total())
    print("shared high price, One saving by reserving", means[menus["decline"]["One"]].total()
          - shared.total(HIGH))
    print("shared minus fused, reserved One loss writes total",
          shared.loss-fused.loss, shared.writes-fused.writes, shared.total()-fused.total())
    assert shared.total()-fused.total() == F(5, 256)-F(399, 2048*256)


def conflict_certificate(panel, means):
    # A legal first action leaves both effective directions aligned. The
    # final write suffices even if either or both second votes reverse.
    confirm = F(43, 50)
    costs = []
    for p, q, i in ((confirm, confirm, 68), (confirm, F(1, 2), 92),
                    (F(1, 2), F(1, 2), 137)):
        a, b, u, v = TUPLES[i]
        z = [F(a*u, 16), F(b*u, 16), F(a*v, 16), F(b*v, 16)]
        costs.append(F(5, 32)*sum((x-y)**2 for x, y in zip(z, (p, 1-p, q, 1-q))))
    conflict = (F(5, 32)*2*((F(25, 32)-F(1, 2))**2 + F(7, 32)**2) + F(1, 256))
    worst = conflict + max(costs) + F(1, 256)
    assert worst < F(5, 64) and max(costs)+F(1, 256) < F(3, 64)
    print("reserved one-slot worst excess bound", worst, "early floor", F(5, 64))

    # Check the exact high-price gap by first pair, using the selected
    # contracts throughout. No change of reservation after seeing pilots.
    from replay import old
    totals = dict.fromkeys(PAIRS, 0)
    for d, word, mass in old["draws"]():
        bills = []
        for rule, model, price in (("shared", "One", HIGH), ("decline", "Adaptive", 0)):
            p = panel["policies"][panel["menus"][rule][model]]
            bills.append(old["path"](p, rule, model, d, word).total(price))
        totals[word[:2]] += mass*(bills[0]-bills[1])
    gaps = {h: totals[h]/(SIZE//4) for h in PAIRS}
    one = means[panel["menus"]["shared"]["One"]]
    adaptive = means[panel["menus"]["decline"]["Adaptive"]]
    assert sum(gaps.values())/4 == one.total(HIGH)-adaptive.total()
    assert gaps["++"] == gaps["--"] == 3*HIGH
    assert gaps["+-"] == gaps["-+"] < 0
    print("high price, shared One minus Adaptive by first pair", gaps)


if __name__ == "__main__":
    panel = read()
    means, _ = evaluate(panel)
    for rule in ("decline", *RULES):
        check(panel, means, rule)
    thresholds(panel, means["all"])
    conflict_certificate(panel, means["all"])
