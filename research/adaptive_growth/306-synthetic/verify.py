"""Second search from #299 with direct latent likelihoods and advance sensing."""
from functools import cache
from fractions import Fraction as F
from itertools import product
from math import prod, lcm

from replay import read, draws, path, mean, observed

WORDS = ("++", "+-", "-+", "--")
SHAPES = [(4, 0), (0, 4)] + [(4, i) for i in range(1, 5)] + [(i, 4) for i in range(1, 4)]
UNITS = [(a, b, u, v) for a, b in SHAPES for u, v in product(range(5), repeat=2)]
START = UNITS.index((4, 0, 2, 2))
I = range(len(UNITS))
R = 2**20
DEN = 4*4*8*32**2
D = lcm(DEN, 13508608, 112)
UNIT = D*R**3
SLOT, RENT = UNIT//32, UNIT//112
MAKE, WRITE, FLIP = UNIT//64+R**2, UNIT//256+R, UNIT//256+1
INSTALL = UNIT//64
EVAL = 687275*(UNIT//13508608)
MASS = 4*8**5
Q = ("0", "A", "B")
MODES = ("unreserved", "reserved")
DATES = ("One", "Early", "Late")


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


@cache
def task(j, numerator, denominator):
    # Conditional risk on the original input. A negative persistent sign
    # exchanges the posterior weights by symmetry of the service distribution.
    cost = {pair: (D//DEN)*R**3*(numerator*x+(denominator-numerator)*y)
            for pair, (x, y) in LOSS.items()}

    def choices(t):
        a, b, *u = t
        x, y = a*u[j], b*u[j]
        return ((0, 0, 0), (x, y, 0), (y, x, denominator*EVAL))

    # Units with identical weights for task j are interchangeable for its cost.
    features = [tuple(choices(t)) for t in UNITS]
    unique = set(features)
    table = {(a, b): min(cost[x+u, y+v]+p+q for x, y, p in a for u, v, q in b)
             for a in unique for b in unique}
    return [[table[a, b] for b in features] for a in features]


def risk(h):
    # One potential extra answer per decision, marginalized if skipped.
    observations = list(enumerate(h[:2]))+list(enumerate(h[4:]))
    if h[2] != "0":
        observations.append((int(h[2] == "B"), h[3]))
    weights = {d: 8**(5-len(observations))*prod(7 if x == d[j] else 1
                                               for j, x in observations)
               for d in WORDS}
    mass = sum(weights.values())
    tasks = {}
    for j, sign in product(range(2), "+-"):
        yes = sum(w for d, w in weights.items() if d[j] == sign)
        p = F(yes, mass)
        tasks[j, sign] = task(j, p.numerator, p.denominator)
    totals = {}
    for s in WORDS:
        a, b = (tasks[j, s[j]] for j in (0, 1))
        den = [F(sum(w for d, w in weights.items() if d[j] == s[j]), mass).denominator
               for j in (0, 1)]
        u, v = (mass//d for d in den)
        totals[s] = [[u*x+v*y for x, y in zip(l, r)] for l, r in zip(a, b)]
    return mass, totals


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
            # Include even the installation that blocks all final changes.
            price = mass*(INSTALL+RENT)
            prev["unreserved"] = ([min(x, y+price) for x, y in zip(one, single)],
                                [[min(x, y+price) for x, y in zip(l, r)]
                                 for l, r in zip(two, raw[s])])
        a, b = [raw[z] for z in WORDS if sum(x != y for x, y in zip(s, z)) == 1]
        price = mass*FLIP
        prev[s] = ([min(x, min(y[0], z[0])+price) for x, y, z in zip(one, a, b)],
                   [[min(x, min(y, z)+price) for x, y, z in zip(u, v, w)]
                    for u, v, w in zip(two, a, b)])
    return mass, prev


def first(h):
    mass, raw = risk(h)
    later = [final(h+k) for k in WORDS]
    assert sum(w for w, _ in later) == mass

    def branch(s, state, fee, writable):
        tails = [(w, *v[state]) for w, v in later]
        now = raw[s]
        both = [[mass*fee+now[i][j]+sum(t[i][j] for _, _, t in tails) for j in I] for i in I]
        pre = update(both, mass*WRITE)[START] if writable else both[START]
        early = pre[0]+mass*(2*SLOT+MAKE)
        rows, differences = [], []
        for i in I if writable else (START,):
            cur = now[i][0] + mass*(fee+WRITE*(i != START))
            no = [t[i] for _, t, _ in tails]
            # Every zero-weight clone gives the same predictions and write options.
            yes = [t[i][0]+w*(SLOT+MAKE) for w, _, t in tails]
            rows.append((cur+sum(no), cur+sum(yes), cur+sum(map(min, no, yes))))
            differences.append(tuple(a//R**3-b//R**3 for a, b in zip(yes, no)))
        one, late, wait = map(min, zip(*rows))
        if state == "unreserved" or fee == INSTALL+2*RENT:
            for (_, _, v), diffs in zip(rows, differences):
                if v//R**3 == wait//R**3:
                    witnesses.append((v//R**3, diffs))
        return dict(One=one, Early=early, Late=late, Wait=wait,
                    Adaptive=min(early, wait)) | dict(enumerate(pre))

    def minimum(options):
        return {m: min(t[m] for t in options) for m in options[0]}

    witnesses = []
    active = minimum([branch(s, s, FLIP*(s != "++"), s == "++") for s in WORDS[:3]])
    defer = branch("++", "unreserved", 0, True)
    install = branch("++", "++", INSTALL+2*RENT, False)
    off = minimum([defer, install])
    gaps = [g for value, g in witnesses if value == off["Wait"]//R**3]
    timing = "".join("".join(sorted({("L" if g < 0 else "K" if g > 0 else "=")
                                     for g in col}))+" " for col in zip(*gaps)).strip()
    return mass, {"reserved": {k: v+mass*3*RENT for k, v in active.items()},
                  "unreserved": off}, (len(gaps), timing)


def verify(p):
    rows = {}
    cases = list(draws())
    n = 0
    print("Unreserved after sensing. First minus wait, optimal Wait openings,",
          "last decision (++ +- -+ --), K keep, L create, = tie")
    for pair, q in product(WORDS, Q):
        prefixes = [pair+q+s for s in ("." if q == "0" else "+-")]
        for h in prefixes:
            weight, totals, timing = first(h)
            rows[h] = weight, totals
            off = totals["unreserved"]
            delta = unpack(off["Early"], weight)[0]-unpack(off["Wait"], weight)[0]
            print(h, delta, *timing)
            for mode, plans in p["plans"].items():
                for name in plans:
                    index = int(name) if name.isdigit() else name
                    fixed = (6 if name.isdigit() else 3)*SLOT + 12*(UNIT//8192)
                    value = totals[mode][index]+weight*(fixed+(q != "0")*(UNIT//64))
                    sample = [(w, path(plans[name][h], mode, name, d, observed(raw, q), False))
                              for d, raw, w in cases if observed(raw, q).startswith(h)]
                    assert sum(w for w, _ in sample) == 8*weight
                    assert unpack(value, weight) == mean(sample).key(), (mode, name, h)
                    n += 1
        assert sum(rows[h][0] for h in prefixes) == MASS//4
    print("Verified sealed conditional optima and counts", n)

    # Enumerate whole maps, with no minimization within an advance choice.
    @cache
    def menu(mode, name):
        fees = (6 if isinstance(name, int) else 3)*SLOT+12*(UNIT//8192)
        return {(pair, q): MASS//4*(fees+(UNIT//64)*(q != "0"))
                + sum(r[mode][name] for h, (_, r) in rows.items() if h[:3] == pair+q)
                for pair, q in product(WORDS, Q)}

    for regime in ("none", "fixed", "selective"):
        maps = {"none": ["0000"], "fixed": [q*4 for q in Q],
                "selective": list(map("".join, product(Q, repeat=4)))}[regime]
        print(regime, len(maps), "maps in ++ +- -+ -- order. Cost, creates, writes, flips.",
              "All advance cost ties (mode, date or preload, map)")
        for m in (*DATES, "Wait", "Adaptive", "Commit", "Resident"):
            names = {"Commit": DATES, "Resident": I}.get(m, (m,))
            offers = []
            for mode, name in product(MODES, names):
                table = menu(mode, name)
                for query in maps:
                    val = sum(table[x] for x in zip(WORDS, query))
                    offers.append((val, mode, str(name), query))
            v, mode, name, query = min(offers, key=lambda x: x[0])
            c = p["contracts"][regime][m]
            assert (name, mode, dict(zip(WORDS, query))) == (c["name"], c["mode"], c["query"])
            selected = []
            for d, raw, w in cases:
                word = observed(raw, c["query"][raw[:2]])
                plan = p["plans"][mode][name][word[:4]]
                selected.append((w, path(plan, mode, name, d, word, False)))
            assert unpack(v, MASS) == mean(selected).key()
            ties = [pick for value, *pick in offers if value//R**3 == v//R**3]
            print(m, *unpack(v, MASS), *ties)
            if regime == "fixed" and m == "Adaptive":
                for q in Q:
                    opt = min(x[0] for x in offers if x[3] == q*4)
                    print("Forced", q, unpack(opt, MASS)[0])


if __name__ == "__main__":
    verify(read())
