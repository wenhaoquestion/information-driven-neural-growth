"""No-audit action switch and the exact loss of all audit value."""
from decimal import Decimal as D, getcontext
from fractions import Fraction as F

getcontext().prec = 60
b = 4 - D(40).sqrt()/3
switch = 1-b+(D(20)/3).sqrt()


def g(x):
    return max((4+abs(x))**2, D(248)/9+2*x*x)


def slope(r):
    left, right = max(-4, 1-r), min(4, 3+r)
    return (g(right)-g(left))/(right-left)


assert slope(D(5)/3) > 4*b > slope(D(17)/10)
assert abs(slope(switch)-4*b) < D('1e-55')
s = slope(D(1))
keep = (s-4*b)/(8+2*b-4*b)
assert 0 < keep < 1 and abs(keep-(2-31/(6*D(10).sqrt()))) < D('1e-55')
for x in (D(0), D(4)):
    # Value at each endpoint of the two tangents mixed by the planner.
    one = (4+b)**2 + 2*(4+b)*(x-b)
    add = D(248)/9+2*b*b + 4*b*(x-b)
    cost = (g(x)-keep*one-(1-keep)*add)*9/16
    assert abs(cost-(g(D(0))+s*b-g(b))*9/16) < D('1e-55')
print(f"delta=1/8, keep probability {keep:.10f}, equal regrets {cost:.10f}")
print(f"switch to always buying at delta={switch/8:.10f}")

# At delta=3/8, L alone spans the hull [-2,4]. Reconstruct from service
# means. Nature weights these endpoints so the optimal working x is 7/6.
u = F(7, 6)
qfit = (4+u)/8
costs = []
for x in (-2, 4):
    q = F(4+x, 8)
    oracle = max(36*q*q, 36*(1-q)**2, 36*(q*q+(1-q)**2)-F(5, 2))
    actual = 36*(q*q+(1-q)**2)-F(5, 2)-72*(q-qfit)**2
    costs.append(oracle-actual)
assert costs == [F(369, 32)]*2
assert 36*min(qfit, 1-qfit)**2 > F(5, 2)
assert (4-u)/6 * (-2) + (u+2)/6 * 4 == u
print("delta=3/8, disclosure and no-audit regret", costs[0])
