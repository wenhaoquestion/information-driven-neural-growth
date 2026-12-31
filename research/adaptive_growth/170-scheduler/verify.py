"""Round 012. Reprice a single optional read and check five pinned studies."""

import csv
import hashlib
import json
import re
import subprocess
from collections import defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from pathlib import Path


PINS = {
    165: ("65c3a0d482c604bf76d16e64ad76ec56bd8a131c", "163-formal"),
    166: ("62b37c9add40d17413ff75bbcd8f3dd2380a6bdb", "160-synthetic"),
    167: ("0123db14cb40c8a3280cda40f2f666a59f0bb19f", "164-discovery"),
    168: ("070d535cb9f19bf499b5f8210d00f077acd86f3d", "162-theory"),
    169: ("49621db4dac747139ad997da083dc30f6d73a1c5", "161-mechanism"),
}


def blob(pr, name):
    head, folder = PINS[pr]
    return subprocess.check_output(
        ["git", "cat-file", "blob", f"{head}:research/adaptive_growth/{folder}/{name}"],
        cwd=Path(__file__).resolve().parent,
    )


def table(pr, name):
    return json.loads(blob(pr, name), parse_float=Q)


def lines(pr, name):
    return blob(pr, name).decode().splitlines()


S = 3 * 2**160
FEE = Q(1, 125)
PRICE = (Q(9, 32), Q(1, 3))
# Event likelihoods in sixteenths. Agreement, X wins, Z wins for both.
EVENT = {"X": ((14, 8), (2, 8)), "Z": ((8, 14), (8, 2)),
         "B": ((8, 8), (7, 1), (1, 7))}
STEP = {(14, 8): (1, 255), (2, 8): (1, -1),
        (8, 14): (1, -255), (8, 2): (1, 1),
        (8, 8): (1, 0), (7, 1): (1, 256), (1, 7): (1, -256),
        (9, 15): (Q(3, 5), 0), (15, 9): (Q(5, 3), 0), (16, 16): (1, 0)}
SINGLE = (255, -1, -255, 1)
BOTH = (0, 256, -256)


def menu(spot):
    for access in ("NR" if spot else "NRL"):
        for read in ("XZB" if spot or access != "N" else "XZ"):
            for bit in ("-CAXZ" if read == "B" else "-CM"):
                yield access+read+bit


def shared(script):
    return script[0] != "L" and script[1] == "B"


def channels(script):
    _, read, bit = script
    if bit in "-C":
        return [(16, 16)]
    x, z = EVENT[read]["AXZ".index(bit) if read == "B" else 0]
    return [(x, z), (16-x, 16-z)]


def odds(s, k):
    i = (k+128)//256
    j = k-256*i
    assert max(abs(i), abs(j)) <= 65
    return (9*s.numerator*7**max(i, 0)*4**max(j, 0),
            7*s.denominator*7**max(-i, 0)*4**max(-j, 0))


@lru_cache(None)
def start(read, other):
    rows = []
    for a, b in product(EVENT[read], channels(other)):
        u, k = STEP[a]
        s, j = STEP[b]
        x, z = 9*a[0]*b[0], 7*a[1]*b[1]
        v, w = odds(s*u, k+j)
        assert x*w == z*v and u == 1
        rows.append((s, k+j, x+z))
    assert sum(m for _, _, m in rows) == 4096
    return rows


def layers(keys, steps):
    result = [keys]
    for _ in range(62):
        result.append({k+h for k in result[-1] for h in steps})
    return result


def state(s, k):
    x, z = odds(s, k)
    square = 16*(x+z)**2
    rx = S - (9*S*x*x+square-1)//square
    rz = S - (9*S*z*z+square-1)//square
    rb = S - (9*S*(x*x+z*z)+square-1)//square
    return (rx, rz, rb, 7*x+4*z, x+4*z, 4*x+7*z, 4*x+z, 7*x+z, x+7*z, 8*(x+z))


def solve():
    # Columns 0..3 are never, ordinary, installed and unlimited spot at 1/3.
    # Columns 4..5 have one right left. Pairs after those refer to fixed dates.
    seeds, live = defaultdict(set), defaultdict(set)
    for read, other in product("XZB", menu(False)):
        for s, k, _ in start(read, other):
            seeds[s].add(k)
            if read != "B":
                live[s].add(k)
    out = {}
    rents = 9*S//32, 5*S//32, S//3
    for s in seeds:
        all_keys = layers(seeds[s], SINGLE+BOTH)
        eligible = layers(live[s], SINGLE)
        rows = {k: state(s, k) for k in all_keys[-1]}
        nxt = defaultdict(lambda: (0,)*6)
        for t, keys, rights in zip(range(64, 1, -1), reversed(all_keys), reversed(eligible), strict=True):
            now = {}
            for k in keys:
                rx, rz, rb, a, b, c, d, f, g, den = rows[k]
                m, n, u, v = (nxt[k+h] for h in SINGLE)
                e, x, z = (nxt[k+h] for h in BOTH)
                # Floor each conditional expectation. No further rounding.
                if k in rights:
                    assert len(m) == len(n) == len(u) == len(v) >= 6
                one = [min(rx+(a*i+b*j)//den, rz+(c*l+d*r)//den)
                       for i, j, l, r in zip(m, n, u, v)]
                two = [rb+(den*e[i]+f*x[i]+g*z[i])//(2*den) for i in range(4)]
                current = [one[0]]+[min(one[i], two[i]+cost)
                                    for i, cost in enumerate(rents, 1)]
                if k in rights:
                    use = two[0]+rents[0], two[0]+rents[2]
                    current.extend([min(one[4], use[0]), min(one[5], use[1]),
                                    min(one[0], use[0]), min(one[0], use[1])])
                    current.extend(one[6:])
                # A saw an X match and B reported zero. The next X misses.
                # Reading both on request 3 can leave the belief unchanged.
                if s == Q(5, 3) and (t, k) in ((2, 255), (3, 254), (4, 254)):
                    for idx, use in [(3, two[3]+rents[2]), (5, two[0]+rents[2])]:
                        if t == 4 and idx == 5:
                            continue  # A second exercise needs a reusable right.
                        if t == 2:
                            assert one[idx] == rx+(a*m[idx]+b*n[idx])//den
                            assert one[idx]+S//100 < min(use, rz+(c*u[idx]+d*v[idx])//den)
                        else:
                            margin = Q(one[idx]-use, S)
                            assert margin > Q(".020")
                            wx, wz = odds(s, k)
                            assert Q(wx, wx+wz) == Q(15, 31)
                            current_gain = Q(9, 16)*Q(15, 31)**2
                            future_gain = margin + PRICE[1] - current_gain
                            assert future_gain-Q(256, S) > (Q(".247") if idx == 3 else Q(".223"))
                            print("Request", t, "column", idx, "wait minus use", float(margin))
                now[k] = current
            nxt = now
        for k in seeds[s]:
            out[s, k] = nxt[k]
    return out


def search():
    future = solve()

    @lru_cache(None)
    def private(script, other, price, rule):
        access, read, bit = script
        value = Q(1) - Q(9, 16*16**2)*(81*(read != "Z")+49*(read != "X"))
        value += Q(bit != "-", 16)
        idx = "NRL".index(access)
        if access == "L":
            value += Q(1, 2) + (read == "B")*Q(5, 32)
        elif access == "R":
            value += Q(1, 16) + (read == "B")*PRICE[0]
        elif price is not None:
            if read == "B":
                value += PRICE[price]
            if rule == "unlimited":
                idx = 1 if price == 0 else 3
            elif read != "B" and rule != 1:
                idx = 4+price if rule == "choose" else 6+2*(rule-2)+price
        return value+Q(sum(w*future[s, k][idx] for s, k, w in start(read, other)), 4096*S)

    def rank(price, rule):
        offers = []
        for a, b in product(menu(price is not None), menu(False)):
            if shared(a) and shared(b):
                continue
            if price is not None and rule not in (1, "choose", "unlimited") and a[:2] == "NB":
                continue
            bill = private(a, b, price, rule)+private(b, a, None, None)
            offers.append((bill, a, b))
        assert len(offers) == (759 if price is None else 451 if isinstance(rule, int) and rule > 1 else 566)
        return sorted(offers)

    fixed = rank(None, None)
    base = fixed[0][0]
    print("Binding", float(base), [(a, b) for v, a, b in fixed if v == base])
    eps = Q(256, S)
    assert {pair[1:] for pair in fixed[:2]} == {("NXM", "RBZ"), ("RBZ", "NXM")}
    assert fixed[0][0] == fixed[1][0] < fixed[2][0]-eps
    selected = []
    for price in range(2):
        choice = rank(price, "choose")
        multi = rank(price, "unlimited")
        dates = sorted((rank(price, day)[0], day) for day in range(1, 65))
        print("Price", PRICE[price])
        for name, rows in [("unlimited", multi), ("choose", choice),
                           ("date", [v for v, _ in dates])]:
            bill, a, b = rows[0]
            print(name, a, b, "paid", float(bill+FEE), "net", float(base-bill-FEE),
                  "next gap", float(rows[1][0]-bill))
        print("Best dates", [(d, float(base-v-FEE)) for (v, _, _), d in dates[:5]])
        print("Timing gain", float(dates[0][0][0]-choice[0][0]))

        assert choice[0][1:] == ("NXM", "RBZ")
        assert dates[0][1] == (1, 3)[price]
        best = rank(price, dates[0][1])
        assert best[1][0]-best[0][0] > eps
        assert dates[0][0][1:] == (("NBZ", "NXM"), ("NXM", "RBZ"))[price]
        assert multi[0][1:] == dates[0][0][1:]
        for pairs in (choice, multi, [v for v, _ in dates]):
            assert pairs[1][0]-pairs[0][0] > eps
        gains = tuple(base-v-FEE for v in (dates[0][0][0], choice[0][0], multi[0][0]))
        assert all(abs(v-Q(z))+eps < Q(1, 2*10**9) for v, z in zip(gains, [
            (".006973324", ".014779889", ".054500000"),
            ("-.004666244", "-.002374692", ".004441576")][price], strict=True))
        selected.append(gains[1])
        if price == 0:
            assert gains[0]+FEE+eps < Q(".020") < gains[1]+FEE-eps
            assert gains[2] == Q(1, 16)-FEE
            assert dates[1][1] == 3 and dates[1][0][1:] == ("NXM", "RBZ")
            assert dates[1][0][0]+eps < dates[2][0][0]
            assert dates[1][0][0]-choice[0][0] > Q(".01181")+eps
        else:
            assert gains[1] < -eps < 0 < gains[2]
            assert min(gains[1], gains[2]) > Q("-.00249876")+eps
    low, high = selected
    # A fixed policy's saving has slope in [-1, 0]. Bound the envelope
    # from below by continuing a policy and from above by the secant.
    assert PRICE[0]+low-eps > Q(".296")
    upper = PRICE[0]+(low+eps)*(PRICE[1]-PRICE[0])/(low-high)
    assert upper < Q(".327")
    print("One-use crossing inside", float(PRICE[0]+low-eps), float(upper))
    assert abs(base-Q("60.43892488870339")) < Q(1, 10**14)
    return base


def spot(base):
    for name, digest in table(166, "seal.json")["files"].items():
        assert hashlib.sha256(blob(166, name)).hexdigest() == digest
    new, old = lines(166, "results.txt"), lines(166, "results-e13bb38c.txt")
    assert [i for i, (x, y) in enumerate(zip(old, new, strict=True), 1) if x != y] == [25, 28]

    def interval(line):
        return tuple(map(Q, re.search(r"\[([^\]]+)\]", line).group(1).split(",")))

    for i, val in [(24, FEE-Q(1, 16)), (27, FEE)]:
        left, right = interval(new[i])
        assert left < val < right and interval(old[i]) == (left, right-Q(1, 10**22))
    for index in range(1, 22, 3):
        row = new[index].split()
        error, orders, rent, inst, uses, entry, bits, oc, rc, ic, sc, fee, charges, paid = map(Q, row[4:])
        lo, hi = interval(new[index+2])
        assert max(abs(oc-orders/2), abs(rc-9*rent/32), abs(ic-5*inst/32),
                   abs(charges-entry-bits-oc-rc-ic-sc-fee), abs(paid-error-charges),
                   abs(paid-lo), abs(paid-hi)) < Q(4, 10**12)
    assert interval(new[3])[0] < base-Q(256, S) < base+Q(256, S) < interval(new[3])[1]
    assert interval(new[6])[0] > base+Q(".00249876")
    assert interval(new[24])[1] < 0 < interval(new[27])[0]
    crossing = interval(new[29])
    assert Q(".34143602867693") < crossing[0] < crossing[1] < Q(".34143602867694")
    use = Q(new[28].split()[-1])
    assert sum(Q(s.split("=")[1]) for s in new[30].split()[4:]) == use
    print("#166 verified seven bills, repair and local spot use", float(use))

def batch():
    cases = {}
    checked = 0
    rows = lines(165, "results.txt")
    for line in rows:
        fields = dict(re.findall(r"(\w+)=([0-9/]+)", line))
        if line.startswith("d="):
            n, cap = 2**int(fields["d"]), int(fields["cap"])
            bills = cases[cap] = {"guess": n*int(fields["m"])}
        if "bill" not in fields:
            continue
        cost = {k: Q(v) for k, v in fields.items()}
        key = line.split()[0]
        if key == "walk":
            reads = cost["reads"]
            errors = cost["wrong"]+cost["unfinished"]/2
        else:
            reads = cost["fees"]
            errors = cost["wrong_agreements"]+cost["retry_errors"]+cost["guesses"]/2
        assert reads <= cap and reads+2*n*errors == cost["bill"]
        assert cost["millionths"] == round(10**6*cost["bill"])
        bills[key] = cost["bill"]
        checked += 1
    assert len(cases) == 8 and checked == 52
    for cap, b in cases.items():
        assert b["pool"] <= min(b["fill"], b["separate"])
        assert (b["pool"] < b["separate"]) == (cap in (636, 764))
        assert min(b, key=b.get) == ("guess" if cap < 500 else "walk")
    print("#165 pooled, separate, walk at 764", *(float(cases[764][k]) for k in ("pool", "separate", "walk")))


def registers():
    switch = Q(5199, 784)
    for case, row in table(167, "replay.json").items():
        lower, upper = map(Q, row["interval"])
        plans = table(167, "search.json")[case]["memory"]
        prices = []
        variants = row["variants"]
        for j in "0123":
            v = variants[j]
            assert v["panel"][:3] == variants["0"]["panel"][:3]
            loss = sum((Q(a)+27*Q(b))/28 for t in v["panel"] for a, b in t)
            words = sum(map(Q, v["seconds"]))
            assert loss == Q(v["loss"]) == Q(plans[j]["loss"])
            assert words == Q(plans[j]["bits"])
            bill = loss+words/40+Q(3, 4)
            assert bill == Q(v["bill"]) == Q(plans[j]["bill"])
            prices.append(bill)
        assert switch < lower < upper == prices[3] < min(prices[:3])
        assert prices[0]-upper == Q(row["saving"])
        assert upper-switch == Q(row["above_switch"])
        assert upper-lower == Q(row["width"])
        print("#167", case, "saving and excess over switch", float(prices[0]-upper), float(upper-switch))


def contamination():
    cert = defaultdict(dict)
    rows = list(csv.DictReader(lines(168, "certificate.csv")))
    assert len(rows) == 868
    for r in rows:
        case = r["mechanism"], r["mode"], r["timing"], r["eta"]
        low, high = Q(r["lower"]), Q(r["upper"])
        assert low <= high and r["quantity"] not in cert[case]
        cert[case][r["quantity"]] = low, high
    assert len(cert) == 84
    off = 0
    for (kind, mode, timing, rate), row in cert.items():
        if not rate:
            continue
        a, b = cert[kind, mode, timing, ""]["fraction"]
        lo, hi = row["slope"]
        if Q(rate) >= b:
            assert lo == hi == 0
            off += 1
        else:
            assert Q(rate) < a and lo > 0
            x, y = row["gain"]
            u, v = row["budget"]
            assert u > 0 and max(x/v, lo) <= min(y/u, hi)
    assert off == 23
    for kind in ("target", "mixture"):
        for timing in ("select", "advance"):
            cut = cert[kind, "full", timing, ""]["fraction"]
            slope = cert[kind, "full", timing, "1/32"]["slope"]
            print("#168", kind, timing, "cutoff and slope", float(cut[0]), float(slope[0]))


def decoder():
    data = table(169, "bills.json")
    t = data["transfers"]
    assert t["purchase_lower"] > Q("3.375e-9") and t["combined_upper"] < Q(".000156")
    for shared, indexed, buyer in product("01", repeat=3):
        r = data[shared+indexed+buyer]
        fixed = Q(".605")+2*r["old_visit"]+Q(".020")*(r["first_clues"]+r["second_clues"])/99
        lo, hi = r["new_with_increment"]
        x, y = r["feasible"]
        assert x <= fixed+lo <= fixed+hi <= y
        assert r["optimum"][0] <= x and r["optimum"][1] <= y
    for buyer in "01":
        a, b = data["00"+buyer]["optimum"]
        c, d = data["01"+buyer]["optimum"]
        assert Q(".000040") < a-d <= b-c < Q(".000100")
        print("#169 indexing, independent signs, purchase option", buyer, float(a-d), float(b-c))
        lo = data["10"+buyer]["feasible"][0]-data["11"+buyer]["feasible"][1]
        assert lo > Q(".000070")
        assert data["10"+buyer]["optimum"][0] <= data["11"+buyer]["optimum"][1]
    lo, hi = table(169, "audit.json")["001"]["savings_fixed_upstream"]
    assert Q(".000002136") < lo <= hi < Q(".000002154")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    spot(search())
    batch()
    registers()
    contamination()
    decoder()
