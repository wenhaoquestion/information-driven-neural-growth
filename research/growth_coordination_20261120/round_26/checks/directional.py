"""Verify the exact break-even identity and subset budget by exhaustive binary completions."""
import itertools
import json
import math
from pathlib import Path

E=math.log1p(.05)
A=-math.expm1(-E)


def prices(q,g):
    uniform=q+A*(g-q)
    case=min(max(g, math.exp(-E)*q), q+A*(1-q))
    return uniform,case


def oriented_terms(q,g):
    u,v=prices(q,g)
    l,h=(u,v) if g>=q else (1-u,1-v)
    if u==v:
        return 0.,0.
    signed_intercept=math.log1p(-l)-math.log1p(-h)
    weight=math.log(h/l)+signed_intercept
    assert weight>=-2e-14
    if weight>1e-10:
        assert l-1e-10<=signed_intercept/weight<=h+1e-10
    return weight,signed_intercept


def excess(q,p,y):
    return math.log(q/p) if y else math.log1p(-q)-math.log1p(-p)


def verify():
    pairs=tuple((q,g) for q in (.03,.23,.5,.82,.97) for g in (.01,.15,.5,.75,.99,q))
    err=0.
    for q,g in pairs:
        u,v=prices(q,g)
        w,b=oriented_terms(q,g)
        for y in (0,1):
            expected=w*(y if g>=q else 1-y)-b
            err=max(err,abs(excess(v,u,y)-expected))
            assert max(excess(q,u,y),excess(q,v,y))<=E+2e-14
    assert err<1e-12
    panel=((.1,.8),(.4,.42),(.7,.22),(.95,.5),(.6,.6),(.2,.08))
    K=2
    def worst_for(weight):
        capped=[q+weight*(g-q) for q,g in panel]
        extremes=[max(excess(q,p,0),excess(q,p,1)) for (q,g),p in zip(panel,capped)]
        return sum(sorted(extremes,reverse=True)[:K]),capped
    low,high=0.,1.
    for _ in range(64):
        mid=(low+high)/2
        if worst_for(mid)[0]<=K*E:
            low=mid
        else:
            high=mid
    worst,cap=worst_for(low)
    maximum={m:float('-inf') for m in range(1,len(panel)+1)}
    checks=0
    for outcome in itertools.product((0,1),repeat=len(panel)):
        values=[excess(q,p,y) for (q,g),p,y in zip(panel,cap,outcome)]
        for m in maximum:
            for i in itertools.combinations(range(len(panel)),m):
                v=sum(values[j] for j in i)/m
                maximum[m]=max(maximum[m],v)
                checks+=1
    assert abs(maximum[K]-E)<1e-12 and maximum[1]>E and all(v<=E+1e-13 for m,v in maximum.items() if m>=K)
    return dict(pointwise_pairs=len(pairs),binary_outcomes_tested=len(pairs)*2,identity_max_error=err,
               subset_size=K,protected_budget_per_hour=E,weight=low,subset_outcome_tests=checks,
               max_mean_excess_by_subset_size=maximum)


if __name__=='__main__':
    r=verify()
    print(r)
    Path(__file__).with_name('directional_fixture.json').write_text(json.dumps(r,indent=2)+'\n')
