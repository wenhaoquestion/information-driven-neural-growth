"""Observable events, contract choices and likelihood grid. No forward scoring."""
from collections import defaultdict
from itertools import combinations_with_replacement, product

T, Q = 64, 1 << 240
ENTRY, BUY, RATE, USE = Q//16, Q//2, 9*Q//32, 5*Q//32
N, R, L = range(3)  # no contract, rental member, live port
MODES = tuple(combinations_with_replacement(range(3), 2))
START = (0, 1, 3)  # NN, NR, RR before adaptive decisions
READS = tuple(combinations_with_replacement(range(3), 2))
# Each local row is (likelihood exponents, conditional weights out of 16).
EVENTS = (
    ((1, -1, 14, 8), (0, -1, 2, 8)),
    ((-1, 1, 8, 14), (0, 1, 8, 2)),
    ((0, 0, 8, 8), (1, 0, 7, 1), (-1, 0, 1, 7)),
)


def observations(pair):
    if not pair:
        return EVENTS
    result = []
    for x, y in READS:
        merged = defaultdict(lambda: [0, 0])
        for (i, j, a, b), (k, h, c, d) in product(EVENTS[x], EVENTS[y]):
            merged[i+k, j+h][0] += a*c
            merged[i+k, j+h][1] += b*d
        assert tuple(map(sum, zip(*merged.values()))) == (256, 256)
        result.append(tuple((i, j, a, b) for (i, j), (a, b) in merged.items()))
    return tuple(result)


def lattice(pair):
    moves = tuple(dict.fromkeys((i, j) for row in observations(pair) for i, j, _, _ in row))
    states, ids, sizes = [(0, 0)], {(0, 0): 0}, [1]
    for t in range(T):
        start = sizes[t-1] if t else 0
        for k in range(start, sizes[t]):
            i, j = states[k]
            for u, v in moves:
                dst = i+u, j+v
                if dst not in ids:
                    ids[dst] = len(states)
                    states.append(dst)
        sizes.append(len(states))
    return states, ids, sizes


def posterior(state):
    i, j = state
    a = 9*7**max(i, 0)*4**max(j, 0)
    b = 7*7**max(-i, 0)*4**max(-j, 0)
    return a, b


def kernel(graph, pair):
    states, ids, sizes = graph
    patterns = observations(pair)
    data = []
    for i, j in states[:sizes[-2]]:
        a, b = posterior((i, j))
        m = a+b
        den = 16*m*m
        loss = [(den-9*e)*Q//den for e in (a*a, b*b, a*a+b*b)]
        if pair:
            loss = [loss[u]+loss[v] for u, v in READS]
        transitions = tuple(tuple((ids[i+x, j+y], l*a+s*b) for x, y, l, s in row)
                            for row in patterns)
        data.append(((256 if pair else 16)*m, tuple(loss), transitions))
    return data


def menu(mode, adaptive, first):
    """All distinct common-source experiments after removing dominated assignments.

    Encode a purchase mask followed by the two live choices in pre-order slot
    order. Slots are re-sorted by contract for the next request. A label swap
    leaves the symmetric continuation unchanged.
    """
    initial = MODES[mode]
    options = {}
    for mask in range(4 if adaptive else 1):
        order = (mask & 1, mask >> 1)
        if any(o and s == L for s, o in zip(initial, order)):
            continue
        # Upgrading N preserves R, whereas upgrading R would leave only N.
        if initial == (N, R) and mask == 2:
            continue
        after = tuple(L if o else s for s, o in zip(initial, order))
        nxt = MODES.index(tuple(sorted(after)))
        for x, y in product(range(3), repeat=2):
            actions = x, y
            # A purchase can wait until the first installed use.
            if mask and any(s == L and u != 2 for s, u in zip(after, actions)):
                continue
            users = [s for s, u in zip(after, actions) if u == 2]
            if N in users or (first and users.count(R) > 1):
                continue
            cost = BUY*sum(order)+RATE*users.count(R)+USE*users.count(L)
            exp = READS.index(tuple(sorted(actions)))
            code = 9*mask+3*x+y
            tie = (sum(order), len(users), cost, mask, x, y)
            key = nxt, exp
            options[key] = min(options.get(key, (cost, tie, code)), (cost, tie, code))
    order = sorted(options, key=lambda key: options[key][1])
    return tuple((s, u, options[s, u][0], options[s, u][2]) for s, u in order)


def solo_menu(mode, adaptive, denied):
    options = [(mode, x, 0, x) for x in (0, 1)]
    if mode == L or (mode == R and not denied):
        options.append((mode, 2, USE if mode == L else RATE, 2))
    if adaptive and mode != L:
        options.append((L, 2, BUY+USE, 5))
    return tuple(options)


def entry(mode):
    return MODES[mode].count(R)*ENTRY+MODES[mode].count(L)*BUY
