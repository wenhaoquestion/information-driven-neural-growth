"""Independent integer minimization. No fit routines or conditional risk tables."""
from fractions import Fraction as F
from itertools import product
from math import prod

from replay import read, evaluate

WORDS = ("++", "+-", "-+", "--")
SHAPES = [(4, 0), (0, 4)] + [(4, i) for i in range(1, 5)] + [(i, 4) for i in range(1, 4)]
UNITS = [(a, b, u, v) for a, b in SHAPES for u, v in product(range(5), repeat=2)]
START = UNITS.index((4, 0, 2, 2))
I = range(len(UNITS))
R = 65536
D = 7*4*4*8*32**2
UNIT = D*R**3
SLOT, RENT = UNIT//32, UNIT//112
MAKE, WRITE, FLIP = UNIT//64+R**2, UNIT//256+R, UNIT//256+1
INSTALL = UNIT//64
MASS = 4*8**4


def unpack(value, mass):
    cost, ops = divmod(value, R**3)
    creates, rest = divmod(ops, R**2)
    writes, flips = divmod(rest, R)
    return F(cost, D*mass), F(creates, mass), F(writes, mass), F(flips, mass)


def errors(a, b, direction):
    # Twice the original input and 32 times the label and prediction.
    return sum(w*(abs(x)*(a if x > 0 else b)-16*max(0, x*direction*f))**2
               for x in (-3, -1, 1, 3) for w, f in ((7, 1), (1, -1)))


LOSS = {(a, b): (errors(a, b, 1), errors(a, b, -1))
        for a, b in product(range(33), repeat=2)}


def risk(h):
    """Unconditional integer mass from all four latent pairs at this prefix."""
    weights = {d: 8**(4-len(h))*prod(7 if x == y else 1 for x, y in zip(h, d*2))
               for d in WORDS}
    mass = sum(weights.values())

    def task(j, flip):
        plus = sum(w for d, w in weights.items() if d[j] == "+")
        loss = {t: 7*R**3*(plus*x+(mass-plus)*y) for t, (x, y) in LOSS.items()}
        points = [(b*u[j], a*u[j]) if flip else (a*u[j], b*u[j]) for a, b, *u in UNITS]
        single = [loss[t] for t in points]
        return [[min(loss[0, 0], x, y, loss[a+c, b+d]) for (c, d), y in zip(points, single)]
                for (a, b), x in zip(points, single)]

    a, b = [[task(j, f) for f in (False, True)] for j in (0, 1)]
    return mass, {s: [[x+y for x, y in zip(l, r)]
                      for l, r in zip(a[s[0] == "-"], b[s[1] == "-"])] for s in WORDS}


def update(table, charge):
    # Either keep both tuples or retain exactly one and choose its best partner.
    cost = [min(row)+charge for row in table]
    return [[min(v, cost[i], cost[j]) for j, v in enumerate(row)]
            for i, row in enumerate(table)]


def final(k):
    mass, raw = risk(k)
    prev = {}
    for s in WORDS[:3]:
        # No flip. Compare skip and all writes without any installation.
        single = [row[0] for row in raw[s]]
        cheap = min(single)+mass*WRITE
        one = [min(v, cheap) for v in single]
        two = update(raw[s], mass*WRITE)
        if s == "++":
            prev["advance"] = (one, two)
            # Include even the installation that blocks all final changes.
            price = mass*(INSTALL+RENT)
            prev["consumes"] = ([min(x, y+price) for x, y in zip(one, single)],
                                [[min(x, y+price) for x, y in zip(l, r)]
                                 for l, r in zip(two, raw[s])])
        # One flip retains both tuples. An outside installation without
        # a flip would only add fees to an available no-flip action.
        a, b = [raw[z] for z in WORDS if sum(x != y for x, y in zip(s, z)) == 1]
        for mode, fee in [(s, FLIP)] + ([("outside", FLIP+INSTALL+RENT)] if s == "++" else []):
            price = mass*fee
            prev[mode] = ([min(x, min(y[0], z[0])+price) for x, y, z in zip(one, a, b)],
                          [[min(x, min(y, z)+price) for x, y, z in zip(u, v, w)]
                           for u, v, w in zip(two, a, b)])
    return mass, prev


def first(h):
    mass, raw = risk(h)
    later = [final(h+k) for k in WORDS]
    assert sum(w for w, _ in later) == mass == MASS//4

    def branch(s, state, fee, writable):
        tails = [(w, *v[state]) for w, v in later]
        now = raw[s]
        both = [[mass*fee+now[i][j]+sum(t[i][j] for _, _, t in tails) for j in I] for i in I]
        pre = update(both, mass*WRITE)[START] if writable else both[START]
        early = pre[0]+mass*(2*SLOT+MAKE)
        rows = []
        for i in I if writable else (START,):
            cur = now[i][0] + mass*(fee+WRITE*(i != START))
            no = [t[i] for _, t, _ in tails]
            # Every zero-weight clone gives the same predictions and write options.
            yes = [t[i][0]+w*(SLOT+MAKE) for w, _, t in tails]
            rows.append((cur+sum(no), cur+sum(yes), cur+sum(map(min, no, yes))))
        one, late, wait = map(min, zip(*rows))
        return dict(One=one, Early=early, Late=late, Wait=wait,
                    Adaptive=min(early, wait)) | dict(enumerate(pre))

    def minimum(options):
        return {m: min(t[m] for t in options) for m in options[0]}

    active = minimum([branch(s, s, FLIP*(s != "++"), s == "++") for s in WORDS[:3]])
    out = {("reserved", 0): {k: v+mass*3*RENT for k, v in active.items()},
           ("advance", 0): branch("++", "advance", 0, True)}
    for mode in ("outside", "consumes"):
        defer = branch("++", mode, 0, True)
        base = active if mode == "outside" else branch("++", "++", 0, False)
        install = {k: v+mass*(INSTALL+2*RENT) for k, v in base.items()}
        out[mode, 0] = minimum([defer, install])
        out[mode, 1], out[mode, 2] = defer, install
    return out


def verify(p, means):
    rows = {h: first(h) for h in WORDS}
    scores = {}
    for mode in ("advance", "reserved", "outside", "consumes"):
        def cost(j):
            return sum(rows[h][mode, 0][j] for h in WORDS)

        preload = min(I, key=cost)
        ties = [UNITS[j] for j in I if cost(j) == cost(preload)]
        print(mode, "optimal preloads in quarters after counts, chosen first", ties)
        for m, keys in p["menus"][mode].items():
            index = preload if m == "Resident" else m
            fixed = (6 if m == "Resident" else 3)*SLOT + 12*(UNIT//8192)
            vals = []
            for arm, key in enumerate(keys):
                if m == "Resident":
                    assert p["policies"][key]["preload"] == preload
                total = 0
                for h in WORDS:
                    v = rows[h][mode, arm][index] + MASS//4*fixed
                    assert unpack(v, MASS//4) == means[h][mode, m, arm].key()
                    total += v
                assert unpack(total, MASS) == means["all"][mode, m, arm].key()
                vals.append(total)
            scores[mode, m] = vals[0]
            print(m, "cost creations writes flips", *unpack(vals[0], MASS))
    for rule in ("advance", "outside", "consumes"):
        for m in (*p["menus"][rule], "Commit"):
            dates = ("One", "Early", "Late") if m == "Commit" else (m,)
            options = [(k, d) for k in (rule, "reserved") for d in dates]
            choice = min(options, key=scores.get)
            assert list(choice) == p["choices"][rule][m]
            assert sum(scores[k]//R**3 == scores[choice]//R**3 for k in options) == 1
        print(rule, "all seven advance choices strictly cheapest in their menus")


if __name__ == "__main__":
    panel = read()
    means, _ = evaluate(panel)
    verify(panel, means)
