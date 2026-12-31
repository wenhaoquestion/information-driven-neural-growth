"""Integer backward induction and policy commitments for two independent sources."""
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
T, LIMIT, Q = 64, 8, 1 << 240
C, R, BUY, ENTRY = 5*Q//32, 9*Q//32, Q//2, Q//16
BOUND = 4*T
# Solo columns. BUY_LATER is a nonmember with a conditional order option.
ONE, ACTIVE, RENT, BUY_LATER = range(4)
MOVES = ((1, -1), (0, -1), (-1, 1), (0, 1), (1, 0), (-1, 0))
# 3*a+b for live read codes 0=X, 1=Z, 2=both. At most one rental.
WAIT = (0, 1, 3, 4, 6, 7, 2, 5)
ORDER_A, ORDER_B = 8, 9
SWAP = (0, 3, 6, 1, 4, 7, 2, 5, 9, 8)


def lattice():
    states, sizes, ids, edges = [(0, 0)], [1], {(0, 0): 0}, []
    for _ in range(T):
        for k in range(len(edges), sizes[-1]):
            i, j = states[k]
            row = []
            for di, dj in MOVES:
                dst = i+di, j+dj
                if dst not in ids:
                    ids[dst] = len(states)
                    states.append(dst)
                row.append(ids[dst])
            edges.append(row)
        sizes.append(len(states))
    return states, sizes, ids, edges


def model(graph):
    states, _, _, edges = graph
    data, fits = [], []
    for k, ((i, j), (xm, xd, zm, zd, bx, bz)) in enumerate(zip(states, edges)):
        a = 9*7**max(i, 0)*4**max(j, 0)
        b = 7*7**max(-i, 0)*4**max(-j, 0)
        m = a+b
        fits.append((3*a, 3*b, 4*m))
        loss = tuple(Q-(9*e*Q+16*m*m-1)//(16*m*m) for e in (a*a, b*b, a*a+b*b))
        events = (((xm, 14*a+8*b), (xd, 2*a+8*b)),
                  ((zm, 8*a+14*b), (zd, 8*a+2*b)),
                  ((k, 8*m), (bx, 7*a+b), (bz, a+7*b)))
        assert all(sum(w for _, w in row) == 16*m for row in events)
        data.append((16*m, loss, events))
    return data, fits


def pick(options, symmetric=False):
    best = min(options, key=lambda row: row[0])
    for other in options:
        if other[1] == best[1] or other[0]-best[0] >= BOUND:
            continue
        if symmetric and SWAP[other[1]] == best[1] and other[0] == best[0]:
            continue
        raise ArithmeticError(("unresolved decision", best, other))
    return best


def solo_read(node, future, rate):
    den, losses, events = node
    candidates = []
    for u in range(2 if rate is None else 3):
        value = losses[u]+sum(w*future[k] for k, w in events[u])//den
        candidates.append((value+(rate if u == 2 else 0), u))
    return pick(candidates)


def solo(data, sizes):
    future = [[0]*sizes[T] for _ in range(4)]
    maps, boundary = [None]*T, [None]*(LIMIT+2)
    premium = Q
    for t in reversed(range(T)):
        now = [[] for _ in range(4)]
        codes = [bytearray() for _ in range(4)]
        for k in range(sizes[t]):
            one, active, rent, wait = [solo_read(data[k], v, r)
                                       for v, r in zip(future, (None, C, R, None))]
            order = BUY+active[0], 4+active[1]
            premium = min(premium, order[0]-rent[0])
            late = pick((wait, order))
            for s, (value, code) in enumerate((one, active, rent, late)):
                now[s].append(value)
                codes[s].append(code)
        maps[t] = tuple(map(bytes, codes))
        if t < len(boundary):
            boundary[t] = now
        future = now
    # This strict inequality rules out future orders by an unconstrained member.
    assert premium > BOUND
    return maps, boundary, premium


def wait_value(left, right, a, b, future, stride):
    d, loss, events = left
    e, risk, replies = right
    carry = sum(w*z*future[i*stride+j] for i, w in events[a] for j, z in replies[b])
    return loss[a]+risk[b]+R*((a == 2)+(b == 2))+carry//(d*e)


def joint(h, flexible, sizes, data, boundary):
    # After capacity expires two uninstalled members face independent continuations.
    rent = boundary[h][RENT]
    future = [x+y for x in rent for y in rent]
    maps = [None]*h
    for t in reversed(range(h)):
        _, active, rent, _ = boundary[t]
        now, codes = [], bytearray()
        for i in range(sizes[t]):
            for j in range(sizes[t]):
                options = [(wait_value(data[i], data[j], code//3, code%3,
                                       future, sizes[t+1]), code) for code in WAIT]
                if flexible:
                    # Ordering ends contention before the current live choices.
                    options.extend(((BUY+active[i]+rent[j], ORDER_A),
                                    (rent[i]+BUY+active[j], ORDER_B)))
                v, c = pick(options, i == j)
                now.append(v)
                codes.append(c)
        maps[t] = bytes(codes)
        future = now
    return future[0]+2*ENTRY, maps


def digest(obj):
    return sha256(json.dumps(obj, separators=(",", ":")).encode()).hexdigest()


def solve():
    if not __debug__:
        raise RuntimeError("enable assertions")
    graph = lattice()
    states, sizes, _, edges = graph
    data, fits = model(graph)
    maps, boundary, premium = solo(data, sizes)
    seal = {f: sha256((HERE/f).read_bytes()).hexdigest() for f in ("PROTOCOL.md", "plan.py")}
    seal["graph"] = digest([states, sizes, edges])
    seal["fits"] = digest(fits)
    seal["solo"] = [sha256(b"".join(row[i] for row in maps)).hexdigest() for i in range(4)]
    seal["joint"] = {}
    seal["enrollment"] = {}
    n, l, r, a = [row[0] for row in boundary[0]]
    fixed, member = min(n, BUY+l), r+ENTRY
    assert n-(BUY+l) > BOUND and fixed-a > BOUND
    windows = {}
    for h in range(LIMIT+1):
        for flexible, own in enumerate((fixed, a)):
            both, actions = joint(h, flexible, sizes, data, boundary)
            candidates = (2*own, member+own, both)
            _, chosen = pick([(v, k) for k, v in enumerate(candidates)])
            key = f"{h}-{'adaptive' if flexible else 'fixed'}"
            seal["joint"][key] = sha256(b"".join(actions)).hexdigest()
            seal["enrollment"][key] = chosen
            windows[h, flexible] = (actions, candidates, chosen)
    return seal, graph, maps, windows, boundary, premium


def verify():
    seal, *objects = solve()
    if seal != json.loads((HERE/"seal.json").read_text()):
        raise ValueError("policy or input digest mismatch")
    return objects


if __name__ == "__main__":
    print(json.dumps(solve()[0], indent=2))
