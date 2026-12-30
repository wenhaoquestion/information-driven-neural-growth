"""Independent checks of the reference costs and the small exclusion."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import gcd

from bound import G, U, grid, groups
from machines import LAW, T
from replay import EPS, ONE, PLAN, outcomes, weights


def reference(allowed, published):
    """Reconstruct by rational odds, without the interpolation grid."""
    scale = 1 << 88

    @lru_cache(None)
    def cost(n, a, b):
        if n == 0:
            return 0
        best = None
        for act in allowed:
            stage = (a+b)**2*16 - 9*((a*a if act != "Z" else 0)
                                      + (b*b if act != "X" else 0))
            paid = scale*stage//(16*(a+b)**2) + (scale*5//32 if act == "B" else 0)
            later = 0
            for l, r in weights(act):
                x, z = a*l, b*r
                d = gcd(x, z)
                later += (x+z)*cost(n-1, x//d, z//d)
            paid += later//(32*(a+b))
            if best is None or paid < best:
                best = paid
        return best

    low = F(cost(64, 1, 1), scale) + (F(1, 2) if "B" in allowed else 0)
    high = low+F(2*T, scale)  # two floors per step
    assert published-EPS < low <= high < published+EPS
    cost.cache_clear()
    print(allowed, "unrestricted", format(low, ".12f"), "verified")


def visits(edges, start, world):
    """All three-state likelihood-event graphs use the order B, X, Z."""
    weights16 = ([8, 7, 1, 14, 2, 8, 8] if world == 0 else [8, 1, 7, 8, 8, 14, 2])
    mass = [0, 0, 0]
    mass[start] = 1
    sums = [0, 0, 0]
    for _ in range(64):
        sums = [16*x+y for x, y in zip(sums, mass)]
        nxt = [0, 0, 0]
        for origin, dst, prob in zip((0, 0, 0, 1, 1, 2, 2), edges, weights16):
            nxt[dst] += mass[origin]*prob
        mass = nxt
    assert sum(sums) == 64*16**63
    return sums


def direct_three():
    # Minimize analytically over arbitrary predictions on the pooled visits.
    # No pruning, no interpolation, no symmetry assumption on edges.
    unit = 2*16**63
    count = 0
    low = F(100)
    for edges in product(range(3), repeat=7):
        for start in range(3):
            left, right = (visits(edges, start, w) for w in (0, 1))
            cost = F(129, 2) + F(5*(left[0]+right[0]), 32*unit)
            for j, (a, b) in enumerate(zip(left, right)):
                if a+b:
                    signal = (a*a if j != 2 else 0) + (b*b if j != 1 else 0)
                    cost -= F(9*signal, 16*unit*(a+b))
            low = min(low, cost)
            count += 1
    assert count == 6561 and low > ONE+EPS
    print(count, "three-state graphs with all actions, minimum", format(low, ".12f"))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    for act in "BXZ":
        assert weights(act) == tuple((2*x, 2*y) for x, y in LAW[act])
        assert len(outcomes(act)) == (8 if act == "B" else 4)
        for w in (0, 1):
            assert sum(row[w]*row[2] for row in groups(True)[act]) == 32
    reference("XZ", ONE)
    reference("BXZ", PLAN)
    rows = grid()
    assert F(rows[-1][G//2], U) + F(1, 2) < PLAN-EPS
    direct_three()
