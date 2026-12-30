"""Exact prices from released midpoint risks. No service sampling."""
import csv
import hashlib
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent
CELLS = (ROOT / '../41-mechanism/variance.csv').read_bytes()
assert hashlib.sha256(CELLS).hexdigest() == (
    '3bfaad93a4d7d51ee76b34f063b93a083887f754a404c9918d4c07c315bf718a')
V = {F(int(a), int(b)): F(2*int(k)+1, 2*10**20)
     for a, b, k in list(csv.reader(CELLS.decode().splitlines()))[1:]}
SCORES = tuple(F(i, 100) for i in range(1, 100))
CLUE, ROUTE, EDIT, BUY = map(F, ('.020', '.001', '.002', '.201'))


def risk(r, pair):
    a, b = V[r], V[1-r]
    return 2 - (a+b if pair else max(a, b))


def branches(p, ask):
    if not ask:
        return [(F(1), p)]
    q = F(72, 100)
    yes = q*p + (1-q)*(1-p)
    return [(yes, q*p/yes), (1-yes, (1-q)*p/(1-yes))]


def plans(p):
    """Also the first menu. True means fit a pair. Signs use the best prior direction."""
    for ask in (False, True):
        replies = branches(p, ask)
        for counts in product((True, False), repeat=len(replies)):
            yield ask, tuple((a, r, b) for (a, r), b in zip(replies, counts))


class Line(NamedTuple):
    mse: F
    ask: F
    pair: F

    def cost(self, d):
        return self.mse + self.ask*CLUE + (1-self.pair)*ROUTE + d*self.pair


def lines(p):
    return [Line(sum(a*risk(r, b) for a, r, b in acts), F(ask),
                 sum(a*b for a, r, b in acts)) for ask, acts in plans(p)]


MENUS = [lines(p) for p in SCORES]


def mean_line(d):
    chosen = [min(menu, key=lambda l: l.cost(d)) for menu in MENUS]
    return Line(*(sum(column)/len(chosen) for column in zip(*chosen)))


def envelope():
    """Return successive open intervals' left boundaries and mean active lines."""
    delta = {}
    for menu in MENUS:
        cuts = {F(0), F(1)}
        for u, v in product(menu, repeat=2):
            if u.pair != v.pair:
                d = (u.cost(0)-v.cost(0))/(v.pair-u.pair)
                if 0 < d < 1:
                    cuts.add(d)
        last = None
        for a, b in zip(sorted(cuts), sorted(cuts)[1:]):
            active = min(menu, key=lambda l: l.cost((a+b)/2))
            if active != last:
                old = last or Line(F(0), F(0), F(0))
                step = delta.setdefault(a, [F(0)]*3)
                for i in range(3):
                    step[i] += (active[i]-old[i])/len(MENUS)
                last = active
    agg = Line(F(0), F(0), F(0))
    out = []
    for cut, change in sorted(delta.items()):
        new = Line(*(a+b for a, b in zip(agg, change)))
        if out:
            assert agg.cost(cut) == new.cost(cut) and agg.pair > new.pair
        out.append((cut, new))
        agg = new
    assert agg.pair == 0
    return out


if __name__ == '__main__':
    hull = envelope()
    print(len(hull), 'pieces, final cut', float(hull[-1][0]))
    for d in (F(0), EDIT, BUY, F(1)):
        active = mean_line(d)
        assert active == max((a, b) for a, b in hull if a <= d)[1]
        print(float(d), 'cost, clue, pair', float(active.cost(d)),
              float(active.ask), float(active.pair), active.pair)
    for p in (F('.01'), F('.28'), F('.50')):
        print(p, 'second variance', float(risk(p, False)-risk(p, True)))
