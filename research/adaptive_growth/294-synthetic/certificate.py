"""A one-slot certificate for the Sum optimum with no two-slot search."""
from fractions import Fraction as F
from itertools import product
from functools import cache

R, C = F(25, 32), F(43, 50)
HALF, WRITE, FEE = F(1, 2), F(1, 256), F(1, 64)
TUPLES = [t for t in product(range(5), repeat=4) if max(t[:2]) == 4]
START = (4, 0, 2, 2)


@cache
def responses(a, b, w, p):
    x, y = F(a*w, 16), F(b*w, 16)
    return [F(5, 32)*((u-p)**2+(v+p-1)**2) + FEE*(i >= 2)
            for i, (u, v) in enumerate(((0, 0), (x, y), (y, x), (x+y, x+y)))]


@cache
def best(t, pair):
    a, b, u, v = t
    x = responses(a, b, u, pair[0])
    y = responses(a, b, v, pair[1])
    return min(x)+min(y), [(i, j) for i in range(4) for j in range(4)
                           if x[i] == min(x) and y[j] == min(y)]


@cache
def free_tuple(pair):
    costs = {t: best(t, pair)[0] for t in TUPLES}
    floor = min(costs.values())
    return floor, [t for t in TUPLES if costs[t] == floor]


def equality_cases(h):
    # With no persistent sign, a final write can choose any tuple. Check
    # both skipping and refitting, including all tied masks and tuples.
    def targets(k):
        return tuple((C if s else 1-C) if keep else HALF for s, keep in zip(h, k))

    first = tuple(R if s else 1-R for s in h)
    cases = [(targets(k), R**sum(k)*(1-R)**(2-sum(k))) for k in product((0, 1), repeat=2)]
    candidates = {}
    for t in TUPLES:
        v = best(t, first)[0] + WRITE*(t != START)
        for pair, w in cases:
            v += w*min(best(t, pair)[0], WRITE+free_tuple(pair)[0])
        candidates[t] = v
    optimum = min(candidates.values())
    ties = [t for t in TUPLES if candidates[t] == optimum]
    print("first positive flags", h, "excess", optimum, "optimal first tuples", ties)
    for t in ties:
        assert t != START
        for i, j in best(t, first)[1]:
            assert 3 not in (i, j)
            assert (i == 2)+(j == 2) == (h[0] != h[1])
        for pair, _ in cases:
            raw, fits = free_tuple(pair)
            fixed = best(t, pair)[0]
            options = ([t] if fixed <= raw+WRITE else []) + (fits if fixed >= raw+WRITE else [])
            for q in options:
                assert (t == q) == (HALF not in pair)
                for i, j in best(q, pair)[1]:
                    assert 3 not in (i, j)
                    assert (i == 2)+(j == 2) == (HALF not in pair and h[0] != h[1])
    return optimum


if __name__ == "__main__":
    # Common conditional mean loss, one slot and search.
    base = F(5, 8)*(R*(1-R)+R*C*(1-C)+(1-R)/4) + F(3, 32) + F(12, 8192)
    assert base == F(12083, 40960)
    values = [equality_cases(h) for h in product((1, 0), repeat=2)]
    mean = sum(values)/4
    assert base+mean == F(1355961, 4194304)
    print("mean excess", mean, "bill", base+mean)

    # No creation at the first pair. At any last pair, even after any
    # other first action, one available write always suffices.
    first_min = min(free_tuple(p)[0] for p in product((R, 1-R), repeat=2))
    skip_min = min(best(START, p)[0] for p in product((R, 1-R), repeat=2))
    final_max = max(free_tuple(p)[0]+WRITE for p in product((C, HALF, 1-C), repeat=2))
    assert max(values) < F(5, 64)
    assert final_max < F(3, 64)
    assert skip_min > WRITE+first_min
    assert mean < F(3, 112)+WRITE+first_min
    assert max(values) < skip_min + F(15, 448)
    print("worst final refit", final_max, "last creation", F(3, 64))
    print("first skip floor", skip_min, "first change floor", first_min+WRITE)
    print("reservation floor", F(3, 112)+WRITE+first_min, "first installation floor",
          skip_min+F(15, 448))
    print("all optimal paths exclude sums, extra evaluations", (1+R*R)/2)
