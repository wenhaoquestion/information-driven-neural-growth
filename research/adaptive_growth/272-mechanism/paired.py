"""Compare with returning each exception to its original table on the same fit."""
import csv
import sys
import numpy as np
from rates import (setup, OLD, BASE, PREV, BAND, ONE, Path, key, SIZE, DIV, ceil,
                   N, units, F)
from search import load
from anchors import Plan, curves, dense, compose, axes, integral, OLD as KNOTS
from linked import C, COST
from certify import ask, PAD
from sharpen import GRID
from tolerance import deletion, margin

TRIALS = ((15,16),(39,32))
LATER = ((15,48),(15,64))
MESH = 4096


def envelope(fun):
    # On this entire prior range, a signed optimum exists. With a full
    # core, smaller side levels and buying lose to a fixed mixture.
    forced = np.array(list(margin(C,deletion(C))))[10:20]
    assert forced.min()>1e-5
    r = C.r
    mids = (r[1:]+r[:-1])/2
    t = np.r_[r,mids,mids]
    idx = np.r_[np.arange(len(r)),np.arange(len(r)-1),np.arange(1,len(r))]
    domain = (t>=.30-1e-9)&(t<=.845+1e-9)
    a,b = [t*z[idx,0]+(1-t)*z[idx,1]+PAD for z in C.pair]
    small = C.interp(COST[2])(t)
    buyer = C.interp(ask(C.interp(C.all),r))(t)
    assert (small-(a+b)/2)[domain].min()>1e-4
    assert (buyer-np.maximum(a,b))[domain].min()>.002
    # A short linear spline bounds F(off)-F(on). Check it against a
    # feasible off policy and signed lower chords at all intersections.
    knots = np.arange(300,851,25)
    take = np.unique(np.r_[GRID,t])
    take = take[(take>=.30)&(take<=.85)]
    result = []
    for s in (0,1):
        # The signed lower curves list plus first. The feasible knot
        # array lists minus first, so this is the opposite sign.
        ref = C.pair[s]
        centers = (fun[1-s,knots]-fun[s,knots])*1e6
        heights = np.rint(centers)+9
        upper = np.interp(take,knots/1000,heights)*1e-6
        for lo,hi,y,z in zip(take[:-1],take[1:],upper[:-1],upper[1:]):
            k = np.argmin(abs(r-(lo+hi)/2))
            for u,target in ((lo,y),(hi,z)):
                diff = u*ref[k,0]+(1-u)*ref[k,1]+PAD-np.interp(u,GRID,fun[s])
                assert diff<target-1e-7,(s,u,diff,target)
        result.append(heights)
    return knots/1000,np.array(result)


def rows(p,s,fun,knots,height,trials):
    cuts,blocks = [],[]
    for a,t in trials:
        for j in (0,1):
            raw,nodes = dense((p+s)/2,fun[j])
            x = np.unique(np.r_[nodes,knots,p/2,(1+p)/2])
            x = x[(x>=p/2)&(x<=(1+p)/2)]
            x = x[np.r_[True,np.diff(x)>1e-12]]
            assert abs(x[0]-p/2)<1e-12 and abs(x[-1]-(1+p)/2)<1e-12
            # True signed cost minus a times the off-minus-on gap.
            # Chord the signed cost on the refined knots too.
            value = np.interp(x,GRID,fun[j])
            diff = np.interp(x,knots,height[j])
            y = value+((1+a)*(1+t)-a*diff)*1e-6
            slope = np.diff(y)/np.diff(x)
            intercept = y[:-1]-slope*x[:-1]
            lines = compose(p,np.c_[intercept+slope,intercept])
            cuts.append(len(lines))
            blocks.append(lines)
    return cuts,blocks


def build(root,trials=TRIALS,dest="paired.csv"):
    fun = curves(KNOTS)
    knots,height = envelope(fun)
    print('Upper signed gaps in millionths',height.tolist(),flush=True)
    d,*_ = setup(OLD)
    with (root/dest).open('w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['score','terms','price']+[f'{a}_{t}_{s}_{j}' for a,t in trials
                   for s in ('to_plus','to_minus') for j in range(12)])
        for i in BAND:
            p = i/100
            fit = Plan(root,p,'Score').fit(1)
            ref = np.ascontiguousarray(fit[6][:,2:])
            cuts,where,blocks = [],[0],[]
            for s in fit[8]:
                lengths,arr = rows(p,s,fun,knots,height,trials)
                cuts.extend(lengths)
                blocks.extend(arr)
                where.append(sum(cuts))
            mat = np.ascontiguousarray(np.vstack(blocks))
            assert mat.min()>-.61,mat.min()
            out = np.zeros(len(mat)+1)
            terms = integral(root)(MESH,1024,axes(MESH),p,1,ref,
                                   np.array(where,dtype=np.int32),mat,out)
            pay = np.maximum.reduceat(out[1:],np.r_[0,np.cumsum(cuts)[:-1]])
            assert units(F('6.624999')+F(str(out[0])))==d.ch[i,1][0]
            w.writerow([i,terms,out[0],*pay.reshape(12,-1).T.ravel()])
            f.flush()


if __name__=='__main__':
    build(Path(sys.argv[1]))
    build(Path(sys.argv[1]),LATER,"later.csv")
