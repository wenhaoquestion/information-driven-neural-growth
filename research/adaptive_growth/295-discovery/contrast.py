"""What if the next request is ignored when pricing a relay at one or both dates?"""
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import json

import allocation as a

bridge = a.bridge


@cache
def local_only(x0, w0, ch, cg, outgoing, absent):
    # Remove only a nonnegative delayed variance term. Keep the incoming
    # disclosure, fees, current variance and future collision transfers.
    w = [a.a.mass(d, x0)*a.a.mass(y, 1)*a.a.mass(r, w0) for d, y, r in a.TRIPLES]
    now = a.stats3(w, [(0, y, r) for d, y, r in a.TRIPLES])
    menu = {}
    costs = {g: a.fee(g, w, cg)+a.risk(now, cells)+outgoing*a.a.lost(g, w)
             for g, cells in a.partitions(8) if max(g) < 2**cg}
    for h, _ in a.partitions(8):
        if max(h) >= 2**ch or absent and len(set(zip(h, (r >> 1 & 1 for r in range(8))))) > 2:
            continue
        ids = tuple(a.P.index(a.a.key(block)) for block in (h[3::-1], h[4:]))
        val = a.fee(h, w, ch)+min(costs[g] for g in a.coarser(h, cg))
        menu[ids] = min(menu.get(ids, a.S*10), val//sum(w))
    return menu


if __name__ == '__main__':
    prior = json.loads(Path('allocation.json').read_text())
    ceiling = Q(json.loads(Path('decision.json').read_text())['threshold'])
    data = {}
    for m, rows in a.parameters().items():
        if all(m >> i & 1 for i in a.EVEN):
            continue
        bills = []
        for first, second in product((False, True), repeat=2):
            bill = a.BASE+Q(m.bit_count(), 8)
            for t, retain in enumerate((first, second, True), 1):
                a.account.cache_clear()
                a.bridge = bridge if retain else local_only
                bill += sum(a.calculate(m, rows, t, i, -1, -1) for i in a.EVEN)
            bills.append(bill)
        assert max(bills) == bills[-1] == Q(prior[str(m)]['decline'])
        data[m] = bills
        print(m, [round(float(b), 8) for b in bills])
    assert all(max(data[m][:-1]) < ceiling < data[m][-1] for m in (27, 30, 47))
    # Consistency with the two earlier scalar stress curves on surviving mask 63.
    x, q, z = Q(3, 4), Q(27, 32), Q(27, 28)
    t, h = Q('7.50'), Q('6.644')
    for k in (8, 12):
        u = (9*t+7*h)/16+k*(q-x)*(z-q)
        gap = (16*u-9*t-7*Q(5199, 784))/32-Q(729, 14336)
        assert Q(prior['63']['decline']) <= u < Q('7.26497')
        assert (gap < 0) == (k == 8)
        print('Hypothetical', k, u, gap)
    Path('contrast.json').write_text(json.dumps(data, default=str, indent=2)+'\n')
