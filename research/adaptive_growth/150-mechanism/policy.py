"""Exact post-calibration choices at supplied posterior means and continuation costs."""
from fractions import Fraction as Q
from itertools import product
from functools import lru_cache

M = (Q(1,5),Q(3,5),Q(1))
GRID = tuple(sorted(s*x for s,x in product((-1,1),M)))
WIRE = Q(1,1000)


@lru_cache(None)
def nearest(x, grid=GRID):
    return min(grid, key=lambda z:(abs(z-x),abs(z),-z))


def loss(x,y,pair):
    a,b = pair
    return ((a-x)**2+(b-y)**2)/2


def first(x,y,g):
    """g gives three second-task premia for repeating a magnitude."""
    x,y = Q(x),Q(y)
    ordinary = nearest(x),nearest(y)
    def key(pair):
        a,b = map(abs,pair)
        extra = g[M.index(a)] if a==b else 0
        return 2*loss(x,y,pair)+extra, pair!=ordinary, pair
    return min(product(GRID,repeat=2),key=key)


def fit(old,x,y,price=None,grid=GRID):
    """Return (conditional objective up to a constant, route, serving pair).
    None disables purchase. Insertion order resolves ties before the pair.
    """
    x,y = Q(x),Q(y)
    ordinary = nearest(x,grid),nearest(y,grid)
    def offers():
        for sign in (1,-1):
            z = nearest((x+sign*y)/2,grid)
            yield ('single',sign),(z,sign*z),WIRE
        for dest,src,sign in product(range(2),range(2),(1,-1)):
            value = list(ordinary)
            value[dest] = sign*old[src]
            yield ('copy',dest,src,sign),tuple(value),WIRE
        if price is not None:
            yield ('buy',),ordinary,Q(price)
    return min(((loss(x,y,pair)+fee,route,pair) for route,pair,fee in offers()),
               key=lambda row:row[0])


def tent(old,x,y):
    """Missing-pair surcharge for three slots, with no wire fee included."""
    if abs(old[0])!=abs(old[1]):
        return Q(0)
    f,b = sorted((abs(Q(x)),abs(Q(y))))
    l,h = Q(2,5),Q(4,5)
    d = [(b-h,h-f,f-l), (b-h,l-f), (b-l,h-b,l-f)]
    return l*max(0,min(d[M.index(abs(old[0]))]))


def exit_cost(x,y):
    """Two-visit distortion to reach two distinct magnitudes."""
    f,b = sorted((abs(Q(x)),abs(Q(y))))
    l,h = Q(2,5),Q(4,5)
    return h*max(0,l-b,min(h-b,f-l),f-h)
