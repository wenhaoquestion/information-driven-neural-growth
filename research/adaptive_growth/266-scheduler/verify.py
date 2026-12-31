"""Offline round 020. Use only the five reviewed Git trees and the standard library."""

import csv
import json
import subprocess
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import comb
from pathlib import Path

PINS = {
    261: ("4591acb2e45f919b213fbeff2a5689dd878c0244", "256-synthetic"),
    262: ("c0cd0c775c7f0ba5665872488323400c36127622", "257-discovery"),
    263: ("2dd55fb13e069d22f09caa7e91b0977462f412f7", "259-formal"),
    264: ("5b5f520b51efd7aacfd409e257a35e11baad6246", "258-theory"),
    265: ("747419d77341e0266c5e3ff09d023be11b577a3a", "260-mechanism"),
}


def blob(pr, name):
    sha, directory = PINS[pr]
    return subprocess.check_output(
        ["git", "cat-file", "blob", f"{sha}:research/adaptive_growth/{directory}/{name}"],
        cwd=Path(__file__).resolve().parent,
    )


def lines(pr, name):
    return blob(pr, name).decode().splitlines()


def maps(size):
    # Transcripts 0,1 on the first branch and 2,3 on the other.
    for buy in product(range(2), repeat=2):
        leaves = [2 * b + j for b in range(2) for j in range(buy[b] + 1)]
        for labels in product(leaves, repeat=size):
            yield buy, labels


def bounds():
    a = json.loads(blob(262, "envelope.json"))
    b = a["bounds"]
    w = [comb(3, k) * (3**k + 3**(3-k)) for k in range(4)]
    assert w == [28, 36, 36, 28]  # denominator 128
    post = [Q(3**k, 3**k + 3**(3-k)) for k in range(4)]
    assert post == [Q(j, 28) for j in (1, 7, 21, 27)]
    assert (9 * post[2] + 7 * post[3]) / 16 == Q(27, 32)
    low = Q(b["low_threshold"])
    u0, u1 = map(Q, b["high_threshold"])
    g0, g1 = map(Q, b["full_gain"])
    assert low == Q(2655, 1024) - (7 * Q(495, 784) + 9 * Q(63, 16)) / 16
    assert Q(1, 40) < u0 == Q(729, 28672) < low < u1 < Q(".370001")
    assert Q(".00001728") < g0 < g1 < Q(".003089")
    assert Q(607077, 114688) > Q(b["one_bit"][1])
    assert set(b["cross_regrets"]) == {"02", "03", "12", "13"}
    assert min(map(Q, b["cross_regrets"].values())) - g1 > (low + u1) / 2
    assert set(b["replacement_margins"]) == {"0", "1", "2", "01", "23"}
    assert min(map(Q, b["replacement_margins"].values())) > g1
    assert 9 * low / 32 - g1 == Q(b["edit_isolation_margin"]) > Q(".025514")
    return a["counts"], low, (u0, u1), (g0, g1)


def tariffs():
    counts, low, us, gs = bounds()
    w = (7, 9, 9, 7)
    fixed, early, late = {}, [], {}
    costs = {}
    shapes = Counter()
    for buy, x in maps(4):
        roots = tuple(i // 2 for i in x)
        c = sum(m * buy[b] for m, b in zip(w, roots))
        d = sum(m for m, b in zip(w, roots) if b == roots[3])
        costs[buy, x] = c, d
        if set(x[:2]) & set(x[2:]):
            continue  # mixed terminal leaf
        majority = roots[0] == roots[1] != roots[2] == roots[3]
        left, right = x[0] != x[1], x[2] != x[3]
        fixed.setdefault((left, right), set()).add(c)
        if not right:
            continue  # every edit would touch a count below 3
        if d == 7:
            early.append((left, c))
            continue
        assert buy[roots[3]]
        # Only the branch reaching 3 need be held. Holding elsewhere
        # or binding early on this pooled branch cannot lower either fee.
        late.setdefault((left, majority), set()).add((c, d))
        if left:
            shapes[d, majority] += 1
    assert len(costs) == counts["count_maps"] == 434
    assert {k: min(v) for k, v in fixed.items()} == {
        (0, 0): 0, (0, 1): 16, (1, 0): 16, (1, 1): 32
    }
    assert set(early) == {(False, 25), (False, 32)}
    assert late == {
        (0, True): {(16, 16), (32, 16)}, (0, False): {(23, 23), (32, 23)},
        (1, True): {(32, 16)}, (1, False): {(32, 14), (32, 16)}
    }
    assert shapes == {(14, False): 8, (16, True): 8, (16, False): 8}
    print("#262 maps", len(costs), "full splits by (held / 32, majority)", dict(shapes))
    for u, g in product(us, gs):
        for c in (Q(0), Q(1, 40), u, low, u + 2*g, low + 2*g, Q(1)):
            base = (min(c, low) + min(c, u)) / 2
            for d in (Q(0), Q(1, 32768), 2*g, 15*g/7, 16*g/7, Q(1, 128)):
                both = c + 7*d/16 - g
                high = (low + c + d)/2 - g
                for restricted in (False, True):
                    rows = [(1-left)*low/2 + Q(i, 32)*c + Q(j, 32)*d - g
                            for (left, majority), fees in late.items()
                            if majority or not restricted for i, j in fees]
                    all_four = c + d/2 - g if restricted else both
                    gain = base - min([base] + rows)
                    assert gain == max(0, base - all_four, base - high)
                    if d == 0:
                        assert (gain > 0) == (c < u + 2*g)
                    if c <= Q(1, 40):
                        assert gain == max(0, g - (d/2 if restricted else 7*d/16))
                        if d == 15*g/7:
                            assert gain == (0 if restricted else g/16)
    assert Q(1, 32768) < 2*gs[0] and 16*gs[1]/7 < Q(1, 128)
    print("#262 hold cutoff at c = 0 or 1/40 bounded by", *(float(16*g/7) for g in gs))
    return costs


def ordered(costs):
    source = json.loads(blob(262, "ordered.json"))
    full, total = set(), 0
    # The two nonunanimous counts each have three equiprobable logs.
    for buy, x in maps(8):
        total += 1
        reps = [(x[0], x[i], x[j], x[7]) for i in (1, 2, 4) for j in (3, 5, 6)]
        left = right = 0
        for y in reps:
            c, d = costs[buy, y]
            left += c
            right += d
        weights = (7, 3, 3, 3, 3, 3, 3, 7)
        assert left == 9 * sum(w * buy[t//2] for w, t in zip(weights, x))
        assert right == 9 * sum(w for w, t in zip(weights, x) if t//2 == x[7]//2)
        if all(len(set(y)) == 4 for y in reps):
            full.add(tuple(sum(1 << i for i, t in enumerate(x) if t == j) for j in range(4)))
    assert total == source["total"] == 78914 and len(full) == 24
    for price in ("0", "1/40"):
        assert full == set(map(tuple, source["winners"][price]))
    print("#262 ordered trees", total, "representatives per tree", len(reps), "full maps", len(full))


def reflection():
    a = [line.split() for line in lines(261, "results.txt")]
    bills = {}
    for i, row in enumerate(a):
        if row[0] == "branch":
            branch = row[1]
            if branch in ("++", "paid", "free"):
                for item in a[i+7:i+9]:
                    one, wait, early, best, delta = map(Q, item[-5:])
                    assert wait - early == delta and min(wait, early) == best
                    if branch == "++":
                        assert delta == Q(27815, 2097152)
                    else:
                        assert delta == -Q(301815, 4194304) and best == one
        if row[0] != "flip":
            continue
        g, r = Q(row[1]), Q(row[3])
        bill = {}
        for item in a[i+2:i+8]:
            name, menu, date = item[:3]
            loss, store, writes, create, search, reserve, flips = map(Q, item[3:10])
            n, changes, switches, first, last = map(Q, item[12:])
            assert (store, writes, create, search) == (n/32, changes/256, (first+last)/64, Q(3, 2048))
            assert reserve == 3*r*(menu != "++") and flips == g*switches
            bill[name] = loss + store + writes + create + search + reserve + flips
            assert bill[name] == Q(item[10])
            if name in ("One", "Adaptive", "Commit"):
                assert first == last == 0 and switches == Q(1, 2) and changes == Q(1423, 1024)
                assert name != "Commit" or date == "One"
        assert bill["One"] == bill["Commit"] == bill["Adaptive"] == min(bill.values())
        bills[g, r] = bill["One"]
    paid = bills[Q(1, 256), Q(1, 112)]
    assert len(bills) == 4 and paid == Q(9966127, 29360128)
    assert (Q(5900047, 16777216) - bills[Q(1, 256), 0])/3 == Q(218169, 16777216)
    bound = max(Q(5, 8192), Q(2297, 512000), Q(5193, 256000), 0) + Q(3, 256)
    assert bound < Q(25, 768) < min(Q(3, 64), Q(5, 128))
    print("#261 reservation and flip combinations", len(bills), "both positive", paid)


def lists():
    a = [line.split() for line in lines(263, "results.txt")]
    menu = {}
    for i, row in enumerate(a):
        if row[0] != "bill":
            continue
        header, plan = a[i-2:i]
        cap = int(header[2 if header[0] == "old" else 3])
        key = tuple(header[:2 if header[0] == "old" else 3])
        peak = int(plan[plan.index("peak")+1])
        assert header[-2:] == ["ties", "1"] and peak <= cap
        bill = Q(row[1])
        assert abs(10**6 * bill - int(row[3])) <= Q(1, 2)
        menu[cap, key] = bill, peak
    assert len(menu) == 56
    for cap in (504, 636, 764, 1660):
        hidden = {k[1:]: v for (limit, k), v in menu.items() if limit == cap and k[0] == "hidden"}
        winner = min(hidden, key=lambda k: hidden[k][0])
        assert winner == (("unique", "trust") if cap < 764 else ("uniform", "check"))
        if cap >= 764:
            diff = hidden["unique", "trust"][0] - hidden[winner][0]
            assert hidden[winner][1] == (718 if cap == 764 else 803)
            assert round(diff*10**6) == (119900 if cap == 764 else 282324)
    print("#263 bills", len(menu), "hidden crossover between tested caps 636 and 764")


def table(pr, name):
    return list(csv.DictReader(lines(pr, name + ".csv")))


def audits():
    million = 10**6
    ceilings = table(264, "upper")
    assert all(int(t["upper_millionths"]) < int(t["record_millionths"]) == 10000 for t in ceilings)
    assert {(t["comparison"], int(t["warning"])): int(t["upper_millionths"]) for t in ceilings} == {
        ("cap4", 0): 8077, ("cap4", 1): 3493, ("cap6", 0): 8443,
        ("cap6", 1): 8805, ("batch", 0): 9491, ("batch", 1): 9135
    }
    for filename, sign, cap in (("fixed", -1, 16), ("fixed", 1, 16), ("policy", -1, 21)):
        rule = {}
        for t in table(264, filename):
            if int(t.get("sign", -1)) == sign:
                k = int(t["replies"]), int(t["ones"])
                prob = tuple(int(t[s]) for s in ("continue", "install", "one_input"))
                assert min(prob) >= 0 and sum(prob) == million and k not in rule
                rule[k] = prob
        # Check all possible binary replies on audited products.
        reachable = {0}
        for n in range(cap+1):
            assert reachable
            more = {j for j in reachable if rule.get((n, j), (million,))[0]}
            reachable = more | {j+1 for j in more}
        assert not reachable
    print("#264 six ceilings below fee, reachable caps 16, 16, 21")


def override():
    bound = {}
    for t in table(265, "upper"):
        value = Q(max(int(t["retained"]), int(t["discarded"])), 990000000000) - 1
        assert abs(value - Q(t["net_micro"])) < Q(1, 10**14)
        bound[int(t["error_percent"])] = value
    assert 0 < bound[1] < Q(".82238") and bound[13] > 0 > bound[14]
    right = 13 + bound[13]/(bound[13] - bound[14])
    rows = table(265, "fallback")
    assert [int(r["score"]) for r in rows] == list(range(50, 100))
    slope = 1 + sum((1 + (i > 0))*int(r["loss_cap_micro"]) for i, r in enumerate(rows)) * Q(1, 99)
    assert slope == Q(169761, 99)
    left = 100 * Q(".019163699") / slope
    assert Q(".00111757") < left < 1 < right <= Q("13.3246607")
    for t in table(265, "examples"):
        net = (Q(t["copy"]) + Q(t["redraw"]))/2 + (1 + Q(t["true"]) + Q(t["false"]))/10**6
        assert abs(net - Q(t["net_half"])) < Q(1, 10**14)
    print("#265 tie bracket in percent", float(left), float(right), "1% unresolved")


if __name__ == "__main__":
    reflection()
    ordered(tariffs())
    lists()
    audits()
    override()
