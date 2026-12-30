"""Supplemental experiment. Report a sharp simulation boundary."""
from fractions import Fraction as F
from itertools import product
from math import prod

from risk import experiment

L, H = F(5, 8), F(7, 8)


def savings(mode, weight):
    gains = {}
    for seq in product(range(3), repeat=2):
        def prob(p):
            def one(k):
                return p*(7, 1, 8)[k] + (1-p)*(1, 7, 8)[k]
            if mode == "fresh":
                return prod(map(one, seq))/256
            return (p*prod((7, 1, 8)[k] for k in seq)
                    + (1-p)*prod((1, 7, 8)[k] for k in seq))/256
        key = "".join("+-0"[k] for k in seq)
        gains[key] = prob(L) - weight*prob(H)
    buy = {key: gain for key, gain in gains.items() if gain > 0}
    total = sum(buy.values(), F(0))
    if weight == F(3, 2):
        # Missing the same histories in both designs preserves their difference.
        assert len(gains) == 9 and all(gain != 0 for gain in gains.values())
        assert buy == {"--": F(17, 512) if mode == "one" else F(191, 8192),
                       "-0": F(5, 256), "0-": F(5, 256)}
        assert total == (F(37, 512) if mode == "one" else F(511, 8192))
    return total


def boundary(n):
    den, cells = experiment("fresh", n)
    need = L*den
    high = 0
    for a, b in sorted(cells, key=lambda ab: F(ab[1], ab[0]), reverse=True):
        if need <= a:
            return (high+need*b/a)/den, F(b, a), need/a
        need -= a
        high += b
    raise AssertionError("unreachable")


def verify(n, value, cut, frac):
    # Propagate both vote laws, without multinomial formula or sorting.
    table = {(0, 0): (1, 1)}
    for _ in range(n):
        next_table = {}
        for (j, k), (a, b) in table.items():
            for pos, l, h in (((j+1, k), 19, 25), ((j, k+1), 13, 7), ((j, k), 32, 32)):
                x, y = next_table.get(pos, (0, 0))
                next_table[pos] = (x+l*a, y+h*b)
        table = next_table
    low = high = dual = 0
    for a, b in table.values():
        prob = frac if b == cut*a else int(b > cut*a)
        low += prob*a
        high += prob*b
        dual += max(0, b-cut*a)
    assert low == L*64**n and high == value*64**n
    assert value == cut*L + dual/64**n
    if value >= H:
        w = (H-L)/(value-L)
        assert 0 <= w <= 1 and w*value+(1-w)*L == H
        print("mix with optimal test at probability", w)


if __name__ == "__main__":
    for ratio in (F(1), F(3, 2)):
        d = savings("one", ratio) - savings("fresh", ratio)
        print("weight", ratio, "one minus fresh", d)
        assert (d < 0 if ratio == 1 else d > 0)
    for size in range(65):
        best, price, split = boundary(size)
        print(size, "max H", best, "cutoff", price, "split", split)
        verify(size, best, price, split)
        if best >= H:
            break
    else:
        print("No simulation through 64.")
