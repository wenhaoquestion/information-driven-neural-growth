"""Enumerate the public final-round example, including all free masks."""
from fractions import Fraction as F
from itertools import product


def error(t, flip=None):
    a, b, u, v = t
    # Coefficients in sixteenths. Minimize independently over keeping or
    # masking each task. Only a flip can interchange the two coefficients.
    total = 0
    for j, (w, p) in enumerate(((u, 43), (v, 7))):
        x, y = (b, a) if flip == j else (a, b)
        total += min((50*x*z-16*p)**2 + (50*y*z-16*(50-p))**2 for z in (0, w))
    return F(5*total, 32*800**2)


if __name__ == "__main__":
    start = (4, 0, 2, 2)
    fee, change = F(1, 64)+F(1, 112), F(1, 256)
    before = min((error(t) + change*(t != start), t)
                 for t in product(range(5), repeat=4) if max(t[:2]) == 4)
    outside = fee + min(before[0], *(error(start, j)+change for j in (0, 1)))
    consumes = fee + error(start)
    assert before == (F(2717, 32000), (4, 4, 2, 2))
    assert outside == fee + change + error(start, 1) == F(16819, 224000)
    assert consumes == F(18647, 112000)
    print("defer forever", before[0], "install outside", outside, "install consuming", consumes)
