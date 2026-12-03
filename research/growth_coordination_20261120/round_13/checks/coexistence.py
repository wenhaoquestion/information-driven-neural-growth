"""Boundary checks for the registered two-slot loss attribution."""
from itertools import product
from math import exp, isclose, log1p


def loss(h, y):
    signed = h if not y else -h
    return max(signed, 0.) + log1p(exp(-abs(signed)))


def contributions(h, a, b, r, y):
    c = a if b == 0 else b
    return loss(h+a+b,y) - loss(h+c,y), loss(h+c,y) - loss(h+r,y)


if __name__ == "__main__":
    count = 0
    offsets = (-1., -.5, 0., .5, 1.)
    for h,a,b,r,y in product((-4.,-1.05,-.25,.25,1.05,4.), offsets, offsets, offsets, (0,1)):
        both, other = contributions(h,a,b,r,y)
        assert isclose(both+other, loss(h+a+b,y)-loss(h+r,y), abs_tol=1e-14)
        if a == 0 or b == 0:
            assert both == 0.
        curves = [loss(h+a+b,k)-loss(h+a,k)-loss(h+b,k)+loss(h,k) for k in (0,1)]
        assert abs(curves[0]-curves[1]) < 1e-14
        assert curves[0]*a*b >= -1e-14 and abs(curves[0]) <= abs(a*b)/4 + 1e-14
        count += 1
    print(f"Verified {count} configurations including empty anchors, deletions and reversals.")
