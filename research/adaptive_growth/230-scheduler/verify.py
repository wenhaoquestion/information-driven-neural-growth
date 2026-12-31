"""Round 017. Price one score indicator and check five released results."""

import csv
import json
import re
import subprocess
from fractions import Fraction as Q
from hashlib import sha256
from itertools import accumulate, product
from pathlib import Path


PINS = {
    225: ("da6aa21c48d62bfd5f4ba1ba946f18c7540679c4", "220-synthetic"),
    226: ("575388aa1d2bb86dde79084c196209b33f369122", "222-theory"),
    227: ("ed71453dbe5eb840c42c2d8de4713e09c820be31", "223-formal"),
    228: ("cc5db6cc0bcfa24b82110d6d8d7d66a4e9238739", "221-mechanism"),
    229: ("8b8183261aa01f66b16a4f5b690e4ceb0e8c169e", "224-discovery"),
}


def blob(pr, name, sibling=False):
    head, folder = PINS[pr]
    path = name if sibling else f"{folder}/{name}"
    return subprocess.check_output(
        ["git", "cat-file", "blob", f"{head}:research/adaptive_growth/{path}"],
        cwd=Path(__file__).resolve().parent,
    )


def table(pr, name):
    return json.loads(blob(pr, name), parse_float=Q)


def lines(pr, name):
    return blob(pr, name).decode().splitlines()


SCALE = 10**44
ORBIT = [(a, b) for a in (1, 3, 5) for b in range(-a, a+1, 2)]
N = tuple(2 if a == abs(b) else 4 for a, b in ORBIT)
GATE = tuple(n * (b < 0) for n, (a, b) in zip(N, ORBIT))
FLIP = [ORBIT.index((a, -b)) for a, b in ORBIT]
GRID = range(1, 100)
BAND = range(60, 70)


def units(value):
    v = value * SCALE
    assert v.denominator == 1
    return int(v)


def micro(total, count=99):
    return Q(total * 10**6, count * SCALE)


def prior(name):
    data = blob(228, name, sibling=True)
    assert f"{sha256(data).hexdigest()}  ../{name}" in lines(228, "inputs.sha256")
    return data.decode()


def read():
    prices = {}
    for name in ("197-mechanism/fine.csv", "209-mechanism/tight.csv"):
        data = list(csv.reader(prior(name).splitlines()))[1:]
        assert len(data) == (100 if not prices else 54)
        for row in data:
            i, q = map(int, row[:2])
            z = units(Q(row[5]) + Q("6.604999") + Q(q, 50))
            cols = [tuple(units(Q(s)/n) for s, n in zip(row[j:j+12], N))
                    for j in range(6, min(54, len(row)), 12)]
            if len(cols) == 2:
                base, old, _ = prices[i, q]
                assert z == base
                cols.extend(old[2:])
            totals = [sum(a*n for a, n in zip(c, N)) for c in cols]
            assert len(totals) == 4
            prices[i, q] = z, cols, totals
    rows = list(csv.DictReader(lines(228, "panel.csv")))
    assert [int(r["score"]) for r in rows] == list(GRID)
    panel = {}
    for i in GRID:
        j = max(i, 100-i)
        a, b = [prices[j, q] for q in (0, 1)]
        score = min(z-max(t) for z, _, t in (a, b))
        r = rows[i-1]
        pad = SCALE // 10**12
        assert abs(units(Q(r["score_floor"])) - score) < pad
        g, h = [units(Q(r[k+"_upper"])) + pad for k in ("gate", "flag")]
        assert (h < g if j in BAND else h == g)
        panel[i] = (a, b), score, g, h
    assert all(panel[i] == panel[100-i] for i in GRID)
    return panel


def vertices():
    for mask in range(2048):
        yield tuple(n * (mask >> k & 1) for k, n in enumerate(N))
    for k in range(12):
        x = list(GATE)
        x[k] += 1 if x[k] == 0 else -1
        yield tuple(x)


def distinct(branch, x):
    z, cols, totals = branch
    left = [sum(a*b for a, b in zip(c, x)) for c in cols]
    right = [v-u for v, u in zip(totals, left)]
    lo = z-max(left)-max(right)
    k = left.index(max(left))
    if k >= 2 or right[k] != max(right):
        return lo

    def divert(t):
        side = t[k]-max(t[1-k], t[2])
        assert side % 4 == 0
        return min(t[k]-t[3], side//4)

    return lo + min(divert(left), divert(right))


def faces():
    # Orient the two smallest-magnitude orbit counts by complementation.
    # Equal counts need only their common endpoints. The others are integers.
    for u, v in ((0, 0), (0, 1), (1, 2), (0, 2)):
        for rest in product(*[(0, n) for n in N[2:]]):
            yield u, v, *rest


def scan():
    panel = read()
    out = {}
    for x in dict.fromkeys((*vertices(), *faces())):
        rev = tuple(x[k] for k in FLIP)
        g, h, absolute = [0], [0], [0]
        for i in GRID:
            branches, score, ug, uh = panel[i]
            d = min(distinct(b, x if i >= 50 else rev) for b in branches)
            absolute.append(min(score, d))
            g.append(min(max(0, score-ug), d-ug))
            h.append(min(max(0, score-uh), d-uh))
        out[x] = g, h, absolute
    return out


def score_only():
    # Use the earlier feasible Score program, including the upper allowance.
    cost = {}
    seen = set()
    for r in csv.DictReader(prior("197-mechanism/fixed.csv").splitlines()):
        if r["kind"] != "Score":
            continue
        i, k, q = (int(r[key]) for key in ("score", "code", "ask"))
        assert (i, k) not in seen and q == int(i <= 82)
        seen.add((i, k))
        a, b = [Q(t, 5) for t in ORBIT[k]]
        p = Q(i, 100)
        P, M, A, B, x, y = [Q(r[t]) for t in ("P", "Q", "U", "V", "new_pos", "new_neg")]
        old = (P+M)*(a*a+b*b)-2*((a+b)*A+(a-b)*B)
        new = (P*x+M*y+(P+M)*(p*x+(1-p)*y))/2
        cost[i] = cost.get(i, Q("6.6050002")+Q(q, 50)) + old + new
    assert seen == set(product(range(50, 100), range(12)))
    return [0] + [units(cost[max(i, 100-i)]) for i in GRID]


def show(*args):
    print(*(f"{float(t):.9f}" if isinstance(t, Q) else t for t in args))


def lower(out):
    # A common optimum satisfies sum C_G <= 0. Evaluate concave
    # objectives on whole faces, never just on feasible-looking corners.
    cells = [[] for _ in range(3)]
    for x in faces():
        cells[x[1]-x[0]].append(out[x])
    assert list(map(len, cells)) == [1024, 2048, 1024]
    equal = micro(min(sum(g) for g, h, _ in cells[0]))
    assert equal > Q("0.01506")
    show("equal counts excluded by", equal)

    def bound(group, k):
        def adjusted(row):
            g, h, _ = row
            pair = sum(h[i]+h[100-i] for i in group)
            return 50*pair + (len(group)*sum(g) if k == 1 else 0)
        return micro(min(map(adjusted, cells[k])), 9900)

    best = []
    for group in [BAND] + [(i,) for i in BAND]:
        a, b = (bound(group, k) for k in (1, 2))
        val = min(a, b)
        assert val > 0
        show("band" if len(group) > 1 else group[0], a, b, "flat", val, "active", val*99/len(group))
        if len(group) == 1:
            best.append((val, group[0]))
        else:
            band = val
    show("best singleton lower", *max(best))
    local = []
    for i in BAND:
        for j in range(i, 70):
            group = range(i, j+1)
            val = min(bound(group, k) for k in (1, 2))
            local.append((val*99/len(group), group[0], group[-1], val))
    show("strongest active floor within band", *max(local))
    assert Q("1.16279") < band < Q("1.16280")
    assert max(best)[0] > Q(".12570") and max(best)[1] == 63
    assert max(local)[1:3] == (62, 63) and max(local)[0] > Q("12.8369")
    return band, max(best)[0]


def upper(out):
    # Price both branches relative to Gate. Isolate its actual zero gap.
    rows = [out[x] for x in vertices() if x != GATE]
    assert len(rows) == 2059
    diff = micro(min(sum(h) for _, h, _ in rows))
    assert Q("0.84450") < diff < Q("0.84452")
    show("non-Gate vs Hybrid floor after padding", diff)
    prefix = [list(accumulate(g)) for g, _, _ in rows] + [[0]*100]
    # Alternatively extend either partition to every score. The newly
    # covered scores can always duplicate the Score table.
    score = score_only()
    assert Q("5.04358360") < Q(sum(score), SCALE*99) < Q("5.04358361")
    rows.append(out[GATE])
    gap = [0] + [score[i]-min(l[i] for _, _, l in rows) for i in GRID]
    assert min(gap) == 0 and max(gap) == gap[50]
    value = list(accumulate(gap))

    def interval(i, j):
        a = max(x[i-1]-x[j] for x in prefix)
        b = max(x[j]-x[i-1]-x[-1] for x in prefix)
        c = value[j]-value[i-1]
        return micro(min(a+b, c, value[-1]-c))

    result = {(i, j): interval(i, j) for i in GRID for j in range(i, 100)}
    assert len(result) == 4950 and result[1, 99] == 0
    band = result[60, 69]
    show("band upper", band, band*99/10, "reflected", result[31, 40])
    for i in BAND:
        show("singleton upper", i, result[i, i], result[i, i]*99)
    single = max((v, i) for (i, j), v in result.items() if i == j)
    show("singleton maximum upper", *single, "active", single[0]*99)
    show("interval maximum upper", *max((v, k) for k, v in result.items()))
    show("interval active upper", *max((v*99/(j-i+1), (i, j)) for (i, j), v in result.items()))
    assert single[0] < Q(".81906") and single[0]*99 < Q("81.0864")
    assert result[31, 40] == band < Q("2.27022")
    assert max(result.values()) < Q("5.05773")
    assert all(v*99 < Q("81.0864")*(j-i+1) for (i, j), v in result.items())
    return single[0]


def selector():
    out = scan()
    band, one = lower(out)
    single = upper(out)
    assert band > single > one and band-single > Q(".34374")
    show("band advantage over every singleton", band-single)


def other_studies():
    rows = lines(225, "results.txt")
    marks = [i for i, r in enumerate(rows) if r.startswith("price in")]
    assert len(marks) == 2
    for i, fee in zip(marks, (0, 42)):
        extra = int(rows[i].split()[-1])
        assert int(rows[i].split()[3]) == fee
        runs = [(int(a), int(b)) for a, b in re.findall(r"(\d+)x(\d+)", rows[i+1])]
        assert all(sum(y for x, y in runs if x == n) == 64 for n in (1, 2, 3))
        assert len(runs)-3 == extra and Q(rows[i+4].split()[-1]) == Q(extra*fee, 10**9)
        intervals = [list(map(Q, v)) for r in rows[i+8:i+15]
                     for v in re.findall(r"\[([\d.]+), ([\d.]+)\]", r)]
        assert len(intervals) == 14 and all(0 < l <= u for l, u in intervals)
        l, u = min(intervals)
        assert all(l == a or u < a for a, _ in intervals)
        show(225, fee, "changes", extra+2, "least saving in millionths", l*10**6, u*10**6)
    assert "labeled minimizers 48 min and max changes 8 8" in lines(225, "certificate.txt")

    cut = {mode: (Q(a), Q(b)) for mode, name, a, b in csv.reader(lines(226, "certificate.csv"))
           if name == "error"}
    assert Q(".10") < cut["fixed"][0] <= cut["fixed"][1] < Q(".12") < cut["hidden"][0]
    a, b = cut["advance"]
    assert cut["hidden"][1] < Q(".134") < a < b < Q(".14")
    assert (a, b) == (Q(".1352599858623545"), Q(".1352599858623546"))
    e = Q(1, 4)
    assert (1-2*e)/(128*(1-e)) == Q(1, 192)
    print(226, "audit cutoff", a, b, "TV at 25% error", "1/192")

    data = lines(227, "results.txt")
    def bills(menu):
        return [Q(r.split()[2]) for r in data if r.startswith("  "+menu+" bill ")]
    gains = [a-b for a, b in zip(bills("prepaid"), bills("seven"), strict=True)]
    assert len(gains) == 8 and gains[:4] == [0]*4 and min(gains[4:]) > 0
    show(227, "waiting at depth eight", min(gains[4:]), max(gains[4:]))

    ledger = table(229, "bills.json")
    lo, hi = map(Q, ledger["bounds"]["lease_cutoff"])
    C, fee = Q(5199, 784), Q(1, 40)
    assert 0 < lo <= hi < fee
    assert fee-hi == Q(ledger["bounds"]["lease_margin"])
    a, b = map(Q, ledger["bounds"]["lease_gain"])
    assert Q(".0000172811") < a < b < Q(".00308870")
    r = ledger["released"]
    assert len(r["tests"]) == 15
    H, h = Q(r["H"]), Q(r["h"])
    assert lo <= C-H <= hi and H < C < h
    assert lo == C-H and lo < 9*(Q(r["t"])-Q(r["T"]))/25 < lo+h-C
    for row in r["tests"]:
        x = Q(row["price"])
        gain = Q(7, 32)*min(h-C, max(0, x-(C-H)))
        assert gain == Q(row["gain"]["lease"]) == Q(row["fixed"]["lease"])-Q(row["edit"]["lease"])
    show(229, "lease cutoff", lo, hi, "saving at 1/40", a, b)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Please enable assertions")
    other_studies()
    selector()
