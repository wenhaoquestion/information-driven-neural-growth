"""Backward optimization and deterministic seal. No forward pricing."""
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
T = 64
U = 1 << 256
USE, FEE = 5*U//32, U//2
PRIORS = tuple(F(i, 64) for i in (32, 33, 36, 40, 44, 48, 52, 56, 60, 63, 64))
# X match/miss, Z match/miss, both disagree favoring X/Z. Agreement stays put.
MOVES = ((1, -1), (0, -1), (-1, 1), (0, 1), (1, 0), (-1, 0))
ARMS = ("Never", "Live", "Order1", "Adaptive0", "Adaptive1", "Select")


def lattice():
    states = [(0, 0)]
    sizes = [1]
    indices = {states[0]: 0}
    edges = []
    for t in range(T):
        for k in range(len(edges), sizes[t]):
            i, j = states[k]
            dst = []
            for x, y in MOVES:
                s = i+x, j+y
                if s not in indices:
                    indices[s] = len(states)
                    states.append(s)
                dst.append(indices[s])
            edges.append(tuple(dst))
        sizes.append(len(states))
    return states, sizes, indices, edges


def model(graph, p):
    states, sizes, _, edges = graph
    nodes = []
    for (i, j), neighbors in zip(states, edges):
        a = p.numerator*7**max(i, 0)*4**max(j, 0)
        b = (p.denominator-p.numerator)*7**max(-i, 0)*4**max(-j, 0)
        m = a+b
        den = 16*m*m
        xloss = (den-9*a*a)*U
        zloss = (den-9*b*b)*U
        nodes.append((a, b, m, den, xloss, zloss, *neighbors))
    return nodes


def singles(next_v, n, node):
    """Single live input now. Return cost and the chosen source code."""
    a, b, m, den, rx, rz, xm, xd, zm, zd, _, _ = node
    x = ((14*a+8*b)*next_v[xm] + (2*a+8*b)*next_v[xd])*m
    z = ((14*b+8*a)*next_v[zm] + (2*b+8*a)*next_v[zd])*m
    return source((rx+x)//den, (rz+z)//den, n, a == b)


def source(x, z, n, symmetry):
    if symmetry:
        assert x == z
    elif abs(x-z) < n:
        raise ArithmeticError("unresolved single-source comparison")
    return (x, 0) if x <= z else (z, 4)


def choose(stop, cont, n):
    if abs(stop[0]-cont[0]) < n:
        raise ArithmeticError("unresolved purchase comparison")
    return stop if stop[0] < cont[0] else cont


def select(a, b, after, same, win, lose, match, miss, n):
    """One orientation. Decide only after seeing match or miss."""
    pm, pd = 14*a+8*b, 2*a+8*b
    no_m, no_d = pm*after[match], pd*after[miss]
    yes_m = 7*same + (7*a+b)*after[win] + pm*USE
    yes_d = same + (a+7*b)*after[lose] + pd*USE
    if abs(no_m-yes_m) < (n-1)*pm or abs(no_d-yes_d) < (n-1)*pd:
        raise ArithmeticError("unresolved audit comparison")
    return (min(no_m, yes_m)+min(no_d, yes_d),
            int(yes_m < no_m)+2*int(yes_d < no_d))


def solve(graph, prior):
    nodes = model(graph, prior)
    sizes = graph[1]
    tables = [None]*T
    after = [[0]*sizes[T] for _ in ARMS]
    for t in reversed(range(T)):
        n = T-t
        never, live, _, adaptive0, adaptive1, audit = after
        now = [[] for _ in ARMS]
        codes = [bytearray(sizes[t]) for _ in ARMS]
        for k in range(sizes[t]):
            node = nodes[k]
            a, b, m, den, rx, rz, xm, xd, zm, zd, bx, bz = node
            one = singles(never, n, node)
            wait0 = singles(adaptive0, n, node)
            wait1 = singles(adaptive1, n, node)
            pending = singles(live, n, node)
            paired = 8*m*live[k]+(7*a+b)*live[bx]+(a+7*b)*live[bz]
            both = ((rx-9*b*b*U + m*paired)//den + USE, 8)
            active = choose(both, pending, n)
            order0 = active[0]+FEE, active[1]+16
            order1 = pending[0]+FEE, pending[1]+16
            stop0 = choose(order0, wait0, n)
            stop1 = choose(order1, wait1, n)
            vx, ax = select(a, b, audit, m*audit[k], bx, bz, xm, xd, n)
            vz, az = select(b, a, audit, m*audit[k], bz, bx, zm, zd, n)
            value, side = source((rx+m*vx)//den, (rz+m*vz)//den, n, a == b)
            selected = value, side+(az if side else ax)
            for idx, (cost, code) in enumerate((one, active, order1, stop0, stop1, selected)):
                now[idx].append(cost)
                codes[idx][k] = code
        tables[t] = tuple(map(bytes, codes))
        after = now
    roots = [v[0] + (FEE if arm in ("Live", "Select") else 0)
             for v, arm in zip(after, ARMS)]
    return tables, dict(zip(ARMS, roots)), nodes


def digest(obj):
    return sha256(json.dumps(obj, separators=(",", ":")).encode()).hexdigest()


def generate():
    graph = lattice()
    states, sizes, _, edges = graph
    receipt = {f: sha256((ROOT/f).read_bytes()).hexdigest() for f in ("PROTOCOL.md", "plan.py")}
    receipt.update(model=digest([states, sizes, edges, ARMS]), states=sum(sizes[:-1]), panels={})
    panels = {}
    for p in PRIORS:
        tables, roots, nodes = solve(graph, p)
        weights = [[3*a, 3*b, 4*m] for a, b, m, *_ in nodes]
        codes = b"".join(row for layer in tables for row in layer)
        receipt["panels"][str(p)] = [digest(weights), sha256(codes).hexdigest()]
        panels[p] = (tables, roots)
    return receipt, graph, panels


def verify():
    if not __debug__:
        raise RuntimeError("enable assertions")
    receipt, graph, panels = generate()
    if receipt != json.loads((ROOT/"seal.json").read_text()):
        raise ValueError("policy seal mismatch")
    return graph, panels


if __name__ == "__main__":
    print(json.dumps(generate()[0], indent=2))
