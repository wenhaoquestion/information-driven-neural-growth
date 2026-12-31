"""Round 018. Exact standby prices and checks on five released studies."""

import csv
import json
import subprocess
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product
from pathlib import Path


PINS = {
    237: ("a8b585baa369674c081ac2f9750e3d025fd32159", "232-synthetic"),
    238: ("e991324d9259a03ff50763793a409948241a48f8", "235-formal"),
    239: ("89dedd6aa3acfcd4f28da7e5d9bff10741e7c21c", "234-theory"),
    240: ("a74a3aae8e0801cdc5cc8b81baec983fed97a410", "236-discovery"),
    241: ("2de14943e3e66c9cc7e8298dbc57b07f65ca93ca", "233-mechanism"),
}


def blob(pr, name):
    head, folder = PINS[pr]
    return subprocess.check_output(
        ["git", "cat-file", "blob", f"{head}:research/adaptive_growth/{folder}/{name}"],
        cwd=Path(__file__).resolve().parent,
    )


def table(pr, name):
    return json.loads(blob(pr, name), parse_float=Q)


def lines_for(pr, name):
    return blob(pr, name).decode().splitlines()


# Intercepts and slopes in units of 1/10240, omitting three base slot
# payments and the common search until the end. Only b varies here.
S = 10240
WRITE, SPLIT, SLOT, SEARCH = S//256, S//64, S//32, 3*S//2048
SIGNS = list(product((1, -1), repeat=2))
U = list(product((1, -1), range(5), range(5)))
N = len(U)
START = U.index((1, 2, 2))
CLONE = [U.index((s, 0, 0)) for s, _, _ in U]
ZERO = ((0, 0),)
ALL = range(N)
PAIRS = range(N*N)


def cross(left, right):
    return Q(right[0]-left[0], left[1]-right[1])


def envelope(lines):
    # Cheapest intercept at each slope. Retain open segments on [0,1].
    low = {}
    for c, d in lines:
        if d not in low or c < low[d]:
            low[d] = c
    if len(low) == 1:
        d = next(iter(low))
        return ((low[d], d),)
    stack = []
    for d in sorted(low, reverse=True):
        line = low[d], d
        while stack:
            x = cross(stack[-1], line)
            if x > 0 and (len(stack) == 1 or x > cross(*stack[-2:])):
                break
            stack.pop()
        stack.append(line)
    while len(stack) > 1 and cross(*stack[-2:]) >= 1:
        stack.pop()
    return tuple(stack)


def add(components):
    total = ZERO
    for w, lines in components:
        total = envelope((x+w*c, y+w*d) for x, y in total for c, d in lines)
    return total


def choice(*options):
    return envelope((v+fee, d) for fee, lines in options for v, d in lines)


def visible(i, j, mask):
    out = [0]*4
    used = 0
    for k, unit in enumerate((U[i], U[j])):
        for t in (0, 1):
            if mask >> (2*k+t) & 1:
                out[2*t+(unit[0] < 0)] += unit[t+1]
                used |= 1 << k
    return used, tuple(out)


MASKS = [set(visible(i, j, m) for m in range(16)) for i in ALL for j in ALL]


def positive(s, t):
    # 800 times the predictive probability of a positive vote.
    if t is None:
        return 625 if s == 1 else 175
    return 400 if s != t else (688 if s == 1 else 112)


def stage(first, second, future):
    # future[k] already includes the future conditional mass, summing to w.
    w = 1024 if second is None else 1
    if second is None:
        second = (None, None)
    prices = []
    for s, t in zip(first, second):
        p = positive(s, t)
        prices.append([[100*(a*a+b*b+16)-p*a-(800-p)*b
                        for b in range(9)] for a in range(9)])
    A, B = prices
    skip, change0, change1 = [], [], []
    for k, outputs in enumerate(MASKS):
        best = [10**8]*4
        for use, (a, b, c, d) in outputs:
            best[use] = min(best[use], A[a][b]+B[c][d])
        none, only0, only1, both = best
        for out, fee, idle, full in (
            (skip, 0, min(none, only0, only1), both),
            (change0, WRITE, min(none, only0), min(only1, both)),
            (change1, WRITE, min(none, only1), min(only0, both)),
        ):
            candidates = ((fee+idle, SLOT), (fee+full+SLOT, 0))
            out.append(add(((w, candidates), (1, future[k]))))

    # Include a paid rewrite of an unchanged unit in the row/column
    # minima. Skipping the write always dominates that extra option.
    col = [envelope(l for i in ALL for l in change0[i*N+j]) for j in ALL]
    row = [envelope(l for j in ALL for l in change1[i*N+j]) for i in ALL]
    dual = [choice((0, skip[i*N+j]), (0, col[j]), (0, row[i])) for i in ALL for j in ALL]

    def single(tail):
        raw = []
        for i, (s, a, b) in enumerate(U):
            def cost(price, z):
                return min(price[0][0], price[z][0] if s == 1 else price[0][z])
            now = w*(cost(A, a)+cost(B, b))
            raw.append(tuple((now+c, d) for c, d in tail[i]))
        pay = envelope((v+w*WRITE, d) for lines in raw for v, d in lines)
        return [choice((0, r), (0, pay)) for r in raw]

    return dual, single


def grow(pair, w):
    return [tuple((c+w*SPLIT, d) for c, d in pair[i*N+CLONE[i]]) for i in ALL]


def options():
    initial = []
    for first in SIGNS:
        paths = []
        for second in SIGNS:
            w = (25 if first[0] == second[0] else 7)*(25 if first[1] == second[1] else 7)
            dual, single = stage(first, second, [ZERO]*(N*N))
            one = single([ZERO]*N)
            late = grow(dual, 1)
            flex = [choice((0, x), (0, y)) for x, y in zip(one, late)]
            paths.append((w, (dual, one, late, flex)))
        assert sum(w for w, _ in paths) == 1024

        def future(t, states):
            return [add((w, r[t][i]) for w, r in paths) for i in states]

        dual, single = stage(first, None, future(0, PAIRS))
        resident = dual[START*N:(START+1)*N]
        early = grow(dual, 1024)[START]
        one, late, wait = [single(future(t, ALL))[START] for t in (1, 2, 3)]
        initial.append([one, early, late, choice((0, wait), (0, early)), *resident])

    models = [add((1, r[k]) for r in initial) for k in range(4+N)]
    one, early, late, flex = models[:4]
    resident = envelope(l for plan in models[4:] for l in plan)
    commit = choice((0, one), (0, early), (0, late))
    return dict(One=one, Resident=resident, Split=flex, Early=early, Late=late, Commit=commit)


UNIT = S*4096
BASE_COST = Q(3*SLOT+SEARCH, S)
SEARCH_FEE = Q(SEARCH, S)


def bill(lines, b):
    return BASE_COST + min(Q(c, UNIT)+b*Q(d, UNIT) for c, d in lines)


def knots(lines):
    return [Q(0)] + [cross(x, y) for x, y in zip(lines, lines[1:])] + [Q(1)]

# Independent point checks. Recover each risk from fresh test signs and
# magnitudes, then enumerate actual next states for each source pair.
def raw_risk(votes):
    masses = []
    for d in (1, -1):
        w = 1
        for v in votes:
            w *= 7 if d == v else 1
        masses.append(w)
    row = {}
    for pos, neg in product(range(9), repeat=2):
        num = 0
        for d, weight in zip((1, -1), masses):
            for x in (-3, -1, 1, 3):  # twice the actual input
                yhat = (pos if x > 0 else neg)*abs(x)  # eighths
                for sign, freq in ((d, 7), (-d, 1)):
                    num += weight*freq*(yhat-4*max(0, sign*x))**2
        loss = Q(num*S, sum(masses)*8*4*64*4)
        assert loss.denominator == 1
        row[pos, neg] = int(loss)
    return sum(masses), row


def direct_inputs():
    risks = {v: raw_risk(v) for n in (1, 2) for v in product((1, -1), repeat=n)}
    forecasts = []
    for x, y in product(U, repeat=2):
        possible = []
        for ca, cb, da, db in product((0, 1), repeat=4):
            p = (ca or cb, da or db)
            coefficients = tuple(tuple(sum(m*u[t] for m, u in zip(bits, (x, y)) if u[0] == s)
                                       for s in (1, -1))
                                 for t, bits in ((1, (ca, da)), (2, (cb, db))))
            possible.append((p, coefficients))
        forecasts.append(possible)

    for first in SIGNS:
        block = []
        for second in SIGNS + [()]:
            votes = list(zip(first, second)) if second else [(d,) for d in first]
            (u, a), (v, b) = [risks[seq] for seq in votes]
            mass = u*v//4 if second else 1024
            assert (mass*4 == u*v if second else u*v == 64)
            one = []
            for sign, x, y in U:
                def loss(t, z):
                    k = (z, 0) if sign == 1 else (0, z)
                    return min(t[0, 0], t[k])
                one.append(loss(a, x)+loss(b, y))
            pair = []
            for outputs in forecasts:
                c = [10**7]*4
                for (left, right), (m, n) in outputs:
                    k = left + 2*right
                    c[k] = min(c[k], a[m]+b[n])
                pair.append(tuple(c))
            block.append((mass, one, pair))
        assert sum(x[0] for x in block[:-1]) == block[-1][0] == 1024
        yield block


def direct(inputs, b):
    den = b.denominator
    idle, full, write = SLOT*b.numerator, SLOT*den, WRITE*den
    def step(data, tails):
        w, one, pair = data
        zero = (0,)*(N*N)
        def singles(tail):
            after = [v*w*den + t for v, t in zip(one, tail)]
            return [min(v, min(after)+write*w) for v in after]
        fullcost = full*w
        both, left, right = [], [], []
        for (empty, use_l, use_r, use_both), rem in zip(pair, tails[0] if tails else zero):
            c = min(empty, use_l, use_r)
            both.append(rem+min(w*(c*den+idle), w*use_both*den+fullcost))
            left.append(rem+w*(write+min(min(empty, use_l)*den+idle, min(use_r, use_both)*den+full)))
            right.append(rem+w*(write+min(min(empty, use_r)*den+idle, min(use_l, use_both)*den+full)))
        paid = []
        for k in PAIRS:
            x, y = divmod(k, N)
            best = both[k]
            for z in ALL:
                if z != x and left[z*N+y] < best:
                    best = left[z*N+y]
                if z != y and right[x*N+z] < best:
                    best = right[x*N+z]
            paid.append(best)
        add_now = [paid[i*N+U.index((U[i][0], 0, 0))]+w*SPLIT*den for i in ALL]
        only = singles(tails[1] if tails else zero)
        if not tails:
            return paid, only, add_now, list(map(min, only, add_now))
        wait = singles(tails[3])
        return [only[START], add_now[START], singles(tails[2])[START],
                min(add_now[START], wait[START]), *paid[START*N:(START+1)*N]]

    plans = []
    for block in inputs:
        ends = [step(row, None) for row in block[:-1]]
        tails = [[sum(c) for c in zip(*part)] for part in zip(*ends)]
        plans.append(step(block[-1], tails))
    vals = [BASE_COST+Q(sum(v), den*UNIT) for v in zip(*plans)]
    return dict(One=vals[0], Early=vals[1], Late=vals[2], Split=vals[3],
                Resident=min(vals[4:]), Commit=min(vals[:3]))


def region():
    r = options()
    M = 2**20
    display = {
        "One": [(439132, 0)],
        "Resident": [(375635, 34784), (375845, 26384), (381466, 18192), (386091, 13192)],
        "Split": [(392518, 2800), (392588, 0)],
        "Early": [(399128, 31984), (399268, 26384)],
        "Late": [(428644, 21200), (428924, 10000)],
    }
    assert r["Commit"] == r["Early"]
    for name, pieces in display.items():
        lines = r[name]
        coeff = [(M*(BASE_COST+Q(c, UNIT)), Q(M*d, UNIT)) for c, d in lines]
        assert coeff == pieces
        print(name, "knots", *knots(lines), "coefficients", pieces)
    primary = {x.split()[0]: Q(x.split()[-2]) for x in lines_for(237, "results.txt")[2:7]}
    for name, key in zip(display, ("One", "Resident", "Split", "1", "2")):
        assert bill(r[name], 1) + Q(name == "Resident", 32) == primary[key]

    points = sorted({x for v in r.values() for x in knots(v)})
    def threshold(b, discount=0):
        return 32*(bill(r["Split"], b)-bill(r["Resident"], b)+discount)

    for b in points:
        assert bill(r["One"], b) - SEARCH_FEE > bill(r["Split"], b)
        assert bill(r["Commit"], b) - bill(r["Split"], b) >= Q(3305, 524288)
    assert all(threshold(x) > threshold(y) for x, y in zip(points, points[1:]))
    for fee, diagonal, right in [(0, Q(16743, 59152), Q(16743, 26384)),
                                  (SEARCH_FEE, Q(18279, 59152), Q(12658, 18192))]:
        assert threshold(diagonal, fee) == diagonal and threshold(right, fee) == 0
        print("fixed search discount", fee, "diagonal", diagonal, "b at a=0", right,
              "a at b=0", threshold(0, fee))
    direct_data = list(direct_inputs())
    for b in points + [Q(16743, 59152)]:
        checks = direct(direct_data, b)
        assert checks == {k: bill(v, b) for k, v in r.items()}
        print("direct check", b, "all six values agree")


def grouped_reads():
    text = lines_for(238, "results.txt")
    bills = {}
    for name in ("keep", "refresh"):
        bills[name] = [int(row.split()[-1]) for row in text if row.startswith(name+" millionths ")]
        assert len(bills[name]) == 16
    paper = lines_for(238, "README.md")
    start = paper.index("| Groups | Cap | Keep | Refresh | Separate | Prior | Walk | Guess |")+2
    for k in range(16):
        groups, cap, keep, refresh, separate, prior, walk, guess = [
            Q(x.strip()) for x in paper[start+k].strip("|").split("|")]
        assert groups == k//4+1 and cap == (504, 636, 764, 1660)[k % 4]
        assert bills["keep"][k] == 10**6*keep and bills["refresh"][k] == 10**6*refresh
        assert separate == Q(min(v[12+k % 4] for v in bills.values()), 10**6)
        assert walk < min(keep, refresh, separate, prior, guess)
        if groups < 4:
            assert keep < refresh
    refinement, = [r for r in text if r.startswith("conditional bill 3 501 ")]
    assert round(10**6*Q(refinement.split()[4])) == 324388914 < bills["keep"][0]
    print(238, "32 menu prices and 16 comparisons, conditional refinement at peak 501")


def targeted_audit():
    rows = list(csv.reader(lines_for(239, "witness.csv")))[1:]
    assert len(rows) == 104
    reports = []
    for endpoint in (0, 1):
        observed, clean, mass = (defaultdict(Q) for _ in range(3))
        for row in rows:
            r, a, b, x, y, warn, audit = map(int, row[:-1])
            if r != endpoint:
                continue
            p = Q(row[-1])
            assert p > 0 and warn in (0, 1) and audit in (0, 1)
            assert {a, b, x, y} <= {-1, 0, 1}
            changed = int((a, b) != (x, y))
            mass[changed, warn, audit != changed] += p
            observed[x, y, warn, audit] += p
            clean[a, b] += p
        assert sum(observed.values()) == 1 and len(observed) == 36
        for changed, prob, warning in ((0, Q(15, 16), Q(1, 8)), (1, Q(1, 16), Q(3, 4))):
            total = [v for (c, w, e), v in mass.items() if c == changed]
            assert sum(total) == prob
            assert sum(v for (c, w, e), v in mass.items() if c == changed and w) == prob*warning
            assert sum(v for (c, w, e), v in mass.items() if c == changed and e) == prob/10
        # Fair-source vote has mass (1,2,1)/4. Under retention the
        # nonzero-sign probabilities co-vary by plus or minus (3/16)^2.
        for a, b in product((-1, 0, 1), repeat=2):
            assert clean[a, b] == Q((2-abs(a))*(2-abs(b)), 16)+Q(9*endpoint*a*b, 256)
        for pos, sign in product((0, 1), (-1, 0, 1)):
            assert sum(p for k, p in observed.items() if k[pos] == sign) == Q(2-abs(sign), 4)
        reports.append(observed)
    assert reports[0] == reports[1]
    cut = {mode: (Q(lo), Q(hi)) for mode, name, lo, hi in csv.reader(lines_for(239, "certificate.csv"))
           if name == "error"}
    assert cut["fixed"][1] < Q(".0014") < cut["hidden"][0] < cut["hidden"][1]
    assert cut["hidden"][1] < Q(".00155") < cut["full"][0] < cut["full"][1] < Q(".001579")
    print(239, "104 masses, 36 identical report probabilities and three thresholds")


def stopping():
    ledger = table(240, "stop.json")

    def mass(s):
        return Q(3**s.count("1")+3**s.count("0"), 2*4**len(s))

    for mode in ("fixed", "editable"):
        data = ledger[mode]
        assert len(data["nodes"]) == 7
        for s, node in data["nodes"].items():
            tails = [s+"".join(y) for y in product("01", repeat=3-len(s))]
            stop, buy = [], []
            for service in data["service"]:
                def cost(t):
                    return Q(service[3+t.count("1")-t.count("0")])
                stop.append(cost(s))
                buy.append(Q(3-len(s), 16)+sum(mass(t)*cost(t) for t in tails)/mass(s))
            assert list(map(Q, node["stop"])) == stop
            assert list(map(Q, node["buy"])) == buy
            assert stop[0]-buy[1] == Q(node["margin"]) > 0
        assert Q(data["nodes"]["11"]["margin"]) > Q(".001566")
    assert mass("111") == mass("000") == Q(7, 32)
    assert [len(ledger["classes"][k]) for k in ("tie", "strict", "open")] == [10, 8, 8]
    assert Q(ledger["saving"][0]) == Q(6193569, 358400000000)
    print(240, "14 strict continuation decisions and counts for 26 common trees")


def switching():
    rows = list(csv.DictReader(lines_for(241, "bounds.csv")))
    assert [int(r["k"]) for r in rows] == list(range(19))
    sizes = [2 if a == abs(b) else 4 for a in (1, 3, 5) for b in range(-a, a+1, 2)]
    for k, row in enumerate(rows):
        x, y = (list(map(int, row[key])) for key in ("outside", "inside"))
        assert len(x) == len(y) == len(sizes)
        assert all(max(i, j) <= n for i, j, n in zip(x, y, sizes))
        straight = sum(abs(i-j) for i, j in zip(x, y))
        reverse = sum(abs(i+j-n) for i, j, n in zip(x, y, sizes))
        assert min(straight, reverse) <= k
    lower = [Q(r["lower_micro"]) for r in rows]
    upper = [Q(r["upper_micro"]) for r in rows]
    assert lower == sorted(lower) and all(a <= b for a, b in zip(lower, upper))
    assert 0 < lower[1] <= upper[1] == Q(".85")
    assert all(lower[k] < 1 < upper[k] for k in range(2, 6))
    assert lower[6] > Q("1.04033575") and lower[18] > Q("1.20837850")
    print(241, "19 printed budget bounds and aligned count distances, unresolved 2 through 5")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    region()
    grouped_reads()
    targeted_audit()
    stopping()
    switching()
