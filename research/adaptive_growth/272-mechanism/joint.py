"""Combine both comparisons by the same outside map and exact edit count."""
import csv
import sys
import numpy as np
from limit import LATER, arrays, offer, load, Path, SLOTS, INDEX
from rates import (setup, OLD, BASE, PREV, BAND, ONE, N, SIZE, FLIP, DIV, ceil,
                   key, floors, prices, feasible, different, PRICE)
from search import Search


def tighten(root,d,X):
    bill = feasible(PREV,d)
    rates = prices(root,d)
    tax = np.zeros_like(X)
    for i in range(50,100):
        s = (d.score[i]-d.gate[i])//DIV
        fixed,v = bill[i]
        w = np.array([ceil(t) for t in v])
        for k,A in enumerate((X,X[:,FLIP])):
            if (i==50 and k) or (i in BAND and not k):
                continue
            g = np.minimum(max(0,s),different(d,i,A,1))
            u = ceil(fixed-d.gate[i])+np.minimum(0,A@w)+np.minimum(0,(N-A)@w)
            extensions = []
            for q in (0,1):
                # Spread any guaranteed surplus across six edits. When
                # negative, conservatively charge it to every edit.
                gap = floors(d,i,A,q)-np.maximum(g,u)
                reserve = np.minimum(gap,gap//6)
                extensions.append(np.maximum(0,np.array(rates[i,q][0])+reserve[:,None]))
            order = FLIP if k else range(12)
            tax += np.minimum(*extensions)[:,order]//PRICE
    return tax


def combine(root):
    d,*table = setup(OLD)
    X,cost = load(root)['outside']
    tax = tighten(root,d,X)
    assert (tax>=cost[:,2:14]).all()
    print('Tightened minima',np.round(tax.min(0)/ONE,7),flush=True)
    search = Search(d,table,(X,cost),True)
    block = list(arrays(root,X,LATER,"later.csv"))
    remove = INDEX<X[:,SLOTS]
    with (root/'joint.csv').open('w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow('price count survivors direct joint'.split())
        for t in (48,52,56,57,58,60,64):
            penalty = t*tax[:,SLOTS]
            for k in range(1,7):
                cap = offer(block,k,0,LATER)
                pair = np.where(remove,cap[0][:,SLOTS],cap[1][:,SLOTS])-penalty
                pa = np.partition(pair,-k,axis=1)[:,-k:].sum(1)
                # Zero or negative already suffices to exclude a strict win.
                mask = pa>0
                pos = np.where(mask)[0]
                mx = np.full(len(pos),-10**17,dtype=np.int64)
                for h,v in enumerate(search.v):
                    direction = remove[pos] if h<11 else ~remove[pos]
                    move = np.where(direction,v[SLOTS],-v[SLOTS])
                    gain = move-(t+1)*search.inside[SLOTS]-penalty[pos]
                    direct = search.base[h,pos]+np.partition(gain,-k,axis=1)[:,-k:].sum(1)
                    mx = np.maximum(mx,direct)
                best = int(mx.max(initial=-10**17))
                top = int(np.minimum(mx,pa[pos]).max(initial=-10**17))
                w.writerow([t,k,len(pos),best if len(pos) else '',max(0,top)])
                print(t,k,len(pos),round(max(0,top)/ONE,8),flush=True)


if __name__=='__main__':
    combine(Path(sys.argv[1]))
