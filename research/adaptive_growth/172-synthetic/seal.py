"""Lower Bellman bounds and a reproducible policy commitment for issue 172."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError("enable assertions")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


for line in (HERE/"inputs.sha256").read_text().splitlines():
    expected, name = line.split()
    assert digest(HERE.parent/name) == expected, name
sys.path.insert(0, str(HERE.parent/"128-synthetic"))
import continuation as c
import plan

Q, SPOT, FEE = c.Q, c.Q//3, F(1, 125)
WIDTH = 512  # downward error per pair in 1/Q units
FIXED = {"N": None, "R": c.RENT, "L": c.USE, "U": SPOT}
CAP = 3


def scripts(binding, available):
    for d in plan.DIRECTIONS:
        for a, b in product(plan.scripts(d in ("AB", "both")),
                            plan.scripts(d in ("BA", "both"))):
            if not binding and a[0] == "L":
                continue
            if a[:2] == b[:2] == "RB":
                continue
            yield a, b
            if available and a[:2] == "RB":
                yield "N"+a[1:], b


def rank(pair):
    return (sum(p[0] == "R" for p in pair), sum(p[2] != "-" for p in pair),
            sum(p[0] == "L" for p in pair), sum(p[1] == "B" for p in pair), pair)


def opening(ids, values, balance, previous, n):
    # Values for positive balances exclude the future bill at the starting
    # balance. On a first spot use, continue with one fewer right.
    binding = balance == "binding"
    finite = isinstance(balance, int)
    offers = []
    for pair in scripts(binding, not binding and balance != 0):
        cost = previous[balance] if finite else 0
        weights = Counter()
        for side, (arm, read, bit) in enumerate(pair):
            mode = arm
            if side == 0 and not binding and arm == "N":
                if finite:
                    left = balance-int(read == "B")
                    assert left >= 0
                    cost = previous[left] + (SPOT if read == "B" else 0)
                    mode = left or "N"
                else:
                    mode = "U"
            x = "XZB".index(read)
            cost += Q-9*(81, 49, 130)[x]*Q//4096
            cost += (arm == "R")*c.ENTRY+(arm == "L")*c.BUY+(bit != "-")*c.BIT
            if read == "B" and not (arm == "N" and finite):
                cost += FIXED[mode]
            for l, r, i, j in c.ROWS[x]:
                for u, v, s, a, b in plan.messages(pair[1-side], "common"):
                    weights[s, mode, ids[i+a, j+b]] += 9*l*u+7*r*v
        assert sum(weights.values()) == 8192
        bill = cost+sum(w*values[s, m][k] for (s, m, k), w in weights.items())//4096
        offers.append((bill, pair, cost, weights))
    assert len(offers) == (759 if binding else 451 if balance == 0 else 566)
    offers.sort(key=lambda row: (row[0], rank(row[1])))
    best = offers[0][0]
    tied = [row for row in offers if row[0]-best <= WIDTH*n]
    assert all(row[2:] == offers[0][2:] for row in tied), (balance, n, tied)
    gap = offers[len(tied)][0]-best
    return best, [list(row[1]) for row in tied], len(offers), gap


def choose(values, fee, width):
    x, z, both = values
    options = [(x, 0), (z, 1)]
    if fee is not None:
        options.append((both+fee, 2))
    options.sort()
    assert options[1][0]-options[0][0] > width
    return options[0]


def solve(graph, data, s, prices, tables, n):
    # For a finite balance the dual read continues in a lower column.
    sizes = graph[1]
    after = {m: [0]*sizes[-1] for m in prices}
    for t in range(64, 1, -1):
        now = {}
        for mode, fee in prices.items():
            nxt = after[mode]
            code, vals = bytearray(), []
            if isinstance(mode, int):
                lower = after[mode-1 or "N"]
            for node in data[:sizes[t]]:
                if isinstance(mode, int):
                    x, z, _ = c.costs(node, nxt, False)
                    a, b, m, _, _, rb, _, _, _, _, same, bx, bz = node
                    both = rb+(8*m*lower[same]+(7*a+b)*lower[bx]+(a+7*b)*lower[bz])//(16*m)
                    costs = x, z, both
                else:
                    costs = c.costs(node, nxt, fee is not None)
                val, read = choose(costs, fee, WIDTH*n)
                vals.append(val)
                code.append(read)
            now[mode] = vals
            tables[n, s, t, mode] = bytes(code)
        after = now
    return {(s, m): v for m, v in after.items()}


def generate():
    files = {name: digest(HERE/name) for name in ("PROTOCOL.md", "inputs.sha256", "seal.py")}
    graph = c.lattice()
    signature = c.digest([graph[0], graph[1], graph[3], c.ROWS, c.BASE, c.MODES])
    prior = json.loads((HERE.parent/"128-synthetic"/"seal.json").read_text())
    assert signature == prior["graph"]
    models = {s: c.model(graph, s) for s in c.OFFSETS}
    fits = {str(s): c.digest([(3*a, 3*b, 4*m) for a, b, m, *_ in data])
            for s, data in models.items()}
    assert all(prior["grids"][s]["fits"] == v for s, v in fits.items())
    receipt = dict(files=files, graph=signature, fits=fits, first=[27, 21, 64],
                   cap=CAP, actions={}, openings={})
    tables, values, rows = {}, {}, {}
    previous = [0]*(CAP+1)
    for n in range(1, CAP+1):
        prices = FIXED.copy() if n == 1 else {"N": None}
        for k in range(1, CAP+1):
            # Cost of a spot use includes the difference in future bills.
            prices[k] = SPOT+previous[k-1]-previous[k]
        for s, data in models.items():
            values.update(solve(graph, data, s, prices, tables, n))
        receipt["actions"][str(n)] = sha256(b"".join(
            tables[n, s, t, m] for s in c.OFFSETS for t in range(2, 65)
            for m in prices)).hexdigest()
        keys = ["binding", "unlimited"] if n == 1 else []
        for balance in keys+list(range(CAP+1)):
            label = f"{n}/{balance}"
            row = opening(graph[2], values, balance, previous, n)
            rows[n, balance] = row
            receipt["openings"][label] = row[1]
        previous = [rows[n, k][0] for k in range(CAP+1)]
    return receipt, graph, tables, rows


def verify():
    receipt, *data = generate()
    assert receipt == json.loads((HERE/"seal.json").read_text())
    return data


if __name__ == "__main__":
    print(json.dumps(generate()[0], sort_keys=True, indent=2))
