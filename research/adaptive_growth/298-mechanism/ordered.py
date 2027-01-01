"""Second combination of released columns, expanded onto the 36 ordered predictions."""
import os
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import csv
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
PREV = HERE.parent/'272-mechanism'
sys.path.insert(0,str(PREV))
try:
    os.chdir(PREV)
    from recheck import prior, screens, charges, dp, N, IDX, SCALE, maps, point, UNIT
    from audit import MIX, PAIRS
    from paired import C, KNOTS, COST
finally:
    os.chdir(HERE)


def menu():
    # Both one-sided feasible lines, evaluated at the endpoints of each
    # overlapping half interval and each interior lower knot.
    knots = np.linspace(0,1,1001)
    lower = np.array([np.interp(knots,C.r,y) for y in COST[1:4]])
    pure = np.loadtxt(KNOTS/'signed.csv',delimiter=',',skiprows=1)[::-1,1]
    x = knots[1:-1]
    q = .28+.44*x
    buy = .02+q*np.interp(.72*x/q,C.r,C.all)+(1-q)*np.interp(.28*x/(1-q),C.r,C.all)
    lower[0,1:-1] = np.maximum(lower[0,1:-1],np.minimum(buy,pure-1e-7))
    margins = []
    for j,(a,b) in enumerate(zip(C.r,C.r[1:])):
        mid = (a+b)/2
        for u,v,k in [(a,mid,j),(mid,b,j+1)]:
            u,v = max(.501,u),min(.918,v)
            if v<=u:
                continue
            pts = np.r_[u,knots[(knots>u)&(knots<v)],v]
            p,n = C.pair[1][k]
            gaps = np.array([np.interp(pts,knots,y) for y in lower])-n-pts*(p-n)-3e-8
            margins.append(gaps.min(1)*1e6)
    gap = np.min(margins,axis=0)
    assert np.all(gap>[.26,147.44,.55])
    print('Rebuilt prior margins',np.round(gap,5))


def code_prices(data,g,common):
    probes = np.genfromtxt('probes.csv',delimiter=',',names=True)
    for i,q in [(86,0),(70,1)]:
        j = i-50
        r = data[2*j+q]
        free = data[2*j+1-q]
        assert 6.604999+free[5]+.02*(1-q)-free[6:].reshape(4,12).max(0).sum()>g[j]+.001
        w = r[6:].reshape(4,12)/N
        z = 6.604999+.02*q+r[5]-g[j]
        menu = (MIX@w)[:,IDX]
        labels = maps(common)
        left,right = menu@labels.T,menu@(~labels).T
        split = min(z-np.max(left[m]+right[n]) for m,n in PAIRS)
        assert split*1e6>(3.61 if i==86 else .192)
        assert min(z-x.sum() for m,x in zip(MIX,menu) if m[0]!=1)>8e-6
        a = probes[probes['score']==i]
        assert (a['reference']==r[5]).all()
        assert np.max(abs(a['base']/N-w[0]))<1e-12
        def cost(field):
            # Replace one ordered entry in an otherwise unchanged table.
            P = np.tile(w[0,IDX],(36,1))
            np.fill_diagonal(P,(a[field]/N)[IDX])
            return (z-P.sum(1))*1e6
        lo = cost('price')/4096
        if i==86:
            assert min(cost('left'))>7.52 and min(cost('right'))>25.1
            assert min(lo)>.00045412
        print('Score, distinct bound, least mass',i,round(split*1e6,5),round(min(lo),9))
    assert min(lo)>.00105235
    return lo,z,w,(a['credit']/N-w[0])*1e6


def split_set(z,w):
    # Enumerate left and right halves separately with a budget on their sum.
    v = w[0]-w[1]
    counts = [range(k+1) for k in N]
    a,b = (np.array(list(product(*part))) for part in (counts[:6],counts[6:]))
    order = np.argsort(b@v[6:])
    b = b[order]
    qty = np.searchsorted(b@v[6:],-z-a@v[:6])
    Y = np.column_stack((np.repeat(a,qty,axis=0),np.vstack([b[:k] for k in qty if k])))
    assert len(Y)==10319
    return Y,-(z+Y@v)*1e6


def offer_caps(common,z,w,credit):
    slack = (w[0]@N-z)*1e6
    cap = {}
    with open('../285-mechanism/offers.csv') as f,open('caps.csv') as g:
        for r,s in zip(csv.DictReader(f),csv.DictReader(g),strict=True):
            assert r['common']==s['common']
            m = np.array([int(a)+int(b) for a,b in zip(r['add'],r['remove'])])
            freq = (slack+credit@m)/512
            up = 4*freq*.04*UNIT/int(r['net'])
            assert abs(float(F(s['excess_upper']))-up)<1e-8
            cap[tuple(map(int,r['common']))] = up
    bounds = np.array([cap[tuple(x if x[2] else N-x)] for x in common])
    assert bounds.max()<.52730 and bounds.reshape(2,-1).min(0).max()<.19337
    print('All 750 mixture prices checked')


def verify():
    menu()
    data,g,high,low,_,rate,_ = prior()
    xx,n = screens(data,g)
    common,B = xx[:n],xx[n:]
    os.chdir(HERE)
    lo,z,w,credit = code_prices(data,g,common)
    offer_caps(common,z,w,credit)
    A,h = split_set(z-w[0]@N,w)
    assert len(B)==12321 and np.max(h)<11.05
    for k,X in enumerate((B,A)):
        os.chdir(PREV)
        gt,tax,*_ = charges(data,g,X)
        os.chdir(HERE)
        x = maps(X)
        origin = np.minimum(point(x,high)*SCALE,g[10:20].sum()*SCALE-gt)
        pay = 4*tax[:,IDX]+5*rate
        empty = origin-point(x,low)*SCALE
        active = origin-dp(x,low,pay).min(0)
        upper = origin-dp(x,low,pay+.1046*4*lo).min(0)
        if k==0:
            assert max(active)<.89188 and abs(max(upper)-.81707916)<4e-6
            print('Active bound after pricing at .70',round(max(upper),7))
        else:
            assert np.maximum(empty,active).max()<-.01284
            a,b = max(upper+.1046*h),max(empty+.1046*h)
            assert abs(a-.80011258)<4e-6 and abs(b-.81692961)<4e-6
            print('All 10319 splits. Best average, active and empty support',
                  round(np.maximum(empty,active).max(),7),round(a,7),round(b,7))


if __name__=='__main__':
    verify()
