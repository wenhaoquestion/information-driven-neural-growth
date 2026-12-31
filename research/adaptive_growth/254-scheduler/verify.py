"""Offline round 019. Use only the five reviewed Git trees and the standard library."""

import csv
import json
import subprocess
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import comb, isqrt
from pathlib import Path

PINS = {
    249: ("0fcea81464f258a8118f10b53181909dcd4a5af9", "244-synthetic"),
    250: ("f8696394ac5f048947bf27cb8f666dc4760f24ee", "247-formal"),
    251: ("09fb16f016ab98b506fad5dfa8f4ce51f3ca2832", "248-discovery"),
    252: ("22dbfad2dc6c215d178e79b1fd26797bc10baa2a", "245-mechanism"),
    253: ("756f00b4ba5564da4168acdb8b7ace507133ed64", "246-theory"),
}


def blob(pr, name):
    sha, directory = PINS[pr]
    return subprocess.check_output(
        ["git", "cat-file", "blob", f"{sha}:research/adaptive_growth/{directory}/{name}"],
        cwd=Path(__file__).resolve().parent,
    )


def lines(pr, name):
    return blob(pr, name).decode().splitlines()


def released():
    text = lines(249, "results.txt")
    primary = text[text.index("shapes 9 h 0 q 0")+1:text.index("shapes 9 h 3/224 q 0")]
    headers = primary[0].split()[2:]
    rows = {}
    compared = []
    for i, line in enumerate(primary):
        words = line.split()
        if words[0] in ("all", "shared", "distinct"):
            for entry in primary[i+1:i+6]:
                name, *values = entry.split()
                row = dict(zip(headers, map(Q, values), strict=True))
                assert sum(row[k] for k in headers[:7]) == row["total"]
                rows[words[0], name] = row
        if words[0] == "conditional":
            compared.append(words[2])
            bills = {s.split()[0]: Q(s.split()[2]) for s in primary[i+1:i+6]}
            if words[2] in ("++--", "--++"):
                assert bills["Create"]-bills["Keep"] == Q(3, 64)
            else:
                assert bills["Wait"]-bills["Early"] == Q(27815, 2097152)
    assert compared == ["++--", "--++", "+-", "-+"]
    for name in ("One", "Resident", "Early", "Late", "Split"):
        for k, v in rows["all", name].items():
            assert 2*v == rows["shared", name][k]+rows["distinct", name][k]
    split = rows["all", "Split"]
    assert rows["all", "Resident"]["loss"] < split["loss"]
    assert rows["shared", "One"]["minus_split"] < 0
    assert split["total"] == Q(5900047, 2**24)
    assert rows["all", "One"]["total"]-split["total"] == Q(112507, 2**24)
    return split["total"]


# Each row consists of a history mass and the two predictive probabilities.
K, W, EARLY, LATE = Q(3, 32), Q(1, 256), Q(5, 64), Q(3, 64)
UNIT = Q(5, 32)
GRID = 10**20
EPS = Q(1, 10**15)


def root(x):
    floor = isqrt(x.numerator*GRID**2//x.denominator)
    assert floor**2 <= x*GRID**2 < (floor+1)**2
    return Q(floor, GRID)


def risk(rows, unrestricted=False):
    a = b = c = mass = Q(0)
    for weight, p, q in rows:
        mass += weight
        for x in (p, q):
            a += weight*x*x
            b += weight*x*(1-x)
            c += weight*(1-x)**2
    gain = a+c if unrestricted else (a+c+root((a-c)**2+4*b*b))/2
    return UNIT*(2*mass-gain)


def histories(t):
    first = (Q(1), Q(25, 32), Q(1, 2)+t*Q(9, 32))
    children = []
    for i, j in product(range(2), repeat=2):
        prob = Q(25**(i+j)*7**(2-i-j), 1024)
        children.append((prob, Q(1, 2)+i*Q(9, 25), Q(1, 2)+j*t*Q(9, 25)))
    assert sum(v[0] for v in children) == 1
    return first, children


def plans(first, children):
    data = []
    for mask in range(16):
        kept = [first]
        separate = writes = Q(0)
        for j, row in enumerate(children):
            if mask & (1 << j):
                kept.append(row)
            else:
                separate += risk([row])
                writes += row[0]
        data.append((risk(kept)+separate, writes))
    return data


def val(line, w):
    return line[0]+line[1]*w


def show(label, value):
    print(label, f"{float(value):.12f}")


def feature():
    target = released()
    same, agree = histories(1)
    opposite, conflict = histories(-1)
    P, C = plans(same, agree), plans(opposite, conflict)
    bayes = risk([same]+agree, True)
    assert bayes == risk([opposite]+conflict, True) == Q(8183, 40960)
    # For conflict, retaining neither, either or both symmetric leaves
    # costs the same at zero. Only retaining both minimizes the slope.
    for m in range(16):
        if m in (0, 1, 8, 9):
            assert C[m][0] == C[9][0] and C[m][1] >= C[9][1]
        else:
            assert C[m][0] > C[9][0]+EPS
        if m != 9:
            assert val(C[m], W) > val(C[9], W)+EPS
        if m not in (0, 8):
            for w, i in [(0, 0), (Q(18, 10000), 0), (Q(17, 10000), 8), (W, 8)]:
                assert val(P[m], w) > val(P[i], w)+EPS
    assert C[9][1] == Q(350, 1024)
    assert P[0][1] == 1 and P[8][1] == Q(399, 1024)
    switch = (P[8][0]-P[0][0])/(P[0][1]-P[8][1])
    assert Q(".0017331367")+EPS < switch < Q(".0017331368")-EPS
    show("agreement switch", switch)

    reverse = (Q(1), Q(7, 32), Q(7, 32))
    for other in (opposite, reverse):
        pooled = (risk([same, other])-risk([same])-risk([other]))/4
        assert pooled > Q(".00448")+EPS > W
        show("pooled first loss penalty", pooled)

    excess = risk([opposite])-risk([opposite], True)
    assert excess == Q(405, 8192)
    wait = excess
    for r, s in zip(agree, conflict, strict=True):
        assert risk([r])-risk([r], True) < r[0]*(LATE-W)-EPS
        wait += min(risk([s])-risk([s], True), s[0]*LATE)
    assert wait > Q(".084")+EPS > EARLY+W
    assert P[0][0]+2*W < bayes+EARLY-EPS
    show("conflict delay floor above Bayes", wait)

    def fixed(w):
        return K+(min(val(P[i], w) for i in (0, 8))+val(C[9], w)+w)/2

    for w in (0, W):
        adaptive = K+(min(val(P[i], w) for i in (0, 8))+bayes+EARLY+3*w/2)/2
        show("fixed at "+str(w), fixed(w))
        show("adaptive at "+str(w), adaptive)
        show("matched gain", fixed(w)-adaptive)
        assert fixed(w)-adaptive > Q(".01308")+EPS
    assert fixed(W)+EPS < K+bayes+min(K, EARLY, LATE+excess/2)
    assert fixed(0)+EPS < target < fixed(W)-EPS
    for fee, low, high in [(0, ".0024645175", ".0024645176"),
                           (Q(3, 2048), ".0010228524", ".0010228525")]:
        assert fixed(Q(low))+fee+EPS < target < fixed(Q(high))+fee-EPS
        print("fixed search", fee, "crossing in", low, high)

def sharing():
    text = lines(250, "results.txt")
    costs = {}
    for i, row in enumerate(text):
        if row.startswith("domain "):
            _, group, method, cap, _, ties = row.split()
            assert ties == "1"
            _, price, _, rounded = text[i+2].split()
            costs[group, method, int(cap)] = Q(price)
            assert abs(Q(price)*10**6-int(rounded)) <= Q(1, 2)
    assert len(costs) == 24
    controls = [s.split("|")[1:-1] for s in lines(250, "README.md")
                if s.startswith("| ") and s.count("|") == 7 and "1024.000000" in s]
    assert len(controls) == 4
    for row in controls:
        cap, _, _, prior, walk, _ = map(Q, row)
        assert costs["balanced", "frequency", cap] == costs["full", "frequency", cap]
        assert costs["near", "frequency", cap] == costs["edge", "frequency", cap]
        near, edge = (costs[g, "contrast", cap] for g in ("near", "edge"))
        assert walk+1 < near < prior-1 and prior+1 < edge
    print("250", len(costs), "menu bills, Contrast reversal at all four caps")


def messages():
    maps = json.loads(blob(251, "maps.json"))
    decision = json.loads(blob(251, "decision.json"))
    rules = maps["rules"]
    assert len(rules) == 256
    maj = sum(1 << i for i in range(8) if i.bit_count() >= 2)
    winners = {maj, 255-maj}
    assert sorted(winners) == decision["shared_optimal_maps"]
    feasible = Q(maps["majority"])
    for i in winners:
        assert all(Q(x) == feasible for x in rules[i]["upper"])
        assert Q(rules[i]["other"]) > feasible
    assert min(Q(x["editable"]) for i, x in enumerate(rules)
               if i not in winners) == Q(172521, 32768) > feasible
    for p in ("5/32", "27/32"):
        r = maps["cells"][p]
        assert Q(r["change"]) > Q(r["witness"])
    rare = sorted({i for bit in (1, 128) for i in (bit, 255-bit)})
    assert rare == decision["positive_maps_both_experiments"]
    assert winners.isdisjoint(rare) and decision["shared_saving"] == 0
    assert Q(decision["both_see_bit"]["singleton_editable"][0])-feasible > Q(".710875")
    assert decision["topology_only"]["best"] == decision["full"]["editable"]
    assert Q(decision["full_saving"][0]) == Q(6193569, 358400000000)
    print("251", len(rules), "maps, majority wins, four isolated unanimity maps")


def firing():
    bills = {}
    for row in csv.DictReader(lines(252, "bounds.csv")):
        t, *v = map(Q, row.values())
        assert all(x <= y for x, y in zip(v[::2], v[1::2]))
        bills[t] = v
    assert len(bills) == 7
    a, b, c, d, e, f = bills[1]
    assert Q(".01916") < a <= b < Q(".91063") and c < 0 < d and e < f < 0
    assert bills[2][0] < 0 < bills[2][1] and bills[64][1] < 0
    witness = json.loads(blob(252, "witness.json"))
    lo, hi = (Q(witness[k]["ratio"]) for k in ("lower", "upper"))
    assert Q("1.90514") < lo < 2 < hi < Q("36.86694")
    bounds = list(csv.DictReader(lines(252, "frequency.csv")))
    low = max(Q(r["lower_rate"]) for r in bounds if r["lower_rate"])
    high = min(Q(r["upper_rate"]) for r in bounds if r["upper_rate"])
    assert len(bounds) == 16 and Q(".00823") < low < high < Q(".04529")
    print("252", len(bills), "tariffs, two ratios and 16 rate bounds, conditional on inputs")


def verification():
    # Conditional independence makes the probability of an ordered word
    # depend only on its length and count of ones. Store one cell per count.
    for source, limit in [("endpoints.csv", 2), ("mixture.csv", 3)]:
        cells = [Counter(), Counter()]
        mixture = limit == 3
        for row in csv.DictReader(lines(253, source)):
            if not mixture and row["law"] != "two":
                continue
            endpoint = int(row["r"])
            c, d = [tuple(int(row[k+j]) for j in "12") for k in "cd"]
            u = Q(row["error"])
            p = u if c == d else 1-u
            mass = Q(row["weight"])*Q(row["probability"])
            images = [d]
            if mixture:
                images = [(s*x, s*y) for x, y in (d, d[::-1]) for s in (-1, 1)]
            for image in images:
                for n in (limit, limit+1):
                    for k in range(n+1):
                        key = (image, row["warning"], n, k)
                        cells[endpoint][key] += mass/len(images)*p**k*(1-p)**(n-k)
        for n in (limit, limit+1):
            a, b = [Counter({key: v for key, v in c.items() if key[2] == n}) for c in cells]
            assert (a == b) == (n == limit)
            for dist in (a, b):
                assert sum(v*comb(n, key[-1]) for key, v in dist.items()) == 1
    prices = list(csv.DictReader(lines(253, "prices.csv")))
    assert len(prices) == 6
    for r in prices:
        assert max(int(r[k]) for k in ("clear_upper", "warn_upper")) <= 10000+9327*int(r["first"])
    print("253", "two and three reply matches, both fail one later, six price ranges")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    feature()
    sharing()
    messages()
    firing()
    verification()
