"""Serving pair and continuation. Only the two rounded values survive."""
from fractions import Fraction as F
from itertools import product

SLOPE = F(15421, 41250)
ALPHA = F('.026155016925')


def install(x, y):
    """x,y are the signed output posterior means. Ties go to nearest."""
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
    signs = [(1 if z > 0 else -1) for z in before]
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


if __name__ == '__main__':
    from inputs import LINES, PLANS
    from menu import LABEL
    low, high, beta = LINES[48]
    assert low <= ALPHA <= high and beta == SLOPE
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
