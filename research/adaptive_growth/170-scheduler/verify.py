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
        for keys, rights in zip(reversed(all_keys), reversed(eligible), strict=True):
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


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    search()
