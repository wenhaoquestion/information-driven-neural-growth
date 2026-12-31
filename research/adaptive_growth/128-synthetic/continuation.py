"""Private Bellman continuations for the 63 requests following the bit exchange."""
from hashlib import sha256
import json

Q, T = 1 << 240, 64
BUY, ENTRY, RENT, USE, BIT = Q//2, Q//16, 9*Q//32, 5*Q//32, Q//16
# mode order: never, member, installed, conditional nonmember/member, #123 rule
MODES = ("N", "R", "L", "AN", "AR", "G")
OFFSETS = (0, 1, -1)
BASE = {0: (9, 7), 1: (27, 35), -1: (15, 7)}
# (X-world mass, Z-world mass) out of 16 and increments of exponents of 7, 4.
ROWS = (
    ((14, 8, 1, -1), (2, 8, 0, -1)),
    ((8, 14, -1, 1), (8, 2, 0, 1)),
    ((8, 8, 0, 0), (7, 1, 1, 0), (1, 7, -1, 0)),
)


def digest(obj):
    return sha256(json.dumps(obj, separators=(",", ":")).encode()).hexdigest()


def lattice():
    moves = tuple((i, j) for rows in ROWS for _, _, i, j in rows)
    states, sizes, ids, edges = [(0, 0)], [1], {(0, 0): 0}, []
    # Two possible first-record increments, then up to 63 private ones.
    for _ in range(T+1):
        for k in range(len(edges), sizes[-1]):
            i, j = states[k]
            dst = []
            for x, y in moves:
                s = i+x, j+y
                if s not in ids:
                    ids[s] = len(states)
                    states.append(s)
                dst.append(ids[s])
            edges.append(dst)
        sizes.append(len(states))
    return states, sizes, ids, edges


def model(graph, offset):
    states, _, _, edges = graph
    u, v = BASE[offset]
    data = []
    for (i, j), dest in zip(states, edges):
        a = u*7**max(i, 0)*4**max(j, 0)
        b = v*7**max(-i, 0)*4**max(-j, 0)
        assert a != b
        m = a+b
        den = 16*m*m
        risk = [(den-9*e)*Q//den for e in (a*a, b*b, a*a+b*b)]
        data.append((a, b, m, *risk, *dest))
    return data


def costs(node, after, pair=True):
    a, b, m, rx, rz, rb, xp, xm, zp, zm, same, bx, bz = node
    d = 16*m
    x = rx+((14*a+8*b)*after[xp]+(2*a+8*b)*after[xm])//d
    z = rz+((8*a+14*b)*after[zp]+(8*a+2*b)*after[zm])//d
    both = rb+(8*m*after[same]+(7*a+b)*after[bx]+(a+7*b)*after[bz])//d if pair else None
    return x, z, both


def better(v, w):
    if abs(v[0]-w[0]) < 128:
        raise ArithmeticError(("overlap in private decisions", v, w))
    return v if v[0] < w[0] else w


def read(values, price=None):
    x, z, both = values
    one = better((x, 0), (z, 1))
    return one if price is None else better(one, (both+price, 2))


def solve(graph, offset):
    sizes = graph[1]
    data = model(graph, offset)
    after = [[0]*sizes[-1] for _ in MODES]
    tables = [None]*(T-1)
    for t in reversed(range(1, T)):
        now = [[] for _ in MODES]
        codes = [bytearray() for _ in MODES]
        for node in data[:sizes[t+1]]:
            never = read(costs(node, after[0], False))
            member = read(costs(node, after[1]), RENT)
            live = read(costs(node, after[2]), USE)
            order = (live[0]+BUY, 4+live[1])
            wait = read(costs(node, after[3], False))
            stay = read(costs(node, after[4]), RENT)
            greedy = int(node[1] > node[0])
            rule = costs(node, after[5], False)[greedy], greedy
            choices = (never, member, live, better(wait, order), better(stay, order), rule)
            for values, actions, (bill, code) in zip(now, codes, choices):
                values.append(bill)
                actions.append(code)
        tables[t-1] = tuple(map(bytes, codes))
        after = now
    fits = [(3*a, 3*b, 4*m) for a, b, m, *_ in data]
    receipt = dict(fits=digest(fits), decisions=sha256(b"".join(
        row for table in tables for row in table)).hexdigest())
    return tables, after, receipt
