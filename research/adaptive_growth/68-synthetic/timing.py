"""Supplementary accounting on the two sealed advance-order schedules."""
from collections import defaultdict
from fractions import Fraction as F

from plan import LIVE, U, verify
from replay import EPS, SCALE, UNIT, experiments, fmt


def immediate(data, table, kind):
    """Integrate omitted conditional-mean energy only on paid requests."""
    mass = {(0, 0): (UNIT, UNIT)}
    total = visits = 0
    for layer in table:
        following = defaultdict(lambda: [0, 0])
        for (i, j), (a, b) in mass.items():
            index = data[3][(i, j) if a >= b else (-i, -j)]
            action = layer[index]  # in the orientation of the more likely source
            if action == 8 or action & 3:
                assert (kind == "Live" and action == 8) or (kind == "Commit" and action == 3)
                total += (9*min(a, b)**2*SCALE)//(32*UNIT*(a+b))
                visits += 1
            if a < b and action != 8:
                action ^= 4
            for u, v, l, r in experiments(action)[1]:
                following[i+u, j+v][0] += a*l//32
                following[i+u, j+v][1] += b*r//32
        mass = following
        assert sum(x+y for x, y in mass.values()) == 2*UNIT
    assert F(visits, SCALE) < EPS
    return F(total, SCALE)


if __name__ == "__main__":
    data, values, policies, _ = verify()
    commit, live = ("Commit", LIVE), ("Live", LIVE)
    lower = immediate(data, policies[commit], "Commit")
    upper = immediate(data, policies[live], "Live")
    gap = F(values[commit]-values[live], U)
    assert lower+2*EPS < gap < upper-2*EPS
    print("Commit immediate gain", fmt(lower))
    print("Optimized timing gap", fmt(gap))
    print("Live immediate gain", fmt(upper))
    print("Additional gain from replanning", fmt(gap-lower))
