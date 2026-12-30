"""Verify the layout reductions, the small-price formula and both price guarantees."""
from fractions import Fraction as Q
from itertools import permutations, product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITES = range(6)
INITIAL = (1, 2, 3, 4, 5, 0)
OTHER = (1, 4, 3, 0, 5, 2)
UNIT = 4*28**2*16**3
POST = (1, 7, 21, 27)


def prior(k, i, j):
    def hit(g):
        return i in (g[j], g[g[j]])
    return ((28-POST[k])*hit(INITIAL)+POST[k]*hit(OTHER))**2


GAIN = [[[tuple(prior(k, i, j)*(4-d)*9**d*16**(3-d) for k in range(4))
          for j in SITES] for i in SITES] for d in range(4)]


def wide(graph, mask):
    """Trace paths backwards, visiting a source only on its freshest arrival."""
    pred = [graph.index(i) for i in SITES]
    near = [{i, pred[i], pred[pred[i]]} for i in SITES]
    bills = [12*UNIT + mask.bit_count()*(UNIT//8)]*4
    for i in SITES:
        known, layer = set(), near[i]
        for age in range(4):
            nxt = set()
            for j in layer:
                for k, reward in enumerate(GAIN[age][i][j]):
                    bills[k] -= reward
                if (mask >> j) & 1:
                    nxt.update(near[j])
            known.update(layer)
            layer = nxt-known
            if not layer:
                break
    return bills


def layouts():
    costs = {}
    for g in permutations(SITES):
        costs[g] = [min(col) for col in zip(*(wide(g, m) for m in range(64)))]
    assert len(costs) == 720

    def total(row):
        return Q(3, 16)+Q(sum(n*v for n, v in zip((7, 9, 9, 7), row)), 32*UNIT)
    change, editable = {}, {}
    for g, retain in costs.items():
        best = [100*UNIT]*4
        for h, bill in costs.items():
            if g == h:
                continue
            fee = 2*UNIT*sum(a != b for a, b in zip(g, h))
            for k in range(4):
                best[k] = min(best[k], bill[k]+fee)
        change[g] = best
        editable[g] = total(list(map(min, retain, best)))
    assert costs[INITIAL] == costs[OTHER][::-1]
    assert change[INITIAL] == change[OTHER][::-1]
    assert min(editable.values()) == total(costs[INITIAL]) == Q(68445, 14336)
    rest = min(v for g, v in editable.items() if g not in (INITIAL, OTHER))
    assert rest == Q(607077, 114688)
    assert rest > Q(2355, 448)
    retain = [Q(v, UNIT) for v in costs[INITIAL]]
    forced = [Q(v, UNIT) for v in change[INITIAL]]
    no_mask = [Q(v, UNIT) for v in wide(INITIAL, 0)]
    missing = [min(Q(wide(INITIAL, m)[k], UNIT) for m in range(63)) for k in (2, 3)]
    assert no_mask[:2] == retain[:2]
    assert all(no_mask[k] < forced[k] for k in range(3))
    assert forced[3] == Q(5199, 784) == no_mask[0]+6
    assert total(wide(INITIAL, 0)[:3]+change[INITIAL][3:]) == Q(2355, 448)
    return dict(retain=retain, forced=forced, plain=no_mask, other=rest, missing=missing)


def single_cut(p, first):
    """Posterior variance for an output behind one binary link, old and new signs."""
    signs = (-1, 1)
    pairs = list(product(signs, repeat=2))
    result = []
    for x0, u0 in product(signs, (0,) if first else signs):
        masses = [Q(7 if x == x0 else 1, 8)*Q(7 if u == u0 else 1, 2 if first else 8)
                  for x, u in pairs]
        target = [((1-p)*x+Q(3, 4)*p*u)/2 for x, u in pairs]
        assert len(set(target)) == 4
        def error(word):
            value = 0
            for bit in set(word):
                idx = [i for i, x in enumerate(word) if x == bit]
                mean = sum(masses[i]*target[i] for i in idx)/sum(masses[i] for i in idx)
                value += sum(masses[i]*(mean-target[i])**2 for i in idx)
            return value
        result.append(min(map(error, product((0, 1), repeat=4))))
    return sum(result)/len(result)


def main():
    data = layouts()
    cuts = [[single_cut(Q(a, 28), t == 1) for t in (1, 2, 3)] for a in POST[2:]]
    slope_end = min(min(row) for row in cuts)/2
    assert slope_end == Q(1, 14336)
    assert all(data['missing'][k]-data['retain'][k+2] > 36*slope_end for k in (0, 1))
    bills = json.loads((HERE/'bills.json').read_text())
    bypass = json.loads((HERE/'bypass.json').read_text())
    low = Q(bills['summary']['late_limit'])
    assert low == Q(1765, 112896) > Q(bills['summary']['full_limit']) > slope_end
    cuts_data = json.loads((HERE/'bounds.json').read_text())['cases']
    switch = data['forced'][3]
    for row in cuts_data:
        values = {int(n): Q(v) for n, v in row['lower'].items()}
        assert values[0] > switch
        if 1 in row['forbid']:
            assert min(values.values()) > switch
        if not row['forbid']:
            high = max((switch-v)/n for n, v in values.items() if n)
            assert high == Q(row['upper']) and low < high
            assert values[1] > switch
            def guarantee(price):
                margin = min(v+n*price for n, v in values.items()) - switch
                return min(Q(7, 32)*margin, data['other']-Q(2355, 448))
            examples = {str(u): guarantee(u) for u in (Q(1, 40), Q(1, 20), Q(12))}
            assert min(examples.values()) > 0
    assert all(Q(row['price']) > 0 for row in bypass.values())
    data.update(single_cut=cuts, exact_through=slope_end, tie_through=low,
                strict_above=high, saving_lower=examples)
    print(json.dumps(data, default=str))
    (HERE/'comparison.json').write_text(json.dumps(data, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
