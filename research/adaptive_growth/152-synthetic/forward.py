"""Reproduce all decision seals before charging the two private streams."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256

import policy
from policy import Q, PAIR, OPEN, HERE
import dates
from score import restrict, bits
import replay
from observations import posterior_map, weights, increments, error_fraction

D, UNIT, WIDTH = replay.D, replay.UNIT, replay.WIDTH
FEE = F(1, 125)


def display(x):
    return replay.display(x)


def directed(x, radius=WIDTH, digits=14):
    scale = 10**digits
    lo, hi = (x-radius)*scale//1, -((radius-x)*scale//1)
    assert hi-lo <= 2

    def show(n):
        a, b = divmod(abs(n), scale)
        return ("-" if n < 0 else "")+f"{a}.{b:0{digits}d}"
    return f"[{show(lo)},{show(hi)}]"


def first_states(graph, local, side):
    lookup = posterior_map(graph[0][:graph[1][2]])
    day, (_, masses) = replay.start(OPEN[side], "fixed", local, lookup)
    return day, {(s, graph[2][i, j], False): (x, z) for s, i, j, x, z in masses}


def step(nxt, graph, s, k, installed, read, x, z):
    i, j = graph[0][k]
    assert x%32 == z%32 == 0
    for u, v, l, r in increments(read):
        dest = graph[2][i+u, j+v]
        pair = nxt[s, dest, installed]
        pair[0] += x//32*l
        pair[1] += z//32*r


def stream(name, side, graph, grids, tables, local):
    day, hist = first_states(graph, local, side)
    ledger, risk, active, uninstalled = [day], 0, 0, {}
    delayed = name == "delayed" and side == 0
    for t in range(2, 65):
        nxt = defaultdict(lambda: [0, 0])
        orders = rented = used = serving = 0
        for (s, k, installed), (x, z) in hist.items():
            i, j = graph[0][k]
            a, b = weights(s, i, j)
            assert a*z == b*x
            table = grids[s][t-2]
            if installed:
                code = table[2][k]
            elif side:
                code = table[4 if name == "full" else 1][k]
            elif delayed:
                code = tables[s][t][2][k]
            else:
                code = table[0 if name == "fixed" else 3][k]
            buy, r = divmod(code, 4)
            assert buy in (0, 1) and r < 3 and not (installed and buy)
            if not installed and not side:
                uninstalled[t, s, k] = x+z
            live = installed or (buy and not delayed)
            read = "XZB"[r]
            orders += buy*(x+z)
            serving += live*(x+z)
            if read == "B":
                if live:
                    used += x+z
                else:
                    assert side == 1
                    rented += x+z
            num, den = error_fraction(s, i, j, read)
            risk += (x+z)*(num*UNIT//den)
            step(nxt, graph, s, k, bool(installed or buy), read, x, z)
        assert tuple(map(sum, zip(*nxt.values()))) == (9*D//16, 7*D//16)
        assert serving == active+(0 if delayed else orders)
        assert used <= serving <= D-rented
        active += orders
        assert active <= D
        ledger.append((orders, rented, used))
        hist = nxt
    assert not ledger[-1][0]
    return F(risk, D*UNIT), ledger, uninstalled


def report(name, bill, graph, grids, tables, seen, initial):
    a, left, path = stream(name, 0, graph, grids, tables, seen[0])
    b, right, _ = stream(name, 1, graph, grids, tables, seen[1])
    assert left[0] == (0, 0, 0) and right[0] == (0, D, 0)
    assert all(x == u == 0 for x, _, u in right)
    orders, rents, uses = (F(sum(v), D) for v in zip(*(left+right)))
    loss = initial+a+b
    fees = [F(1, 16), F(2, 16), rents*F(9, 32), orders/2, uses*F(5, 32)]
    gross = loss+sum(fees)
    assert F(bill, Q) <= gross+WIDTH and gross <= F(bill+PAIR, Q)
    fee = 0 if name == "fixed" else FEE
    tag = sha256("".join(f"{x} {r} {u}\n" for x, r, u in left+right).encode()).hexdigest()
    if name != "delayed":
        ref = "full" if name == "immediate" else name
        text = (HERE.parent/"140-synthetic/results.txt").read_text().splitlines()
        n, = [i for i, line in enumerate(text) if line.startswith(ref+" ") and line.split()[1][0].isdigit()]
        assert abs(gross-F(text[n].split()[-3]))+WIDTH < F(2, 10**12)
        assert any(tag in row for row in text[n+1:n+3])
    print(name, *(display(v) for v in [loss, orders, rents, uses, *fees, sum(fees),
                                       gross, fee, gross+fee]))
    print("  ledger", tag)
    if name == "delayed":
        print("  error", directed(loss), "service", directed(sum(fees), 0),
              "gross", directed(gross), "paid", directed(gross+fee))
        print("  orders", *(f"{t}={F(x,D)}" for t, (x, _, _) in enumerate(left, 1) if x),
              "never", 1-orders)
    return gross, loss, left, right, path


def changes(graph, tables, margins, local, immediate, delayed):
    # Stop matching at the first different action, or at a joint order.
    _, hist = first_states(graph, local, 0)
    common = {}
    split = defaultdict(int)
    for day in range(2, 65):
        nxt = defaultdict(lambda: [0, 0])
        for (s, k, _), (x, z) in hist.items():
            common[day, s, k] = x+z
            i, d = (tables[s][day][m][k] for m in (1, 2))
            if i >= 4 or d >= 4:
                split["both" if min(i, d) >= 4 else "immediate" if i >= 4 else "delayed"] += x+z
            elif i != d:
                split["read"] += x+z
            else:
                step(nxt, graph, s, k, False, "XZ"[i], x, z)
        hist = nxt
    split["never"] = sum(x+z for x, z in hist.values())
    assert sum(split.values()) == D
    print("first split or common stop", *(f"{k}={F(v,D)}" for k, v in sorted(split.items())))
    print("day posterior immediate_mass delayed_mass shared_mass immediate delayed",
          "immediate_margin delayed_margin")
    for key in sorted(immediate.keys() | delayed.keys()):
        day, s, k = key
        codes = [tables[s][day][m][k] for m in (1, 2)]
        if codes[0] == codes[1] or min(codes) >= 4:
            continue
        x, z = weights(s, *graph[0][k])
        mass = [F(h.get(key, 0), D) for h in (immediate, delayed, common)]
        assert mass[2] <= min(mass[:2])
        signs = [margins[s][day][m][k] for m in range(2)]
        assert all((v > 0) == (c >= 4) for v, c in zip(signs, codes))
        print(day, F(x, x+z), *mass,
              *(("order-" if r >= 4 else "wait-")+"XZB"[r%4] for r in codes),
              *(directed(F(v, Q), F(128, Q)) for v in signs))


def main():
    _, graph, grids, tables, gaps, options, fixed, full, rejected = policy.verify()
    _, _, _, layers, menus, bills, previous, _, _ = dates.verify()
    assert full == previous and fixed == bills[()]
    chosen = (3, 7)
    two = restrict(grids, layers, menus[chosen])
    seen, first_loss = bits()
    for name, rows in options.items():
        print(name, "openings", len(rows), "best by direction before fee")
        for d in policy.plan.DIRECTIONS:
            v, p, pending, _ = next(r for r in rows if r[3] == d)
            print(" ", d, *p, "order-first", pending, directed(F(v, Q), F(PAIR, Q)))
        ties = sum(r[0] == rows[0][0] for r in rows)
        print("  exact minimizers", ties, "next strict gap",
              directed(F(rows[ties][0]-rows[0][0], Q), F(PAIR, Q)))
    print("class error orders rentals uses entry bits rental_cost purchase_cost use_cost",
          "service gross fee paid")
    results = {}
    for name, cost in (("fixed", fixed), ("3+7", bills[chosen]), ("full", full),
                       ("immediate", options["immediate"][0][0]),
                       ("delayed", options["delayed"][0][0])):
        results[name] = report(name, cost, graph, two if name == "3+7" else grids,
                               tables, seen, first_loss)
    assert results["immediate"] == results["full"]
    assert results["delayed"] == results["fixed"]
    assert all(v[3] == results["fixed"][3] for v in results.values())
    f, two, full, i, d = [v[0] for v in results.values()]
    for name, value in (("3+7", two), ("immediate", i), ("full", full), ("delayed", d)):
        if name == "delayed":
            print(name, "gross saving exactly 0 net exactly -0.008")
        else:
            print(name, "gross saving", directed(f-value), "net", directed(f-value-FEE))
    print("delay cost", directed(d-i), "delayed minus two", directed(d-two))
    changes(graph, tables, gaps, seen[0], results["immediate"][4], results["delayed"][4])


if __name__ == "__main__":
    main()
