"""Give each receiving table a fallback that works for any misrouted prior."""
from pathlib import Path
import csv
import itertools
import sys
import numpy as np
from converse import BASE, PREV, FEE, setup, feasible, SIZE, GATE, direct
sys.path.insert(0,str(BASE/'161-mechanism'))
from certify import Curves, COUNTS, SETS, ORD, PAD, ask
from bounds import axes

OLD = BASE/'161-mechanism'
WEIGHTS = (0,.25,.5,.75,.90,.95,.98,1)
J = ((1,1),(3,1),(3,3),(1,-1),(3,-1),(3,-3),(5,5),(5,-5))
CORE = tuple(range(8))
PART = (0,1,2,3,6,7)


def deletion(c):
    # Delete a specified member of orbit j. Other singletons can be
    # the cheapest available. Buy may use a free new table after the clue.
    m = COUNTS[COUNTS.sum(1)>4]
    price = np.array([c.sides[:,group].min(axis=1) for group in SETS])
    sides = price[m].sum(axis=1)
    bought = ask(c.interp(c.all),c.r)
    def gap(j):
        u = np.delete(np.repeat(c.single,ORD,axis=1),sum(ORD[:j]),axis=1)
        others = np.c_[np.zeros(len(c.r)),np.sort(u,axis=1).cumsum(axis=1)]
        a = (sides+others[:,m.sum(1)-5].T).min(axis=0)+c.single[:,j]+c.base
        return np.minimum(a,bought)
    return np.stack([gap(i) for i in CORE],axis=1)


def endpoints(r):
    # Use one feasible line on each half interval, check both ends.
    idx = np.arange(len(r))
    mid = (r[:-1]+r[1:])/2
    return np.r_[r,mid,mid],np.r_[idx,idx[:-1],idx[1:]]


def margin(c,d):
    x,k = endpoints(c.r)
    y = np.array([np.interp(x,c.r,col) for col in d.T]).T
    for i in range(50,100):
        use = (x>=i/200-1e-10)&(x<=(100+i)/200+1e-10)
        vals = []
        for w in WEIGHTS:
            t = c.pair[0]*(1-w)+c.pair[1]*w
            ref = x*t[k,0]+(1-x)*t[k,1]+PAD
            vals.append((y-ref[:,None])[use].min(axis=0))
        yield np.max(vals,axis=0)


def points(group):
    return sorted(set((s*a,s*b) for j in group for s in (1,-1)
                      for a,b in (J[j],J[j][::-1])))


def fallback(group,priors,n=128):
    # A symmetric table on the folded positive quadrant. Each Gaussian
    # overflow bin is part of the policy, with exactly integrated moments.
    action = np.array(points(group))/5
    table = axes(n)
    table[-1,:3] = (1,table[-1,1]/(1-np.exp(-64/3)),1)
    a,b,z = np.diff(table[:,:3],axis=0).T
    P,Q = np.outer(a,z),np.outer(z,a)
    U,V = np.outer(b,z)*2/3,np.outer(z,b)*2/3
    # Posterior variate on the broad axis has conditional mean 2x/3.
    X = np.array([P*(x*x+y*y)/2-U*(x+y) for x,y in action]).reshape(len(action),-1)
    Y = np.array([Q*(x*x+y*y)/2-V*(x-y) for x,y in action]).reshape(len(action),-1)
    idx = np.arange(X.shape[1])
    for t in priors:
        best = (t*X+(1-t)*Y).argmin(axis=0)
        yield (X[best,idx].sum(),Y[best,idx].sum())


def damage(c,group):
    # Upper line for fallback minus lower chord for unrestricted buyer.
    t = np.array(list(fallback(group,c.r)))
    x,k = endpoints(c.r)
    low = np.minimum(c.all,ask(c.interp(c.all),c.r))
    loss = x*t[k,0]+(1-x)*t[k,1]+2e-7-np.interp(x,c.r,low)
    # Max of loss/(1-t) can be loose near certainty. Try fixed slopes
    # and retain the cheapest affine nonnegative majorant at the mean.
    sl = np.arange(-128,33)/2048
    out = []
    for i in range(50,100):
        lo,hi = i/200,(100+i)/200
        assert all(min(abs(c.r-r))<1e-12 for r in (lo,hi))
        use = (x>=lo-1e-10)&(x<=hi+1e-10)
        height = np.maximum(0,loss[use])[:,None]-(x[use,None]-i/100)*sl
        out.append(height.max(axis=0).min())
    return np.array(out)


def frozen(root):
    from charges import FLIP
    d,_,_,_ = setup(PREV)
    bills = feasible(root,d)
    def cost(x):
        return (direct({i:b for i,b in bills.items() if not 60<=i<=69},x)
                +direct(d.lines,x)
                +direct({i:b for i,b in bills.items() if i>50},[x[j] for j in FLIP]))
    win = min((cost(x),x) for x in itertools.product(*[(0,n) for n in SIZE]))
    print('Frozen common saving over product sign',round((cost(GATE)-win[0])/FEE,8))
    print('Frozen common corner',''.join(map(str,win[1])))
    # Subtract feasible padding from the displayed nominal bill.
    common = win[0]/(FEE*10**6)-2e-7
    print('Frozen common nominal',round(common,12))
    with (root/'examples.csv').open() as f:
        for r in csv.DictReader(f):
            if r['fit']=='fixed':
                print('Fixed net vs frozen common',r['error'],
                      round(1e6*(common-float(r['net_half'])),7))


def run(root):
    c = Curves(OLD/'knots.txt',False)
    assert len(points(CORE))==20 and len(points(PART))==14
    drop = np.array(list(margin(c,deletion(c))))
    assert drop[:31].min()>5e-6 and drop[31:,PART].min()>4e-6
    full,part = [damage(c,j) for j in (CORE,PART)]
    total = 0
    with (root/'fallback.csv').open('w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow('score retained margin_micro loss_cap_micro'.split())
        for j in range(50):
            group,D = (CORE,full) if j<=30 else (PART,part)
            cap = int(np.ceil(D[j]*10**6))
            w.writerow([50+j,len(points(group)),int(np.floor(drop[j,list(group)].min()*1e6)),cap])
            total += (1+(j>0))*cap
    print('Upper slope including one trigger',total+99,'/ 99')
    with (PREV/'bounds.csv').open() as f:
        start = float(list(csv.DictReader(f))[1]['firing_lower'])
    print('Safe to error below',round(start*99/(total+99),12))
    frozen(root)


if __name__=='__main__':
    run(Path(sys.argv[1]))
