"""Rank and score counterexamples on deterministic synthetic original marginal issues."""
from fractions import Fraction
from math import exp, fsum, log, log1p, sqrt
from pathlib import Path
import sys

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'prototype'))
from transform import issue as native_issue

EPS=log1p(.05)
A=1/21


def shift(q,d):
    return q/(q+(1-q)*exp(-d)) if d else q


def issue(q,g):
    """Independent binary64 formula, using a feasible lower bisection endpoint."""
    k=max(1,len(q)//10)
    s=tuple((z-b)/(1-b) if z>=b else (b-z)/b for b,z in zip(q,g))
    sh=sorted(s,reverse=True)[:k]
    cost=lambda u:fsum(-log1p(-u*x) for x in sh)
    uh=min(1.,A/sh[0]) if sh[0] else 1.
    lo,hi=0.,1.
    if cost(hi)<=k*EPS:
        lo=1.
    else:
        for _ in range(80):
            mid=(lo+hi)/2
            if mid==lo or mid==hi:
                break
            if cost(mid)<=k*EPS:
                lo=mid
            else:
                hi=mid
        assert cost(lo)<=k*EPS and cost(hi)>k*EPS
    def mix(b,z,u):
        return b if b==z or u==0 else z if u==1 else b+u*(z-b)
    paths={key:tuple(mix(b,z,u) for b,z in zip(q,g)) for key,u in
           (('uniform',A),('hourly',uh),('subset',lo))}
    paths['casewise']=tuple(z if b==z else min(max(z,(1-A)*b),b+A*(1-b)) for b,z in zip(q,g))
    actual=native_issue(q,g)
    names={'uniform':'uniform','hourly':'common_hour','subset':'common_subset','casewise':'casewise'}
    for name,nm in names.items():
        emitted=tuple(map(float,actual[nm].a_probabilities))
        assert max(abs(a-b) for a,b in zip(paths[name],emitted))<4e-16
        paths[name]=emitted
    assert abs(actual['common_hour'].common_weight-uh)<2e-15
    assert abs(actual['common_subset'].common_weight-lo)<2e-15
    return paths,(uh,lo),s


def picked(p):
    return tuple(sorted(sorted(range(len(p)),key=lambda i:(-p[i],i))[:max(1,len(p)//10)]))


def loss(p,y,indices=None):
    ids=range(len(y)) if indices is None else indices
    return fsum(-log(p[i]) if y[i] else -log1p(-p[i]) for i in ids)


def risk(p,r,ids):
    return fsum(-r[i]*log(p[i])-(1-r[i])*log1p(-p[i]) for i in ids)


def alternatives():
    q=[.5]*20
    g=[shift(.5,1.5),shift(.5,.25)]+q[2:]
    p,(uh,us),s=issue(q,g)
    # Two nonzero prices give a quadratic that can be solved without a numerical root.
    c=1-(1-A)**2
    root=2*c/(s[0]+s[1]+sqrt((s[0]+s[1])**2-4*s[0]*s[1]*c))
    assert abs(root-us)<1e-15
    assert p['subset'][0]>p['casewise'][0] and p['subset'][1]<p['casewise'][1]
    print('two moving hours; common hourly/subset weights',uh,us)
    print('forecasts',{k:v[:2] for k,v in p.items()})
    for y,r,expected_sign in [([1,0],[.9,.1],1),([0,1],[.1,.9],-1)]:
        yy=y+[0]*18;truth=r+[.5]*18
        diff=[loss(p[m],yy)-loss(p['subset'],yy) for m in ('hourly','casewise')]
        mean=[risk(p[m],truth,range(2))-risk(p['subset'],truth,range(2)) for m in ('hourly','casewise')]
        assert all(expected_sign*z>0 for z in diff+mean)
        print('labels',y,'other-minus-subset realized',diff,'expected',mean)
    # Every nonneutral issuance has strictly worse expected Bernoulli loss under a correct bank.
    for v in p.values():
        assert risk(v,q,range(2))>risk(q,q,range(2))
        assert risk(v,g,range(2))<risk(q,g,range(2))
    # Comparing endpoint forecasts on equal groups makes symmetry and lack of hit change explicit.
    assert all(picked(v)==picked(q) for v in p.values())


def ordering():
    q=[.9,.525,.5]+[.1]*17
    g=[q[0],shift(q[1],-.5),shift(q[2],.5)]+q[3:]
    p,(uh,us),_=issue(q,g)
    u=(q[1]-q[2])/((g[2]-q[2])-(g[1]-q[1]))
    assert A<u<uh<=us
    assert picked(p['uniform'])==picked(q)==(0,1)
    assert picked(p['hourly'])==picked(p['subset'])==picked(p['casewise'])==(0,2)
    print('strict scheduling crossing',u,'weights',A,uh,us,'allocations',{k:picked(v) for k,v in p.items()})
    # Exact binary fractions produce a literal tie at one half; index 1 has priority over index 2.
    x=[.9,.625,.375]+[.1]*17;z=[.9,.375,.625]+[.1]*17
    def at(w):
        return [b+w*(c-b) for b,c in zip(x,z)]
    assert at(.5)[1]==at(.5)[2] and picked(at(.5))==(0,1)
    assert picked(at(.51))==(0,2)
    flat,_,_=issue(q,q)
    assert all(tuple(q)==v for v in flat.values())


def subset_crossing():
    q=[.9,.535,.5]+[.1]*17
    g=[.9,.535,shift(.5,1.5),shift(.1,.25)]+[.1]*16
    p,(uh,us),_=issue(q,g)
    threshold=(q[1]-q[2])/(g[2]-q[2])
    assert uh<threshold<us
    assert picked(p['subset'])==(0,2)
    assert all(picked(p[v])==(0,1) for v in ('uniform','casewise','hourly'))
    print('subset-only rank change',uh,threshold,us)


def calibrated_hit_regret():
    for gap in (.049,.04999,.05001):
        q=[.9,.5+gap,.5]+[.1]*17
        g=[q[0],shift(q[1],-1.5),shift(q[2],1.5)]+q[3:]
        out,_,_=issue(q,g)
        base=set(picked(q))
        for name in ('casewise','uniform','hourly'):
            selected=set(picked(out[name]))
            d=len(selected-base)
            regret=fsum(q[i] for i in base)-fsum(q[i] for i in selected)
            assert -1e-14<=regret<=.05*d+1e-14
            if name=='casewise':
                assert d==int(gap<.05)
    q=[.9]*9+[.65,.5]+[.1]*89
    g=q.copy()
    g[10]=shift(.5,1.5)
    out,_,_=issue(q,g)
    assert set(picked(out['subset']))-set(picked(q))=={10}
    assert set(picked(q))-set(picked(out['subset']))=={9}
    assert all(picked(out[m])==picked(q) for m in ('uniform','casewise','hourly'))
    print('subset one-swap calibrated regret',q[9]-q[10],'emitted on promoted hour',out['subset'][10])


def changed_portfolios(delta):
    q=[1-delta]*2+[1-1.01*delta]*2+[.1]*16
    g=[*q[:2],*(shift(b,1.5) for b in q[2:4]),*q[4:]]
    p,weights,_=issue(q,g)
    bank=picked(q)
    assert bank==(0,1)
    seq=[1,1,0,0]+[0]*16
    report={}
    for name,v in p.items():
        top=picked(v)
        assert top==(2,3)
        old=sum(seq[i] for i in bank)
        assert sum(seq[i] for i in top)-old==-2
        worst_same=loss(v,seq,top)-loss(q,seq,top)
        assert worst_same<=2*EPS+1e-13
        across=loss(v,seq,top)-loss(q,seq,bank)
        report[name]=(worst_same,across)
        for y,answer in (([1,1,1,1]+[0]*16,0),([0,0,1,1]+[0]*16,2)):
            assert sum(y[t] for t in top)-sum(y[t] for t in bank)==answer
    return report


def ties_and_gap():
    # Exact registered uniform weight. Earlier synthetic tie key is row 1.
    q=[.9,63/128,65/128]+[.1]*17
    g=[.9,21/32,11/32]+[.1]*17
    assert picked(q)==(0,2)
    p,_,_=issue(q,g)
    assert p['uniform'][1]==p['uniform'][2]==.5 and picked(p['uniform'])==(0,1)
    inv=Fraction(20,21)
    for q_hi,relation in [(Fraction(54,100),-1),(Fraction(55,100),0),(Fraction(56,100),1)]:
        lowest_inside=inv*q_hi
        highest_outside=(1-inv)+inv*Fraction(1,2)
        assert (lowest_inside>highest_outside)-(lowest_inside<highest_outside)==relation


def score_hits_opposite():
    q=[.9999]*2+[1-.000101]*2+[.1]*16
    g=[*q[:2],*(shift(b,1.5) for b in q[2:])]
    out,_,_=issue(q,g)
    for y,hit_delta in (([1,1,0,0]+[1]*16,-2),([0,0,1,1]+[0]*16,2)):
        gains={}
        for name,v in out.items():
            assert sum(y[i] for i in picked(v))-sum(y[i] for i in picked(q))==hit_delta
            gains[name]=loss(q,y)-loss(v,y)
            assert gains[name]*hit_delta<0
        print('all-hours bank-minus-protected loss and hit change',gains,hit_delta)


def auxiliary_joint():
    q=[.5]*20
    g=[shift(.5,1.5)]+q[1:]
    original=[[.1,.1,.4,.4] for _ in q]
    for obj in native_issue(q,g,joint=original).values():
        p=float(obj.a_probabilities[0])
        joint=tuple(map(float,obj.probabilities[0]))
        assert p>.5 and joint[1]+joint[2]<original[0][1]+original[0][2]
        for state,(v,old) in enumerate(zip(joint,original[0])):
            scalar=p/.5 if state%2 else (1-p)/.5
            assert abs(v/old-scalar)<1e-15


if __name__=='__main__':
    alternatives()
    ordering()
    subset_crossing()
    calibrated_hit_regret()
    ties_and_gap()
    auxiliary_joint()
    score_hits_opposite()
    for delta in (1e-2,1e-4,1e-6):
        print('distinct selected portfolios',delta,changed_portfolios(delta))
