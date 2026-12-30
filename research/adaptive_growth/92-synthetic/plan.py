"""Seal the 9/32 tariff panel. Values are integer lower bounds, no replay here."""
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
T, Q = 64, 1 << 240
C, R, FEE, ENTRY = 5*Q//32, 9*Q//32, Q//2, Q//16
# X match/miss, Z match/miss, paired disagreement favoring X/Z.
MOVES = ((1, -1), (0, -1), (-1, 1), (0, 1), (1, 0), (-1, 0))
PLANS = ("Never", "First0", "First1", "Adaptive0", "Adaptive1")
ARMS = tuple(prefix+name for prefix in ("Plain", "Member") for name in PLANS)


def lattice():
    states, sizes, lookup, neighbors = [(0, 0)], [1], {(0, 0): 0}, []
    for _ in range(T):
        for k in range(len(neighbors), sizes[-1]):
            i, j = states[k]
            row = []
            for di, dj in MOVES:
                key = i+di, j+dj
                if key not in lookup:
                    lookup[key] = len(states)
                    states.append(key)
                row.append(lookup[key])
            neighbors.append(tuple(row))
        sizes.append(len(states))
    return states, sizes, lookup, neighbors


def nodes(graph):
    states, _, _, edges = graph
    for k, ((i, j), edge) in enumerate(zip(states, edges)):
        a = 9*7**max(0, i)*4**max(0, j)
        b = 7*7**max(0, -i)*4**max(0, -j)
        m = a+b
        den = 16*m*m
        # No symmetric tie. The initial factor of 9 cannot cancel.
        assert a != b
        yield (k, a, b, m, den, (den-9*a*a)*Q, (den-9*b*b)*Q,
               (den-9*(a*a+b*b))*Q, *edge)


def choices(v, node):
    """X, Z, pair before usage charge. Floor once per stage."""
    k, a, b, m, den, rx, rz, rb, xm, xd, zm, zd, bx, bz = node
    x = (14*a+8*b)*v[xm]+(2*a+8*b)*v[xd]
    z = (14*b+8*a)*v[zm]+(2*b+8*a)*v[zd]
    pair = 8*m*v[k]+(7*a+b)*v[bx]+(a+7*b)*v[bz]
    return (rx+m*x)//den, (rz+m*z)//den, (rb+m*pair)//den


def prefer(left, right, n):
    if abs(left[0]-right[0]) < n:
        raise ArithmeticError("overlapping bounds in a sealed decision")
    return min(left, right)


def read(values, rate, n):
    x, z, pair = values
    one = prefer((x, 0), (z, 1), n)
    return one if rate is None else prefer(one, (pair+rate, 2), n)


def order(action):
    return action[0]+FEE, action[1]+4


def panel(graph):
    _, sizes, _, _ = graph
    data = list(nodes(graph))
    tables = [None]*T
    roots = {}
    # Common active continuation followed by three uninstalled values per menu.
    prev = [[0]*sizes[-1] for _ in range(7)]
    for t in reversed(range(T)):
        n = T-t
        now = [[] for _ in prev]
        codes = [bytearray(sizes[t]) for _ in ARMS]
        for k in range(sizes[t]):
            node = data[k]
            after = choices(prev[0], node)
            active = read(after, C, n)
            now[0].append(active[0])
            for enrolled, rate in enumerate((None, R)):
                j = 1+3*enrolled
                skip, wait0, wait1 = (read(choices(prev[h], node), rate, n)
                                      for h in range(j, j+3))
                first0 = order(active)
                first1 = order(read(after, rate, n))
                a0, a1 = prefer(wait0, first0, n), prefer(wait1, first1, n)
                for h, (cost, code) in enumerate((skip, a0, a1)):
                    now[j+h].append(cost)
                for h, (cost, code) in enumerate((skip, first0, first1, a0, a1)):
                    codes[5*enrolled+h][k] = code
                    if t == 0:
                        roots[ARMS[5*enrolled+h]] = cost+enrolled*ENTRY
        tables[t] = tuple(map(bytes, codes))
        prev = now
    return tables, roots, data


def digest(obj):
    return sha256(json.dumps(obj, separators=(",", ":")).encode()).hexdigest()


def generate():
    if not __debug__:
        raise RuntimeError("enable assertions")
    graph = lattice()
    states, sizes, _, edges = graph
    tables, roots, data = panel(graph)
    seal = {name: sha256((HERE/name).read_bytes()).hexdigest()
            for name in ("PROTOCOL.md", "plan.py")}
    seal["nodes"] = sum(sizes[:-1])
    seal["graph"] = digest([states, sizes, edges, ARMS])
    seal["fits"] = digest([[3*a, 3*b, 4*m] for _, a, b, m, *_ in data])
    seal["actions"] = {name: sha256(b"".join(row[i] for row in tables)).hexdigest()
                       for i, name in enumerate(ARMS)}
    return seal, graph, tables, roots


def verify():
    seal, graph, tables, roots = generate()
    if json.loads((HERE/"seal.json").read_text()) != seal:
        raise ValueError("map seal mismatch")
    return graph, tables, roots


if __name__ == "__main__":
    print(json.dumps(generate()[0], indent=2))
