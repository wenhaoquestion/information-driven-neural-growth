"""Independent mask enumeration and line test for the fallback."""
import itertools
from fractions import Fraction
from math import erf, exp, pi, sqrt
import numpy as np
from tolerance import Curves, OLD, ORD, PAD, CORE, PART, WEIGHTS, endpoints, points

c = Curves(OLD/'knots.txt',False)
knots = c.r
x,k = endpoints(knots)
records = np.loadtxt('fallback.csv',delimiter=',',skiprows=1,dtype=int)
# Enumerate unordered quadruples of masks and retain the cheapest side
# cost at each deletion count, before imposing any required deletion.
side = np.full((13,len(knots)),np.inf)
for t in itertools.combinations_with_replacement(range(16),4):
    j = sum(m.bit_count() for m in t)-4
    if j>=0:
        side[j] = np.minimum(side[j],c.sides[:,t].sum(axis=1))

single = np.repeat(c.single,ORD,axis=1)
order = np.argsort(single,axis=1)
prices = np.take_along_axis(single,order,axis=1)
cum = np.c_[np.zeros(len(knots)),np.cumsum(prices,axis=1)]
least = c.base+np.min(side.T+cum[:,:13],axis=1)
assert max(abs(least-c.all))<1e-13
w = .72*knots+.28*(1-knots)
clue = (.02+w*np.interp(.72*knots/w,knots,least)
        +(1-w)*np.interp(.28*knots/(1-w),knots,least))
ref = np.array([x*r[k,0]+(1-x)*r[k,1]+PAD for r in c.pair])
base = np.array([ref[0]+f*(ref[1]-ref[0]) for f in WEIGHTS])
for j in CORE:
    m = int(sum(ORD[:j]))
    # Substitute a specific point for the most expensive of the cheapest
    # deletions if necessary.
    loss = np.maximum(0,single[:,m,None]-prices[:,:12])
    cost = c.base+np.min(side.T[:,1:]+cum[:,1:13]+loss,axis=1)
    gap = np.interp(x,knots,np.minimum(cost,clue))-base
    for i,size,margin,_ in records:
        if size==14 and j not in PART:
            continue
        active = (200*x>=i-1e-9)&(200*x<=i+100+1e-9)
        assert gap[:,active].min(1).max()>=margin*1e-6
print('All 3876 unordered mask quadruples and forced margins checked')

# New encoder, independently generate conditional moments and choose
# Euclidean nearest predictions from the retained sets.
edge = [j/16 for j in range(128)]+[np.inf]
p = np.diff([erf(v/sqrt(3)) for v in edge])
q = np.diff([erf(v) for v in edge])
u = np.diff([-2*exp(-v*v/3)/sqrt(3*pi) for v in edge])
P,R = np.outer(p,q),np.outer(u,q)
low = np.interp(x,knots,np.minimum(least,clue))
for group in (PART,CORE):
    action = np.array(points(group))/5
    def line(t):
        mass = t*P+(1-t)*P.T
        A = t*R+(1-t)*R.T
        B = t*R-(1-t)*R.T
        value = np.full_like(mass,np.inf)
        for a,b in action:
            cost = (mass*(a*a+b*b)/2-a*A-b*B)
            better = value>cost
            value[better] = cost[better]
        # Reuse the fitted line from the main calculation to check
        # both components against an independent risk minimization.
        return value.sum()
    from tolerance import fallback
    X,Y = np.array(list(fallback(group,knots))).T
    residual = knots*X+(1-knots)*Y-np.array([line(t) for t in knots])
    assert max(abs(residual))<1e-12
    damage = np.maximum(0,x*X[k]+(1-x)*Y[k]+2e-7-low)
    for i,size,_,cap in records:
        if len(action)!=size:
            continue
        # Feasibility of any majorant at the printed height, without a slope grid.
        use = (x>=i/200-1e-10)&(x<=.5+i/200+1e-10)
        delta = x[use]-i/100
        d = damage[use]-cap*1e-6
        a,b = delta<-1e-11,delta>1e-11
        assert np.all(d[~(a|b)]<=0)
        assert max(d[b]/delta[b])<=min(d[a]/delta[a])
s = 99+2*int(records[:,3].sum())-int(records[0,3])
assert s==169761 and Fraction('0.019163699')>Fraction('0.0000111757')*s/99
print('Both fallback grids, affine slope intervals and small-error sign checked')
