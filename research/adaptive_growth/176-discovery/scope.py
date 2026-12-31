"""Check the implication for #100 using all layouts and the #112 partial floors."""
from fractions import Fraction as Q
from itertools import permutations
from pathlib import Path
import json

I = range(6)
ORDERS = [(0, 1, 2, 3, 4, 5), (0, 1, 4, 5, 2, 3)]
WEIGHTS = (7, 9, 9, 7)
S = 4*28**2*16**3


def wires(order):
    return tuple(order[order.index(i)-1] for i in I)


g0, g1 = map(wires, ORDERS)


def reach(w, i):
    return (1 << i) | (1 << w[i]) | (1 << w[w[i]])


def scores():
    for k in (1, 7, 21, 27):
        row = []
        for i in I:
            targets = [{w[i], w[w[i]]} for w in (g0, g1)]
            weights = [((28-k)*(j in targets[0])+k*(j in targets[1]))**2 for j in I]
            row.append([sum(a for j, a in enumerate(weights) if mask >> j & 1)
                        for mask in range(64)])
        yield row


def options(w, pay):
    # Start at an output. Move up to two edges back per request.
    closure = [reach(w, i) for i in I]
    expand = [sum(1 << j for j in I if any(m >> i & 1 and closure[i] >> j & 1 for i in I))
              for m in range(64)]
    best = [12*S]*4
    for mask in range(64):
        costs = [12*S+mask.bit_count()*(S//8)]*4
        for i in I:
            now, seen = closure[i], 0
            for d in range(4):
                fresh = now & ~seen
                if not fresh:
                    break
                coeff = (4-d)*9**d*16**(3-d)
                for j in range(4):
                    costs[j] -= coeff*pay[j][i][fresh]
                seen |= now
                now = expand[now & mask]
        if not mask:
            plain = costs
        best = list(map(min, best, costs))
    return best, plain


def main():
    pay = list(scores())
    table = {w: options(w, pay) for w in permutations(I)}
    assert len(table) == 720
    stay, plain = table[g0]
    assert [Q(t, S) for t in stay] == [Q(495, 784), Q(63, 16), Q(7221, 1024), Q(6357, 1024)]
    assert plain == table[g1][1][::-1]
    change = {}
    others = []
    for start, (fixed, _) in table.items():
        edit = [100*S]*4
        for end, (terms, _) in table.items():
            if start == end:
                continue
            price = 2*S*sum(a != b for a, b in zip(start, end))
            edit = [min(x, y+price) for x, y in zip(edit, terms)]
        if start in (g0, g1):
            change[start] = [Q(v, S) for v in edit]
        else:
            others.append(Q(3, 16)+Q(sum(n*min(a, b) for n, a, b in zip(WEIGHTS, edit, fixed)), 32*S))
    assert change[g0] == change[g1][::-1] == [Q(943, 112), Q(169, 16), Q(159, 16), Q(5199, 784)]
    assert all(Q(a, S) < b for a, b in zip(plain[:3], change[g0]))
    switch = 6+Q(table[g1][1][3], S)
    benchmark = Q(3, 16)+Q(sum(a*b for a, b in zip(plain[:3], WEIGHTS)), 32*S)+7*switch/32
    assert benchmark == Q(2355, 448) < min(others) == Q(607077, 114688)
    assert switch == Q(5199, 784)
    d = json.loads(Path('floor.json').read_text())
    masks = json.loads(Path('prior/112-discovery/lower.json').read_text())['storage']
    proper = min(map(Q, masks[:-1]))
    lower = Q(d['results']['parity']['lower'])
    upper = min(map(Q, d['upper'].values()))
    assert len(masks) == 64 and switch < lower < proper
    lo, hi = [7*(t-switch)/32 for t in (lower, upper)]
    assert 0 < lo < hi < min(others)-benchmark
    print('Minimum proper-mask floor', proper, 'other starts', min(others))
    print('Edit saving interval', lo, hi, float(lo), float(hi))


if __name__ == '__main__':
    main()
