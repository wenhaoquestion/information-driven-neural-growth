"""Rebuild the comparison in floating point on each of the 36 ordered codes."""
import csv
from itertools import product
import os
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
PREV = HERE.parent/'272-mechanism'
sys.path.insert(0,str(PREV))
try:
    os.chdir(PREV)
    from recheck import (prior, screens, charges, dp, N, REV, IDX, SCALE,
                         maps, point, close, UNIT)
finally:
    os.chdir(HERE)


def physical():
    with (HERE/'offers.csv').open() as f:
        rows = list(csv.reader(f))[1:]
    x,remove,add = [np.array([list(map(int,r[h])) for r in rows]) for h in range(3)]
    assert (remove<=x).all() and (add<=N-x).all()
    off = maps(x)
    # Remove the first ones, add the last zeros. Even opposite edits
    # in one orbit would have to use distinct entries.
    on = (off & ~maps(remove)) | ~maps(N-add)
    hit = on^off
    assert np.all(hit.sum(1)==(remove+add).sum(1))
    assert np.all(hit.sum(1)<=6)
    return x,off,on,hit,np.array([list(map(int,r[3:])) for r in rows])/UNIT


def check():
    data,g,high,low,fixed,rate,_ = prior()
    z,n = screens(data,g)
    outside = z[n:]
    common = z[:n]
    try:
        os.chdir(PREV)
        gt,tax,_,over,credit = charges(data,g,z)
    finally:
        os.chdir(HERE)
    x,off,on,hit,expected = physical()
    order = {tuple(v):j for j,v in enumerate(x)}
    pick = [order[tuple(v if v[2] else N-v)] for v in common]
    assert len(set(pick))==len(order)==750
    minus = np.loadtxt(PREV/'anchors.csv',delimiter=',',skiprows=1)[21:41:2,6:54]
    raw = np.loadtxt(HERE/'prices.csv',delimiter=',',skiprows=1)
    alt = -raw[:,5:].reshape(10,12,2,5)[:,IDX]/N[IDX,None,None]
    assert np.array_equal(raw[::24,2],data[21:41:2,5])
    old = np.stack(low[1:],axis=-1)
    assert np.max(abs(alt))<1
    mult = np.array([4,10,20,40,80])
    neg = over[:n]+(credit[:n,IDX]*hit[pick]).sum(1)
    close(neg,expected[pick,0],2e-6)
    results = []
    for j in range(10):
        u = point(off,tuple(a[j:j+1] for a in high))
        force = data[20+2*j]
        assert 6.604999+force[5]-force[6:].reshape(4,12).max(0).sum()>u.max()+.001
        free = data[21+2*j,6:].reshape(4,12)
        bump = np.maximum(0,(minus[j].reshape(4,12)-free).max(0))/N
        cnt = hit@bump[IDX]
        trials = []
        for s in product((0,1),repeat=2):
            source = np.array(s)[off.astype(int)]
            base = low[0][j]+old[j,np.arange(36),source].sum(1)
            charged = (cnt+u-base)*SCALE/512
            by_target = []
            for v in product((0,1),repeat=2):
                target = np.array(v)[on.astype(int)]
                pair = alt[j,np.arange(36),source]
                same = old[j,np.arange(36),source,None]
                bill = low[0][j]+np.where((source==target)[:,:,None],same,pair).sum(1)
                lower = (bill-u[:,None])*SCALE/mult
                identical = np.all(source==target,axis=1)
                if s==v and s[0]==s[1]:
                    assert identical.all()
                    lower[:] = 0
                by_target.append(lower)
            best = np.max(by_target,axis=0)-5*charged[:,None]
            best[base>u] = np.inf
            trials.append(np.column_stack([best.max(1),best]))
        results.append(np.min(trials,axis=0))
    results = np.array(results)
    close(results[:,:,0].T,expected[:,1:11],1e-7)
    net = results.sum(0)[pick]-4*neg[:,None]
    close(net,expected[pick,11:],1e-5)
    floor = net[:,0].min()
    paired = net[:,0].reshape(2,-1).max(0).min()
    assert floor>.04003 and paired>.13956
    print('750 ordered offers, 7500 score guarantees and all five scales')
    print('All and reflected',round(floor,7),round(paired,7))
    xx = maps(outside)
    cap = np.minimum(point(xx,high)*SCALE,sum(g[10:20])*SCALE-gt[n:])
    joint = cap-dp(xx,low,4*tax[n:,IDX]+5*rate).min(0)
    assert abs(joint.max()-.891879)<1e-6
    possible = xx[joint>.06941]
    assert len(possible)==1913
    print('Price screen by ordered dynamic program',len(possible))
    i = 20
    skip,ask = data[2*i:2*i+2]
    assert 6.604999+skip[5]-skip[6:].reshape(4,12).max(0).sum()>g[i]+.009
    price = 6.624999+ask[5]-g[i]
    p,m = (ask[6:30].reshape(2,12)/N)[:,IDX]
    assert price-m.sum()>.00021
    assert min(price-np.delete(p,j).sum() for j in range(36))>.000042
    for group,limit in [(off,7.60),(possible,5.75)]:
        gap = min((price-np.where(y,p,m).sum(1)).min() for y in (group,~group))*1e6
        assert gap>limit
        print('Score 70 minimum split gap',round(gap,5))
    print('Both signs, all single omissions and first clue checked')


if __name__=='__main__':
    check()
