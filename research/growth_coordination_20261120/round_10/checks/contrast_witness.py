"""Exact four-predicate witnesses for the registered four-column nomination sketch."""
from fractions import Fraction as F
from itertools import combinations, product
from math import exp, isclose, log
from random import Random


PAIRS = tuple(combinations(range(4), 2))
TARGET = (2, 3)
SCALE = F(1, 800)
RNG = Random(910271)  # Registered toy route ID zero, drawn row-major.
SIGNS = [[2 * RNG.getrandbits(1) - 1 for _ in range(4)] for _ in range(4)]


def dot(x, y):
    return sum(a * b for a, b in zip(x, y, strict=True))


def winning_pair(scores, eligible):
    return min(eligible, key=lambda pair: (-abs(scores[pair]), pair))


def logit(p):
    return log(float(p / (1 - p)))


def verify_case(name, nuisance, nuisance_size, fitted_size, last_tested):
    moments = [[F(0)] * 4 for _ in range(4)]
    sketch = [[F(0)] * 4 for _ in range(4)]
    # Signed centered probabilities can be written as a two-term logistic law.
    true_size = fitted_size + nuisance_size
    positive = logit(F(1, 2) + true_size + SCALE)
    negative = logit(F(1, 2) + true_size - SCALE)
    beta_u, beta_v = (positive + negative) / 2, (positive - negative) / 2
    for x, s, t in product(range(3), (-1, 1), (-1, 1)):
        z = (2 * (x >= 1) - 1, 2 * (x >= 2) - 1, s, t)
        assert z[0] * z[1] == 1 - z[0] + z[1]
        probability = (F(1, 4), F(1, 2), F(1, 4))[x] / 4
        u, v = z[nuisance[0]] * z[nuisance[1]], s * t
        p = F(1, 2) + fitted_size * u
        q = F(1, 2) + true_size * u + SCALE * v
        assert isclose(1 / (1 + exp(-beta_u * u - beta_v * v)), float(q), abs_tol=1e-15)
        weight = probability * (q - p)
        for i, j in PAIRS:
            moments[i][j] += weight * z[i] * z[j]
            moments[j][i] = moments[i][j]
        for k, sign_column in enumerate(zip(*SIGNS)):
            projection = dot(z, sign_column)
            for i in range(4):
                sketch[i][k] += weight * (z[i] * projection - SIGNS[i][k])
    exact, decoded = {}, {}
    for i in range(4):
        assert sketch[i] == [dot(moments[i], column) for column in zip(*SIGNS)]
    for i, j in PAIRS:
        exact[i, j] = moments[i][j]
        decoded[i, j] = (dot(sketch[i], SIGNS[j]) + dot(sketch[j], SIGNS[i])) / 8
    eligible = [p for p in PAIRS if p not in {(0, 1), nuisance, last_tested}]
    assert {p: v for p, v in exact.items() if v} == {nuisance: nuisance_size, TARGET: SCALE}
    assert winning_pair(exact, eligible) == TARGET
    assert winning_pair(decoded, eligible) == (0, 3)
    assert abs(decoded[0, 3]) == F(5, 4) * SCALE and exact[0, 3] == 0
    print(name, 'exact/sketch winners:', winning_pair(exact, eligible), winning_pair(decoded, eligible))
    print('  eligible (pair, exact/a, compressed/a):',
          ', '.join(f'{p} {exact[p]/SCALE} {decoded[p]/SCALE}' for p in eligible))


if __name__ == '__main__':
    print('Route-zero signs:', SIGNS)
    verify_case('Nested main effect', (0, 1), -4 * SCALE, F(0), (0, 2))
    verify_case('Already served', (0, 2), 4 * SCALE, F(1, 20), (0, 2))
