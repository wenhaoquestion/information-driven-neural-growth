"""Forward reachability and exact optimization with free unlimited messages."""
from itertools import permutations, product
from fractions import Fraction as Q
from pathlib import Path
import json

G = (1, 2, 3, 4, 5, 0)
H = (1, 4, 3, 0, 5, 2)
SITES = range(6)
SCALE = 4*28**2*16**3
WEIGHTS = (7, 9, 9, 7)
CAL = Q(3, 16)


def mixture(row):
    return CAL + sum(q*w for q, w in zip(row, WEIGHTS))/32


def posterior():
    prior = [0]*4
    post = [None]*4
    for log in product((0, 1), repeat=3):
        k = sum(log)
        weights = [Q(3**log.count(state), 128) for state in (0, 1)]
        prior[k] += sum(weights)
        post[k] = weights[1]/sum(weights)
    assert prior == [Q(n, 32) for n in WEIGHTS]
    assert post == [Q(n, 28) for n in (1, 7, 21, 27)]
    return post


def rewards():
    # Pay for each source-output pair once, at its earliest delay.
    posterior_one = posterior()
    gain = {}
    for j, i, age in product(SITES, SITES, range(4)):
        alpha = [(1-p)*(i in (G[j], G[G[j]])) + p*(i in (H[j], H[H[j]]))
                 for p in posterior_one]
        row = [a*a*(4-age)*Q(9, 16)**age*SCALE/4 for a in alpha]
        assert all(x.denominator == 1 for x in row)
        gain[j, i, age] = tuple(map(int, row))
    return gain


def allocation_costs(g, gain):
    reach = [{j, g[j], g[g[j]]} for j in SITES]
    for mask in range(64):
        paid = {j for j in SITES if mask >> j & 1}
        costs = [(12 + Q(len(paid), 8))*SCALE]*4
        costs = list(map(int, costs))
        for j in SITES:
            layer, seen = reach[j], set()
            for age in range(4):
                for i in layer:
                    line = gain[j, i, age]
                    for k in range(4):
                        costs[k] -= line[k]
                seen.update(layer)
                layer = set().union(*(reach[i] for i in layer & paid)) - seen
                if not layer:
                    break
        yield costs


def main():
    gain = rewards()
    rows = {g: tuple(min(col) for col in zip(*allocation_costs(g, gain)))
            for g in permutations(SITES)}
    assert len(rows) == 720 and rows[G] == rows[H][::-1]
    other, other_fixed = [], []
    for g, stay in rows.items():
        edit = [100*SCALE]*4
        for h, service in rows.items():
            if g == h:
                continue
            cost = 2*SCALE*sum(x != y for x, y in zip(g, h))
            for k in range(4):
                edit[k] = min(edit[k], cost+service[k])
        if g == G:
            force = [Q(v, SCALE) for v in edit]
        elif g != H:
            other.append(mixture([Q(min(a, b), SCALE) for a, b in zip(stay, edit)]))
            other_fixed.append(mixture([Q(a, SCALE) for a in stay]))
    masks = [[Q(x, SCALE) for x in row] for row in allocation_costs(G, gain)]
    keep = [min(col) for col in zip(*masks)]
    assert masks[0][:2] == keep[:2]
    assert all(keep[k] == masks[-1][k] < min(row[k] for row in masks[:-1])
               for k in (2, 3))
    assert keep == [Q(495, 784), Q(63, 16), Q(7221, 1024), Q(6357, 1024)]
    assert force == [Q(943, 112), Q(169, 16), Q(159, 16), Q(5199, 784)]
    bills = json.loads(Path('bills.json').read_text())
    assert list(map(Q, bills['plain'])) == masks[0]
    assert Q(bills['switch_111']['bill']) == force[-1]
    for rule in ('full', 'tail'):
        data = bills[rule]
        feasible = masks[0][:2]+[Q(data[k]['bill']) for k in ('k2', 'k3')]
        assert all(x < y for x, y in zip(feasible, force))
        assert mixture(feasible) == Q(data['mean_bill']) < min(other)
        assert masks[0][2] < force[2]
        assert Q(data['ceiling']) > Q(1, 40)
    assert len(other) == 718 and min(other) == Q(607077, 114688)
    assert mixture(keep) == Q(68445, 14336)
    assert mixture(masks[0][:3]+force[3:]) == Q(2355, 448) < min(other)
    result = dict(retain=keep, require_edit=force, other_editable=min(other),
                  other_fixed=min(other_fixed), wide=mixture(keep),
                  storage=[[row[2], row[3]] for row in masks])
    Path('layouts.json').write_text(json.dumps(result, indent=2, default=str)+'\n')
    print('Optimized tie verified. All other starts excluded even with free messages.')


if __name__ == '__main__':
    main()
