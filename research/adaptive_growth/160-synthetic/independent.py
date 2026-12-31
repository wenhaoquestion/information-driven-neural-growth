"""Raw upper bounds, separate opening search and checks of paid use by day."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
U = 1 << 160
PROBS = 10*256*32**65
N, R, L, HN, HR = range(5)
OFFSETS = (0, 1, -1)


@cache
def raw(read):
    mass = defaultdict(lambda: [0, 0])
    for x, z, y in product((-1, 1), repeat=3):
        row = mass[0 if read == "Z" else x, 0 if read == "X" else z, y]
        row[0] += 7 if x == y else 1
        row[1] += 7 if z == y else 1
    assert tuple(map(sum, zip(*mass.values()))) == (32, 32)
    return mass


def signal(code, x, z, y):
    if code == "M":
        return int(x+z == y)
    if code == "E":
        return int(x == z)
    if code in "XZ":
        return int(x != z and (x if code == "X" else z) == y)
    return 0


def graph():
    moves = {F(7)**a*F(4)**b: (a, b) for a, b in product(range(-1, 2), repeat=2)}
    steps = {}
    for r in "XZB":
        groups = defaultdict(lambda: [0, 0])
        for a, b in raw(r).values():
            v = groups[moves[F(a, b)]]
            v[0] += a
            v[1] += b
        steps[r] = groups
    states, ids, sizes, edges = [(0, 0)], {(0, 0): 0}, [1], []
    for _ in range(65):
        for i, j in states[len(edges):]:
            row = []
            for r in "XZB":
                exits = []
                for (a, b), (l, h) in steps[r].items():
                    key = i+a, j+b
                    if key not in ids:
                        ids[key] = len(states)
                        states.append(key)
                    exits.append((ids[key], l, h))
                row.append(exits)
            edges.append(row)
        sizes.append(len(states))
    return states, sizes, edges


def kernel(g, s):
    cells = []
    for (i, j), moves in zip(g[0], g[2]):
        odds = F(9, 7)*F(3, 5)**s*F(7)**i*F(4)**j
        a, b = odds.numerator, odds.denominator
        m = a+b
        trials = []
        for r, links in zip("XZB", moves):
            loss = sum((a*l+b*h)*(4*m*y-3*(a*x+b*z))**2
                       for (x, z, y), (l, h) in raw(r).items())
            terms = [(k, (a*l+b*h)*(4*m)**2) for k, l, h in links]
            trials.append((loss, terms))
        cells.append((a, b, 32*m*(4*m)**2, trials))
    return cells


def upper(g, cells, prices):
    # Round the total step upward. Select a fast and a slow read separately.
    scale = [-(int(-v.numerator*U//v.denominator)) for v in prices]
    fees = [None, 9*U//32, 5*U//32, None, 9*U//32, *scale]
    future = [(0,)*len(fees)]*g[1][-1]
    acts = {}
    for t in range(64, 1, -1):
        codes = [bytearray() for _ in fees]
        now = []
        for _, _, den, trials in cells[:g[1][t]]:
            menus = [[] for _ in fees]
            for r, (loss, terms) in enumerate(trials):
                for m, fee in enumerate(fees):
                    if r == 2 and fee is None:
                        continue
                    total = loss*U+sum(w*future[k][m] for k, w in terms)
                    value = (total+den-1)//den
                    menus[m].append((value+(fee if r == 2 else 0), r))
            for m in (HN, HR):
                for fast, r in menus[L]:
                    for slow, u in menus[L]:
                        if u == 2:
                            if m == HN:
                                continue
                            slow += U//8
                        menus[m].append((U//2+(9*fast+slow+9)//10, 4+3*r+u))
            row = []
            for choices, out in zip(menus, codes):
                choices.sort()
                assert choices[1][0]-choices[0][0] > 192
                row.append(choices[0][0])
                out.append(choices[0][1])
            now.append(row)
        future = now
        acts[t] = tuple(map(bytes, codes))
    return future, acts


def openings(spot, lottery):
    for arm in ("NR" if lottery or spot else "NRL"):
        for r in "XZB":
            if r == "B" and arm == "N" and not spot:
                continue
            for bit in ("-0XZE" if r == "B" else "-0M"):
                yield arm+r+bit


@cache
def first(left, right):
    a, b = raw(left[1]), raw(right[1])
    seen = [defaultdict(lambda: [0, 0]) for _ in range(2)]
    joint, loss = Counter(), 0
    for x, y in product(a, b):
        i, j = signal(left[2], *x), signal(right[2], *y)
        for h, prior in enumerate((9, 7)):
            m = prior*a[x][h]*b[y][h]
            joint[i, j] += m
            seen[0][x, j][h] += m
            seen[1][y, i][h] += m
            for u, v, w in (x, y):
                loss += (64*w-27*u-21*v)**2*m
    assert sum(joint.values()) == 16384
    return seen, joint, F(loss, 16384*64**2)


def access(name, side, arm, p, idx):
    mode = {"N": N, "R": R, "L": L}[arm]
    if not side:
        if name == "lottery":
            mode += 3
        elif p and (arm == "N" or p <= F(9, 32)):
            mode = idx
    return mode


def charge(m, p):
    if m in (N, HN):
        raise AssertionError("second read unavailable")
    return F(5, 32) if m == L else F(9, 32) if m in (R, HR) else p


def optimize(name, price, idx, lookup, start):
    bills = {}
    for a, b in product(openings(bool(price), name == "lottery"), openings(False, False)):
        if a[1] == "B" and a[0] != "L" and b[:2] == "RB":
            continue
        seen, _, risk = first(a, b)
        total = risk*U
        for side, (arm, read, code) in enumerate((a, b)):
            m = access(name, side, arm, price, idx)
            total += (code != "-")*U//16+(arm == "R")*U//16+(arm == "L")*U//2
            if read == "B":
                total += U*charge(m, price)
            for x, z in seen[side].values():
                s, k = lookup[F(x, z)]
                total += F((x+z)*start[s][k][m], 16384)
        bills[a, b] = total
    best = min(bills.values())
    assert min(v-best for v in bills.values() if v != best) > 384
    winners = [list(pair) for pair, v in bills.items() if v == best]
    return (best/U+(F(1, 125) if name != "binding" else 0)), winners, len(bills)


def trace(name, pair, price, idx, lookup, actions, cells, g, ledger_hash, bill):
    seen, joint, loss = first(*pair)
    ledger = []
    for side, (arm, read, code) in enumerate(pair):
        mode = access(name, side, arm, price, idx)
        first_counts = [int(mode == L), 0, 0, 0]
        if read == "B":
            first_counts[1 if mode in (R, HR) else 2 if mode == L else 3] += 1
        ledger.append([x*PROBS for x in first_counts])
        hist = Counter()
        for x, z in seen[side].values():
            hist[(*lookup[F(x, z)], mode)] += (x+z)*(PROBS//16384)
        error = 0
        for t in range(2, 65):
            uses = [0, 0, 0, 0]
            nxt = Counter()
            for (s, k, m), mass in hist.items():
                a, b, den, trials = cells[s][k]
                code = actions[s][t][m][k]
                if code >= 4:
                    assert m in (HN, HR) and mass%10 == 0
                    u, v = divmod(code-4, 3)
                    paths = [(9*mass//10, u, L), (mass//10, v, m)]
                    uses[0] += mass
                else:
                    paths = [(mass, code, m)]
                for weight, r, serving in paths:
                    if r == 2:
                        assert serving not in (N, HN)
                        uses[2 if serving == L else 1 if serving in (R, HR) else 3] += weight
                    error += weight*((trials[r][0]*U+den-1)//den)
                    for dest, l, h in g[2][k][r]:
                        x, z = cells[s][dest][:2] if t < 64 else (a*l, b*h)
                        assert x*b*h == z*a*l
                        amount, rem = divmod(weight*(a*l+b*h), 32*(a+b))
                        assert rem == 0
                        nxt[s, dest, L if code >= 4 else m] += amount
            assert sum(nxt.values()) == PROBS
            hist = nxt
            ledger.append(uses)
        loss += F(error, PROBS*U)
    assert ledger[0][1]+ledger[0][3]+ledger[64][1]+ledger[64][3] <= PROBS
    digest = sha256("".join(" ".join(map(str, r))+"\n" for r in ledger).encode()).hexdigest()
    assert digest == ledger_hash
    orders, rentals, installed, spot = (F(sum(col), PROBS) for col in zip(*ledger))
    fees = F(sum((arm == "R")+(bit != "-") for arm, _, bit in pair), 16)
    fees += orders/2+F(9, 32)*rentals+F(5, 32)*installed+price*spot
    fees += F(name != "binding", 125)
    assert abs(loss+fees-bill) <= F(384, U)
    print("  ledger matched, spot reads", spot, "error upper in 1e-12 units", -(-loss*10**12//1))
    return spot


def main():
    if not __debug__:
        raise RuntimeError("enable assertions")
    seal = json.loads((HERE/"seal.json").read_text())
    prices = {name: F(rec["price"]) for name, rec in seal["spot"].items()}
    g = graph()
    cells = {s: kernel(g, s) for s in OFFSETS}
    start, actions = {}, {}
    for s in OFFSETS:
        start[s], actions[s] = upper(g, cells[s], prices.values())
    lookup = {F(a, b): (s, k) for s in OFFSETS
              for k, (a, b, _, _) in enumerate(cells[s][:g[1][2]])}
    names = ["binding", "lottery", *prices]
    roots, counts = {}, {}
    lines = (HERE/"results.txt").read_text().splitlines()
    for idx, name in enumerate(names, 3):
        modes = [idx] if name in prices else range(5)
        data = b"".join(actions[s][t][m] for s in OFFSETS for t in range(2, 65) for m in modes)
        expected = seal["spot"][name]["actions"] if name in prices else seal["controls"]
        assert sha256(data).hexdigest() == expected
        price = prices.get(name, 0)
        bill, winners, n = optimize(name, price, idx, lookup, start)
        pair = seal["starts"][name]
        assert pair in winners
        roots[name] = bill
        print(name, n, "scripts, winners", winners, "bill in 1e-22 units",
              (bill-F(384, U))*10**22//1, -(-bill*10**22//1))
        row = next(i for i, line in enumerate(lines) if line.startswith(name+" "))
        ledger = lines[row+1].split()[-1]
        counts[name] = trace(name, pair, price, idx, lookup, actions, cells, g, ledger, bill)
    err = F(384, U)
    assert roots["low"] < roots["binding"]-err < roots["binding"] < roots["high"]-err
    assert roots["binding"] < roots["lottery"]-err
    assert counts["high"] == counts["low"] > 0
    x = prices["low"]+(roots["binding"]-roots["low"])/counts["low"]
    radius = err/counts["low"]
    print("crossing in 1e-30 units", (x-radius)*10**30//1, -(-(x+radius)*10**30//1))


if __name__ == "__main__":
    main()
