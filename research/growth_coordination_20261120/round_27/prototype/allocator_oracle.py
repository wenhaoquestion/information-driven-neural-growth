"""Independent optimality certificate on emitted floats and finite-subset stress solver."""
from collections import Counter
from decimal import Decimal,localcontext
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
import math
import numpy as np
from scipy.optimize import minimize,minimize_scalar

Q=F(21,20)
@lru_cache(maxsize=32768)
def log_interval(a):
    """Rational enclosing interval for ln(a), a>=1. Decimal.ln is correctly rounded."""
    assert a>=1
    if a==1:return F(0),F(0)
    h=a-1
    if h<F(1,10**35):return h/a,h
    with localcontext() as ctx:
        ctx.prec=70
        z=Decimal(a.numerator)/Decimal(a.denominator)
        lo=z.next_minus().ln().next_minus();hi=z.next_plus().ln().next_plus()
        return F(lo),F(hi)
E=log_interval(Q);EPS=math.log1p(.05)
def price(p,t):
    with np.errstate(divide='ignore',invalid='ignore'):
        return float(math.fsum(np.where(t==0,0,-t*np.log(p))+np.where(t==1,0,-(1-t)*np.log1p(-p))))
def fl(v):
    try:return float(v)
    except OverflowError:return math.copysign(1.e308,1 if v>0 else -1)
@lru_cache(maxsize=32768)
def row_exact(q,g,t,p):
    q,g,t,p=map(F,(q,g,t,p))
    assert min(q,g)<=p<=max(q,g)
    if g==q:return F(1),F(1),F(0)
    if g<q:a,b,r=q,t,p
    else:a,b,r=1-q,1-t,1-p
    dest=min(a,max(b,g if g<q else 1-g));ratio=a/r;dcap=a/dest
    return ratio,dcap,(r-b)/(1-r)
def upward(v):
    if v<=0:return 0.
    out=fl(v);return math.nextafter(out,math.inf) if F(out)<v else out

def bounds(rows,k,hint=None,tol=1e-10):
    """Feasible dual with box bounds: beta in [0,lambda], sum beta<=K*lambda.
    For any z, beta.z<=lambda*sum(topK(z)). The unassigned slope is supported on the box.
    All arithmetic in the final upper bound is exact rational or an outward log interval.
    """
    rows=Counter(rows);items=[];intercept=F(0)
    for (ratio,cap,w),count in rows.items():
        if not w:continue
        lo,hi=log_interval(ratio);intercept-=count*w*(lo if w>0 else hi)
        if w>0 and cap>1:items.append((cap,w,count))
    if not items:return upward(intercept)
    items.sort(reverse=True,key=lambda r:r[0]);H=k*E[1]
    def ub(lam):
        spare=k*lam;z=intercept+H*lam
        for cap,w,count in items:
            paid=min(spare,count*min(w,lam));spare-=paid
            z+=(w*count-paid)*log_interval(cap)[1]
        return max(F(0),z)
    mmax=max(v[1] for v in items)
    candidates={F(0),sum(w*n for _,w,n in items)/k,mmax}
    if hint is not None and math.isfinite(hint) and hint>=0:candidates.add(F(float(hint)))
    best=None
    for v in candidates:
        val=ub(v);best=val if best is None else min(best,val)
        if fl(best)<=tol:return upward(best)
    # Independently optimize the single nonnegative dual price. Every tested price is feasible.
    d=np.array([fl(log_interval(item[0])[1]) for item in items]);w=np.array([fl(item[1]/mmax) for item in items]);n=np.array([r[2] for r in items])
    def numeric(l):
        avail=np.minimum(w,l)*n;remain=k*l-np.r_[0.,np.cumsum(avail[:-1])]
        paid=np.minimum(np.maximum(remain,0),avail)
        return EPS*k*l+np.dot(d,w*n-paid)
    opt=minimize_scalar(numeric,method='bounded',bounds=(0.,1.),options=dict(xatol=5e-16))
    candidates={F(float(opt.x))*mmax}
    # The dual is piecewise linear. Snap to a nearby exact slope or prefix intersection.
    active=float(opt.x);candidates.update(x[1] for x in items if abs(fl(x[1]/mmax)-active)<1e-6)
    count=0;total=F(0)
    for _,weight,num in items:
        if fl(weight/mmax)>active:count+=num
        else:total+=weight*num
        if count<k:
            value=total/(k-count)
            if abs(fl(value/mmax)-active)<1e-6:candidates.add(value)
    for v in candidates:best=min(best,ub(v))
    return upward(best)
def check(q,g,t,p,k,hint=None,tol=1e-10):
    hz=[row_exact(float(a),float(b),float(c),float(r)) for a,b,c,r in zip(q,g,t,p)]
    order=sorted(range(len(p)),key=lambda i:-hz[i][0]);prod=math.prod((hz[i][0] for i in order[:k]),start=F(1))
    assert prod<=Q**k,('violated binary64 risk product',fl(prod),k)
    upper=bounds(hz,k,hint,tol)
    return upper,order
def both_losses(q,p):
    return np.log1p(-q)-np.log1p(-p),np.log(q)-np.log(p)
def independent_solve(q,g,t,k):
    """Direct SciPy convex program. Each K-subset is a linear constraint; symmetric rows are compressed."""
    grouped=Counter(zip(map(float,q),map(float,g),map(float,t)));keys=list(grouped);cnt=np.array(list(grouped.values()))
    bank,growth,v=map(np.asarray,zip(*keys));up=growth>bank;best=np.clip(v,np.minimum(bank,growth),np.maximum(bank,growth))
    raw=np.where(up,np.log1p(-bank)-np.log1p(-best),np.log(bank)-np.log(best));raw=np.maximum(0.,raw)
    if sum(sorted(np.repeat(raw,cnt),reverse=True)[:k])<=k*EPS:
        sol=best
    else:
        A=np.array([z for z in product(*[range(min(n,k)+1) for n in cnt]) if sum(z)==k])
        def to_p(c):
            out=bank.copy();out[up]=bank[up]+(1-bank[up])*(-np.expm1(-c[up]));out[~up]=bank[~up]*np.exp(-c[~up])
            return np.clip(out,np.nextafter(0.,1.),np.nextafter(1.,0.))
        def fun(c):
            p=to_p(c);return float(np.dot(cnt,-v*np.log(p)-(1-v)*np.log1p(-p)))
        def jac(c):
            p=to_p(c)
            with np.errstate(over='ignore',divide='ignore'):der=np.where(up,(p-v)/p,(v-p)/(1-p))
            return np.clip(der,-1e13,1e13)*cnt
        best_cost=float('inf');solution=None
        for factor in (.7,.97):
            result=minimize(fun,np.minimum(factor*EPS,raw),method='SLSQP',jac=jac,bounds=list(zip(np.zeros(len(raw)),np.minimum(k*EPS,raw))),
                constraints=[dict(type='ineq',fun=lambda c:k*EPS-A@c,jac=lambda c:-A)],options=dict(ftol=3e-13,maxiter=600))
            if np.all(A@result.x<=k*EPS+3e-10) and result.fun<best_cost:best_cost=result.fun;solution=result.x
        if solution is None:raise ArithmeticError('small reference optimization did not converge')
        sol=to_p(solution)
    by=dict(zip(keys,sol));return np.asarray([by[vv] for vv in zip(q,g,t)])
