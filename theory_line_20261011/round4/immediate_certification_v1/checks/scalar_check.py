"""Small stdlib scalar illustrations; no target/model/array/data imports."""
import math
import json
import time
from fractions import Fraction as F

start = time.perf_counter()

def lse(v):
    m = max(v)
    return m + math.log(sum(math.exp(x-m) for x in v))

def ce(z, y):
    return lse(z)-z[y]

def rational_interval(t):
    return t, t+t*t/2

ts = [F(-1,2), F(1,2), F(3,5), F(0)]
intervals = [rational_interval(t) for t in ts]
assert intervals[0][1] < intervals[1][0]
assert not (intervals[1][1] < intervals[2][0] or intervals[2][1] < intervals[1][0])
assert intervals[3] == (F(0), F(0))
examples=[]
for t,(lo,hi) in zip(ts, intervals):
    x=float(t)
    delta=x+math.log((2*math.cosh(x)+4)/6)
    assert float(lo)-1e-14 <= delta <= float(hi)+1e-14
    examples.append({'t':str(t),'lower':str(lo),'upper':str(hi),'nominal_delta':delta})
assert examples[1]['nominal_delta'] < examples[2]['nominal_delta']
mean_delta=(examples[0]['nominal_delta']+examples[1]['nominal_delta'])/2
assert 0 < mean_delta < .125

zs=[(0.,)*6,(1.5,-1.5,0.,0.,0.,0.),(2.,1.,-1.,.5,-2.,0.)]
vs=[(1.,-1.,0.,0.,0.,0.),(.4,-.1,-.3,.2,-.2,0.),(2.,2.,2.,2.,2.,2.)]
acts=[-.5,0.,.6]
worst_identity=worst_violation=worst_factorization=0.
cases=0
for z in zs:
    logp=[x-lse(z) for x in z]
    prob=[math.exp(x) for x in logp]
    for v in vs:
        centered=[x-sum(v)/6 for x in v]
        for a in acts:
            u=[a*x for x in centered]
            radius=max(u)-min(u)
            for y in range(6):
                direct=ce([x-t for x,t in zip(z,u)],y)-ce(z,y)
                exact_formula=u[y]+lse([lp-t for lp,t in zip(logp,u)])
                lower=u[y]-sum(pc*t for pc,t in zip(prob,u))
                upper=lower+radius*radius/8
                tightened=min(upper,u[y]-min(u))
                factorized=a*(v[y]-sum(pc*vc for pc,vc in zip(prob,v)))
                worst_identity=max(worst_identity,abs(exact_formula-direct))
                worst_violation=max(worst_violation,lower-direct,direct-upper,direct-tightened)
                worst_factorization=max(worst_factorization,abs(lower-factorized))
                cases+=1
assert worst_identity < 1e-12
assert worst_violation < 1e-12
assert worst_factorization < 1e-12
print(json.dumps({'status':'PASS','scope':'nominal stdlib scalar sanity only, not outward float certification',
                  'examples':examples,'two_row_signed_cancel_mean_delta':mean_delta,
                  'two_row_valid_basic_interval':[0.,.125],
                  'grid_cases':cases,'max_identity_residual':worst_identity,
                  'max_bound_excess':worst_violation,'max_raw_centered_L_residual':worst_factorization,
                  'elapsed_seconds':time.perf_counter()-start},indent=2))
