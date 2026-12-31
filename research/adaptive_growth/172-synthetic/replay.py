"""Score the sealed choices by propagating exact source masses and inventory."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256

from seal import verify, c, Q, FEE, CAP, WIDTH, SPOT
from observations import START, first, posterior_map, weights, increments, error_fraction

U = 1 << 192
ERR = F(126, U)


def decimal(x, digits=12):
    v = round(x*10**digits)
    whole, fraction = divmod(abs(v), 10**digits)
    return ("-" if v < 0 else "")+f"{whole}.{fraction:0{digits}d}"


def bounds(lo, hi):
    unit = 10**18
    a, b = lo*unit//1, -((-hi*unit)//1)
    assert F(a, unit) <= lo <= hi <= F(b, unit) and b-a <= 2
    return f"[{decimal(F(a, unit), 18)}, {decimal(F(b, unit), 18)}]"


def population():
    return defaultdict(lambda: [0, 0])


def stream(graph, tables, initial, n, mode, deviations):
    # All selected scripts start with A reading X, B renting both.
    lookup = posterior_map(graph[0][:graph[1][2]])
    hist = population()
    for x, z in initial.values():
        s, i, j = lookup[F(x, z)]
        cell = hist[s, i, j, mode]
        cell[0] += x
        cell[1] += z
    den, loss, uses = START, 0, 0
    for t in range(2, 65):
        nxt = population()
        for (s, i, j, k), (x, z) in hist.items():
            a, b = weights(s, i, j)
            assert a*z == b*x and x+z > 0
            idx = graph[2][i, j]
            r = tables[n, s, t, k or "N"][idx]
            if isinstance(k, int):
                baseline = tables[1, s, t, "U"][idx]
                if r != baseline:
                    deviations[s, t, idx, r, k] += F(x+z, den)
            left = k
            if r == 2:
                uses += x+z
                if isinstance(k, int):
                    assert k > 0
                    left -= 1
                else:
                    assert k in ("R", "U")
            num, div = error_fraction(s, i, j, "XZB"[r])
            loss += (x+z)*(num*U//div)
            for di, dj, l, h in increments("XZB"[r]):
                dst = nxt[s, i+di, j+dj, left]
                dst[0] += x*l
                dst[1] += z*h
        den *= 32
        uses *= 32
        loss *= 32
        assert tuple(map(sum, zip(*nxt.values()))) == (9*den//16, 7*den//16)
        hist = nxt
    end = Counter()
    for (*_, k), pair in hist.items():
        end[k] += F(sum(pair), den)
    assert sum(end.values()) == 1
    if isinstance(mode, int):
        assert all(0 <= k <= mode for k in end)
        assert F(uses, den) == mode-sum(k*w for k, w in end.items())
    return F(loss, den*U), F(uses, den), end


def regret(graph, tables, cases):
    # Bellman differences against unlimited access, evaluated on bank histories.
    needed = {key[:4] for entries in cases.values() for key in entries}
    gaps = {}
    for s in c.OFFSETS:
        nodes = c.model(graph, s)
        after = [0]*graph[1][-1]
        for t in range(64, 1, -1):
            now = []
            for idx, node in enumerate(nodes[:graph[1][t]]):
                x, z, b = c.costs(node, after)
                options = x, z, b+SPOT
                r = tables[1, s, t, "U"][idx]
                assert options[r] == min(options)
                now.append(options[r])
                for a in range(3):
                    key = s, t, idx, a
                    if key in needed:
                        gaps[key] = F(options[a]-options[r], Q)
            after = now
    assert needed == gaps.keys()
    data = {}
    for key, entries in cases.items():
        costs = Counter()
        for (s, t, idx, r, k), prob in entries.items():
            better = tables[1, s, t, "U"][idx]
            kind = ("reserve" if k else "empty") if better == 2 else "other"
            costs[kind] += prob*gaps[s, t, idx, r]
            costs[kind+" count"] += prob
        data[key] = costs
    return data


def main():
    graph, tables, rows = verify()
    assert all(row[1][0] == ["NXM", "RBZ"] for row in rows.values())
    _, initial, risk = first("common", ("NXM", "RBZ"))
    partner, rental, _ = stream(graph, tables, initial[1], 1, "R", {})
    rental += 1
    fixed = F(3, 16)+rental*F(9, 32)
    print("Per pair: membership 1/16, two bits 1/8, no installation, rentals",
          decimal(rental), "charges before spot and option", decimal(fixed))
    errors, spot, transitions, bills, cases = {}, {}, {}, {}, {}
    for key in rows:
        n, k = key
        mode = {"binding": "N", "unlimited": "U"}.get(k, k)
        loss, count, end = stream(graph, tables, initial[0], n, mode,
                                  cases.setdefault(key, Counter()))
        errors[key] = loss+partner+risk
        spot[key] = count
        transitions[key] = end
        bills[key] = errors[key]+fixed+count/3+(k != "binding")*FEE
    bind, free = bills[1, "binding"], bills[1, "unlimited"]
    costs = regret(graph, tables, cases)
    print("remaining/balance scripts tied next_gap current_error spots current_bill",
          "end probabilities in ascending balance, exact distribution SHA-256")
    for key, (_, starts, menu, gap) in rows.items():
        n, k = key
        end = transitions[key]
        probs = [end[j] for j in range(k+1)] if isinstance(k, int) else []
        digest = sha256(" ".join(map(str, probs)).encode()).hexdigest() if probs else "-"
        print(f"{n}/{k}", menu, len(starts), *map(decimal, (
            F(gap, Q), errors[key], spot[key], bills[key], *probs)), digest)
        if isinstance(k, int):
            charge = sum(costs[key][v] for v in ("empty", "reserve", "other"))
            assert abs(bills[key]-free-charge) <= 2*ERR
    print("Controls per pair: binding, one, unlimited")
    for name in ("binding", 1, "unlimited"):
        lo = F(rows[1, name][0], Q)+(name != "binding")*FEE
        assert lo <= bills[1, name]+ERR and bills[1, name] <= lo+F(WIDTH, Q)
        print(name, bounds(lo, lo+F(WIDTH, Q)), "saving", decimal(bind-bills[1, name]))
    assert decimal(bind) == "60.438924888703"
    assert decimal(bind-bills[1, 1], 9) == "-0.002374692"
    assert decimal(bind-free, 9) == "0.004441576"
    for m in range(1, CAP+1):
        dist = Counter({m: F(1)})
        bill = loss = used = F(0)
        print("bank", m, "service, entry probabilities 0..m, spots, current bill,",
              "excess over unlimited, empty, reserve, other, empty and reserve counts")
        for n in range(m, 0, -1):
            def mean(mapping):
                return sum(w*mapping[n, k] for k, w in dist.items())

            current = mean(bills)
            bill += current
            loss += mean(errors)
            used += mean(spot)
            breakdown = [sum(w*costs[n, k][tag] for k, w in dist.items())
                         for tag in ("empty", "reserve", "other", "empty count", "reserve count")]
            print(m+1-n, *map(decimal, [*(dist[k] for k in range(m+1)), mean(spot),
                                       current, current-free, *breakdown]))
            nxt = Counter()
            for k, w in dist.items():
                for j, p in transitions[n, k].items():
                    nxt[j] += w*p
            assert sum(nxt.values()) == 1 and used+sum(k*w for k, w in nxt.items()) == m
            dist = nxt
        lo = F(rows[m, m][0], Q)+m*FEE
        width = F(m*WIDTH, Q)
        assert lo <= bill+m*ERR and bill <= lo+width
        assert bill == loss+m*(fixed+FEE)+used/3
        print("end", *map(decimal, (dist[k] for k in range(m+1))), "unused", decimal(m-used))
        print("error spots spot_cost fees charges total", *map(decimal, (
            loss, used, used/3, m*FEE, bill-loss, bill)))
        print("optimal bill", bounds(lo, lo+width))
        for name in ("binding", 1, "unlimited"):
            delta = F(m*rows[1, name][0]-rows[m, m][0], Q)-m*FEE*(name == "binding")
            if m == name == 1:
                print("saving vs 1 exact tie")
            else:
                print("saving vs", name, bounds(delta-width, delta+width))


if __name__ == "__main__":
    main()
