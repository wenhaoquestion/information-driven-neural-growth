"""Self-check by direct terminal bills, raw likelihoods and upward rounding."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import ceil
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError("enable assertions")
for line in (HERE/"inputs.sha256").read_text().splitlines():
    digest, name = line.split()
    assert sha256((HERE.parent/name).read_bytes()).hexdigest() == digest
sys.path.insert(0, str(HERE.parent/"160-synthetic"))
from independent import graph, kernel, openings, first, OFFSETS

S = 375 << 160
FEE = S//125
PRICE = {"R": 9*S//32, "L": 5*S//32, "U": S//3, 1: S//3, 2: S//3, 3: S//3}
MASS = 16384*32**63
BUDGETS = range(4)


def upper(cells, sizes, previous, modes, n):
    # Future pairs enter as the full terminal bill at each possible balance.
    end = {m: [previous.get(m, 0)]*sizes[-1] for m in modes}
    decisions = {}
    for t in range(64, 1, -1):
        start = {}
        for m in modes:
            dst = end[m]
            dual = end[m-1] if isinstance(m, int) and m else dst
            values, actions = [], bytearray()
            for _, _, d, trials in cells[:sizes[t]]:
                risk, ((x, a), (y, b)) = trials[0]
                left = (risk*S+a*dst[x]+b*dst[y]+d-1)//d
                risk, ((x, a), (y, b)) = trials[1]
                right = (risk*S+a*dst[x]+b*dst[y]+d-1)//d
                choices = [(left, 0), (right, 1)]
                if m in PRICE:
                    risk, ((x, a), (y, b), (z, c)) = trials[2]
                    pay = (risk*S+a*dual[x]+b*dual[y]+c*dual[z]+d-1)//d
                    choices.append((pay+PRICE[m], 2))
                choices.sort()
                assert choices[1][0]-choices[0][0] > 128*n
                values.append(choices[0][0])
                actions.append(choices[0][1])
            start[m] = values
            decisions[t, m] = bytes(actions)
        end = start
    return end, decisions


def search(k, roots, previous, lookup, seal, n):
    # A with zero inventory has exactly the non-installing, non-spot menu.
    finite = isinstance(k, int)
    offers = {}
    for a, b in product(openings(k != "binding" and k != 0, k == 0),
                        openings(False, False)):
        if a[1] == "B" and a[0] != "L" and b[:2] == "RB":
            continue
        seen, _, risk = first(a, b)
        value = risk*S+(k != "binding")*FEE
        for side, (arm, read, bit) in enumerate((a, b)):
            value += (bit != "-")*S//16+(arm == "R")*S//16+(arm == "L")*S//2
            mode = arm
            if side == 0 and arm == "N" and k != "binding":
                mode = k if finite else "U"
            elif side == 0 and finite:
                value += previous[k]  # member pays by ordinary rental
            if read == "B":
                value += PRICE[mode]
                if isinstance(mode, int):
                    mode -= 1
            for u, v in seen[side].values():
                s, idx = lookup[F(u, v)]
                value += F((u+v)*roots[s][mode][idx], 16384)
        offers[a, b] = value
    assert len(offers) == (759 if k == "binding" else 451 if k == 0 else 566)
    best = min(offers.values())
    tied = sorted([a, b] for (a, b), v in offers.items() if v == best)
    assert tied == sorted(seal["openings"][f"{n}/{k}"])
    assert min(v-best for v in offers.values() if v != best) > 128*n
    return ceil(best)


def trace(records, mode, cells, actions, lookup, edges):
    # Propagate total predictive mass. No hidden-source weights in this pass.
    hist = Counter()
    for u, v in records.values():
        hist[(*lookup[F(u, v)], mode)] += (u+v)*(MASS//16384)
    risk = count = 0
    for t in range(2, 65):
        nxt = Counter()
        for (s, i, m), weight in hist.items():
            a, b, d, options = cells[s][i]
            r = actions[s][t, m][i]
            risk += weight*((options[r][0]*S+d-1)//d)
            if r == 2:
                assert m in PRICE
                count += weight
                if isinstance(m, int):
                    m -= 1
                    assert m >= 0
            for j, l, h in edges[i][r]:
                part, rem = divmod(weight*(a*l+b*h), 32*(a+b))
                assert rem == 0
                if t < 64:
                    x, z = cells[s][j][:2]
                    assert x*b*h == z*a*l
                nxt[s, j, m] += part
        assert sum(nxt.values()) == MASS
        hist = nxt
    end = Counter()
    for (_, _, m), weight in hist.items():
        end[m] += F(weight, MASS)
    return F(risk, MASS*S), F(count, MASS), end


def endpoints(line):
    return tuple(map(F, line.split("[")[1].split("]")[0].split(", ")))


def main():
    seal = json.loads((HERE/"seal.json").read_text())
    report = (HERE/"results.txt").read_text().splitlines()
    states, sizes, edges = graph()
    cells = {s: kernel((states, sizes, edges), s) for s in OFFSETS}
    lookup = {F(a, b): (s, i) for s in OFFSETS
              for i, (a, b, _, _) in enumerate(cells[s][:sizes[2]])}
    assert len(lookup) == 3*sizes[2]
    seen, _, initial = first("NXM", "RBZ")
    roots, actual, transitions, ledger = {}, {}, {}, {}
    previous = dict.fromkeys(BUDGETS, 0)
    for n in (1, 2, 3):
        modes = (["R", "L", "U"] if n == 1 else [])+list(BUDGETS)
        actions = {}
        for s in OFFSETS:
            vals, actions[s] = upper(cells[s], sizes, previous, modes, n)
            if n == 1:
                roots[s] = dict(vals, N=vals[0])
            else:
                roots[s].update(vals)
        order = [0, *[m for m in modes if m != 0]]
        data = b"".join(actions[s][t, m] for s in OFFSETS for t in range(2, 65) for m in order)
        assert sha256(data).hexdigest() == seal["actions"][str(n)]
        if n == 1:
            partner, rentals, _ = trace(seen[1], "R", cells, actions, lookup, edges)
            fixed = F(3, 16)+(1+rentals)*F(9, 32)
        for k in (["binding", "unlimited"] if n == 1 else [])+list(BUDGETS):
            value = search(k, roots, previous, lookup, seal, n)
            actual[n, k] = value
            label = f"{n}/{k}"
            assert seal["openings"][label][0] == ["NXM", "RBZ"]
            m = {"binding": 0, "unlimited": "U"}.get(k, k)
            risk, count, end = trace(seen[0], m, cells, actions, lookup, edges)
            loss = initial+partner+risk
            bill = loss+fixed+count/3+F(k != "binding", 125)
            line = next(r.split() for r in report if r.startswith(label+" "))
            for v, printed in zip((loss, count, bill), line[4:7], strict=True):
                assert abs(v-F(printed)) <= F(1, 2*10**12)
            if isinstance(k, int):
                assert all(0 <= j <= k for j in end)
                assert sum((k-j)*p for j, p in end.items()) == count
                raw = " ".join(str(end[j]) for j in range(k+1))
                assert sha256(raw.encode()).hexdigest() == line[-1]
                transitions[n, k] = end
                ledger[n, k] = loss, count, bill
                bill += sum(w*F(previous[j], S) for j, w in end.items())
            assert abs(bill-F(value, S)) <= F(128, S)
        previous = {k: actual[n, k] for k in BUDGETS}
        print("pairs left", n, "all actions, openings, transitions, losses and charges matched")

    savings = {0: 0}
    for m in (1, 2, 3):
        block = report.index(next(r for r in report if r.startswith(f"bank {m} service")))
        dist = Counter({m: F(1)})
        used = loss = paid = F(0)
        for n in range(m, 0, -1):
            line = report[block+m-n+1].split()
            for k in range(m+1):
                assert abs(dist[k]-F(line[k+1])) <= F(1, 2*10**12)
            nxt = Counter()
            for k, w in dist.items():
                a, b, c = ledger[n, k]
                loss += a*w
                used += b*w
                paid += c*w
                for j, p in transitions[n, k].items():
                    nxt[j] += w*p
            dist = nxt
        assert used+sum(k*w for k, w in dist.items()) == m
        assert paid == loss+m*(fixed+F(1, 125))+used/3
        assert abs(paid-F(actual[m, m], S)) <= F(128*m, S)
        lines = [r for r in report if r.startswith("optimal bill ")]
        lo, hi = endpoints(lines[m-1])
        assert lo <= F(actual[m, m]-128*m, S) <= F(actual[m, m], S) <= hi
        for name in ("binding", 1, "unlimited"):
            delta = F(m*actual[1, name]-actual[m, m], S)
            if m == name == 1:
                assert delta == 0
                continue
            line = [r for r in report if r.startswith(f"saving vs {name} ")][m-1]
            lo, hi = endpoints(line)
            err = F(128*m, S)
            assert lo <= delta-err <= delta+err <= hi
            if name == "binding":
                savings[m] = delta-err
            win = (name == "binding" and m == 3) or name == 1
            assert (delta-err > 0 if win else delta+err < 0)
        print("bank", m, "exhaustion and expected unused, rounded in trillionths",
              round(dist[0]*10**12), round((m-used)*10**12))
    print("First strict saving over binding and separate rights: 3")
    # One block of three pays for every possible short remainder.
    assert savings[3]+min(savings[r] for r in range(3)) > F(1, 1000)
    print("Certified total saving for one triple plus any remainder exceeds 0.001")


if __name__ == "__main__":
    main()
