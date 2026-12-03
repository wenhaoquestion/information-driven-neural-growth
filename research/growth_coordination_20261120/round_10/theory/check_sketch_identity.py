"""Small direct checks for exact decoding, independent signs, and feedback bias."""

from itertools import combinations, product
from math import cosh, exp, fsum, isclose, prod
from random import Random


def dot(a, b):
    return fsum(x*y for x, y in zip(a, b))


def sketch(matrix, signs):
    columns = list(zip(*signs))
    return [[dot(row, column) for column in columns] for row in matrix]


def decoded(state, signs, i, j):
    return (dot(state[i], signs[j]) + dot(state[j], signs[i])) / (2*len(signs[i]))


def pathwise_check():
    rng = Random(11371)
    width, columns = 5, 4
    signs = [[rng.choice((-1, 1)) for _ in range(columns)] for _ in range(width)]
    dots = [[dot(s, t)/columns for t in signs] for s in signs]
    state = [[0.0]*columns for _ in signs]
    ref = [[0.0]*width for _ in signs]
    rho = 1-2**(-1/256)
    largest = 0.0
    for t in range(93):
        z = [rng.choice((-1, 1)) for _ in signs]
        # Exercise the algebra with forecasts that depend on the previous sketch.
        parent = 1/(1+exp(-z[0]*decoded(state, signs, 2, 4) - (t % 3)/5))
        residual = rng.getrandbits(1)-parent
        projection = [dot(z, column) for column in zip(*signs)]
        for i in range(width):
            for k in range(columns):
                change = residual*(z[i]*projection[k]-signs[i][k])
                state[i][k] = (1-rho)*state[i][k] + rho*change
            for j in range(width):
                if i != j:
                    ref[i][j] = (1-rho)*ref[i][j] + rho*residual*z[i]*z[j]
        exact_state = sketch(ref, signs)
        for i, j in combinations(range(width), 2):
            other = [k for k in range(width) if k not in (i, j)]
            terms = [ref[i][k]*dots[k][j] for k in other] + [ref[j][k]*dots[k][i] for k in other]
            error = decoded(state, signs, i, j)-ref[i][j]
            assert abs(error) <= fsum(abs(v) for v in terms)/2 + 1e-14
            largest = max(largest, abs(error-fsum(terms)/2))
        largest = max(largest, max(abs(a-b) for row, tgt in zip(state, exact_state)
                                   for a, b in zip(row, tgt)))
    assert largest < 1e-14
    return largest


def variance_check():
    matrix = [[value/16 for value in row] for row in (
        (0, 1, 2, -1), (1, 0, -1, 2), (2, -1, 0, .5), (-1, 2, .5, 0))]
    columns = 2
    errors = []
    for entries in product((-1, 1), repeat=4*columns):
        signs = [entries[i*columns:(i+1)*columns] for i in range(4)]
        errors.append(decoded(sketch(matrix, signs), signs, 0, 1)-matrix[0][1])
    a, b = matrix[0][2:], matrix[1][2:]
    predicted_var = (dot(a, a) + dot(b, b))/(4*columns)
    assert abs(fsum(errors)/len(errors)) < 1e-14
    assert isclose(fsum(e*e for e in errors)/len(errors), predicted_var)
    for theta in (.5, 5, 13):
        moment = sum(prod(cosh(theta*(u+s*v)/(2*columns)) for u, v in zip(a, b))
                     for s in (-1, 1))/2
        assert isclose(fsum(exp(theta*e) for e in errors)/len(errors), moment**columns)
    return predicted_var


def feedback_check():
    # Only row 2 vs row 3 affects these three candidates. Fix row 2 to +1
    # columnwise by symmetry, then enumerate all independent row-3 signs.
    available = [(0, 1), (0, 2), (3, 4)]
    pilot = [[0.0]*5 for _ in range(5)]
    u, v, a = 1/8, 1/32, 1/4
    for (i, j), value in zip(available, (u, v, u)):
        pilot[i][j] = pilot[j][i] = value
    leakages = []
    for row3 in product((-1, 1), repeat=4):
        signs = [(1,)*4, (1,)*4, row3, (1,)*4, (1,)*4]
        pilot_sketch = sketch(pilot, signs)
        winner = max(available, key=lambda ij: abs(decoded(pilot_sketch, signs, *ij)))
        assert (winner == (0, 1)) == (sum(row3) >= 0)
        # Enumerate fresh population moments for the forecast after this choice.
        fresh = [[0.0]*5 for _ in range(5)]
        for z in product((-1, 1), repeat=5):
            truth = .5 + a*z[0]*z[1]
            parent = truth if winner == (0, 1) else .5
            for i, j in combinations(range(5), 2):
                fresh[i][j] += (truth-parent)*z[i]*z[j]/32
                fresh[j][i] = fresh[i][j]
        assert fresh[0][2] == 0
        leakages.append(decoded(sketch(fresh, signs), signs, 0, 2))
    bias = fsum(leakages)/len(leakages)
    assert bias == -3*a/32
    return bias


if __name__ == "__main__":
    print(f"Maximum rolling identity error: {pathwise_check():.3g}")
    print(f"Variance over 256 independent sign matrices: {variance_check():.12f}")
    print(f"Mean decoded feedback score for a zero moment: {feedback_check():.10f}")
