"""Exact rational feasibility and issue oracle for the four frozen protection rules."""
from fractions import Fraction as F
from itertools import combinations, product
from decimal import Decimal, localcontext
import hashlib
import json
import math
from pathlib import Path
import struct
import numpy as np
HERE=Path(__file__).resolve().parent
RATIO=F(20,21);ALLOWANCE=1-RATIO;MODES=('uniform','casewise','common_hour','common_subset')
def frac(x):return F.from_float(float(x))
def bits(x):return struct.unpack('>Q',struct.pack('>d',x))[0]
def unbits(x):return struct.unpack('>d',struct.pack('>Q',x))[0]
def severity(q,g):
    return (g-q)/(1-q) if g>q else (q-g)/q
def label_ratios(q,p):return ((1-q)/(1-p),q/p)
def log_fraction(v):
    delta=v-1
    if abs(delta)<F(1,4):return math.log1p(float(delta))
    with localcontext() as ctx:
        ctx.prec=68
        return float((Decimal(v.numerator)/Decimal(v.denominator)).ln())
def ranked(values):return sorted(range(len(values)),key=lambda i:(-values[i],i))
def kept_product(severities,u):
    return math.prod((1-u*s for s in severities),start=F(1))
def feasible(severities,u):
    return kept_product(severities,u)>=RATIO**len(severities)
def maximal(severities):
    if feasible(severities,F(1)):return 1.,1.
    low,high=bits(0.),bits(1.)
    while low+1<high:
        half=(low+high)//2
        if feasible(severities,frac(unbits(half))):low=half
        else:high=half
    return unbits(low),unbits(high)
def projection(q,g):
    if g==q:return float(q)
    target=min(max(g,RATIO*q),1-RATIO*(1-q));p=float(target)
    if max(label_ratios(q,frac(p)))>1/RATIO:p=math.nextafter(p,float(q))
    return p
def corrected(q,g,u):
    return float(q+u*(g-q)) if u not in (0,1) and q!=g else float(g if u==1 else q)
def plan(qs,gs,mode,known_bracket=None):
    q=list(map(frac,qs));g=list(map(frac,gs));s=[severity(a,b) for a,b in zip(q,g)]
    order=ranked(s);n=len(q);k=max(1,n//10);m=min(k,n)
    if mode in ('common_hour','common_subset'):
        active=[s[i] for i in order[:1 if mode=='common_hour' else m]]
        lo,hi=maximal(active) if known_bracket is None else known_bracket
        assert 0<=lo<=hi<=1 and feasible(active,frac(lo))
        if lo<1:assert hi==math.nextafter(lo,1.) and not feasible(active,frac(hi))
        else:assert hi==1.
        us=[frac(lo)]*n;slack=log_fraction(kept_product(active,frac(lo))/RATIO**(1 if mode=='common_hour' else k))
    elif mode=='uniform':us=[ALLOWANCE]*n;lo=hi=slack=None
    else:us=[min(F(1),ALLOWANCE/v) if v else F(1) for v in s];lo=hi=slack=None
    if mode=='casewise':p=[projection(a,b) for a,b in zip(q,g)]
    else:
        p=[corrected(a,b,v) for a,b,v in zip(q,g,us)];protected=[max(label_ratios(a,frac(b))) for a,b in zip(q,p)]
        if mode in ('common_hour','uniform'):
            p=[math.nextafter(c,float(a)) if h>1/RATIO else c for a,c,h in zip(q,p,protected)]
        elif math.prod((protected[i] for i in ranked(protected)[:m]),start=F(1))>1/RATIO**m:
            for i,(a,b,u) in enumerate(zip(q,g,us)):
                real=a+u*(b-a)
                if (frac(p[i])-real)*(b-a)>0:p[i]=math.nextafter(p[i],float(a))
    ratios=[label_ratios(a,frac(b)) for a,b in zip(q,p)];worst=[max(r) for r in ratios];wi=ranked(worst)
    true_impact=[float((frac(c)-a)/(b-a)) if b!=a else 0. for a,b,c in zip(q,g,p)]
    return dict(p=p,k=k,weights=list(map(float,us)),effective=true_impact,severity=list(map(float,s)),lower=lo,upper=hi,
        common=(float(ALLOWANCE) if mode=='uniform' else lo),binding=lo is not None and lo<1.,residual=slack,so=order,wo=wi,
        zero=[log_fraction(v[0]) for v in ratios],one=[log_fraction(v[1]) for v in ratios],worst=[log_fraction(v) for v in worst],
        top=log_fraction(math.prod((worst[i] for i in wi[:m]),start=F(1))),maximum=log_fraction(max(worst,default=F(1))))
def lift(q,p,j):
    result=np.asarray(j,float).copy()
    for i,(a,b) in enumerate(zip(q,p)):
        if a==b:continue
        for state in range(4):
            pair=(1,3) if state&1 else (0,2);mass=b if state&1 else 1-b
            result[i,state]=mass*(j[i,state]/(j[i,pair[0]]+j[i,pair[1]]))
    return result
def tapes():
    towards=lambda a,b:float(np.nextafter(a,b))
    return {
        'empty':([],[]),
        'neutral':([.1,.5,.94],[.1,.5,.94]),
        'exact_cap':([21/32,11/32,3/8],[20/32,12/32,3/8]),
        'one_ulp_out':([21/32,11/32,.5],[towards(20/32,0),towards(12/32,1),.5]),
        'ties':([.25,.75,.5,.25,.75,.5],[.625,.375,.5,.625,.375,.625]),
        'broad_subset':([.5,.25,.75,.65]+[.375]*16,[.995,.35,.66,.65]+[.375]*16),
        'tiny':([towards(1.,0.),2.**-1022,2.**-1022,towards(0.,1.),.99999999999999],[2.**-1022,.9,towards(0.,1.),.25,.99]),
        'mixed':([.125,.27,.79,.88,.99],[.18,.7,.1,.881,.99])
    }
def enumerate_sharp(qs,pp,k):
    """Enumerate all distinct labels/subsets. Neutral-coordinate choices carry explicit multiplicities."""
    ratios=[label_ratios(frac(q),frac(p)) for q,p in zip(qs,pp)]
    changed=[i for i,z in enumerate(ratios) if z!=(1,1)];zeros=len(ratios)-len(changed)
    top={n:F(0) for n in range(len(ratios)+1)};tries=0
    for size in range(len(changed)+1):
        for subset in combinations(changed,size):
            bound=math.prod((max(ratios[i]) for i in subset),start=F(1));best=F(0)
            for labels in product((0,1),repeat=size):
                harm=math.prod((ratios[i][y] for i,y in zip(subset,labels)),start=F(1));best=max(best,harm)
            assert best==bound
            for zz in range(zeros+1):
                count=size+zz;top[count]=max(top[count],bound);tries+=2**count*math.comb(zeros,zz)
    assert tries==3**len(ratios)
    return dict(labelled_subsets=tries,sharp_by_size={str(n):log_fraction(v) for n,v in top.items()},
        within_average=all(bound<=(1/RATIO)**n for n,bound in top.items() if n>=k))
def fixture():
    out={}
    for key,(q,g) in tapes().items():
        arms={}
        for mode in MODES:
            z=plan(q,g,mode);z['enumeration']=enumerate_sharp(q,z['p'],z['k']);arms[mode]=z
        out[key]=dict(q=q,g=g,arms=arms)
    return out
if __name__=='__main__':
    (HERE/'transform_fixture.json').write_text(json.dumps(fixture(),indent=2,allow_nan=False)+'\n')
