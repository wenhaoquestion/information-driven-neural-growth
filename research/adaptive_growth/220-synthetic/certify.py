"""Forward path search, runner-up separation and exact ties on the winning graph."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import factorial
import json
from optimize import HERE, prior, UNIT, Q, G, BILLION, SCALE, TARIFFS
from replay import interval

# Three edges at a given local time, each coefficient at most UNIT**2.
BITS = (3*UNIT**2).bit_length()


def index(x, last):
    return 3*((65*x[0]+x[1])*65+x[2])+last


def payment(stream, counts, x, i):
    # x contains completed counts BEFORE this event. Compute the reward
    # by summing joint probabilities directly, without the reverse tables.
    if not x[i]:
        return 0, (0, 0, 0)
    p, q = (counts[x[j]] for j in G if j != i)
    terms = [0]*3
    for j, k in product(G, repeat=2):
        for g in range(3-j-k):
            terms[g] += p[j]*q[k]
    v = 0
    for g in G:
        n, d = stream[x[i]+1].get((g, 1), (0, 0))
        v += terms[g]*d
        if not n:
            terms[g] = 0
    return BILLION*v, tuple(terms)


def forward(rate, stream, counts):
    # Per final letter, retain the largest and next strictly smaller value.
    toll = rate*(SCALE//BILLION)
    mask = bytearray(3*65**3)
    layer = {(0, 0, 0): {3: (0, None)}}
    for _ in range(192):
        nxt = {}
        for x, row in layer.items():
            for i in G:
                if x[i] == 64:
                    continue
                y = list(x)
                y[i] += 1
                y = tuple(y)
                reward, _ = payment(stream, counts, x, i)
                best = second = None
                for prev, (v, u) in row.items():
                    change = reward-toll*(prev != 3 and prev != i)
                    a = v+change
                    if best is None or a > best:
                        best, second, predecessors = a, best, 1 << prev
                    elif a == best:
                        predecessors |= 1 << prev
                    elif second is None or a > second:
                        second = a
                    if u is not None and (second is None or u+change > second):
                        second = u+change
                mask[index(y, i)] = predecessors
                nxt.setdefault(y, {})[i] = best, second
        layer = nxt
    row = layer[64, 64, 64]
    assert len(set(row.values())) == 1
    first, second = row[0]
    return first+2*toll, first-second, mask


def winners(mask, stream, counts, rate):
    # Only traverse predecessors of a globally best terminal. Pack sums
    # of exact coefficients by local time and previous own count, without
    # carries. Each tied predecessor must agree on the entire vector.
    @lru_cache(None)
    def visit(x, last):
        if last == 3:
            assert x == (0, 0, 0)
            return 0, 1, 0, 0, ""
        y = list(x)
        y[last] -= 1
        y = tuple(y)
        _, terms = payment(stream, counts, y, last)
        code = sum(w << (BITS*(3*y[last]+g)) for g, w in enumerate(terms))
        choices = []
        for j in range(4):
            if mask[index(x, last)] & (1 << j):
                signature, ways, least, most, word = visit(y, j)
                change = int(j != 3 and j != last)
                choices.append((signature+code, ways, least+change, most+change,
                                word+str(last+1)))
        return merge(choices)

    def merge(choices):
        assert len({r[0] for r in choices}) == 1
        least, word = min((r[2], r[4]) for r in choices)
        most = max(r[3] for r in choices)
        assert rate == 0 or least == most
        return choices[0][0], sum(r[1] for r in choices), least, most, word

    return merge([visit((64, 64, 64), j) for j in G])


def main():
    seal = json.loads((HERE/"words.json").read_text())
    data = prior.verify()
    assert all(prior.key(p) == seal["common"] for p in data[-2])
    stream = data[-1][0]
    counts = [[UNIT, 0, 0, 0]]
    for t in range(2, 65):
        counts.append([sum(v[0] for (k, _), v in stream[t].items() if k == j)
                       for j in range(4)])
    counts.append([sum(v[0] for (k, a), v in stream[64].items() if k+a == j)
                   for j in range(4)])
    assert len(counts) == 65 and all(sum(row) == UNIT for row in counts)
    print("legal words", factorial(192)//factorial(64)**3)
    for rate in TARIFFS:
        value, gap, mask = forward(rate, stream, counts)
        plan = seal["plans"][str(rate)]
        assert value == int(plan["numerator"]) and int(seal["scale"]) == SCALE
        difference = F(gap, SCALE)
        error = F(2*3*256, Q)
        assert difference > error
        print("price", rate, "gap to next distinct bill",
              interval(difference-error, difference+error, 25))
        _, n, low, high, word = winners(mask, stream, counts, rate)
        assert word == plan["word"] and low == plan["extra"]+2
        print("labeled minimizers", n, "min and max changes", low, high)
        print("exact coefficient identity and chosen word verified")


if __name__ == "__main__":
    main()
