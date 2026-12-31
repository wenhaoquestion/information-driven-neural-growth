"""Independent check with 36 physical entries and a budget dynamic program."""
from fractions import Fraction as Q
from pathlib import Path
import json
import os
import sys
import numpy as np

OLD = Path('../233-mechanism').resolve()
sys.path.insert(0,str(OLD))
from audit import (IDX, LABELS, N, REV, SCALE, bills, expenses, inputs, maps,
                   point, read, schedule)


def close(a,b,eps=6e-8):
    assert np.max(abs(np.asarray(a)-b))<eps


def prices(data):
    # Sum in millionths per episode. Expand every orbit into a truth table.
    q = data[21:41:2]
    a = read('anchor.csv')
    c = read('credit.csv')
    plus = np.loadtxt('anchor.csv',delimiter=',',skiprows=1)[:,4:].reshape(10,2,12)
    less = np.loadtxt('credit.csv',delimiter=',',skiprows=1)[:,5:].reshape(10,4,12)
    assert np.array_equal(a['score'],range(60,70)) and np.array_equal(c['score'],a['score'])
    assert np.all(a['toll_micro']==128) and np.all(c['multiplier']==-128)
    assert np.array_equal(a['price'],q[:,5]) and np.array_equal(c['price'],q[:,5])
    at0 = q[:,6:].reshape(10,4,12)
    limits = at0[:,[0,1,0,0],:]
    more = at0.copy()
    more[:,:2,:] = plus
    rates = []
    for values,s in [(more,1),(less,-1)]:
        r = np.min(limits-values,axis=1)
        assert np.all(values <= limits-r[:,None,:]+1e-16)
        skip = data[20:40:2]
        free = skip[:,5]-skip[:,6:].reshape(10,4,12).max(axis=1).sum(axis=1)
        assert np.all(free+min(0,s*128e-6) >
                      q[:,5]+.02-at0[:,0,:].sum(axis=1)+np.maximum(0,r).sum(axis=1))
        rates.append((r.sum(axis=0)/N)[IDX]*SCALE/(128*s))
    fit = read('../221-mechanism/policy.csv')
    fit = fit[fit['kind']=='Flag']
    prob = ((fit['P']+fit['Q']).reshape(10,12)/N)[:,IDX]
    close(prob.sum(axis=1),1,1e-12)
    return prob.sum(axis=0)/99,*rates


def optimum(x,table,tolls):
    # For each score prefix, process one ordered code at a time. 'keep'
    # and 'change' are charged on the identical code in the two physical
    # maps. Unused budget is allowed. Include every adverse flip.
    base,p,m = table
    cost = (base.sum()+p.sum())*SCALE
    prefix = np.vstack([np.zeros(36),np.cumsum((m-p)*SCALE,axis=0)])
    cols = x.T.copy()
    val = np.full(len(x),np.inf)
    for v in prefix:
        for old in (cols,~cols):
            dp = np.zeros((7,len(x)))
            for w,t,bit in zip(v,tolls,old,strict=True):
                keep = w*bit
                changed = (w+t)-keep
                dp[1:] = np.minimum(dp[1:]+keep,dp[:-1]+changed)
                dp[0] += keep
            np.minimum(val,dp[-1],out=val)
    return cost+val


def test():
    here = Path.cwd()
    try:
        os.chdir(OLD)
        data = inputs()
        g,u = bills()
        b,p,m = schedule(data,u)
    finally:
        os.chdir(here)
    hi,lo = [(b[:,j],p[:,j],m[:,j]) for j in (1,0)]
    screen = json.loads((OLD/'screen.json').read_text())
    x,y = [np.array([list(map(int,s)) for s in screen[k+'_vectors']]) for k in ('common','outside')]
    assert (len(x),len(y))==(749,3966)
    a,_ = expenses(data,g,y)
    fixed,rate,credit = prices(data)
    witness = json.loads(Path('witness.json').read_text())
    close(fixed,np.array(witness['fixed_rates'])[IDX],1e-12)
    close(rate,np.array(witness['relaxed_coefficients'])[IDX],1e-12)
    inside = maps(np.vstack([x,x[:,REV]]))
    outside = maps(y)
    first = point(inside,lo)*SCALE
    second = np.minimum(point(outside,hi)*SCALE,sum(g[10:20])*SCALE-a)

    def lower(t):
        z = first-optimum(inside,hi,t*fixed)
        return max(0,z.reshape(2,-1).max(axis=0).min())-1

    def retained(t):
        z = second-optimum(outside,lo,t*(rate if t>=0 else credit))
        return z.max()

    def upper(t):
        return max(.85,retained(t))-1

    rows = read('bounds.csv')
    a0,b0 = lower(0),upper(0)
    for r in rows:
        t = int(r['toll_micro'])
        close([lower(t),upper(t),a0-t*10/99,b0-t*10/99,a0-t,b0-t],list(r)[1:])
    for k,fn in [('lower',lower),('upper',upper)]:
        z = witness[k]['root_micro']
        close(z,float(Q(witness[k]['ratio'])),1e-13)
        close(fn(z),0)
        assert fn(z-.0001)>1e-6 and fn(z+.0001)<-1e-6
        print(k,'crossing %.8f'%z,flush=True)
    probes = read('frequency.csv')
    for r in probes:
        s = int(r['multiplier'])
        limit = retained(s)
        close(limit,r['gross_cap_micro'])
        close((1.01916-limit)/(s-1),r['lower_rate' if s>1 else 'upper_rate'])
    print('DP matched 7 tariffs, 2 crossings and',len(probes),'auxiliary caps')


if __name__=='__main__':
    test()
