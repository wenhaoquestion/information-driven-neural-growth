"""Exhaustive starting menu after reduction by observational equivalence."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import continuation as c

HERE = Path(__file__).resolve().parent
DIRECTIONS = ("none", "AB", "BA", "both")
LAWS = ("common", "independent")
OPENINGS = ("NX", "NZ", "RX", "RZ", "RB", "LX", "LZ", "LB")
# A script is contract (N,R,L), read (X,Z,B), then outgoing code.
# B reads both, M reports a match, X/Z report disagreement favoring X/Z,
# E reports agreement, 0 is a paid constant and - is no message.
CODES = ("M0", "M0", "XZE0")
WITNESS = ("NXM", "NXM")
RADIUS = 260


def scripts(on):
    for opening in OPENINGS:
        for code in CODES["XZB".index(opening[1])] if on else "-":
            yield opening+code


def candidates(direction):
    for left, right in product(scripts(direction in ("AB", "both")),
                               scripts(direction in ("BA", "both"))):
        if not (left[:2] == right[:2] == "RB"):
            yield left, right


def messages(sender, law):
    """(l, r, shift, i, j) in units of 1/16. Merge uninformative bits."""
    _, read, code = sender
    if law == "independent" or code in "0-E":
        return ((16, 16, 0, 0, 0),)
    if code == "M":
        return tuple((l, r, 0, i, j) for l, r, i, j in c.ROWS["XZB".index(read)])
    if code == "X":
        return ((7, 1, 0, 1, 0), (9, 15, 1, 0, 0))
    assert code == "Z"
    return ((1, 7, 0, -1, 0), (15, 9, -1, 0, 0))


def mode(arm, timing):
    if timing == "match":
        return "G"
    return "A"+arm if timing == "adaptive" and arm != "L" else arm


def evaluate(policy, law, timing, ids, values):
    """Combine each receiver's own sufficient record with the incoming bit."""
    fixed, weights = 0, Counter()
    for side in (0, 1):
        arm, read, outgoing = policy[side]
        x = "XZB".index(read)
        m = c.MODES.index(mode(arm, timing))
        fixed += c.Q-9*(81, 49, 130)[x]*c.Q//4096
        fixed += (outgoing != "-")*c.BIT+(arm == "R")*c.ENTRY+(arm == "L")*c.BUY
        if x == 2:
            fixed += c.RENT if arm == "R" else c.USE
        for l, r, i, j in c.ROWS[x]:
            for u, v, shift, a, b in messages(policy[1-side], law):
                k = ids[i+a, j+b]
                odds_x, odds_z = c.BASE[shift]
                assert k < 19
                assert 9*l*u*odds_z*7**max(-i-a, 0)*4**max(-j-b, 0) == (
                    7*r*v*odds_x*7**max(i+a, 0)*4**max(j+b, 0))
                weights[shift, m, k] += 9*l*u+7*r*v
    assert sum(weights.values()) == 2*4096
    cost = fixed+sum(w*values[s][m][k] for (s, m, k), w in weights.items())//4096
    # This signature proves equal costs under label swaps and useless messages.
    return cost, (fixed, tuple(sorted(weights.items())))


def tie(policy):
    return (sum(s[0] == "R" for s in policy), sum(s[0] == "L" for s in policy),
            sum(s[1] == "B" for s in policy), tuple(OPENINGS.index(s[:2]) for s in policy),
            tuple("-MXZE0".index(s[2]) for s in policy))


def optimize(law, timing, direction, ids, values):
    options = [(evaluate(p, law, timing, ids, values), p) for p in candidates(direction)]
    (bill, signature), winner = min(options, key=lambda row: (row[0][0], tie(row[1])))
    ties = 0
    for (v, witness), p in options:
        if v-bill < RADIUS:
            if witness != signature:
                raise ArithmeticError(("unresolved first comparison", winner, p, v-bill))
            ties += 1
    return winner, bill, len(options), ties


def generate():
    if not __debug__:
        raise RuntimeError("enable assertions")
    graph = c.lattice()
    states, sizes, ids, edges = graph
    seal = {f: sha256((HERE/f).read_bytes()).hexdigest()
            for f in ("PROTOCOL.md", "continuation.py", "plan.py")}
    seal["graph"] = c.digest([states, sizes, edges, c.ROWS, c.BASE, c.MODES])
    seal["initial_fit"] = [27, 21, 64]
    seal["nodes_per_grid"] = sum(sizes[2:-1])
    grids, values, receipts = {}, {}, {}
    for s in c.OFFSETS:
        grids[s], values[s], receipts[str(s)] = c.solve(graph, s)
    seal["grids"] = receipts
    winners, rows = {}, {}
    for law in LAWS:
        for timing in ("fixed", "adaptive"):
            results = []
            for direction in DIRECTIONS:
                policy, cost, n, ties = optimize(law, timing, direction, ids, values)
                key = law, timing, direction
                rows[key] = policy, cost, n, ties
                results.append(cost)
            assert results[1] == results[2]  # exact exchange symmetry
            choice = results.index(min(results))
            assert all(v-min(results) >= RADIUS or i == choice or {i, choice} == {1, 2}
                       for i, v in enumerate(results))
            winners[law+"-"+timing] = DIRECTIONS[choice]
        rows[law, "match", "both"] = WITNESS, evaluate(WITNESS, law, "match", ids, values)[0], 1, 1
    seal["starts"] = {"-".join(k): list(v[0]) for k, v in rows.items()}
    seal["optional"] = winners
    return seal, graph, grids, rows


def verify():
    seal, graph, grids, rows = generate()
    if seal != json.loads((HERE/"seal.json").read_text()):
        raise ValueError("policy seal mismatch")
    return graph, grids, rows


if __name__ == "__main__":
    print(json.dumps(generate()[0], indent=2))
