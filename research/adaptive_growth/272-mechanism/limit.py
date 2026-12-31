"""Combine the same-assignment comparator and the outside price floor."""
from paired import TRIALS, LATER
from rates import (setup, OLD, BASE, BAND, ONE, Path, key, SIZE, DIV, ceil,
                   N, units, F)
from search import load, SLOTS, INDEX
import sys
import csv
import numpy as np


def arrays(root,X,trials=TRIALS,source="paired.csv"):
    d,low,*_ = setup(OLD)
    with (root/source).open() as f:
        rows = list(csv.reader(f))[1:]
    for i,r in zip(BAND,rows,strict=True):
        assert int(r[0])==i and len(r)==3+24*len(trials)
        z,pay = d.ch[i,1]
        assert z==units(F('6.624999')+F(r[2]))
        # Even the cheapest skipped-clue fit cannot win for the trial
        # tolls, by comparison with two copies of the feasible plus menu.
        skip,P = d.ch[i,0]
        assert skip-sum(n*max(a) for n,a in zip(SIZE,zip(*P)))>d.lines[i][0]+units(F(1,1000))
        base,v = low[i]
        B,c = d.lines[i]
        u = np.array([ceil(a) for a in c])
        start = ceil(B-base)+np.minimum(0,X@u)+np.minimum(0,(N-X)@u)
        # x or its complement uses minus in the off comparison.
        w = np.array([a//DIV for a in v])
        diff = np.array([start-X@w,start-(N-X)@w])
        # Move to plus (formerly minus), or move to minus.
        lift = np.array([ceil(units(F(f)/n)-a) for j in range(2*len(trials))
                         for f,n,a in zip(r[3+j*12:15+j*12],SIZE,pay[1-j%2])])
        yield diff,lift.reshape(len(trials),2,12)


def offer(block,k,j,trials=TRIALS):
    a,t = trials[j]
    out = 0
    for gap,lift in block:
        # Compare when the old bit is one or zero. The sign orientation
        # can vary by score. Equal contents allow zero excess directly.
        scale = k*(1+a)
        u,v = gap[:, :, None]
        scores = np.array([np.maximum(u+k*lift[j,b],v+k*lift[j,1-b]) for b in (0,1)])
        out += (np.maximum(0,scores)+scale-1)//scale
    return out


def bound(X,cost,k,upper):
    pulls = cost[:,2:14][:,SLOTS]
    gains = np.where(INDEX<X[:,SLOTS],upper[0][:,SLOTS],upper[1][:,SLOTS])
    # Dinkelbach with grid rounding. The returned integer is the first
    # hundredth at which every k-edit residual is nonpositive.
    assert pulls.min()>0
    t = 0
    while True:
        assert t<1000000
        objective = 100*gains-t*pulls
        best = np.partition(objective,-k,axis=1)[:,-k:].sum(1)
        j = int(best.argmax())
        order = np.argsort(-objective[j],kind='stable')[:k]
        if best[j]<=0:
            assert t==0 or np.partition(objective+pulls,-k,axis=1)[:,-k:].sum(1).max()>0
            return t,key(X[j]),key(np.bincount(SLOTS[order],minlength=12)),int(best[j])
        t += (int(best[j])-1)//int(pulls[j,order].sum())+1


def run(root,trials=TRIALS,source="paired.csv",dest="limits.csv"):
    X,cost = load(root)['outside']
    block = list(arrays(root,X,trials,source))
    with (root/dest).open('w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow('multiplier trial count ratio_cents outside edited residual ceiling_cents'.split())
        for j,(a,t) in enumerate(trials):
            for k in range(1,7):
                test = bound(X,cost,k,offer(block,k,j,trials))
                row = [a,t,k,*test,max(t*100,test[0])]
                print(*row,flush=True)
                w.writerow(row)


if __name__=='__main__':
    run(Path(sys.argv[1]))
    run(Path(sys.argv[1]),LATER,"later.csv","later_limits.csv")
