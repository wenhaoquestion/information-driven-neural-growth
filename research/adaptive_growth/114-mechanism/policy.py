"""An executable bit and continuation lookup. Inputs are posterior means.
Every first pair pays, even on equal magnitudes. Exact law in the paper.
"""
from fractions import Fraction as F
from itertools import product

# A fixed rational approximation inside the verified contrast interval.
CONTRAST = F('0.00919946555')
D, A = F(6873, 13750), F(16807, 24750)


def install(x, y):
    def quant(t):
        z = F(1) if abs(t) > F(2, 3) else F(1, 3)
        return z if t >= 0 else -z

    pair = quant(x), quant(y)
    if abs(pair[0]) == abs(pair[1]):
        return pair, 0
    f, b = sorted((abs(F(x)), abs(F(y))))
    d = (b-F(2, 3))*2/3
    a = (F(2, 3)-f)*2/3
    return pair, int(CONTRAST+D*d > A*a)


def plan(pair, bit, score):
    """Return second count(s), and old replacement if a new pair is chosen.
    Two letters mean ask. Read the first after +, second after -.
    A new single uses the sign favored by the updated prior (+ on ties).
    """
    assert 1 <= score <= 99 and bit in (0, 1)
    if abs(pair[0]) == abs(pair[1]):
        return 'P', pair
    m = F(1) if bit else F(1, 3)
    converted = tuple(m if x > 0 else -m for x in pair)
    lo, hi = (10, 19) if bit else (13, 32)
    distance = min(score, 100-score)
    code = 'S' if distance <= lo else ('P' if distance > hi else ('PS' if score < 50 else 'SP'))
    return code, converted


if __name__ == '__main__':
    from menu import certify, LABEL
    plans = certify()[1]
    for b, f, bit in [(F('0.7'), F('0.625'), 1), (F('0.7'), F('0.62'), 0), (F('0.7'), F('0.2'), 0)]:
        for left, right, swap in product((1, -1), (1, -1), (True, False)):
            x, y = left*b, right*f
            code, flag = install(y, x) if swap else install(x, y)
            assert flag == bit
            for score in range(1, 100):
                choice, edited = plan(code, flag, score)
                assert LABEL[plans[20 if bit else 36][score-1]] == choice
                assert all(a*c > 0 and abs(c) == (1 if bit else F(1, 3)) for a, c in zip(code, edited))
    for x, y in product((1, -1, F(1, 3), -F(1, 3)), repeat=2):
        if abs(x) == abs(y):
            assert install(x, y) == ((x, y), 0)
            assert plan((x, y), 0, 50) == ('P', (x, y))
    print('Checked both bit values in all orientations, 99 second scores and equal magnitudes.')
