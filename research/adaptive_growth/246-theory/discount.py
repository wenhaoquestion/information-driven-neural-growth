"""A positive per-reply price at which 15 audits suffice, plus a null price."""
from fractions import Fraction as Q
from math import comb

from score import bernstein

weights = list(map(Q, (".96764", ".99776", ".90714")))+[1]*5+[0]*8


def power(v):
    n = len(v)-1
    return [comb(n, j)*sum(v[i]*comb(j, i)*(-1)**(j-i) for i in range(j+1))
            for j in range(n+1)]


if __name__ == "__main__":
    low = power(weights)
    high = power(weights[::-1])
    high[1] -= Q(".07")
    for i in range(64):
        a, b = Q(i, 256), Q(i+1, 256)
        raw = bernstein(low, a, b)
        assert min(raw) >= Q(".9675") and max(raw) <= Q(".9731")
        assert max(bernstein(high, a, b)) <= 0
    center = Q("7.304")
    gap = Q(".436")
    assert 8*Q(".9675") >= center+gap
    assert 7*Q(".9731")+Q(".8")*Q(".07") <= center-gap
    fee = Q(".01")+15*Q(".00034")
    assert Q("9.1")*Q(".49")*gap/128-fee > Q(".00008")
    assert 6*(Q(".0125")+4*Q(".0032")) < Q(".01")+16*Q(".009327")
    print("15-reply expectation at intact: [0.9675,0.9731]. At changed: [0,0.07u].")
    print("Record 0.01. Gain at 0.00034 per reply. Tie at 0.009327 and above.")
