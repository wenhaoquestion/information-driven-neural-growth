"""Single-score legal actions, with no cross-batch data or simulation."""
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path
import csv
import hashlib


ROOT = Path(__file__).resolve().parent.parent


def read(relative, digest):
    data = (ROOT/relative).read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest, relative
    return data.decode()


read('54-mechanism/PROTOCOL.md',
     '33a60cf10870707c9b388e0b520854d024a1265a6190579b1c4f24252a194e25')
cells = read('41-mechanism/variance.csv',
             '3bfaad93a4d7d51ee76b34f063b93a083887f754a404c9918d4c07c315bf718a')
V = {F(int(a), int(b)): F(2*int(k)+1, 2*10**20)
     for a, b, k in list(csv.reader(cells.splitlines()))[1:]}
C = F(1, 5)
FEE = F(1, 50)
ROUTE = PREMIUM = F(1, 1000)
COMPUTE = 2*ROUTE
ALL = tuple(range(1, 100))
MID = tuple(range(34, 67))
OUT = tuple(i for i in ALL if i not in MID)
REGIMES = (MID, OUT)
WEIGHTS = (F(1, 3), F(2, 3))
assert (len(MID), len(OUT)) == (33, 66)
assert all(sum(w/len(group) for group, w in zip(REGIMES, WEIGHTS)
               if i in group) == F(1, 99) for i in ALL)


@dataclass(frozen=True)
class Plan:
    code: str        # One count on skip, counts for D=+, D=- on buy
    extra: F         # Probability of ordering the optional slot
    mse: F

    @property
    def clue(self):
        return FEE if len(self.code) == 2 else F(0)

    @property
    def route(self):
        return ROUTE*(1-self.extra)

    @property
    def fixed(self):
        return C + self.mse + self.clue + self.route + COMPUTE

    def bill(self, second):
        return self.fixed + second*self.extra


def options(i):
    p = F(i, 100)
    t = (7+11*p)/25
    events = [(t, p*18/(25*t)), (1-t, p*7/(25*(1-t)))]
    # Prefer skip, then two slots. For the one-slot refit use positive
    # if r >= 1/2 and negative otherwise.
    for code in ('2', '1', '22', '21', '12', '11'):
        extra = mse = F(0)
        branches = events if len(code) == 2 else [(F(1), p)]
        for count, (w, r) in zip(code, branches, strict=True):
            u, v = V[r], V[1-r]
            retained = u+v if count == '2' else max(u, v)
            mse += w*(2-retained)
            extra += w*(count == '2')
        yield Plan(code, extra, mse)


MENU = {i: tuple(options(i)) for i in ALL}
LATE = {i: min(row, key=lambda x: x.bill(C)) for i, row in MENU.items()}


def demand(group):
    return sum(LATE[i].extra for i in group)/len(group)


def average_bill(group):
    return sum(LATE[i].bill(C) for i in group)/len(group)


if __name__ == '__main__':
    for group in (*REGIMES, ALL):
        print(len(group), demand(group), float(average_bill(group)))
    variance = sum(w*(demand(g)-demand(ALL))**2 for g, w in zip(REGIMES, WEIGHTS))
    print('Limiting common variance', variance, float(variance))
