"""Top-K risk-constrained Bernoulli allocation with exact emitted-risk and global gap checks."""
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal, localcontext
from fractions import Fraction as F
import math
from pathlib import Path
import sys

import numpy as np

SOURCE=Path(__file__).resolve().parents[2]/'round_26'/'prototype'
if str(SOURCE) not in sys.path:sys.path.insert(0,str(SOURCE))
import transform as prior

EPSILON=prior.EPSILON
BASE_GAP=1e-9
ROW_GAP=1e-10
ONE=F(1)
ZERO=F(0)


@dataclass(frozen=True,slots=True)
class Result:
    mode:str
    a_probabilities:np.ndarray
    probabilities:np.ndarray|None
    excess_zero:np.ndarray
    excess_one:np.ndarray
    worst_cost:np.ndarray
    worst_order:np.ndarray
    k:int
    top_k_cost:float
    max_cost:float
    objective:float
    path:str
    gap_bound:float|None
    certificate:dict
    work:dict
    menu_choice:str|None


def _k(n,k):
    if k is None:return max(1,n//10)
    if isinstance(k,(bool,np.bool_)) or not isinstance(k,(int,np.integer)) or not 1<=k<=max(1,n):
        raise ValueError('K must lie inside the nonempty panel; empty panels use one')
    return int(k)


def _freq(x):
    return Counter(map(tuple,zip(*[map(float,v) for v in x])))


def _cost(p,theta):
    return math.fsum(-theta*np.log(p)-(1.-theta)*np.log1p(-p))


def _lu(r,precision=42):
    """Exact rational upper bound on log(r), including a short near-one bound."""
    delta=r-1
    if abs(delta)<F(1,10**10):return delta
    with localcontext() as c:
        c.prec=precision
        x=c.next_plus(c.divide(Decimal(r.numerator),Decimal(r.denominator)))
        return F(c.next_plus(c.ln(x)))


def _up(x):
    y=float(x)
    return math.nextafter(y,math.inf) if F(y)<x else y


def _down(x):
    y=float(x)
    return math.nextafter(y,-math.inf) if F(y)>x else y


def _log_intervals(r,prec):
    with localcontext() as c:
        c.prec=prec
        v=c.divide(Decimal(r.numerator),Decimal(r.denominator))
        return F(c.next_minus(c.ln(c.next_minus(v)))),F(c.next_plus(c.ln(c.next_plus(v))))


def _difference(x,y,t,w):
    """Sign of F(x)-F(y). Intervals combine exact dyadic weights and log-ratio bounds."""
    if np.array_equal(x,y):return 0,0.,0.
    groups=_freq((x,y,t))
    terms=Counter()
    for (xx,yy,tt),n in groups.items():
        if xx==yy:continue
        a,b,v=F(xx),F(yy),F(tt)
        for ratio,wt in ((b/a,v),((1-b)/(1-a),1-v)):
            if wt==0 or ratio==1:continue
            if ratio<1:ratio=1/ratio;wt=-wt
            terms[ratio]+=n*wt
    terms={r:z for r,z in terms.items() if z}
    w['objective_difference_groups']+=len(terms)
    if not terms:return 0,0.,0.
    for prec in (35,70,140,280):
        lo=hi=ZERO
        for ratio,wt in terms.items():
            a,b=_log_intervals(ratio,prec)
            u,v=wt*a,wt*b
            lo+=min(u,v);hi+=max(u,v)
        w['objective_log_enclosures']+=len(terms)
        if lo>0 or hi<0:
            return (1 if lo>0 else -1),_down(lo),_up(hi)
    # A nontrivial exact product identity can survive interval refinement.
    # Reduce bases by their gcd without expanding enormous dyadic exponents.
    parts=Counter()
    for rat,wt in terms.items():
        parts[rat.numerator]+=wt;parts[rat.denominator]-=wt
    while True:
        atoms=[k for k,z in parts.items() if k>1 and z]
        pair=None
        for i,a in enumerate(atoms):
            for b in atoms[:i]:
                d=math.gcd(a,b)
                if d!=1:pair=(a,b,d);break
            if pair:break
        if not pair:break
        a,b,d=pair;az,bz=parts.pop(a),parts.pop(b)
        parts[a//d]+=az;parts[b//d]+=bz;parts[d]+=az+bz
    if not any(z for a,z in parts.items() if a>1):return 0,0.,0.
    prec=560
    while True:
        lo=hi=ZERO
        for rat,wt in terms.items():
            a,b=_log_intervals(rat,prec);u,v=wt*a,wt*b;lo+=min(u,v);hi+=max(u,v)
        w['objective_log_enclosures']+=len(terms)
        if lo>0 or hi<0:return (1 if lo>0 else -1),_down(lo),_up(hi)
        prec*=2


def _menu(q,g,joint,k,w):
    if k!=max(1,len(q)//10):raise ValueError('menu uses the registered R26 K')
    a=prior.issue_arm('casewise',q,g,joint=joint)
    b=prior.issue_arm('common_subset',q,g,joint=joint)
    for label,r in [('casewise',a),('common_subset',b)]:
        w.update({label+'_'+key:int(val) for key,val in r.work.items()})
    sign,lo,hi=_difference(a.a_probabilities,b.a_probabilities,g,w)
    return (a if sign<=0 else b),lo,hi


def menu(q,g,*,joint=None,k=None):
    q,g,j=prior._input(q,g,joint);k=_k(len(q),k);work=Counter()
    chosen,lo,hi=_menu(q,g,j,k,work)
    obj=_cost(chosen.a_probabilities,g)
    cert=dict(primal=obj,lower_bound=None,gap_bound=None,roundoff_allowance=None,repair_objective_cost=0.,repair_steps=0,
              budget=k*EPSILON,budget_slack=k*EPSILON-chosen.top_k_cost,dual_lambda=None,iterations=0,
              casewise_minus_subset_lower=lo,casewise_minus_subset_upper=hi,choice=chosen.mode)
    work['intended_rows']=len(q);work['post_issue_state_bytes']=0;work['returned_array_bytes']=sum(
        a.nbytes for a in (chosen.a_probabilities,chosen.probabilities,chosen.excess_zero,chosen.excess_one,chosen.worst_cost,chosen.worst_order) if a is not None)
    return Result('menu',chosen.a_probabilities,chosen.probabilities,chosen.excess_zero,chosen.excess_one,chosen.worst_cost,
                  chosen.worst_order,k,chosen.top_k_cost,chosen.max_cost,obj,'menu',None,cert,dict(work),chosen.mode)


def _risk(q,p,k,w):
    groups={};s=[]
    for a,b in zip(map(float,q),map(float,p)):
        key=(a,b)
        if key not in groups:groups[key]=prior._severity(F(a),F(b)) if a!=b else ZERO
        s.append(groups[key])
    order=prior._sort(s)
    top=Counter(s[i] for i in order[:k])
    num,den=prior._pay(top,1.,w)
    w['exact_risk_rows']+=len(q)
    return num>=den,order


def _at_cost(q,g,r,cap,endpoint):
    up=g>q
    fav=np.where(up,q,1.-q);adv=np.where(up,1.-q,q)
    moved=fav+adv*(-np.expm1(-r))
    opposite=adv*np.exp(-r)
    p=np.where(up,np.where(moved<=.5,moved,1.-opposite),np.where(opposite<=.5,opposite,1.-moved))
    p=np.clip(p,np.minimum(q,endpoint),np.maximum(q,endpoint))
    p=np.where(r>=cap,endpoint,p)
    return np.where(r<=0,q,p)


def _arrays(q,g,t):
    up=g>q
    end=np.clip(t,np.minimum(q,g),np.maximum(q,g))
    z0,z1=prior._signed(q,end)
    cap=np.maximum(z0,z1)
    f=np.where(up,q,1-q);a=np.where(up,1-q,q)
    val=np.where(up,t,1-t);bad=np.where(up,1-t,t)
    return end,cap,f,a,val,bad


def _equal(q,g,end,k,w):
    # Use exact R26 per-row projection, including its inward rounding.
    r=prior.issue_arm('casewise',q,end)
    w.update({'equal_'+key:int(v) for key,v in r.work.items()})
    return r.a_probabilities.copy()


def _equal_kkt(q,g,end,t,k,w):
    free=ZERO;maximum=ZERO;boundary=[];active=0
    for (qq,gg,ee,tt),n in _freq((q,g,end,t)).items():
        if qq==ee:continue
        b,tar,v=F(qq),F(ee),F(tt)
        if gg>qq:adverse=1-b;endpoint_adverse=1-tar;favored_truth=v
        else:adverse=b;endpoint_adverse=tar;favored_truth=1-v
        cap_adverse=adverse*F(20,21)
        if endpoint_adverse>cap_adverse:continue
        active+=n
        h=max(ZERO,favored_truth/(1-cap_adverse)-1)
        if endpoint_adverse<cap_adverse:
            free+=n*h;maximum=max(maximum,h)
        else:boundary.append((h,n))
    lam=max(maximum,free/k)
    available=free+sum(n*min(h,lam) for h,n in boundary)
    w['exact_equal_kkt_checks']+=1
    return active>=k and available>=k*lam,float(lam)


def _general(cap,f,a,val,bad,k,w):
    budget=k*EPSILON
    # On the potentially active region h(c)=(v-favored_mass)/favored_mass.
    def weights(at):
        prob=f+a*(-math.expm1(-at))
        with np.errstate(over='ignore',divide='ignore'):
            h=np.maximum(0.,(val-prob)/prob)
        return np.minimum(h,np.finfo(float).max)
    def c_lam(lam):
        if lam==0:return cap
        # Difference evaluated before division to preserve small positive gains.
        with np.errstate(over='ignore',divide='ignore',invalid='ignore'):
            div=np.maximum((val-f)-lam*f,0.)/(bad+lam)
            return np.minimum(cap,np.log1p(div))
    def price(tau):
        active=cap>tau
        h=weights(tau)[active]
        h=h[h>0]
        if len(h)<=k:lam=0.
        else:
            # Remove fully priced large slopes until the remaining slopes fill
            # exactly K shared subgradient slots. Normalization avoids overflow.
            scale=float(np.max(h));z=np.sort(h/scale);tail=np.cumsum(z)
            lam=float(np.min(tail[len(z)-np.arange(k)-1]/np.arange(k,0,-1)))*scale
        c=np.minimum(cap,np.maximum(tau,c_lam(lam)))
        work=float(np.sum(np.partition(c,len(c)-k)[-k:]))
        return work,lam,c
    low,high=0.,EPSILON
    for _ in range(55):
        t=(low+high)/2
        if t==low or t==high:break
        cost,lam,c=price(t);w['threshold_steps']+=1
        if cost<=budget:low=t
        else:high=t
    # A capacity breakpoint (or tau=0) can admit a range of dual lambdas.
    # Solve the scalar residual budget at the selected threshold.
    tau=low
    if np.any((cap>=low)&(cap<=high)):tau=float(np.min(cap[(cap>=low)&(cap<=high)]))
    tau=min(EPSILON,max(0.,tau))
    spare=max(0.,budget-k*tau)
    if spare<=8*np.finfo(float).eps*budget:
        _,lam,c=price(tau)
        lam=max(lam,float(np.max(weights(tau)[cap>tau],initial=0.)))
        return np.minimum(cap,tau),tau,lam
    def excess(lam):
        return float(np.maximum(c_lam(lam)-tau,0.).sum())
    _,lam,_=price(tau)
    base=max(1.,lam)
    while excess(base)>spare:
        w['dual_expansions']+=1
        if base>=np.finfo(float).max/2:
            base=np.finfo(float).max;break
        base*=2
    left,right=0.,base
    # Start from the analytic stationarity candidate when it prices the correct budget.
    if lam>0:
        if excess(lam)>spare:left=lam
        else:right=lam
    for _ in range(65):
        v=left+(right-left)/2
        if v==left or v==right:break
        w['dual_steps']+=1
        if excess(v)>spare:left=v
        else:right=v
    return np.minimum(cap,np.maximum(tau,c_lam(right))),tau,right


def _dual(q,g,p,t,tau,lam,k):
    z0,z1=prior._signed(q,p);c=np.maximum(z0,z1)
    up=g>q;fav=np.where(up,p,1-p)
    delta=np.where(up,t-p,p-t)
    with np.errstate(over='ignore',divide='ignore'):
        h=np.maximum(0.,delta/fav)
    h=np.minimum(h,np.finfo(float).max)
    tol=2e-13*max(1.,tau)
    z=np.where(q==g,0.,np.where(c<tau-tol,0.,np.where(c>tau+tol,lam,np.minimum(lam,h))))
    # A tied row at its structural upper bound may absorb less than its
    # marginal benefit. Allocate exactly the remaining top-K multiplier mass.
    c0,c1=prior._signed(q,g)
    bounded=(abs(c-tau)<=tol)&(np.maximum(c0,c1)-c<=tol)
    excess=max(0.,math.fsum(z)-k*lam)
    for i in np.flatnonzero(bounded):
        if excess<=0:break
        cut=min(z[i],excess);z[i]-=cut;excess-=cut
    return z


def _bound(q,g,p,t,z,k,w):
    """Convex supporting plane to F+sum z_i*c_i and dual of the top-K norm."""
    D=_freq((q,g,p,t,z));zs=ZERO;mx=ZERO;term=ZERO;box=ZERO
    for (qq,gg,pp,tt,zz),count in D.items():
        if qq==gg:continue
        b,e,y,v,u=map(F,(qq,gg,pp,tt,zz))
        if gg>qq:
            ratio=(1-y)/(1-b)
            grad=(y-v+u*y)/(y*(1-y))
        else:
            ratio=y/b
            grad=(y-v-u*(1-y))/(y*(1-y))
        l,h=min(b,e),max(b,e)
        box+=count*max(grad*(y-l),grad*(y-h))
        if u:
            zs+=count*u;mx=max(mx,u)
            term+=count*u*_lu(F(21,20)*ratio)
    lam=max(mx,zs/k)
    gap=box+term+(k*lam-zs)*_lu(F(21,20))
    w['certificate_rational_groups']+=len(D)
    # Any interior binary64 Bernoulli forecast has loss at most 745 nats
    # per row; this universal bound also covers uninformative endpoint tangents.
    return _up(min(F(745*len(q)),max(ZERO,gap))),_up(lam)


def _certify(q,g,p,t,tau,lam,k,w):
    z=_dual(q,g,p,t,tau,lam,k)
    gap,lcert=_bound(q,g,p,t,z,k,w)
    if gap<=BASE_GAP+len(q)*ROW_GAP:return gap,lcert
    # When all rows above the threshold hit their own upper bounds, the
    # budget equation has a multiplier plateau. Recover an alternative dual
    # directly from the marginal benefits on the tied, unconstrained rows.
    c0,c1=prior._signed(q,p);cost=np.maximum(c0,c1)
    d0,d1=prior._signed(q,g);limit=np.maximum(d0,d1)
    fav=np.where(g>q,p,1-p)
    with np.errstate(over='ignore'):
        h=np.minimum(np.finfo(float).max,np.maximum(0.,np.where(g>q,t-p,p-t)/fav))
    for tau2 in (tau,float(np.partition(cost,len(cost)-k)[-k]),EPSILON):
        band=2e-13*max(1.,tau2)
        free=(abs(cost-tau2)<=band)&(limit-cost>band)
        larger=cost>tau2+band
        slots=max(1,k-int(larger.sum()))
        candidate=max(float(np.max(h[free],initial=0)),float(np.sum(h[free]/slots)))
        if not math.isfinite(candidate):continue
        zg=_dual(q,g,p,t,tau2,candidate,k)
        alternative,ll=_bound(q,g,p,t,zg,k,w)
        w['alternate_dual_certificates']+=1
        if alternative<gap:gap,lcert=alternative,ll
        if gap<=BASE_GAP+len(q)*ROW_GAP:break
    return gap,lcert


def _primal_interval(p,t,w):
    # Enclose the true objective itself independently of the NumPy report.
    lo=hi=ZERO
    for (pp,tt),n in _freq((p,t)).items():
        a,b=F(pp),F(tt)
        for r,v in ((a,b),(1-a,1-b)):
            if v:
                l,h=_log_intervals(r,32);lo-=n*v*h;hi-=n*v*l
                w['primal_log_enclosures']+=1
    return _down(lo),_up(hi)


def _repair(q,p,k,w):
    ok,order=_risk(q,p,k,w)
    if ok:return p,order,0
    before=p.copy();steps=0
    for _ in range(3):
        p=np.nextafter(p,q);steps+=1
        ok,order=_risk(q,p,k,w)
        if ok:return p,order,steps
    # Scale the entire candidate toward its original bank when adverse endpoint
    # rounding needs more than a few adjacent representable steps.
    low,high=0.,1.;best=q.copy()
    for _ in range(60):
        mid=(low+high)/2
        if mid==low or mid==high:break
        cand=np.array([float(F(float(a))+F(mid)*(F(float(b))-F(float(a)))) for a,b in zip(q,before)])
        ok,ordc=_risk(q,cand,k,w);steps+=1
        if ok:low=mid;best=cand
        else:high=mid
    ok,order=_risk(q,best,k,w);assert ok
    return best,order,steps


def _solve(mode,q,g,t,joint,force_general,k):
    work=Counter(intended_rows=len(q)); n=len(q)
    end,cap,f,a,val,bad=_arrays(q,g,t)
    endpoint_ok,order=_risk(q,end,k,work)
    equal=None; repaired=0;repair_change=0.;fallback=None;mc=None;lam=tau=0.;proved=None
    if endpoint_ok:
        p=end.copy();path='neutral' if np.array_equal(q,g) else 'unconstrained';gap=0.
    else:
        equal=_equal(q,g,end,k,work)
        if force_general:
            easy=False
        else:
            proved,lam=_equal_kkt(q,g,end,t,k,work)
            easy=proved
        if easy:
            p=equal;tau=EPSILON;path='equal_cap'
            gap,_=_certify(q,g,p,t,tau,lam,k,work)
            easy=gap<=BASE_GAP+n*ROW_GAP
        if not easy:
            path='general';costs,tau,lam=_general(cap,f,a,val,bad,k,work)
            guessed=_at_cost(q,g,costs,cap,end)
            p,order,repaired=_repair(q,guessed,k,work)
            if repaired:
                _,cl,ch=_difference(p,guessed,t,work); repair_change=max(0.,ch)
            if k==max(1,n//10):
                bench,_,_=_menu(q,g,None,k,work)
                mc=bench.mode
                sign,_,_=_difference(p,bench.a_probabilities,t,work)
                if sign>0:
                    p=bench.a_probabilities.copy();fallback='menu_cost'
            else:
                sign,_,_=_difference(p,equal,t,work)
                if sign>0:p=equal;fallback='casewise_cost'
        ok,order=_risk(q,p,k,work)
        if not ok:raise ArithmeticError('emitted policy fails exact top-K product')
        gap,lam_cert=_certify(q,g,p,t,tau,lam,k,work)
        lam=lam_cert
    price0,price1=prior._signed(q,p);worst=np.maximum(price0,price1)
    top=math.fsum(float(worst[i]) for i in order[:k]);obj=_cost(p,t)
    low,high=_primal_interval(p,t,work)
    allowance=max(abs(obj-low),abs(obj-high))
    lower=_down(F(low)-F(gap))
    ok=gap<=BASE_GAP+n*ROW_GAP
    cert=dict(primal=obj,primal_lower=low,primal_upper=high,lower_bound=lower,gap_bound=gap,
              gap_target=BASE_GAP+n*ROW_GAP,tolerance_met=ok,roundoff_allowance=allowance,
              repair_objective_cost=repair_change,repair_steps=repaired,budget=k*EPSILON,budget_slack=k*EPSILON-top,
              dual_lambda=lam,equal_cap_kkt=proved,threshold=tau,iterations=work['threshold_steps']+work['dual_steps'],menu_choice=mc,
              fallback_reason=fallback if ok else ('attained_bound_above_target' if not fallback else fallback+'+attained_bound_above_target'))
    j=prior._joint(joint,q,p)
    for arr in (p,price0,price1,worst,order):prior._ro(arr)
    work['repair_steps']=repaired;work['issued_joint_rows']=n if j is not None else 0;work['post_issue_state_bytes']=0
    work['returned_array_bytes']=sum(a.nbytes for a in (p,j,price0,price1,worst,order) if a is not None)
    return Result(mode,p,j,price0,price1,worst,order,k,top,float(np.max(worst,initial=0.)),obj,path,gap,cert,dict(work),mc)


def allocate(q,g,*,joint=None,force_general=False,k=None):
    q,g,j=prior._input(q,g,joint)
    return _solve('allocator',q,g,g,j,bool(force_general),_k(len(q),k))


def oracle(q,g,truth,*,joint=None,force_general=False,k=None):
    q,g,j=prior._input(q,g,joint);t=np.asarray(truth,float)
    if t.shape!=q.shape or not np.all((t>=0)&(t<=1)):raise ValueError('expected one finite Bernoulli generating rate per row')
    return _solve('oracle',q,g,t,j,bool(force_general),_k(len(q),k))


def issue(q,g,*,joint=None):
    return dict(menu=menu(q,g,joint=joint),allocator=allocate(q,g,joint=joint))
