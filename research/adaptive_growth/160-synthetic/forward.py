"""Verify all seals, then replay each stream, splitting speed only at purchase."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import ceil, floor

import problem as p
from seal import verify, PRICES, LOW, HIGH
from observations import first, START, weights, posterior_map, increments, error_fraction

D = START*10*32**63
U = 1 << 200
WIDTH = F(126, U)


def show(x, digits=12):
    n = round(x*10**digits)
    a, b = divmod(abs(n), 10**digits)
    return ("-" if n < 0 else "")+f"{a}.{b:0{digits}d}"


def interval(x, err=WIDTH, digits=22):
    scale = 10**digits
    lo = floor((x-err)*scale)
    hi = ceil((x+err)*scale)
    assert F(lo, scale) <= x-err <= x+err <= F(hi, scale)
    assert hi-lo <= 2
    return f"[{show(F(lo,scale),digits)}, {show(F(hi,scale),digits)}]"


def stream(side, script, local, name, graph, rival, spot):
    arm, initial, _ = script
    if side or name == "binding":
        mode = arm
    elif name == "lottery":
        mode = "H"+arm
    else:
        mode = "R" if arm == "R" and PRICES[name] > p.RENT else "S"
    hist = defaultdict(lambda: [0, 0])
    lookup = posterior_map(graph[0][:graph[1][2]])
    for a, b in local.values():
        s, i, j = lookup[F(a, b)]
        masses = hist[s, graph[2][i, j], mode]
        masses[0] += a*(D//START)
        masses[1] += b*(D//START)
    counts = [D*(arm == "L"), 0, 0, 0]  # orders, rentals, installed uses, spot
    active = counts[0]
    if initial == "B":
        assert mode in ("R", "HR", "L", "S")
        counts[{"L": 2, "S": 3}.get(mode, 1)] = D
    ledger, loss, fast_orders = [counts], 0, 0
    for day in range(2, 65):
        nxt = defaultdict(lambda: [0, 0])
        counts = [0]*4
        online = 0
        for (s, k, mode), (x, z) in hist.items():
            i, j = graph[0][k]
            a, b = weights(s, i, j)
            assert x*b == z*a
            table = spot if mode == "S" else rival
            code = table[s][day][mode][k]
            if code >= 4:
                assert mode in ("HN", "HR") and day < 64 and x%10 == z%10 == 0
                counts[0] += x+z
                fast, slow = divmod(code-4, 3)
                fast_orders += 9*((x+z)//10)
                paths = [(fast, "L", "L", 9*x//10, 9*z//10),
                         (slow, mode, "L", x//10, z//10)]
            else:
                paths = [(code, mode, mode, x, z)]
            for r, serving, tomorrow, left, right in paths:
                assert left%32 == right%32 == 0
                online += (serving == "L")*(left+right)
                if r == 2:
                    assert serving in ("R", "HR", "S", "L")
                    counts[{"L": 2, "S": 3}.get(serving, 1)] += left+right
                read = "XZB"[r]
                num, den = error_fraction(s, i, j, read)
                loss += (left+right)*(num*U//den)
                for di, dj, l, h in increments(read):
                    dest = graph[2][i+di, j+dj]
                    state = nxt[s, dest, tomorrow]
                    state[0] += left//32*l
                    state[1] += right//32*h
        assert tuple(map(sum, zip(*nxt.values()))) == (9*D//16, 7*D//16)
        assert counts[2] <= online == active+9*counts[0]//10
        active += counts[0]
        assert active == sum(x+z for (_, _, m), (x, z) in nxt.items() if m == "L") <= D
        assert sum(counts[1:]) <= D
        hist = nxt
        ledger.append(counts)
    assert 10*fast_orders == 9*(active-ledger[0][0])
    return F(loss, D*U), ledger


def replay(name, row, graph, rival, spot):
    cost, pair, n, ties, gap = row
    joint, seen, loss = first("common", pair)
    ledgers = []
    for side in range(2):
        err, counts = stream(side, pair[side], seen[side], name, graph, rival, spot)
        loss += err
        ledgers.append(counts)
    assert sum(side[0][1]+side[0][3] for side in ledgers) <= D
    daily = ledgers[0]+ledgers[1]
    orders, rent, uses, bought = [F(sum(row), D) for row in zip(*daily)]
    price = PRICES.get(name, 0)
    fees = [F(sum(arm == "R" for arm, _, _ in pair), 16),
            F(sum(code != "-" for _, _, code in pair), 16),
            orders/2, rent*p.RENT, uses*p.USE, bought*price]
    fee = p.FEE if name != "binding" else 0
    total = loss+sum(fees)+fee
    assert F(cost, p.Q) <= total-fee+WIDTH
    assert total-fee <= F(cost+p.WIDTH, p.Q)
    digest = sha256("".join(" ".join(map(str, row))+"\n" for row in daily).encode()).hexdigest()
    print(name, *pair, f"{ties}/{n}", *(show(v) for v in (
        loss, orders, rent, uses, bought, *fees, fee, sum(fees)+fee, total)))
    print("  bits", *(f"{k}={F(joint[k],START)}" for k in sorted(joint)), "ledger", digest)
    print("  bill", interval(total), "runner-up gap", interval(F(gap, p.Q), F(p.WIDTH, p.Q)))
    return total, loss, bought, ledgers


def main():
    _, graph, rows, rivals, tables = verify()
    print("contract A B ties/menu error orders rentals installed_reads spot_reads",
          "entry bits order_cost rent_cost installed_cost spot_cost fee charges paid")
    results = {k: replay(k, v, graph, rivals, tables.get(k)) for k, v in rows.items()}
    fixed, lottery = results["binding"][0], results["lottery"][0]
    assert fixed+WIDTH < lottery
    assert results["probe"][1:] == results["binding"][1:]
    assert results["probe"][0] == fixed+p.FEE
    print("lottery minus binding", interval(lottery-fixed))
    for name, price in PRICES.items():
        cost = results[name][0]
        print(name, "spot minus binding", interval(cost-fixed), "minus lottery", interval(cost-lottery))
    low, high = results["low"], results["high"]
    assert low[1:] == high[1:] and low[2] > 0
    assert low[0]+WIDTH < fixed < high[0]-WIDTH
    assert high[0]-low[0] == low[2]*(HIGH-LOW)
    root = LOW+(fixed-low[0])/low[2]
    print("local expected spot reads", low[2])
    print("crossing", interval(root, WIDTH/low[2], 30))
    assert LOW < root-WIDTH/low[2] <= root+WIDTH/low[2] < HIGH
    print("spot use by request", *(f"{d}={F(h[3],D)}" for d, h in enumerate(low[3][0], 1) if h[3]))


if __name__ == "__main__":
    main()
