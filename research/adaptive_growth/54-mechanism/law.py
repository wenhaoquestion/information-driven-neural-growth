"""One-installation conditional costs and values, from the released cells."""
import csv
from dataclasses import dataclass
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

OLD = Path(__file__).resolve().parent.parent / '41-mechanism'
D = 99 * 2500
C = F(1, 5)
FEE = F(1, 50)
R = PREMIUM = F(1, 1000)
COMPUTE = 2*R
E = F(1, 10**20)


def read(name, digest):
    data = (OLD / name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest
    return data.decode()


read('PROTOCOL.md', 'ab1a5a84003a2e016d1db57be126435f7ebfe349c45b76d20fed00e60a537359')
raw = read('variance.csv', '3bfaad93a4d7d51ee76b34f063b93a083887f754a404c9918d4c07c315bf718a')
prior = json.loads(read('results.json',
                        'a5c76e409d6a2bf964b8a0e2336b0a07d315fdbe444ce9fc07dc7fb33f3371de'))
V = {F(int(a), int(b)): (int(k)+F(1, 2))*E
     for a, b, k in csv.reader(raw.splitlines()[1:])}


def one(r):
    return 2 - V[max(r, 1-r)] + R + COMPUTE + C


def extra(r):
    return V[min(r, 1-r)] + R   # MSE and route saving, before capacity


@dataclass(frozen=True)
class Row:
    i: int
    mult: int
    t: F
    skip: F
    inspected: F
    x: F
    h: F
    l: F

    @property
    def base(self):
        return min(self.skip, self.inspected)

    @property
    def fee(self):
        return self.inspected-self.base

    @property
    def pivot(self):
        # Same as F1 - F2 with the second slot price removed.
        return max(self.x+self.base-self.skip,
                   self.t*self.h+(1-self.t)*self.l-self.fee)

    @property
    def high(self):
        return max(self.pivot, self.h-self.fee/self.t)

    @property
    def low(self):
        return (self.pivot-self.t*self.high)/(1-self.t)

    def distribution(self, mode):
        """Yield (score-conditional values, integer joint masses)."""
        if mode == 'bound':
            h, l = self.high, self.low
        elif mode == 'priority' and self.high > M:
            h, l = self.high, self.l
        elif not self.fee or (mode == 'copy' and self.high > C):
            h, l = self.h, self.l
        else:
            h = l = self.x
        return [(h, int(self.mult*2500*self.t)), (l, int(self.mult*2500*(1-self.t)))]


def row(i):
    # Fold the reflected scores. The more surprising answer is + here.
    p = F(i, 100)
    t = F(18*i+7*(100-i), 2500)
    a, b = p*F(18, 25)/t, p*F(7, 25)/(1-t)
    return Row(i, 1 if i == 50 else 2, t, one(p), FEE+t*one(a)+(1-t)*one(b),
               extra(p), extra(a), extra(b))


ROWS = [row(i) for i in range(1, 51)]
M = max(r.pivot for r in ROWS)


def average(fn):
    return sum(r.mult*fn(r) for r in ROWS)/99


def atoms(mode):
    return [pair for r in ROWS for pair in r.distribution(mode)]


BASE = average(lambda r: r.base)
LATE = BASE - average(lambda r: r.t*max(0, r.high-C))
ALPHA = average(lambda r: r.t*(r.high > C))


def verify():
    assert M < C and all(r.low <= r.pivot <= M for r in ROWS)
    for r in ROWS:
        assert r.t >= F(7, 25) and r.t <= F(1, 2) and r.h >= r.l
        assert abs(r.skip-r.inspected) > 10*E
        assert r.skip-r.x+10*E < r.inspected-r.t*r.h-(1-r.t)*r.l
        assert r.pivot == r.x+r.base-r.skip
        assert abs(r.high-C) > 100*E and r.h < 1
        assert (r.high == M or abs(r.high-M) > 100*E)
        # Direct check of all skip/buy and second-slot decisions.
        skip = r.skip - max(0, r.x-C)
        buy = r.inspected - r.t*max(0, r.h-C) - (1-r.t)*max(0, r.l-C)
        assert min(skip, buy) == r.base-r.t*max(0, r.high-C)
        assert (buy < skip) == (not r.fee or r.high > C)
        assert r.l <= M
    assert sum(w for _, w in atoms('bound')) == D
    for mode in ('priority', 'copy'):
        assert sum(w for x, w in atoms(mode) if x > C) == ALPHA*D
    assert abs(LATE-F(prior['bills']['0.200']['Late']['total'])) < F(6, 10**15)


if __name__ == '__main__':
    verify()
    print('One, Late, demand probability, largest switch', *map(float, (BASE, LATE, ALPHA, M)))
    for mode in ('bound', 'priority', 'copy'):
        a = atoms(mode)
        print(mode, 'neighbors', float(max(x for x, _ in a if x < C)),
              float(min(x for x, _ in a if x > C)), 'mass above switch',
              sum(w for x, w in a if x > M)/D)
