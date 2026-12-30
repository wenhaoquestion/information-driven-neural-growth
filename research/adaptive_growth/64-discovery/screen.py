"""Exhaustively reoptimize initial and final layouts with unlimited messages."""
from fractions import Fraction as Q
from itertools import permutations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITES = range(6)
CYCLES = ((1, 2, 3, 4, 5, 0), (1, 4, 3, 0, 5, 2))
WEIGHTS = (7, 9, 9, 7)  # denominator 32
UNIT = 4 * 28**2 * 16**3

# Receiving source j at age d on 4-d requests saves this many units.
def benefits(i, j, d):
    states = [g[j] == i or g[g[j]] == i for g in CYCLES]
    mult = (4-d)*9**d*16**(3-d)
    return [mult*((28-a)*states[0]+a*states[1])**2 for a in (1, 7, 21, 27)]


GAIN = {(i, j, d): benefits(i, j, d)
        for i in SITES for j in SITES for d in range(4)}


def best_cost(graph, masks=range(64)):
    # Follow one packet per source across paid sites and two-hop neighborhoods.
    two = [{i, graph[i], graph[graph[i]]} for i in SITES]
    best = [12*UNIT]*4
    for mask in masks:
        bill = [12*UNIT + mask.bit_count()*(UNIT//8)]*4
        for j in SITES:
            frontier, seen = two[j], set()
            for d in range(4):
                more = set()
                for i in frontier:
                    for k, gain in enumerate(GAIN[i, j, d]):
                        bill[k] -= gain
                    if mask >> i & 1:
                        more.update(two[i])
                seen.update(frontier)
                frontier = more - seen
                if not frontier:
                    break
        best = list(map(min, best, bill))
    return best


def total(row):
    return Q(sum(v*w for v, w in zip(row, WEIGHTS)), 32*UNIT) + Q(3, 16)


def optimize(masks):
    costs = {g: best_cost(g, masks) for g in permutations(SITES)}
    assert len(costs) == 720
    contenders = {}
    for g in costs:
        change = [99*UNIT]*4
        for h, row in costs.items():
            if h == g:
                continue
            charge = 2*UNIT*sum(x != y for x, y in zip(g, h))
            for k, v in enumerate(row):
                change[k] = min(change[k], v+charge)
        contenders[g] = change
        if g in CYCLES:
            opposite = CYCLES[1-CYCLES.index(g)]
            # The other named cycle is the cheapest edit for the adverse extreme log.
            k = 3 if g == CYCLES[0] else 0
            assert change[k] == costs[opposite][k] + 6*UNIT
    fixed = {g: total(costs[g]) for g in costs}
    editable = {g: total(map(min, costs[g], contenders[g])) for g in costs}
    return fixed, editable, costs, contenders


def main():
    no_memory = optimize([0])
    plain_bills = [min(pool.values()) for pool in no_memory[:2]]
    assert plain_bills == [Q(1293, 224), Q(2355, 448)]
    fixed, editable, costs, contenders = optimize(range(64))
    results = dict(no_memory=plain_bills)
    for label, pool in [('fixed', fixed), ('editable', editable)]:
        assert min(pool.values()) == Q(68445, 14336)
        assert {g for g in pool if pool[g] == min(pool.values())} == set(CYCLES)
        other = min(v for g, v in pool.items() if g not in CYCLES)
        assert other > Q(2355, 448)
        results[label] = dict(minimum=min(pool.values()), other_718=other)
    for rows, label in [(costs, 'retain'), (contenders, 'must_edit')]:
        assert rows[CYCLES[0]] == rows[CYCLES[1]][::-1]
        results[label] = [Q(v, UNIT) for v in rows[CYCLES[0]]]
    plain = json.loads((HERE/'bills.json').read_text())['editable_plain']['by_ones']
    for k, record in enumerate(plain):
        witness = Q(record['conditional'])
        if k <= 1:
            assert witness == results['retain'][k]
        if k <= 2:
            assert witness < results['must_edit'][k]
        else:
            assert witness == results['must_edit'][k] == Q(5199, 784)
    print(json.dumps(results, default=str))
    (HERE/'screen.json').write_text(json.dumps(results, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
