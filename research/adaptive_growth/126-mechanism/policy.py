"""Serving pair and continuation. Only the two rounded values survive."""
from fractions import Fraction as F
from itertools import product

SLOPE = F(15421, 41250)
ALPHA = F('.026155016925')


def install(x, y):
    """Prefer the nearest rounding of the posterior means, then lexicographic order."""
    def quant(t):
        size = F(1) if abs(t) > F(2, 3) else F(1, 3)
        return size if t >= 0 else -size

    before = quant(x), quant(y)
    if abs(before[0]) == abs(before[1]):
        return before
    f, b = sorted((abs(F(x)), abs(F(y))))
    d = (b-F(2, 3))*2/3
    a = (F(2, 3)-f)*2/3
    if 2*min(d, a) >= ALPHA+SLOPE*d:
        return before
    # Nearest lost. At zero both signs cost the same for each remaining
    # magnitude, so use the smaller signed value before comparing pairs.
    signs = [1 if z > 0 else -1 for z in (x, y)]
    low, high = [tuple(s*t for s in signs) for t in (F(1, 3), F(1))]
    if d == a:
        return min(low, high)
    return low if d < a else high


def respond(code, score):
    """The old replacement applies only when the new allocation is a pair."""
    assert 1 <= score <= 99
    if abs(code[0]) == abs(code[1]):
        return 'P', code
    distance = min(score, 100-score)
    plan = 'S' if distance <= 15 else 'P' if distance >= 43 else ('PS' if score < 50 else 'SP')
    return plan, tuple(F(1 if x > 0 else -1, 3) for x in code)


def check_ties():
    """Rank all 16 actions by exact cost, then nearest preference, then code."""
    z, k, eps = F(1, 3), F(2, 3), F(1, 10**30)
    levels = (-F(1), -z, z, F(1))
    # Include the two mixed/equal crossings at f=0 and the three-way tie.
    delta = ALPHA / (2-SLOPE) / k
    far = k + (2*k*k-ALPHA) / SLOPE / k
    sizes = (eps, z, k-delta, k-eps, k, k+eps, k+delta, F(17, 25),
             2*k-F(17, 25), F(9, 10), far, F(5))
    grid = [F(0)] + [s*t for s, t in product((-1, 1), sizes)]
    for x, y in product(grid, repeat=2):
        nearest = tuple(min(levels, key=lambda t: ((t-u)**2, abs(t), -t))
                        for u in (x, y))

        def rank(code):
            a, b = code
            first = ((a-x)**2 + (b-y)**2) / 2
            cost = 2*first
            if abs(a) != abs(b):
                converted = ((z*a/abs(a)-x)**2 + (z*b/abs(b)-y)**2) / 2
                cost += ALPHA + SLOPE*(converted-first)
            return cost, code != nearest, code

        expected = min(product(levels, repeat=2), key=rank)
        actual = install(x, y)
        assert actual == expected, (x, y, actual, expected)
    print(f'Exact 16-code ranking matched on {len(grid)**2} boundary cases.')


if __name__ == '__main__':
    from inputs import LINES, PLANS
    from menu import LABEL
    low, high, beta = LINES[48]
    assert low <= ALPHA <= high and beta == SLOPE
    check_ties()
    z = F(1, 3)
    for raw, expected in [((68, 30), (z, z)), ((90, 62), (1, 1)), ((90, 30), (1, z))]:
        for m, n, swap in product((-1, 1), (-1, 1), (True, False)):
            def orient(values):
                x, y = values[0]*m, values[1]*n
                return (y, x) if swap else (x, y)
            assert install(*(F(x, 100) for x in orient(raw))) == orient(expected)
    for code in product((-1, -z, z, 1), repeat=2):
        mixed = abs(code[0]) != abs(code[1])
        for i in range(1, 100):
            answer, edit = respond(code, i)
            assert answer == LABEL[PLANS[48 if mixed else 0][i-1]]
            assert abs(edit[0]) == abs(edit[1])
            assert all(a*b > 0 for a, b in zip(code, edit))
    print('Three encoder regions and all 16 codes at 99 second scores checked.')
