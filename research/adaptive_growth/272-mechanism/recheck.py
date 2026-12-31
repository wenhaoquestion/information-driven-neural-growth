"""Independent screens and search using predecessor audit routines and physical bits."""
from pathlib import Path
from itertools import product
import os
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent/'245-mechanism'
sys.path.insert(0,str(SOURCE))
from verify import (OLD, IDX, LABELS, N, REV, SCALE, bills, expenses, inputs,
                    maps, point, prices, read, schedule, close)
from audit import MIX, REP, interpolate


UNIT = 9900000000


def prior():
    try:
        os.chdir(OLD)
        data = inputs()
        g,u = bills()
        b,p,m = schedule(data,u)
        os.chdir(SOURCE)
        fixed,rate,rebate = prices(data)
    finally:
        os.chdir(HERE)
    high,low = [(b[:,j],p[:,j],m[:,j]) for j in (1,0)]
    return data,g,high,low,fixed,rate,rebate


def screens(data,g):
    all_x = np.array(list(product(*[(0,n) for n in N])))
    o,b = expenses(data,g,all_x)
    common = interpolate(o+b,0)
    c1,c2 = expenses(data,g,common)
    others = interpolate(o,-b.min())
    a,_ = expenses(data,g,others)
    x = common[c1+c2<=0]
    y = others[a<=-b.min()]
    print('Dense screens',len(x),len(y))
    return np.vstack([x,x[:,REV],y]),len(x)*2


def charges(data,g,Z):
    # Independently recompute the four-column floors including the
    # identical fallback, and the feasible signed alternative at each score.
    signed = read('../260-mechanism/lines.csv')
    old = read('../221-mechanism/policy.csv')
    a = np.loadtxt('anchors.csv',delimiter=',',skiprows=1)
    assert np.array_equal(a[:,5],data[:,5])
    raw = data[:,6:].reshape(100,4,12)
    minus,plus = a[:,6:].reshape(100,2,4,12).transpose(1,0,2,3)
    less = np.maximum(0,np.min(raw-plus,axis=1))*SCALE/N
    more = np.maximum(0,np.max(minus-raw,axis=1))*SCALE/N
    gt,extra = np.zeros((2,len(Z)))
    tax,tight,credit = np.zeros((3,len(Z),12))
    for j in range(50):
        i = j+50
        row = old[(old['score']==i)&(old['kind']=='Gate')]
        left = row['P']/2+(row['P']+row['Q'])*i/200
        def new(sign):
            r = signed[(signed['kind']=='Gate')&(signed['score']==i)&(signed['sign']==sign)]
            return (left*r['pos']+(row['P']+row['Q']-left)*r['neg'])/N
        pos,neg = new(1),new(-1)
        v = (neg-pos)*SCALE
        base = -((N*np.array([b<0 for a,b in REP]))@v) if i<=63 else 0
        for mirror in (0,1):
            if (i==50 and mirror) or (not mirror and 60<=i<=69):
                continue
            order = REV if mirror else list(range(12))
            x = Z[:,order]
            u = base+np.minimum(0,x@v)+np.minimum(0,(N-x)@v)
            distinct = np.full(len(x),np.inf)
            same = np.inf
            total = []
            for r in (2*j,2*j+1):
                z = (data[r,5]+6.604999+.02*(r%2)-g[j])*SCALE
                menu = raw[r].T@MIX.T*SCALE
                same = min(same,z-menu.sum(0).max())
                one = (x/N@menu).T.copy()
                two = menu.sum(0)[:,None]-one
                total.append(z-one.max(0)-two.max(0))
                for k,m in enumerate(MIX):
                    use = np.arange(len(MIX))!=k if max(m[:2])==1 else slice(None)
                    np.minimum(distinct,z-one[k]-two[use].max(0),out=distinct)
            excess = np.minimum(max(0,same),distinct)
            gt += excess
            gap = np.asarray(total)-np.maximum(u,excess)
            def increment(offset):
                return np.maximum(0,less[2*j:2*j+2,None,:]+offset[:,:,None]).min(0)[:,order]/6144
            tax += increment(np.minimum(0,gap))
            tight += increment(np.minimum(gap,gap/6))
            extra += np.maximum(0,u-np.min(total,axis=0))/512
            credit += more[2*j:2*j+2].max(0)[order]/512
    return gt,tax,tight,extra,credit


def dp(x,cost,amount):
    # Exact edit counts 0 through 6. Columns are maps. Maintain the
    # cheapest partial bill after k changes among the bits seen so far.
    base,plus,minus = cost
    fixed = (base.sum()+plus.sum())*SCALE
    prefix = np.vstack([np.zeros(36),np.cumsum((minus-plus)*SCALE,axis=0)])
    best = np.full((7,len(x)),np.inf)
    for v in prefix:
        for y in (x.T,(~x).T):
            val = np.full_like(best,np.inf)
            val[0] = 0
            for bit,delta,t in zip(y,v,amount.T):
                off = bit*delta
                val[1:] = np.minimum(val[1:]+off,val[:-1]+delta-off+t)
                val[0] += off
            best = np.minimum(best,val)
    return best[1:]+fixed


def paired(x,cost,tight,amount,low,high):
    # Reconstruct the later (15,48) comparison for each actual entry.
    # Write it in terms of the off price and the two options for signs.
    raw = np.loadtxt('later.csv',delimiter=',',skiprows=1)
    shifted = raw[:,3:27].reshape(10,2,12)/N
    feasible = np.array([point(x,tuple(a[i:i+1] for a in high)) for i in range(10)])
    A,B,C = low
    slacks = np.array([feasible-(A[:,None]+B.sum(1)[:,None]+(C-B)@z.T)
                       for z in (x,~x)])
    first = shifted[:,0,IDX]+C
    second = shifted[:,1,IDX]+B
    for k in range(1,7):
        increments = np.zeros(x.shape)
        for i in range(10):
            one = np.where(x,first[i],second[i])+slacks[0,i,:,None]/k
            other = np.where(x,second[i],first[i])+slacks[1,i,:,None]/k
            increments += np.maximum(0,np.maximum(one,other))*SCALE/16
        cap = np.sort(increments-58*tight,axis=1)[:,-k:].sum(1)
        joint = np.minimum(cap,cost-amount[k-1])
        assert joint.max()<-1e-7
        print('Ordered joint at 58',k,'maximum below',round(joint.max()+1e-6,6))


def main():
    data,g,high,low,fixed,rate,rebate = prior()
    Z,n = screens(data,g)
    gt,tax,tight,extra,credit = charges(data,g,Z)
    assert abs((extra+np.sort(credit[:,IDX])[:,-6:].sum(1)).max()+10/99-0.555381095050505)<1e-5
    print('Upper query probability on a free optimum below 0.55539')
    rows = read('bounds.csv')
    old = maps(Z[:n])
    first = point(old,low)*SCALE
    x = maps(Z[n:])
    second = np.minimum(point(x,high)*SCALE,sum(g[10:20])*SCALE-gt[n:])
    for row in rows:
        t = row['cents']/100
        if t<=8:
            chol = t*credit[:n,IDX]+(1+t)*fixed
            cmp = first-t*extra[:n]-dp(old,high,chol).min(0)
            close(cmp.reshape(2,-1).max(0).min(),row['lower_active']/(100*UNIT),2e-6)
    for t in (0,1,4,8,16,64):
        penalty = t*tax[n:,IDX]+(1+t)*rate
        upper = second-dp(x,low,penalty).min(0)
        close(upper.max(),rows[rows['cents']==100*t]['upper_active'][0]/(100*UNIT),4e-6)
    print('Ordered active bounds match at controls, four, lower transition and selected higher prices')
    probes = np.loadtxt('frequency.txt')
    for outside,inside,_,cap in probes:
        payment = outside*tax[n:,IDX]+inside*(rate if inside>0 else rebate)
        max_gain = (second-dp(x,low,payment).min(0)).max()
        close(max_gain,cap,4e-6)
    print('Three separate rate probes match')
    fee = tight[n:,IDX]
    paired(x,second,fee,dp(x,low,58*fee+59*rate),low,high)


if __name__=='__main__':
    main()
