"""Exact finite certificate from the released cells, independent of pool.py."""
import csv
from fractions import Fraction as F
import hashlib
from math import comb
from pathlib import Path


def data():
    source = Path('../41-mechanism/variance.csv').read_bytes()
    assert hashlib.sha256(source).hexdigest() == (
        '3bfaad93a4d7d51ee76b34f063b93a083887f754a404c9918d4c07c315bf718a')
    return {F(int(a), int(b)): F(2*int(v)+1, 2*10**20)
            for a, b, v in list(csv.reader(source.decode().splitlines()))[1:]}


V = data()
C = F(1, 5)
D = 99*2500
EPS = F(1, 10**14)


def pair(a, b):
    # One and two expected bills, excluding the price of a second slot.
    x = V[F(a, a+b)]
    y = V[F(b, a+b)]
    return F(2203, 1000)-max(x, y), F(2202, 1000)-x-y


def reconstruct():
    lower, upper, probes = {}, {}, {}
    one = late = F(0)
    for i in range(1, 100):
        a, b = sorted([(18*i, 7*(100-i)), (7*i, 18*(100-i))], key=sum)
        t = F(sum(a), 2500)
        x, y = pair(i, 100-i)
        h, hh = pair(*a)
        l, ll = pair(*b)
        assert h-hh >= l-ll
        buy1, buy2, mix, reverse = [F(1, 50)+t*u+(1-t)*v
                                    for u, v in ((h, l), (hh, ll), (hh, l), (h, ll))]
        late += min(x, y+C, buy1, buy2+C, mix+t*C, reverse+(1-t)*C)
        b1, b2 = min(x, buy1), min(y, buy2)
        one += b1
        pivot = b1-b2
        # Derive optimistic values from line crossings, then verify
        # dominance of each possible action (including reversed assignment).
        high = max(pivot, (b1-mix)/t)
        low = (pivot-t*high)/(1-t)
        assert b1 <= min(x, buy1) and b1-pivot <= min(y, buy2)
        assert b1-t*high <= mix and b1-(1-t)*low <= reverse
        if buy1 < x:
            zh, zl = h-hh, l-ll
        elif high > pivot:
            zh, zl = high, l-ll
            assert zh > x-y and high < h-hh
            probes[high] = t
        else:
            zh = zl = x-y
        for d, u, v, w in [(lower, high, low, sum(a)), (upper, zh, zl, sum(a))]:
            d[u] = d.get(u, 0)+w
            d[v] = d.get(v, 0)+2500-w
    assert sum(lower.values()) == sum(upper.values()) == D
    return one/99, late/99, lower, upper, probes


def direct(n, base, distribution, probes):
    # For each value, use a clean binomial expansion for how many at or
    # above that value fit. All computations here use exact integers.
    weight, divisor = 0, D**n
    previous = [0]*(n+1)
    bill = [base+C*k/n for k in range(n+1)]
    reads = [F(39, 99)]*(n+1)  # all scores 31 through 69 always buy
    for value, count in sorted(distribution.items(), reverse=True):
        weight += count
        mass = [comb(n, j)*weight**j*(D-weight)**(n-j) for j in range(n+1)]
        assert sum(mass) == divisor
        below = included = 0
        for k in range(1, n+1):
            below += mass[k-1]
            included += divisor-below
            take = F(included-previous[k], n*divisor)
            previous[k] = included
            bill[k] -= value*take
            if value in probes:
                reads[k] += take/probes[value]
    return bill, reads


if __name__ == '__main__':
    base, late, lower, upper, probes = reconstruct()
    saved = list(csv.DictReader(Path('refined.csv').read_text().splitlines()))
    assert abs(late-F('1.70906620673787')) < EPS
    deficits, wins = [], []
    for n in range(1, 48):
        rec = saved[n-1]
        assert int(rec['n']) == n
        lb, _ = direct(n, base, lower, {})
        ub, reads = direct(n, base, upper, probes)
        k = int(rec['k'])
        assert all(a <= b for a, b in zip(lb, ub))
        assert abs(F(rec['lower']) - (min(lb)-late)) < EPS
        assert abs(F(rec['upper']) - (ub[k]-late)) < EPS
        assert abs(F(rec['clues']) - reads[k]/50) < EPS
        assert [i for i, v in enumerate(lb) if v <= ub[k]+EPS] == [k]
        if n <= 23:
            deficits.append(min(lb)-late)
        else:
            wins.append(ub[k]-late)
    assert min(deficits) > F(1, 1000)+EPS and max(wins) < F(1, 1000)-EPS
    print(f'Unpriced on-demand bill {float(late):.14f}')
    print(f'All pools, n=1..23, minimum gap bound {float(min(deficits)):.14f}')
    print(f'Feasible pools, n=24..47, maximum gap {float(max(wins)):.14f}')
    print('Checked all 1175 (n, K) pairs, unique pool sizes and feasible clue bills.')
