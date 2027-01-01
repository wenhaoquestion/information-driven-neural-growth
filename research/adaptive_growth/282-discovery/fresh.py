"""Price current information under a necessary curvature constraint."""
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import json

p = Q(27, 32)
a, b = (1-p)/2, 3*p/8
BASE = 9-36*a*a-27*b*b
s = Q(7, 20)
beta = (1-s)*p*p*Q(4, 5)
rho = Q(1, 2)
MODES = ('pair', 'absent', 'even', 'odd', 'empty')


def mode(mask, i):
    if not mask >> i & 1:
        return 'absent' if i % 2 else 'empty'
    if mask >> ((i+1) % 6) & 1:
        return 'pair'
    return 'odd' if i % 2 else 'even'


def path(t, kind, cap, full):
    # Split each subset into children. Sum variance costs at leaves.
    # Beyond the root, every further split pays for both hops.
    if kind == 'empty':
        return b*b*(1 if t == 1 else Q(7, 16))
    side = kind in ('even', 'odd')
    refs = (1, -1) if t > 1 and side else (0,)
    signs = list(product((1, -1) if side else (0,), (1, -1), (1, -1)))
    n = len(signs)
    means = [20*x+81*(v+u*(kind == 'even')) for u, x, v in signs]
    now = [128*x for u, x, v in signs]
    future = [81*(4*x+3*u) for u, x, v in signs]

    def price(context):
        ref, lag = context
        w = [7**((u == ref and side)+(x == 1)+(v == lag)) for u, x, v in signs]

        @cache
        def mass(g):
            return sum(w[i] for i in range(n) if g >> i & 1)

        def risk(g, z):
            if not g:
                return 0
            first, second = 0, 0
            for i, y in enumerate(z):
                if g >> i & 1:
                    first += w[i]*y
                    second += w[i]*y*y
            return Q(second*mass(g)-first*first, mass(g)*256**2)

        @cache
        def solve(g, depth):
            best = risk(g, means)*(s if full else 1)
            if t < 3:
                best += rho*risk(g, now)
                if kind == 'odd':
                    best += (risk(g & 85, future)+risk(g & 170, future))/16
            if depth:
                extra = Q(mass(g), 20) if depth < cap else 0
                h = (g-1) & g
                while h > g//2:
                    if kind != 'absent' or h & 5 == (h >> 1) & 5:
                        best = min(best, solve(h, depth-1)+solve(g-h, depth-1)+extra)
                    h = (h-1) & g
            return best
        return solve((1 << n)-1, cap)/sum(w)

    contexts = list(product(refs, (0,) if t == 1 else (1, -1)))
    return sum(map(price, contexts))/len(contexts)


def certificate(fn):
    rows = {}
    for cap in (2, 3):
        for kind in MODES:
            rows[cap, kind] = [fn(t, kind, cap, False) for t in (1, 2, 3)]
    partial = {}
    direct = json.loads(Path('prior/248-discovery/prices.json').read_text())['27/32']['cases']
    for m in range(63):
        for cap in (2, 3):
            charge = Q(cap-2, 40)
            scalar = Q(direct[m]['floor'])+charge
            local = BASE+Q(m.bit_count(), 8)+charge+sum(
                sum(rows[cap, mode(m, i)]) for i in range(6))
            partial[m, cap] = max(scalar, local)
    # Full mask. Drop all terminal fees and grant every receiver depth three.
    mid = [fn(t, 'pair', 3, True) for t in (1, 2)]
    M = Q(3, 4)+9*(a*a+b*b)
    D = 9*Q(25, 64)
    cross = 9*(3*b/8-a/2)
    final = beta*cross**2/(M+beta*D)
    total = BASE+Q(3, 4)+6*sum(mid)+beta*Q(9, 32)+final
    low = min(partial.values())
    ties = [idx for idx, v in partial.items() if v == low]
    stop = Q(json.loads(Path('prior/269-discovery/decision.json').read_text())
             ['sufficient_strict_floors'][0])
    unit = rho+4*(1-s)
    need = [(low-stop)/rho, (total-stop)/unit]
    assert min(need) > Q(14, 1000)
    assert ties == [(31, 3), (55, 3), (61, 3)]
    print('Partial', float(low), ties, 'Full', float(total), 'Necessary', list(map(float, need)))
    return dict(prices={str(k): v for k, v in rows.items()}, partial_floor=low, ties=ties,
                mid=mid, terminal=final, full_floor=total, penalties=[rho, unit],
                threshold=stop, required_error=need)


if __name__ == '__main__':
    Path('fresh.json').write_text(json.dumps(certificate(path), default=str, indent=2)+'\n')
