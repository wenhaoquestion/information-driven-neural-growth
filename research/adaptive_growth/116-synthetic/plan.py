"""Backward optimization only. Hash all maps and root decisions before pricing."""
from hashlib import sha256
import json
from pathlib import Path

from model import (T, Q, N, R, L, START, MODES, READS, entry, menu, solo_menu,
                   lattice, kernel, posterior, observations)

HERE = Path(__file__).resolve().parent
BOUND = 4*T
CASES = ("private", "pooled")


def digest(obj):
    return sha256(json.dumps(obj, separators=(",", ":")).encode()).hexdigest()


def choose(values):
    best, code = min(values)
    if any(v-best < BOUND for v, c in values if c != code):
        raise ArithmeticError(("overlapping action intervals", values))
    return best, code


def menus(pair, first):
    if pair:
        return [menu(i, flexible, first) for flexible in (0, 1) for i in range(6)]
    result = [solo_menu(i, flexible, False) for flexible in (0, 1) for i in (N, R, L)]
    if first:
        result.extend(solo_menu(R, flexible, True) for flexible in (0, 1))
    return result


def compile_layer(pair, first, future):
    # Share a dot product only for numerically identical continuation vectors.
    width = len(future)//2
    indices = list(range(width))
    indices.extend(i if future[i] == future[i+width] else i+width for i in range(width))
    work, programs = {}, []
    for j, actions in enumerate(menus(pair, first)):
        flexible = j//width if j < 2*width else j-2*width
        program = []
        for nxt, exp, fee, code in actions:
            key = indices[nxt+flexible*width], exp
            idx = work.setdefault(key, len(work))
            program.append((idx, fee, code))
        programs.append(program)
    return [(future[i], u) for i, u in work], programs


def layer(data, size, pair, first, future):
    work, programs = compile_layer(pair, first, future)
    now = [[] for _ in programs]
    codes = [bytearray() for _ in programs]
    for k in range(size):
        den, costs, branches = data[k]
        totals = [costs[u]+sum(w*f[j] for j, w in branches[u])//den for f, u in work]
        for out, actions, choices in zip(now, codes, programs):
            best, code = choose([(totals[i]+fee, c) for i, fee, c in choices])
            out.append(best)
            actions.append(code)
    return now, tuple(map(bytes, codes))


def initial(root, pair):
    bills, enrollment = {}, {}
    for flexible in (0, 1):
        choices = START if flexible else range(6)
        for i in choices:
            if pair:
                val = root[6*flexible+i][0]
            else:
                left, right = MODES[i]
                # If both are members the left slot has the first opportunity.
                second = 6+flexible if left == right == R else 3*flexible+right
                val = root[3*flexible+left][0]+root[second][0]
            bills[flexible, i] = val+entry(i)
        _, enrollment[flexible] = choose([(bills[flexible, i], i) for i in choices])
    return bills, enrollment


def solve(pair):
    graph = lattice(pair)
    states, _, sizes = graph
    data = kernel(graph, pair)
    future = [[0]*sizes[T] for _ in range(12 if pair else 6)]
    tables = [None]*T
    for t in reversed(range(T)):
        future, tables[t] = layer(data, sizes[t], pair, t == 0, future)
    bills, selected = initial(future, pair)
    fits = [(3*a, 3*b, 4*(a+b)) for a, b in map(posterior, states[:sizes[-2]])]
    receipt = dict(nodes=sum(sizes[:-1]), graph=digest([states, sizes, observations(pair)]),
                   fits=digest(fits), actions=sha256(b"".join(
                       row for table in tables for row in table)).hexdigest(),
                   start=[selected[0], selected[1]])
    return receipt, (graph, tables, bills, selected)


def generate():
    if not __debug__:
        raise RuntimeError("enable assertions")
    seal = {f: sha256((HERE/f).read_bytes()).hexdigest()
            for f in ("PROTOCOL.md", "model.py", "plan.py")}
    seal["contracts"] = digest([MODES, READS, START])
    panels = []
    for pair, name in enumerate(CASES):
        seal[name], panel = solve(pair)
        panels.append(panel)
    return seal, panels


def verify():
    seal, panels = generate()
    if seal != json.loads((HERE/"seal.json").read_text()):
        raise ValueError("seal mismatch")
    return panels


if __name__ == "__main__":
    print(json.dumps(generate()[0], indent=2))
