"""All-code lower bounds on retention for the opposing unanimous log.

All local minimizations use exact fractions. A block is rounded down once
to a multiple of 1/SCALE before the integer sums and maxima.
"""
from fractions import Fraction as Q
from functools import cache
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCALE = 10**10
SIGNS = (-1, 1)
PAIRS = list(product(SIGNS, repeat=2))
FLAGS = list(product((0, 1), repeat=4))
WEIGHTS = list(product((0, 1, 2), repeat=4))  # halves
# Each entry is (minimum chargeable slots, both f and j wide, both h and g wide).
# Type 0 additionally requires f and g narrow. See proof for discarded charges.
TYPES = [(0, False, False), (1, False, False), (2, True, False),
         (2, False, True), (4, True, True)]
LOST = Q(81**2 * 7, 16)
BASE = Q(5589, 1024)
SWITCH = Q(5199, 784)


def weight(x, old):
    return 7 if x == old else 1  # old=0 denotes the initial fair sign


def scatter(n, s, ss):
    return ss-Q(s*s, n) if n else Q(0)


@cache
def second(rows, allow_w):
    """A fiber of f. Enumerate g, minimizing current odd and future odd losses."""
    keys = [(j//4, (j//2) % 2 if allow_w else 0, j % 2) for j in range(len(rows))]
    labels = sorted(set(keys))
    index = [labels.index(key) for key in keys]
    best = {}
    # Complementation within a fiber preserves both decoders' partitions.
    for word in range(1 << (len(labels)-1)):
        g = [(word >> j) & 1 for j in index]
        n, s, ss = [0, 0], [0, 0], [0, 0]
        collisions = 0
        for j, (m, v) in enumerate(rows):
            k = g[j]
            n[k] += m
            s[k] += m*v
            ss[k] += m*v*v
            collisions += m*(k == g[j ^ 1])  # Z flips within a pair
        odd = sum(scatter(*cell) for cell in zip(n, s, ss))
        # For any fixed collision mass keep only the smallest current loss.
        best[collisions] = min(odd, best.get(collisions, odd))
    return {(b, d): min(b*cost + d*count*LOST for count, cost in best.items())
            for b, d in product(range(3), repeat=2)}


@cache
def narrow(a, b, first):
    """Joint f,g cut when both transmissions out of the even site are binary."""
    olds = (0,) if first else SIGNS
    contexts = list(product(SIGNS, olds, olds, SIGNS))
    totals = dict.fromkeys(WEIGHTS, 0)
    for sx, su, sw, sz in contexts:
        best = {}
        for word in range(1, 8):  # refine a constant to X, ignore complements
            f = {pair: (word >> i) & 1 for i, pair in enumerate(PAIRS)}
            if not a and any(f[x, -1] != f[x, 1] for x in SIGNS):
                continue
            even = lost_x = total = 0
            odd_terms = []
            for bit in (0, 1):
                n = s = ss = 0
                rows = []
                for x, u in PAIRS:
                    if f[x, u] != bit:
                        continue
                    for w, z in PAIRS:
                        m = weight(x, sx)*weight(u, su)*weight(w, sw)*weight(z, sz)
                        n += m
                        s += m*(4*x+81*u)
                        ss += m*(4*x+81*u)**2
                        lost_x += m*(bit == f[-x, u])
                        rows.append((m, 112*x+81*w+4*z))
                total += n
                even += scatter(n, s, ss)
                odd_terms.append(second(tuple(rows), b))
            assert total == (256 if first else 4096)
            for key in WEIGHTS:
                e, o, y, z = key
                cost = e*even + y*lost_x*LOST + sum(row[o, z] for row in odd_terms)
                best[key] = min(cost, best.get(key, cost))
        for key in WEIGHTS:
            totals[key] += best[key]/(total*len(contexts))
    return totals


@cache
def lane(paid, middle, wide, first, current, future):
    """Independent pair of signs with a two-send path, one current and one later use."""
    contexts = list(product(SIGNS, (0,) if first else SIGNS))
    if not paid:
        words = [(0, 0, 1, 1)]  # old sign blocked, reveal fresh sign
    elif wide:
        words = [(0, 1, 2, 3)]
    else:
        words = list(product((0, 1), repeat=4))
    total = 0
    for sx, su in contexts:
        scores = []
        for word in words:
            cells = {}
            lost = 0
            for j, (x, u) in enumerate(PAIRS):
                m = weight(x, sx)*weight(u, su)
                v = 4*x+81*u
                r = cells.setdefault(word[j], [0, 0, 0])
                r[0] += m
                r[1] += m*v
                r[2] += m*v*v
                lost += m*(not middle or word[j] == word[j ^ 2])
            scores.append(current*sum(scatter(*r) for r in cells.values()) + future*lost*LOST)
        total += min(scores)
    return total / (len(contexts)*(16 if first else 64))


@cache
def block(flags, first, kind):
    a, b, c, d = flags
    _, open_e, open_o = TYPES[kind]
    out = {}
    for key in WEIGHTS:
        e, o, y, z = key
        v = (lane(a, c, open_e, first, e, y) + lane(b, d, open_o, first, o, z))
        if kind == 0:
            coupled = narrow(a, b, first)[e, o, y*c, z*d]
            coupled += (y*(1-c)+z*(1-d))*LOST
            v = max(v, coupled)
        out[key] = (v*SCALE)//(2*224**2)
    return out


def flags_at(mask, i):
    return tuple((mask >> (j % 6)) & 1 for j in (i, i-1, i+2, i+1))


@cache
def chain(mask):
    """One block per time, advancing by two sites. All cheap type patterns."""
    tables = [[block(flags_at(mask, i), i == 0, k) for k in range(5)] for i in (0, 2, 4)]
    result = []
    for labels in product(range(5), repeat=3):
        p, q, s = [tab[k] for tab, k in zip(tables, labels)]
        penalty = max(p[2, 2, a, b]+q[2-a, 2-b, c, d]+s[2-c, 2-d, 0, 0]
                      for a, b, c, d in WEIGHTS)
        n = sum(TYPES[k][0] for k in labels)
        result.append((labels, n, penalty))
    return result


def frontier(forbid):
    """Min-plus combination of three disjoint chains, for every storage mask."""
    result = {}
    for mask in range(64):
        by_count = {0: 0}
        for i in (0, 2, 4):
            rotated = ((mask >> i) | (mask << (6-i))) & 63
            local = {}
            for labels, n, penalty in chain(rotated):
                if any(labels[t-1] for t in forbid):
                    continue
                local[n] = min(local.get(n, penalty), penalty)
            nxt = {}
            for n, value in by_count.items():
                for m, add in local.items():
                    nxt[n+m] = min(nxt.get(n+m, value+add), value+add)
            by_count = nxt
        for n, total in by_count.items():
            value = BASE + Q(mask.bit_count(), 8) + Q(total, SCALE)
            result[n] = min(result.get(n, value), value)
    return result


def main():
    results = []
    for flags in product((0, 1), repeat=3):
        forbid = [t+1 for t in range(3) if flags[t]]
        values = frontier(forbid)
        assert values[0] > SWITCH
        cutoff = max(((SWITCH-v)/n for n, v in values.items() if n), default=None)
        print('forbid', forbid, 'min', float(min(values.values())),
              'upper', float(cutoff) if cutoff is not None else None)
        results.append(dict(forbid=forbid, upper=cutoff, lower=dict(sorted(values.items()))))
    data = dict(scale=SCALE, switch=SWITCH, cases=results)
    (HERE/'bounds.json').write_text(json.dumps(data, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
