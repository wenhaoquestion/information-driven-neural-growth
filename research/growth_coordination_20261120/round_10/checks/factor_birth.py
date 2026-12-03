"""Designed five-sign cube checks. No fitted policies or data files are used."""
from fractions import Fraction as F
from itertools import combinations, product
from math import isclose, sqrt


J, ANCHOR = 5, 0
C = F(1, 2)  # 1/sqrt(J-1)
PAIRS = list(combinations(range(J), 2))
CUBE = list(product((-1, 1), repeat=J))
V = (C, 0, 0, 0, 0)


def interaction(v, z):
    return sum(v[i]*v[j]*z[i]*z[j] for i, j in PAIRS)


def gradient(v, z):
    projection = sum(vi*zi for vi, zi in zip(v, z))
    return tuple(zi*projection-vi for vi, zi in zip(v, z))


def check_births():
    count = 0
    for v in product((-1, 0, 1), repeat=J):
        vanishes = all(interaction(v, z) == 0 for z in CUBE)
        assert vanishes == (sum(x != 0 for x in v) <= 1)
        count += vanishes
    for z in CUBE:
        assert interaction(V, z) == 0 and gradient((0,)*J, z) == (0,)*J
        g = gradient(V, z)
        assert g[ANCHOR] == 0 and sum(val*val for val in g) == 1
        for feature in range(1, J):
            assert g[feature] == C*z[ANCHOR]*z[feature]
    return count


def check_plain_step():
    rate, residual = F(1, 5), F(1, 2)
    d = rate*residual
    for x in CUBE:
        g = gradient(V, x)
        updated = tuple(v+d*h for v,h in zip(V,g))
        for j,k in PAIRS:
            expected = (d if j == ANCHOR else d*d)*C*C*x[j]*x[k]
            assert updated[j]*updated[k] == expected
        for query in CUBE:
            matches = [u*v for u,v in zip(x,query)]
            rest = sum(matches[1:])
            linear = d*C*C*matches[ANCHOR]*rest
            quadratic = d*d*C*C*(rest*rest-(J-1))/2
            assert interaction(updated, query) == linear+quadratic
        assert interaction(updated, x) == d + d*d*(J-2)/2
    return d*C*C, d*d*C*C, d+d*d*(J-2)/2


def check_target(target):
    m, rate = F(1, 4), F(1, 5)  # q = 1/2 + m x_i x_j, p = 1/2
    expected_grad = [F(0)]*J
    expected_edge = F(0)
    i,j = target
    for x in CUBE:
        q = F(1, 2) + m*x[i]*x[j]
        g = gradient(V, x)
        for y, probability in ((0,1-q),(1,q)):
            weight = probability/len(CUBE)
            r = y-F(1, 2)
            updated = tuple(v+rate*r*h for v,h in zip(V,g))
            for k in range(J):
                expected_grad[k] += weight*r*g[k]
            expected_edge += weight*updated[i]*updated[j]
    expected = tuple(C*m if ANCHOR in target and k in target and k!=ANCHOR else 0 for k in range(J))
    assert tuple(expected_grad) == expected
    assert expected_edge == (rate*C*C*m if ANCHOR in target else 0)
    return tuple(expected_grad), expected_edge


def check_regularized_step():
    rate, ridge = .1, .0001
    c = float(C)
    for x in CUBE:
        for r in (-.5,.5):
            raw = [r*float(g)-ridge*float(v) for g,v in zip(gradient(V,x),V)]
            assert all(abs(value) < 2 for value in raw)
            updated = [float(v)+rate*g/sqrt(1+g*g) for v,g in zip(V,raw)]
            anchor = c-rate*ridge*c/sqrt(1+(ridge*c)**2)
            step = rate*r*c/sqrt(1+(r*c)**2)
            for i,j in PAIRS:
                coefficient = (anchor*step if i==ANCHOR else step*step)*x[i]*x[j]
                assert isclose(updated[i]*updated[j], coefficient, abs_tol=1e-15)


if __name__ == '__main__':
    print('Zero-function seeds among 243 signed/zero vectors:', check_births())
    print('Plain step, absolute star edge, nonstar edge, same-row logit change:', check_plain_step())
    for edge in [(0, 1), (1, 2)]:
        print('Target', edge, 'population gradient and expected target coefficient:', check_target(edge))
    check_regularized_step()
    print('First regularized coordinate-AdaGrad step agrees on all 32 inputs and both outcomes.')
