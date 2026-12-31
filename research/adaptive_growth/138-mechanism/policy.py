"""Serving rules for the three frozen arms. Input means use both labels."""
from fractions import Fraction as F
from itertools import product

GRID = (-F(1), -F(1,3), F(1,3), F(1))


def nearest(u):
    return min(GRID, key=lambda z: (abs(z-F(u)), abs(z), -z))


def fit(route, x, y):
    """After committing the route, supply the two output posterior means."""
    if route == 'P':
        return nearest(x), nearest(y)
    assert route in ('+', '-')
    sign = 1 if route == '+' else -1
    z = nearest((F(x)+sign*F(y))/2)
    return z, sign*z


def first(i):
    assert 1 <= i <= 99
    return 'PP' if 19 <= i <= 81 else 'P'


def second(mode, code, i):
    """Two letters mean ask. Read the positive branch first, negative second."""
    assert mode in ('Single','Share','Late') and 1 <= i <= 99
    assert len(code) == 2 and all(z in GRID for z in code)
    if mode != 'Late':
        return 'SS' if 31 <= i <= 69 else 'S'
    if 26 <= i <= 36:
        return 'PS'
    if 64 <= i <= 74:
        return 'SP'
    return 'SS' if 37 <= i <= 63 else 'S'


def commit(plan, i, reply=None):
    """P on the second task buys the fourth slot. No old code is ever changed."""
    assert 1 <= i <= 99
    if len(plan) == 1:
        assert reply is None
        action, left, right = plan, 1, 1
    else:
        assert reply in ('+', '-')
        if reply == '+':
            action, left, right = plan[0], 72, 28
        else:
            action, left, right = plan[1], 28, 72
    if action == 'P':
        return 'P'
    assert action == 'S'
    return '+' if i*left >= (100-i)*right else '-'


if __name__ == '__main__':
    z, k, tiny = F(1,3), F(2,3), F(1,10**30)
    for v, w in product((-1,-k-tiny,-k,-k+tiny,-tiny,0,tiny,k-tiny,k,k+tiny,1),repeat=2):
        # First encoding tie order matches the ordinary rounded pair.
        def rank(code):
            a,b = code
            return ((a-v)**2+(b-w)**2, abs(a),-a,abs(b),-b)
        assert fit('P',v,w)==min(product(GRID,repeat=2),key=rank)
    assert fit('P',-F(17,25),0)==(-1,z)
    assert fit('P',-k,k)==(-z,z)
    assert fit('-',k,k)==(z,-z)
    assert fit('+',k,k)==(z,z)
    assert commit('S',50)==commit('SS',28,'+')=='+'
    for code in product(GRID,repeat=2):
        assert commit(second('Late',code,28),28,'+')=='P'
        assert commit(second('Late',code,28),28,'-')=='-'
        assert commit(second('Late',code,72),72,'-')=='P'
        assert commit(second('Late',code,50),50,'+')=='+'
        assert commit(second('Share',code,28),28)=='-'
    print('121 posterior pairs, both midpoint conventions, sign ties and all 16 codes passed.')
