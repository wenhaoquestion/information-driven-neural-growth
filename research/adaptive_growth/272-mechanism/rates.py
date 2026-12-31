"""Bound the price of retaining any six-entry mask on the outside scores."""
import csv
from itertools import product
import sys
import numpy as np
from anchors import BASE, CREDIT, PRICE, MESH, BAND, Path
PREV = BASE/'260-mechanism'
sys.path.insert(0,str(PREV))
from converse import (setup, feasible, different, ceil, N, SIZE, DIV, ONE, FEE,
                      FLIP, F, units, key, lines, direct)
from pilot import candidates

OLD = BASE/'245-mechanism'


def prices(root,d):
    # Signed and nonsigned components use the same reference for each i,q.
    with (root/'anchors.csv').open() as f:
        rows = list(csv.reader(f))[1:]
    out = {}
    for (i,q),r in zip(product(range(50,100),range(2)),rows,strict=True):
        z,base = d.ch[i,q]
        assert (int(r[0]),int(r[1]),int(r[3]))==(i,q,MESH) and len(r)==102
        assert z==units(F('6.604999')+F(q,50)+F(r[5]))
        a,b = [],[]
        for j,n in enumerate(SIZE):
            m = [units(F(r[6+j+12*h])/n) for h in range(8)]
            # A free policy also lower-bounds a costly one. The credit
            # can improve by at most its entire value on one code.
            a.append(max(0,min(base[h][j]-m[4+h] for h in range(4)))//DIV)
            b.append(ceil(max(0,max(m[h]-base[h][j] for h in range(4)))))
        out[i,q] = (a,b)
    return out


def initial(d):
    # A strict improvement cannot lose to Gate, so screen at cutoff zero.
    corners = np.array(list(product(*[(0,n) for n in SIZE])))
    outer,inside = np.zeros((2,len(corners)),dtype=np.int64)
    for i in range(50,100):
        s = (d.score[i]-d.gate[i])//DIV
        for k,X in enumerate((corners,corners[:,FLIP])):
            if i==50 and k:
                continue
            excess = np.minimum(max(0,s),different(d,i,X,1))
            if i in BAND and not k:
                inside += excess
            else:
                outer += excess
    target = -int(inside.min())
    C = np.array([x for x in candidates((outer+inside).tolist(),0)
                  if x<=tuple(N-x)])
    X = np.array([x for x in candidates(outer.tolist(),target)
                  if x<=tuple(N-x)])
    return C,X,target


def floors(d,i,X,q):
    # Use all pairs of contents including repeats for this absolute floor.
    z,T = d.ch[i,q]
    p = np.array([[ceil(t-u) for t,u in zip(col,T[0])] for col in T]).T.copy()
    base = (z-sum(v*n for v,n in zip(T[0],SIZE))-d.gate[i])//DIV
    return base-(X@p).max(axis=1)-((N-X)@p).max(axis=1)


def outside(root,d,X):
    # gate and ext are lower bounds on the excess over the two controls.
    # At price zero Gate's comparison uses a distinct-content floor.
    bill = feasible(PREV,d)
    rates = prices(root,d)
    gate,band,over = np.zeros((3,len(X)),dtype=np.int64)
    tax,credit = np.zeros((2,len(X),12),dtype=np.int64)
    for i in range(50,100):
        s = (d.score[i]-d.gate[i])//DIV
        fixed,v = bill[i]
        w = np.array([ceil(t) for t in v])
        for k,A in enumerate((X,X[:,FLIP])):
            if i==50 and k:
                continue
            g = np.minimum(max(0,s),different(d,i,A,1))
            if i in BAND and not k:
                band += g
                continue
            gate += g
            u = ceil(fixed-d.gate[i])+np.minimum(0,A@w)+np.minimum(0,(N-A)@w)
            gap = []
            for q in (0,1):
                v0 = floors(d,i,A,q)
                # Also works against Gate after subtracting the certified
                # unpriced excess g. Use a common conservative increment.
                slack = np.maximum(0,np.maximum(g,u)-v0)
                gap.append((v0,np.maximum(0,np.array(rates[i,q][0])-slack[:,None])))
            order = FLIP if k else range(12)
            tax += np.minimum(gap[0][1],gap[1][1])[:,order]//PRICE
            loss = np.maximum(0,u-np.minimum(gap[0][0],gap[1][0]))
            over += (loss-CREDIT-1)//(-CREDIT)
            amount = np.maximum(rates[i,0][1],rates[i,1][1])
            credit += (amount[list(order)]-CREDIT-1)//(-CREDIT)
    return gate,band,tax,credit,over


def launch(root):
    d,low,actual,rate = setup(OLD)
    C,X,target = initial(d)
    print('Before final tests',len(C),len(X),flush=True)
    # Evaluate both global reflections of the unknown optimal common map.
    A = np.vstack([C,C[:,FLIP],X])
    g,b,tax,credit,over = outside(root,d,A)
    take = g[:len(C)]+b[:len(C)]<=0
    keep = g[2*len(C):]<=target
    c,x = C[take],X[keep]
    print('Eligible',len(c),len(x),'outside cap',target/ONE,flush=True)
    z = np.r_[take,take,keep]
    with (root/'rates.csv').open('w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['kind','counts','gate','credit_overhead']+
                   [f'{label}_{j}' for label in ('tax','credit') for j in range(12)])
        for j in np.where(z)[0]:
            w.writerow(['common' if j<2*len(C) else 'outside',key(A[j]),g[j],
                        over[j],*tax[j],*credit[j]])
    assert tax[z].min()>0
    print('Minimum rates',np.round(tax[z].min(0)/ONE,7))
    print('Maximum rates',np.round(credit[z].max(0)/ONE,7))
    print('Maximum slack',over[z].max()/ONE)


if __name__=='__main__':
    launch(Path(sys.argv[1]))
